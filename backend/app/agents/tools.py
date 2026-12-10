import time
from datetime import datetime, timezone
from typing import Any
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.websocket_manager import ws_manager
from app.models import (
    AIAgent,
    AgentExecutionLog,
    Alert,
    Delivery,
    InventoryItem,
    Order,
    ReliefRequest,
    Route,
    Vehicle,
)
from app.models.user import new_uuid


async def set_agent_status(
    db: AsyncSession,
    agent_key: str,
    status: str,
    current_task: str,
    increment_tasks: bool = False,
) -> AIAgent | None:
    """Update an agent's live status in DB and broadcast over WebSocket."""
    result = await db.execute(select(AIAgent).where(AIAgent.agent_key == agent_key))
    agent = result.scalar_one_or_none()
    if not agent:
        return None
    agent.status = status
    agent.current_task = current_task[:240]
    agent.last_active_at = datetime.now(timezone.utc)
    if increment_tasks:
        agent.tasks_completed += 1
    await db.commit()

    await ws_manager.broadcast(
        "agent.status",
        {
            "id": agent.id,
            "agent_key": agent.agent_key,
            "display_name": agent.display_name,
            "status": agent.status,
            "current_task": agent.current_task,
            "tasks_completed": agent.tasks_completed,
            "last_active_at": agent.last_active_at.isoformat() if agent.last_active_at else None,
        },
    )
    return agent


async def log_agent_event(
    db: AsyncSession,
    run_id: str,
    agent_key: str,
    message_type: str,
    summary: str,
    payload: dict[str, Any] | None = None,
    target_agent: str | None = None,
    emergency_id: str | None = None,
    order_id: str | None = None,
    duration_ms: int = 0,
) -> None:
    """Persist an auditable agent execution log and stream it over WebSocket."""
    result = await db.execute(select(AIAgent).where(AIAgent.agent_key == agent_key))
    agent = result.scalar_one_or_none()
    if not agent:
        return

    log = AgentExecutionLog(
        id=new_uuid(),
        run_id=run_id,
        agent_id=agent.id,
        order_id=order_id,
        emergency_id=emergency_id,
        message_type=message_type,
        target_agent=target_agent,
        summary=summary,
        payload=payload or {},
        duration_ms=duration_ms,
    )
    db.add(log)
    await db.commit()

    await ws_manager.broadcast(
        "agent.log",
        {
            "id": log.id,
            "run_id": log.run_id,
            "agent_id": agent.id,
            "agent_key": agent.agent_key,
            "agent_name": agent.display_name,
            "order_id": log.order_id,
            "emergency_id": log.emergency_id,
            "message_type": log.message_type,
            "target_agent": log.target_agent,
            "summary": log.summary,
            "payload": log.payload,
            "duration_ms": log.duration_ms,
            "created_at": log.created_at.isoformat(),
        },
    )


async def emit_alert(
    db: AsyncSession,
    alert_type: str,
    severity: str,
    title: str,
    message: str,
    emergency_id: str | None = None,
) -> Alert:
    """Create and broadcast an operational alert."""
    alert = Alert(
        id=new_uuid(),
        emergency_id=emergency_id,
        alert_type=alert_type,
        severity=severity,
        title=title,
        message=message,
        is_acknowledged=False,
    )
    db.add(alert)
    await db.commit()

    await ws_manager.broadcast(
        "alert.created",
        {
            "id": alert.id,
            "emergency_id": alert.emergency_id,
            "alert_type": alert.alert_type,
            "severity": alert.severity,
            "title": alert.title,
            "message": alert.message,
            "is_acknowledged": alert.is_acknowledged,
            "created_at": alert.created_at.isoformat(),
        },
    )
    return alert


async def reserve_and_dispatch_order(
    db: AsyncSession,
    order_id: str,
    approved_by: str = "Command Admin",
) -> Order | None:
    """Lock inventory stock, assign vehicles, and transition an approved order to DISPATCHED."""
    order_res = await db.execute(select(Order).where(Order.id == order_id))
    order = order_res.scalar_one_or_none()
    if not order:
        return None

    del_res = await db.execute(select(Delivery).where(Delivery.order_id == order_id))
    deliveries = list(del_res.scalars().all())

    now = datetime.now(timezone.utc)
    for delivery in deliveries:
        # Reserve inventory items
        for alloc in delivery.allocated_items:
            inv_id = alloc.get("inventory_id")
            qty = int(alloc.get("quantity", 0))
            if inv_id and qty > 0:
                inv_res = await db.execute(select(InventoryItem).where(InventoryItem.id == inv_id))
                inv = inv_res.scalar_one_or_none()
                if inv:
                    inv.quantity_reserved += qty
                    if inv.quantity_available <= inv.min_threshold:
                        await emit_alert(
                            db,
                            alert_type="LOW_STOCK",
                            severity="WARNING",
                            title=f"Low Stock Alert — {inv.item_name}",
                            message=f"Available quantity dropped to {inv.quantity_available} {inv.unit} after reservation for {order.order_code}.",
                            emergency_id=order.emergency_id,
                        )

        # Assign vehicle
        veh_res = await db.execute(select(Vehicle).where(Vehicle.id == delivery.vehicle_id))
        vehicle = veh_res.scalar_one_or_none()
        if vehicle:
            vehicle.status = "IN_TRANSIT"
            vehicle.speed_kmh = 42.0

        delivery.status = "IN_TRANSIT"
        delivery.dispatched_at = now
        delivery.progress_pct = 2.0

    # Mark relief request fulfilled/processing
    req_res = await db.execute(select(ReliefRequest).where(ReliefRequest.id == order.request_id))
    req = req_res.scalar_one_or_none()
    if req:
        req.status = "PROCESSING"

    order.status = "IN_TRANSIT"
    order.approved_by = approved_by
    await db.commit()

    await ws_manager.broadcast(
        "order.updated",
        {"id": order.id, "order_code": order.order_code, "status": order.status},
    )
    return order


class Timer:
    def __init__(self) -> None:
        self.start = time.perf_counter()

    def ms(self) -> int:
        return max(12, int((time.perf_counter() - self.start) * 1000))
