from collections import defaultdict
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models import Delivery, Emergency, Order, Route, Supplier, Vehicle

router = APIRouter(tags=["Analytics & Reports"])


@router.get("/analytics/overview")
async def get_analytics_overview(db: AsyncSession = Depends(get_db)):
    orders = (await db.execute(select(Order))).scalars().all()
    deliveries = (await db.execute(select(Delivery))).scalars().all()
    suppliers = {s.id: s for s in (await db.execute(select(Supplier))).scalars().all()}
    vehicles = (await db.execute(select(Vehicle))).scalars().all()
    routes = {r.id: r for r in (await db.execute(select(Route))).scalars().all()}
    emergencies = (await db.execute(select(Emergency).order_by(Emergency.started_at.desc()))).scalars().all()

    supplies_by_cat: dict[str, int] = defaultdict(int)
    supplier_units: dict[str, int] = defaultdict(int)
    total_units = 0
    delivery_durations_min: list[float] = []

    for d in deliveries:
        sup_name = suppliers[d.supplier_id].name if d.supplier_id in suppliers else "Unknown Depot"
        for item in d.allocated_items:
            qty = int(item.get("quantity", 0))
            cat = item.get("category", "OTHER")
            supplies_by_cat[cat] += qty
            supplier_units[sup_name] += qty
            total_units += qty
        if d.status == "DELIVERED" and d.route_id in routes:
            delivery_durations_min.append(routes[d.route_id].duration_min)

    delivered_orders = sum(1 for o in orders if o.status == "DELIVERED")
    avg_delivery_min = (
        round(sum(delivery_durations_min) / len(delivery_durations_min), 1)
        if delivery_durations_min
        else 24.5
    )

    in_use = sum(1 for v in vehicles if v.status in {"IN_TRANSIT", "DISPATCHED"})
    available = sum(1 for v in vehicles if v.status == "AVAILABLE")
    maintenance = sum(1 for v in vehicles if v.status == "MAINTENANCE")
    utilization_pct = round((in_use / max(1, len(vehicles) - maintenance)) * 100, 1)

    emergency_reports = []
    for emg in emergencies:
        emg_orders = [o for o in orders if o.emergency_id == emg.id]
        emg_order_ids = {o.id for o in emg_orders}
        emg_deliveries = [d for d in deliveries if d.order_id in emg_order_ids]
        units = sum(
            int(item.get("quantity", 0)) for d in emg_deliveries for item in d.allocated_items
        )
        avoided = sum(
            len(routes[d.route_id].avoided_zone_ids)
            for d in emg_deliveries
            if d.route_id in routes
        )
        emergency_reports.append(
            {
                "emergency_id": emg.id,
                "title": emg.title,
                "disaster_type": emg.disaster_type,
                "severity": emg.severity,
                "status": emg.status,
                "orders_count": len(emg_orders),
                "delivered_count": sum(1 for o in emg_orders if o.status == "DELIVERED"),
                "units_allocated": units,
                "hazards_avoided": avoided,
                "started_at": emg.started_at.isoformat(),
            }
        )

    return {
        "summary": {
            "total_supplies_distributed": total_units,
            "total_orders": len(orders),
            "successful_deliveries": delivered_orders,
            "success_rate_pct": round((delivered_orders / max(1, len(orders))) * 100, 1),
            "avg_delivery_time_min": avg_delivery_min,
            "vehicle_utilization_pct": utilization_pct,
        },
        "supplies_by_category": [
            {"category": k, "units": v} for k, v in sorted(supplies_by_cat.items())
        ],
        "supplier_contribution": [
            {"supplier": k, "units": v} for k, v in sorted(supplier_units.items(), key=lambda x: -x[1])
        ],
        "fleet_breakdown": [
            {"status": "In Transit", "count": in_use},
            {"status": "Available", "count": available},
            {"status": "Maintenance", "count": maintenance},
        ],
        "emergency_reports": emergency_reports,
    }


@router.get("/analytics/emergencies/{emergency_id}/report")
async def get_emergency_report(emergency_id: str, db: AsyncSession = Depends(get_db)):
    emg = (await db.execute(select(Emergency).where(Emergency.id == emergency_id))).scalar_one_or_none()
    if not emg:
        raise HTTPException(status_code=404, detail="Emergency not found")
    overview = await get_analytics_overview(db)
    report = next(
        (r for r in overview["emergency_reports"] if r["emergency_id"] == emergency_id),
        None,
    )
    return {"emergency": report, "generated_for": emg.title}
