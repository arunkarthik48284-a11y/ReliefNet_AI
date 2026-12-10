from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.core.database import get_db
from app.core.websocket_manager import ws_manager
from app.models import Delivery, Driver, Order, ReliefRequest, Shelter, Vehicle
from app.schemas import DriverOut, VehicleOut, VehicleStatusUpdate

router = APIRouter(tags=["Fleet Management"])


@router.get("/vehicles", response_model=list[VehicleOut])
async def list_vehicles(
    status: str | None = None,
    vehicle_type: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Vehicle).options(selectinload(Vehicle.driver)).order_by(Vehicle.callsign)
    if status and status != "ALL":
        stmt = stmt.where(Vehicle.status == status.upper())
    if vehicle_type and vehicle_type != "ALL":
        stmt = stmt.where(Vehicle.vehicle_type == vehicle_type.upper())

    vehicles = list((await db.execute(stmt)).scalars().all())
    active_deliveries = (
        await db.execute(select(Delivery).where(Delivery.status.in_(["SCHEDULED", "LOADING", "IN_TRANSIT"])))
    ).scalars().all()
    del_by_veh = {d.vehicle_id: d for d in active_deliveries}

    orders_map = {o.id: o for o in (await db.execute(select(Order))).scalars().all()}
    reqs_map = {r.id: r for r in (await db.execute(select(ReliefRequest))).scalars().all()}
    shls_map = {s.id: s for s in (await db.execute(select(Shelter))).scalars().all()}

    result: list[VehicleOut] = []
    for v in vehicles:
        d = del_by_veh.get(v.id)
        order_code = None
        dest_name = None
        if d and d.order_id in orders_map:
            ord_obj = orders_map[d.order_id]
            order_code = ord_obj.order_code
            req = reqs_map.get(ord_obj.request_id)
            if req and req.shelter_id in shls_map:
                dest_name = shls_map[req.shelter_id].name

        result.append(
            VehicleOut(
                id=v.id,
                callsign=v.callsign,
                vehicle_type=v.vehicle_type,
                driver_id=v.driver_id,
                capacity_kg=v.capacity_kg,
                current_lat=v.current_lat,
                current_lng=v.current_lng,
                heading=v.heading,
                speed_kmh=v.speed_kmh,
                fuel_pct=v.fuel_pct,
                status=v.status,
                driver=DriverOut.model_validate(v.driver) if v.driver else None,
                assigned_order_code=order_code,
                assigned_destination=dest_name,
            )
        )
    return result


@router.patch("/vehicles/{vehicle_id}/status", response_model=VehicleOut)
async def update_vehicle_status(
    vehicle_id: str,
    payload: VehicleStatusUpdate,
    db: AsyncSession = Depends(get_db),
):
    veh = (
        await db.execute(select(Vehicle).options(selectinload(Vehicle.driver)).where(Vehicle.id == vehicle_id))
    ).scalar_one_or_none()
    if not veh:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    veh.status = payload.status.upper()
    if veh.status != "IN_TRANSIT":
        veh.speed_kmh = 0.0
    await db.commit()

    await ws_manager.broadcast(
        "vehicle.telemetry",
        {
            "vehicle_id": veh.id,
            "callsign": veh.callsign,
            "lat": veh.current_lat,
            "lng": veh.current_lng,
            "status": veh.status,
        },
    )
    return VehicleOut(
        id=veh.id,
        callsign=veh.callsign,
        vehicle_type=veh.vehicle_type,
        driver_id=veh.driver_id,
        capacity_kg=veh.capacity_kg,
        current_lat=veh.current_lat,
        current_lng=veh.current_lng,
        heading=veh.heading,
        speed_kmh=veh.speed_kmh,
        fuel_pct=veh.fuel_pct,
        status=veh.status,
        driver=DriverOut.model_validate(veh.driver) if veh.driver else None,
    )
