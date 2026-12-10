import asyncio
import random
from sqlalchemy import select
from app.agents.state import ReliefGraphState
from app.agents.tools import Timer, log_agent_event, set_agent_status
from app.core.database import AsyncSessionLocal
from app.models import Delivery, Order, Route
from app.models.user import new_uuid


async def order_agent_node(state: ReliefGraphState) -> dict:
    """Creates structured Relief Order, Route records, and Delivery legs in DB."""
    timer = Timer()
    matches = state.get("inventory_matches", [])
    fleet = {f["supplier_id"]: f for f in state.get("fleet_candidates", [])}
    routes = {r["supplier_id"]: r for r in state.get("route_plans", [])}

    async with AsyncSessionLocal() as db:
        await set_agent_status(
            db,
            "order_agent",
            "PROCESSING",
            "Generating coordinated relief order & delivery manifest",
        )

        existing_cnt = len((await db.execute(select(Order))).scalars().all())
        order_code = f"ORD-2026-{existing_cnt + 101 + random.randint(0, 9)}"

        order = Order(
            id=new_uuid(),
            order_code=order_code,
            request_id=state["request_id"],
            emergency_id=state["emergency_id"],
            status="PENDING",
            requires_approval=not state.get("auto_approve", False),
            ai_rationale="Coordinating multi-agent relief plan...",
        )
        db.add(order)

        created_deliveries: list[dict] = []
        for match in matches:
            sup_id = match["supplier_id"]
            veh = fleet.get(sup_id)
            rte_data = routes.get(sup_id)
            if not veh or not rte_data:
                continue

            route = Route(
                id=new_uuid(),
                origin_lat=rte_data["origin_lat"],
                origin_lng=rte_data["origin_lng"],
                dest_lat=rte_data["dest_lat"],
                dest_lng=rte_data["dest_lng"],
                polyline_geojson=rte_data["polyline_geojson"],
                blocked_polyline_geojson=rte_data.get("blocked_polyline_geojson"),
                distance_km=rte_data["distance_km"],
                duration_min=rte_data["duration_min"],
                avoided_zone_ids=rte_data["avoided_zone_ids"],
                detour_km=rte_data["detour_km"],
                is_safe=rte_data["is_safe"],
            )
            db.add(route)

            delivery = Delivery(
                id=new_uuid(),
                order_id=order.id,
                supplier_id=sup_id,
                vehicle_id=veh["vehicle_id"],
                route_id=route.id,
                allocated_items=match["allocated_items"],
                status="SCHEDULED",
                progress_pct=0.0,
                eta_minutes=max(8, int(round(rte_data["duration_min"]))),
            )
            db.add(delivery)
            created_deliveries.append(
                {
                    "delivery_id": delivery.id,
                    "supplier_name": match["supplier_name"],
                    "vehicle_callsign": veh["callsign"],
                    "distance_km": rte_data["distance_km"],
                }
            )

        await db.commit()

        summary = (
            f"Drafted Relief Order {order_code} with {len(created_deliveries)} delivery leg(s). "
            f"Sending manifest to Master Coordinator for final validation."
        )
        await log_agent_event(
            db,
            run_id=state["run_id"],
            agent_key="order_agent",
            message_type="PROPOSAL",
            target_agent="master_coordinator",
            summary=summary,
            payload={"order_id": order.id, "order_code": order_code, "deliveries": created_deliveries},
            emergency_id=state["emergency_id"],
            order_id=order.id,
            duration_ms=timer.ms(),
        )
        await set_agent_status(
            db,
            "order_agent",
            "IDLE",
            f"Generated {order_code} ({len(created_deliveries)} leg(s))",
            increment_tasks=True,
        )
        await asyncio.sleep(0.3)

    return {
        "draft_order": {
            "order_id": order.id,
            "order_code": order_code,
            "deliveries": created_deliveries,
        },
        "messages": [{"from": "order_agent", "to": "master_coordinator", "type": "PROPOSAL", "text": summary}],
    }
