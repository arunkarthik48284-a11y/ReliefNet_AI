import asyncio
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.agents.graph import run_coordination_workflow
from app.agents.tools import emit_alert, log_agent_event, reserve_and_dispatch_order
from app.core.database import get_db
from app.core.websocket_manager import ws_manager
from app.models import Delivery, Driver, Emergency, Order, ReliefRequest, Route, Shelter, Supplier, Vehicle
from app.models.user import new_uuid
from app.schemas import DeliveryOut, OrderApprovalInput, OrderOut, OrderStatusInput, ReliefRequestCreate, RouteOut

router = APIRouter(tags=["Relief Orders & Deliveries"])


async def _hydrate_orders(db: AsyncSession, orders: list[Order]) -> list[OrderOut]:
    reqs = {r.id: r for r in (await db.execute(select(ReliefRequest))).scalars().all()}
    shls = {s.id: s for s in (await db.execute(select(Shelter))).scalars().all()}
    sups = {s.id: s for s in (await db.execute(select(Supplier))).scalars().all()}
    vehs = {
        v.id: v for v in (await db.execute(select(Vehicle).options(selectinload(Vehicle.driver)))).scalars().all()
    }
    routes = {r.id: r for r in (await db.execute(select(Route))).scalars().all()}

    out: list[OrderOut] = []
    for o in orders:
        req = reqs.get(o.request_id)
        shl_name = shls[req.shelter_id].name if req and req.shelter_id in shls else "Relief Shelter"
        del_outs: list[DeliveryOut] = []
        for d in o.deliveries:
            sup = sups.get(d.supplier_id)
            veh = vehs.get(d.vehicle_id)
            rte = routes.get(d.route_id)
            del_outs.append(
                DeliveryOut(
                    id=d.id,
                    order_id=d.order_id,
                    supplier_id=d.supplier_id,
                    supplier_name=sup.name if sup else "Supplier Depot",
                    vehicle_id=d.vehicle_id,
                    vehicle_callsign=veh.callsign if veh else "TRK",
                    driver_name=veh.driver.name if veh and veh.driver else "Assigned Driver",
                    route_id=d.route_id,
                    allocated_items=d.allocated_items,
                    status=d.status,
                    progress_pct=d.progress_pct,
                    eta_minutes=d.eta_minutes,
                    dispatched_at=d.dispatched_at,
                    completed_at=d.completed_at,
                    route=RouteOut.model_validate(rte) if rte else None,
                )
            )

        out.append(
            OrderOut(
                id=o.id,
                order_code=o.order_code,
                request_id=o.request_id,
                emergency_id=o.emergency_id,
                shelter_name=shl_name,
                status=o.status,
                requires_approval=o.requires_approval,
                approved_by=o.approved_by,
                ai_rationale=o.ai_rationale,
                created_at=o.created_at,
                delivered_at=o.delivered_at,
                deliveries=del_outs,
            )
        )
    return out


@router.get("/orders", response_model=list[OrderOut])
async def list_orders(
    status: str | None = None,
    emergency_id: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Order).options(selectinload(Order.deliveries)).order_by(Order.created_at.desc())
    if status and status != "ALL":
        stmt = stmt.where(Order.status == status.upper())
    if emergency_id:
        stmt = stmt.where(Order.emergency_id == emergency_id)
    orders = list((await db.execute(stmt)).scalars().all())
    return await _hydrate_orders(db, orders)


@router.post("/orders/request")
async def create_relief_request(payload: ReliefRequestCreate, db: AsyncSession = Depends(get_db)):
    emg = (await db.execute(select(Emergency).where(Emergency.id == payload.emergency_id))).scalar_one_or_none()
    shl = (await db.execute(select(Shelter).where(Shelter.id == payload.shelter_id))).scalar_one_or_none()
    if not emg or not shl:
        raise HTTPException(status_code=404, detail="Emergency or Shelter not found")

    req = ReliefRequest(
        id=new_uuid(),
        emergency_id=payload.emergency_id,
        shelter_id=payload.shelter_id,
        created_by="user-admin-01",
        requested_items=[item.model_dump() for item in payload.requested_items],
        urgency=payload.urgency.upper(),
        status="OPEN",
    )
    db.add(req)
    await db.commit()

    if payload.auto_coordinate:
        result = await run_coordination_workflow(
            emergency_id=payload.emergency_id,
            request_id=req.id,
            trigger_source="manual_request",
            auto_approve=payload.auto_approve,
        )
        return {
            "request_id": req.id,
            "order_id": result.get("final_order_id"),
            "status": result.get("status"),
            "ai_rationale": result.get("ai_rationale"),
        }

    return {"request_id": req.id, "status": "OPEN"}


@router.post("/orders/{order_id}/approve")
async def approve_or_reject_order(
    order_id: str,
    payload: OrderApprovalInput,
    db: AsyncSession = Depends(get_db),
):
    order = (await db.execute(select(Order).where(Order.id == order_id))).scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    decision = payload.decision.lower()
    if decision == "approved":
        updated = await reserve_and_dispatch_order(db, order_id, approved_by=payload.approved_by)
        await log_agent_event(
            db,
            run_id=f"approval-{order.id[:8]}",
            agent_key="master_coordinator",
            message_type="DECISION",
            target_agent="fleet_agent",
            summary=f"Commander approved {order.order_code}. Stock reserved and vehicles dispatched.",
            payload={"approved_by": payload.approved_by, "notes": payload.notes},
            emergency_id=order.emergency_id,
            order_id=order.id,
        )
        return {"id": order.id, "status": updated.status if updated else "IN_TRANSIT"}

    order.status = "CANCELLED"
    order.approved_by = payload.approved_by
    await db.commit()
    await ws_manager.broadcast("order.updated", {"id": order.id, "order_code": order.order_code, "status": "CANCELLED"})
    return {"id": order.id, "status": "CANCELLED"}


@router.patch("/orders/{order_id}/status")
async def update_order_status(order_id: str, payload: OrderStatusInput, db: AsyncSession = Depends(get_db)):
    order = (
        await db.execute(select(Order).options(selectinload(Order.deliveries)).where(Order.id == order_id))
    ).scalar_one_or_none()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    new_status = payload.status.upper()
    if new_status in {"APPROVED", "DISPATCHED", "IN_TRANSIT"} and order.status == "PENDING":
        await reserve_and_dispatch_order(db, order_id, approved_by="Operator Override")
        return {"id": order.id, "status": "IN_TRANSIT"}

    order.status = new_status
    if new_status == "DELIVERED":
        now = datetime.now(timezone.utc)
        order.delivered_at = now
        for d in order.deliveries:
            d.status = "DELIVERED"
            d.progress_pct = 100.0
            d.eta_minutes = 0
            d.completed_at = now
            veh = (await db.execute(select(Vehicle).where(Vehicle.id == d.vehicle_id))).scalar_one_or_none()
            if veh:
                veh.status = "AVAILABLE"
                veh.speed_kmh = 0.0
        await emit_alert(
            db,
            alert_type="DELIVERY",
            severity="INFO",
            title=f"Order Marked Delivered — {order.order_code}",
            message=f"{order.order_code} manually confirmed delivered.",
            emergency_id=order.emergency_id,
        )

    await db.commit()
    await ws_manager.broadcast("order.updated", {"id": order.id, "order_code": order.order_code, "status": order.status})
    return {"id": order.id, "status": order.status}
