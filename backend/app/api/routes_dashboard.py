from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.core.database import get_db
from app.models import (
    AIAgent,
    AffectedZone,
    Alert,
    Delivery,
    Emergency,
    InventoryItem,
    Order,
    Route,
    Shelter,
    Supplier,
    Vehicle,
)

router = APIRouter(tags=["Dashboard & Map"])


@router.get("/dashboard/summary")
async def get_dashboard_summary(db: AsyncSession = Depends(get_db)):
    emergencies = (await db.execute(select(Emergency).where(Emergency.status == "ACTIVE"))).scalars().all()
    zones = (await db.execute(select(AffectedZone))).scalars().all()
    deliveries = (await db.execute(select(Delivery))).scalars().all()
    vehicles = (await db.execute(select(Vehicle))).scalars().all()
    inventory = (await db.execute(select(InventoryItem))).scalars().all()
    alerts = (await db.execute(select(Alert).order_by(Alert.created_at.desc()).limit(25))).scalars().all()
    orders = (await db.execute(select(Order).order_by(Order.created_at.desc()))).scalars().all()
    agents = (await db.execute(select(AIAgent))).scalars().all()

    active_deliveries = [d for d in deliveries if d.status in {"SCHEDULED", "LOADING", "IN_TRANSIT"}]
    available_vehicles = [v for v in vehicles if v.status == "AVAILABLE"]
    total_available_units = sum(item.quantity_available for item in inventory)
    low_stock_count = sum(1 for item in inventory if item.quantity_available <= item.min_threshold)
    pending_approvals = [o for o in orders if o.status == "PENDING" and o.requires_approval]

    return {
        "kpis": {
            "active_emergencies": len(emergencies),
            "affected_zones": len(zones),
            "active_deliveries": len(active_deliveries),
            "delivered_orders": sum(1 for o in orders if o.status == "DELIVERED"),
            "available_vehicles": len(available_vehicles),
            "total_vehicles": len(vehicles),
            "total_available_units": total_available_units,
            "low_stock_items": low_stock_count,
            "unread_alerts": sum(1 for a in alerts if not a.is_acknowledged),
            "pending_approvals": len(pending_approvals),
            "active_agents": sum(1 for a in agents if a.status in {"ACTIVE", "PROCESSING"}),
        },
        "alerts": [
            {
                "id": a.id,
                "emergency_id": a.emergency_id,
                "alert_type": a.alert_type,
                "severity": a.severity,
                "title": a.title,
                "message": a.message,
                "is_acknowledged": a.is_acknowledged,
                "created_at": a.created_at.isoformat(),
            }
            for a in alerts[:10]
        ],
    }


@router.get("/map/state")
async def get_map_state(db: AsyncSession = Depends(get_db)):
    emergencies = (
        await db.execute(select(Emergency).options(selectinload(Emergency.affected_zones)))
    ).scalars().all()
    suppliers = (
        await db.execute(select(Supplier).options(selectinload(Supplier.inventory_items)))
    ).scalars().all()
    shelters = (await db.execute(select(Shelter))).scalars().all()
    vehicles = (
        await db.execute(select(Vehicle).options(selectinload(Vehicle.driver)))
    ).scalars().all()
    deliveries = (await db.execute(select(Delivery))).scalars().all()
    routes = (await db.execute(select(Route))).scalars().all()

    route_map = {r.id: r for r in routes}
    active_delivery_by_veh = {
        d.vehicle_id: d for d in deliveries if d.status in {"SCHEDULED", "LOADING", "IN_TRANSIT"}
    }

    return {
        "emergencies": [
            {
                "id": e.id,
                "title": e.title,
                "disaster_type": e.disaster_type,
                "severity": e.severity,
                "status": e.status,
                "epicenter_lat": e.epicenter_lat,
                "epicenter_lng": e.epicenter_lng,
                "is_simulated": e.is_simulated,
                "zones": [
                    {
                        "id": z.id,
                        "name": z.name,
                        "zone_type": z.zone_type,
                        "risk_score": z.risk_score,
                        "polygon_geojson": z.polygon_geojson,
                        "weather_snapshot": z.weather_snapshot,
                    }
                    for z in e.affected_zones
                ],
            }
            for e in emergencies
        ],
        "suppliers": [
            {
                "id": s.id,
                "name": s.name,
                "supplier_type": s.supplier_type,
                "address": s.address,
                "lat": s.lat,
                "lng": s.lng,
                "status": s.status,
                "total_available_units": sum(i.quantity_available for i in s.inventory_items),
                "categories": list({i.category for i in s.inventory_items if i.quantity_available > 0}),
            }
            for s in suppliers
        ],
        "shelters": [
            {
                "id": s.id,
                "name": s.name,
                "address": s.address,
                "lat": s.lat,
                "lng": s.lng,
                "capacity_people": s.capacity_people,
                "current_occupancy": s.current_occupancy,
                "status": s.status,
            }
            for s in shelters
        ],
        "vehicles": [
            {
                "id": v.id,
                "callsign": v.callsign,
                "vehicle_type": v.vehicle_type,
                "capacity_kg": v.capacity_kg,
                "current_lat": v.current_lat,
                "current_lng": v.current_lng,
                "heading": v.heading,
                "speed_kmh": v.speed_kmh,
                "fuel_pct": v.fuel_pct,
                "status": v.status,
                "driver_name": v.driver.name if v.driver else "Unassigned",
                "progress_pct": active_delivery_by_veh[v.id].progress_pct if v.id in active_delivery_by_veh else 0.0,
                "eta_minutes": active_delivery_by_veh[v.id].eta_minutes if v.id in active_delivery_by_veh else 0,
            }
            for v in vehicles
        ],
        "routes": [
            {
                "id": d.route_id,
                "delivery_id": d.id,
                "order_id": d.order_id,
                "vehicle_id": d.vehicle_id,
                "delivery_status": d.status,
                "polyline_geojson": route_map[d.route_id].polyline_geojson,
                "blocked_polyline_geojson": route_map[d.route_id].blocked_polyline_geojson,
                "distance_km": route_map[d.route_id].distance_km,
                "duration_min": route_map[d.route_id].duration_min,
                "detour_km": route_map[d.route_id].detour_km,
                "avoided_zone_ids": route_map[d.route_id].avoided_zone_ids,
            }
            for d in deliveries
            if d.route_id in route_map and d.status in {"SCHEDULED", "LOADING", "IN_TRANSIT"}
        ],
    }
