from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.agents.tools import emit_alert
from app.core.database import get_db
from app.core.websocket_manager import ws_manager
from app.models import AffectedZone, Alert, Emergency, Shelter
from app.models.user import new_uuid
from app.schemas import AlertOut, EmergencyCreate, EmergencyOut, ShelterOut
from app.services.weather_service import evaluate_region_weather, make_circle_polygon

router = APIRouter(tags=["Emergencies & Shelters"])


@router.get("/emergencies", response_model=list[EmergencyOut])
async def list_emergencies(db: AsyncSession = Depends(get_db)):
    res = await db.execute(
        select(Emergency).options(selectinload(Emergency.affected_zones)).order_by(Emergency.started_at.desc())
    )
    return list(res.scalars().all())


@router.post("/emergencies", response_model=EmergencyOut)
async def create_emergency(payload: EmergencyCreate, db: AsyncSession = Depends(get_db)):
    weather = await evaluate_region_weather(
        payload.epicenter_lat,
        payload.epicenter_lng,
        disaster_type=payload.disaster_type,
        is_simulated=payload.is_simulated,
    )
    emg = Emergency(
        id=new_uuid(),
        title=payload.title,
        disaster_type=payload.disaster_type,
        severity=payload.severity,
        status="ACTIVE",
        description=payload.description or weather["advisory"],
        epicenter_lat=payload.epicenter_lat,
        epicenter_lng=payload.epicenter_lng,
        is_simulated=payload.is_simulated,
    )
    db.add(emg)

    zone = AffectedZone(
        id=new_uuid(),
        emergency_id=emg.id,
        name=payload.zone_name,
        zone_type="FLOODED" if payload.disaster_type == "FLOOD" else "HIGH_WIND",
        polygon_geojson=make_circle_polygon(payload.epicenter_lat, payload.epicenter_lng, payload.radius_deg),
        risk_score=weather["risk_score"],
        weather_snapshot=weather,
    )
    db.add(zone)
    await db.commit()

    await emit_alert(
        db,
        alert_type="WEATHER",
        severity=payload.severity if payload.severity in {"CRITICAL", "WARNING"} else "WARNING",
        title=f"Emergency Declared: {emg.title}",
        message=emg.description,
        emergency_id=emg.id,
    )
    await ws_manager.broadcast(
        "hazard.updated",
        {"emergency_id": emg.id, "title": emg.title, "zone_id": zone.id, "polygon_geojson": zone.polygon_geojson},
    )

    res = await db.execute(
        select(Emergency).options(selectinload(Emergency.affected_zones)).where(Emergency.id == emg.id)
    )
    return res.scalar_one()


@router.patch("/emergencies/{emergency_id}/resolve")
async def resolve_emergency(emergency_id: str, db: AsyncSession = Depends(get_db)):
    emg = (await db.execute(select(Emergency).where(Emergency.id == emergency_id))).scalar_one_or_none()
    if not emg:
        raise HTTPException(status_code=404, detail="Emergency not found")
    emg.status = "RESOLVED"
    emg.resolved_at = datetime.now(timezone.utc)
    await db.commit()
    return {"id": emg.id, "status": emg.status}


@router.get("/shelters", response_model=list[ShelterOut])
async def list_shelters(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Shelter).order_by(Shelter.name))
    return list(res.scalars().all())


@router.get("/alerts", response_model=list[AlertOut])
async def list_alerts(
    severity: str | None = None,
    acknowledged: bool | None = None,
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Alert).order_by(Alert.created_at.desc())
    if severity:
        stmt = stmt.where(Alert.severity == severity.upper())
    if acknowledged is not None:
        stmt = stmt.where(Alert.is_acknowledged == acknowledged)
    res = await db.execute(stmt.limit(50))
    return list(res.scalars().all())


@router.post("/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str, db: AsyncSession = Depends(get_db)):
    alert = (await db.execute(select(Alert).where(Alert.id == alert_id))).scalar_one_or_none()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert.is_acknowledged = True
    alert.acknowledged_by = "user-admin-01"
    await db.commit()
    return {"id": alert.id, "is_acknowledged": True}
