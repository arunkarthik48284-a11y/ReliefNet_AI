import asyncio
from sqlalchemy import select
from app.agents.llm import generate_agent_reasoning, synthesize_coordination_summary
from app.agents.state import ReliefGraphState
from app.agents.tools import Timer, emit_alert, log_agent_event, reserve_and_dispatch_order, set_agent_status
from app.core.database import AsyncSessionLocal
from app.core.websocket_manager import ws_manager
from app.models import Emergency, Order, ReliefRequest, Shelter


async def master_init_node(state: ReliefGraphState) -> dict:
    """Master Coordinator initializes emergency context and dispatches Weather Agent."""
    timer = Timer()
    async with AsyncSessionLocal() as db:
        await set_agent_status(
            db,
            "master_coordinator",
            "PROCESSING",
            f"Initializing multi-agent response for emergency {state['emergency_id'][:8]}",
        )

        emg = (await db.execute(select(Emergency).where(Emergency.id == state["emergency_id"]))).scalar_one()
        req = (await db.execute(select(ReliefRequest).where(ReliefRequest.id == state["request_id"]))).scalar_one()
        shl = (await db.execute(select(Shelter).where(Shelter.id == req.shelter_id))).scalar_one()

        emg_ctx = {
            "id": emg.id,
            "title": emg.title,
            "disaster_type": emg.disaster_type,
            "severity": emg.severity,
            "epicenter_lat": emg.epicenter_lat,
            "epicenter_lng": emg.epicenter_lng,
            "is_simulated": emg.is_simulated,
        }
        shl_ctx = {
            "id": shl.id,
            "name": shl.name,
            "lat": shl.lat,
            "lng": shl.lng,
            "occupancy": shl.current_occupancy,
            "capacity": shl.capacity_people,
        }

        summary = (
            f"Master Coordinator initiated workflow for {emg.title} ({emg.severity}). "
            f"Tasking Weather Intelligence Agent to assess hazards around {shl.name}."
        )
        await log_agent_event(
            db,
            run_id=state["run_id"],
            agent_key="master_coordinator",
            message_type="TASK",
            target_agent="weather_agent",
            summary=summary,
            payload={"emergency": emg.title, "shelter": shl.name, "items": req.requested_items},
            emergency_id=emg.id,
            duration_ms=timer.ms(),
        )
        await asyncio.sleep(0.35)

    return {
        "emergency_context": emg_ctx,
        "shelter_context": shl_ctx,
        "requested_items": req.requested_items,
        "urgency": req.urgency,
        "messages": [{"from": "master_coordinator", "to": "weather_agent", "type": "TASK", "text": summary}],
    }


async def master_validate_node(state: ReliefGraphState) -> dict:
    """Master Coordinator validates the combined multi-agent plan and enforces human approval gate."""
    timer = Timer()
    async with AsyncSessionLocal() as db:
        await set_agent_status(
            db,
            "master_coordinator",
            "PROCESSING",
            "Validating cross-agent delivery plan & safety compliance",
        )

        fallback_rationale = synthesize_coordination_summary(state)
        rationale = await generate_agent_reasoning(
            "Master Coordinator Agent",
            f"Emergency: {state['emergency_context'].get('title')}. "
            f"Weather: {state.get('weather_assessment')}. "
            f"Suppliers: {[m['supplier_name'] for m in state.get('inventory_matches', [])]}. "
            f"Routes: {[{ 'km': r['distance_km'], 'detour_km': r['detour_km'], 'avoided': len(r['avoided_zone_ids'])} for r in state.get('route_plans', [])]}.",
            fallback_rationale,
        )

        draft = state.get("draft_order") or {}
        order_id = draft.get("order_id")
        order_code = draft.get("order_code", "ORD-NEW")
        requires_approval = (
            state["urgency"] in {"CRITICAL", "HIGH"} and not state.get("auto_approve", False)
        )

        if order_id:
            order = (await db.execute(select(Order).where(Order.id == order_id))).scalar_one_or_none()
            if order:
                order.ai_rationale = rationale
                order.requires_approval = requires_approval
                await db.commit()

        if requires_approval and order_id:
            await log_agent_event(
                db,
                run_id=state["run_id"],
                agent_key="master_coordinator",
                message_type="APPROVAL_REQUEST",
                target_agent="human_commander",
                summary=f"Plan {order_code} validated (Confidence 95%). Awaiting Commander Approval to dispatch.",
                payload={"order_id": order_id, "order_code": order_code, "rationale": rationale},
                emergency_id=state["emergency_id"],
                order_id=order_id,
                duration_ms=timer.ms(),
            )
            await emit_alert(
                db,
                alert_type="SYSTEM",
                severity="WARNING",
                title=f"Approval Required — {order_code}",
                message=rationale,
                emergency_id=state["emergency_id"],
            )
            await set_agent_status(
                db,
                "master_coordinator",
                "ACTIVE",
                f"Awaiting Commander approval for {order_code}",
                increment_tasks=True,
            )
            await ws_manager.broadcast(
                "order.updated",
                {"id": order_id, "order_code": order_code, "status": "PENDING", "requires_approval": True},
            )
            final_status = "awaiting_approval"
            approval_status = "pending"
        else:
            if order_id:
                await reserve_and_dispatch_order(db, order_id, approved_by="Autonomous Coordinator")
            await log_agent_event(
                db,
                run_id=state["run_id"],
                agent_key="master_coordinator",
                message_type="DECISION",
                target_agent="fleet_agent",
                summary=f"Auto-approved and dispatched {order_code}. Live GPS tracking active.",
                payload={"order_id": order_id, "order_code": order_code, "rationale": rationale},
                emergency_id=state["emergency_id"],
                order_id=order_id,
                duration_ms=timer.ms(),
            )
            await set_agent_status(
                db,
                "master_coordinator",
                "ACTIVE",
                f"Coordinated & dispatched {order_code}",
                increment_tasks=True,
            )
            final_status = "completed"
            approval_status = "auto_approved"

    return {
        "final_order_id": order_id,
        "confidence_score": 0.95,
        "ai_rationale": rationale,
        "requires_human_approval": requires_approval,
        "approval_status": approval_status,
        "status": final_status,
    }
