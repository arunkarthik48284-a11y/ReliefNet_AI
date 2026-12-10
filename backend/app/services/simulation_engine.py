import asyncio
import math
from datetime import datetime, timezone
from sqlalchemy import select
from app.agents.graph import run_coordination_workflow
from app.agents.tools import emit_alert
from app.core.database import AsyncSessionLocal
from app.core.websocket_manager import ws_manager
from app.models import (
    AffectedZone,
    Delivery,
    Emergency,
    InventoryItem,
    Order,
    ReliefRequest,
    Route,
    Shelter,
    Vehicle,
)
from app.models.user import new_uuid
from app.services.weather_service import evaluate_region_weather, make_circle_polygon


class SimulationManager:
    """Manages simulated disaster triggers and real-time vehicle GPS interpolation along safe routes."""

    def __init__(self) -> None:
        self.speed: int = 2
        self._task: asyncio.Task | None = None
        self._running: bool = False

    def start(self) -> None:
        if not self._running:
            self._running = True
            self._task = asyncio.create_task(self._tick_loop())

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    def set_speed(self, speed: int) -> None:
        self.speed = max(1, min(10, speed))

    async def trigger_scenario(
        self,
        scenario: str = "flood",
        speed: int = 2,
        auto_approve: bool = False,
    ) -> dict:
        """Create a simulated disaster + relief request and kick off the 6-agent workflow."""
        self.set_speed(speed)
        is_cyclone = scenario.lower() == "cyclone"

        async with AsyncSessionLocal() as db:
            if is_cyclone:
                title = "Bay of Bengal Cyclone Landfall — Coastal Surge"
                disaster_type = "CYCLONE"
                lat, lng = 13.0250, 80.2680
                zone_name = "Adyar–Santhome Coastal Surge Zone"
                zone_type = "HIGH_WIND"
                shelter_id = "shl-adyar"
                req_items = [
                    {"category": "WATER", "item_name": "Potable Water Cases", "quantity": 320},
                    {"category": "FOOD", "item_name": "Ready-to-Eat Meal Packs", "quantity": 240},
                    {"category": "MEDICINE", "item_name": "First-Aid & Trauma Kits", "quantity": 90},
                    {"category": "BLANKETS", "item_name": "Thermal Emergency Blankets", "quantity": 180},
                ]
            else:
                title = "Adyar–Guindy Flash Flood Emergency"
                disaster_type = "FLOOD"
                lat, lng = 13.0190, 80.2320
                zone_name = "Guindy–Velachery Inundated Corridor"
                zone_type = "FLOODED"
                shelter_id = "shl-velachery"
                req_items = [
                    {"category": "WATER", "item_name": "Potable Water Cases", "quantity": 400},
                    {"category": "FOOD", "item_name": "Ready-to-Eat Meal Packs", "quantity": 250},
                    {"category": "MEDICINE", "item_name": "First-Aid & Trauma Kits", "quantity": 100},
                    {"category": "BLANKETS", "item_name": "Thermal Emergency Blankets", "quantity": 150},
                ]

            weather_snap = await evaluate_region_weather(lat, lng, disaster_type=disaster_type, is_simulated=True)
            polygon = make_circle_polygon(lat, lng, radius_deg=0.022)

            emergency = Emergency(
                id=new_uuid(),
                title=title,
                disaster_type=disaster_type,
                severity="CRITICAL",
                status="ACTIVE",
                description=f"SIMULATED DISASTER: {weather_snap['advisory']}",
                epicenter_lat=lat,
                epicenter_lng=lng,
                is_simulated=True,
            )
            db.add(emergency)

            zone = AffectedZone(
                id=new_uuid(),
                emergency_id=emergency.id,
                name=zone_name,
                zone_type=zone_type,
                polygon_geojson=polygon,
                risk_score=weather_snap["risk_score"],
                weather_snapshot=weather_snap,
            )
            db.add(zone)

            # Verify shelter exists
            shl = (await db.execute(select(Shelter).where(Shelter.id == shelter_id))).scalar_one_or_none()
            if not shl:
                shl = (await db.execute(select(Shelter))).scalars().first()
            if shl:
                shl.status = "CRITICAL_NEED"

            relief_req = ReliefRequest(
                id=new_uuid(),
                emergency_id=emergency.id,
                shelter_id=shl.id if shl else shelter_id,
                created_by="user-admin-01",
                requested_items=req_items,
                urgency="CRITICAL",
                status="OPEN",
            )
            db.add(relief_req)
            await db.commit()

            await ws_manager.broadcast(
                "hazard.updated",
                {
                    "emergency_id": emergency.id,
                    "title": emergency.title,
                    "disaster_type": emergency.disaster_type,
                    "severity": emergency.severity,
                    "zone_id": zone.id,
                    "zone_name": zone.name,
                    "polygon_geojson": zone.polygon_geojson,
                    "risk_score": zone.risk_score,
                },
            )

            await emit_alert(
                db,
                alert_type="WEATHER",
                severity="CRITICAL",
                title=f"CRITICAL DISASTER: {title}",
                message=f"{weather_snap['advisory']} Autonomous 6-Agent response activated.",
                emergency_id=emergency.id,
            )

        # Launch LangGraph 6-agent workflow asynchronously so UI sees step-by-step live telemetry
        asyncio.create_task(
            run_coordination_workflow(
                emergency_id=emergency.id,
                request_id=relief_req.id,
                trigger_source="simulation",
                auto_approve=auto_approve,
            )
        )

        return {
            "emergency_id": emergency.id,
            "request_id": relief_req.id,
            "title": title,
            "scenario": scenario,
            "status": "agents_running",
        }

    async def _tick_loop(self) -> None:
        while self._running:
            try:
                await asyncio.sleep(0.9)
                await self._advance_active_deliveries()
            except asyncio.CancelledError:
                break
            except Exception:
                await asyncio.sleep(1.5)

    async def _advance_active_deliveries(self) -> None:
        async with AsyncSessionLocal() as db:
            del_res = await db.execute(select(Delivery).where(Delivery.status == "IN_TRANSIT"))
            active_deliveries = list(del_res.scalars().all())
            if not active_deliveries:
                return

            now = datetime.now(timezone.utc)
            touched_order_ids: set[str] = set()

            for delivery in active_deliveries:
                route = (await db.execute(select(Route).where(Route.id == delivery.route_id))).scalar_one_or_none()
                vehicle = (await db.execute(select(Vehicle).where(Vehicle.id == delivery.vehicle_id))).scalar_one_or_none()
                if not route or not vehicle:
                    continue

                coords = route.polyline_geojson.get("coordinates", [])
                if len(coords) < 2:
                    continue

                new_progress = min(100.0, delivery.progress_pct + (4.5 * self.speed))
                delivery.progress_pct = round(new_progress, 1)
                frac = new_progress / 100.0

                lat, lng, heading = _interpolate_along_polyline(coords, frac)
                vehicle.current_lat = lat
                vehicle.current_lng = lng
                vehicle.heading = heading
                vehicle.speed_kmh = round(38.0 + 6.0 * math.sin(frac * math.pi), 1)

                remaining_min = max(0, int(round(route.duration_min * (1.0 - frac))))
                delivery.eta_minutes = remaining_min

                await ws_manager.broadcast(
                    "vehicle.telemetry",
                    {
                        "vehicle_id": vehicle.id,
                        "callsign": vehicle.callsign,
                        "delivery_id": delivery.id,
                        "order_id": delivery.order_id,
                        "lat": lat,
                        "lng": lng,
                        "heading": heading,
                        "speed_kmh": vehicle.speed_kmh,
                        "progress_pct": delivery.progress_pct,
                        "eta_minutes": remaining_min,
                        "status": "IN_TRANSIT" if new_progress < 100.0 else "AVAILABLE",
                    },
                )

                if new_progress >= 100.0:
                    delivery.status = "DELIVERED"
                    delivery.completed_at = now
                    vehicle.status = "AVAILABLE"
                    vehicle.speed_kmh = 0.0
                    touched_order_ids.add(delivery.order_id)

                    # Finalize inventory consumption
                    for alloc in delivery.allocated_items:
                        inv_id = alloc.get("inventory_id")
                        qty = int(alloc.get("quantity", 0))
                        if inv_id and qty > 0:
                            inv = (await db.execute(select(InventoryItem).where(InventoryItem.id == inv_id))).scalar_one_or_none()
                            if inv:
                                inv.quantity_on_hand = max(0, inv.quantity_on_hand - qty)
                                inv.quantity_reserved = max(0, inv.quantity_reserved - qty)

            for order_id in touched_order_ids:
                order = (await db.execute(select(Order).where(Order.id == order_id))).scalar_one_or_none()
                if not order:
                    continue
                order_deliveries = (
                    await db.execute(select(Delivery).where(Delivery.order_id == order_id))
                ).scalars().all()
                if all(d.status == "DELIVERED" for d in order_deliveries):
                    order.status = "DELIVERED"
                    order.delivered_at = now
                    req = (await db.execute(select(ReliefRequest).where(ReliefRequest.id == order.request_id))).scalar_one_or_none()
                    if req:
                        req.status = "FULFILLED"
                        shl = (await db.execute(select(Shelter).where(Shelter.id == req.shelter_id))).scalar_one_or_none()
                        if shl:
                            shl.status = "OPEN"

                    await ws_manager.broadcast(
                        "order.updated",
                        {"id": order.id, "order_code": order.order_code, "status": "DELIVERED"},
                    )
                    await emit_alert(
                        db,
                        alert_type="DELIVERY",
                        severity="INFO",
                        title=f"Delivery Confirmed — {order.order_code}",
                        message=f"All relief supplies for {order.order_code} have safely arrived at the destination shelter.",
                        emergency_id=order.emergency_id,
                    )

            await db.commit()


def _interpolate_along_polyline(coords: list[list[float]], frac: float) -> tuple[float, float, float]:
    """Return (lat, lng, heading_deg) at fraction [0..1] along GeoJSON [lng, lat] coordinates."""
    if frac <= 0.0:
        p0, p1 = coords[0], coords[1]
        return p0[1], p0[0], _bearing(p0[1], p0[0], p1[1], p1[0])
    if frac >= 1.0:
        p0, p1 = coords[-2], coords[-1]
        return p1[1], p1[0], _bearing(p0[1], p0[0], p1[1], p1[0])

    idx_float = frac * (len(coords) - 1)
    idx = int(math.floor(idx_float))
    local_t = idx_float - idx
    p0 = coords[idx]
    p1 = coords[min(idx + 1, len(coords) - 1)]
    lng = round(p0[0] + (p1[0] - p0[0]) * local_t, 6)
    lat = round(p0[1] + (p1[1] - p0[1]) * local_t, 6)
    return lat, lng, _bearing(p0[1], p0[0], p1[1], p1[0])


def _bearing(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    dlng = math.radians(lng2 - lng1)
    la1, la2 = math.radians(lat1), math.radians(lat2)
    x = math.sin(dlng) * math.cos(la2)
    y = math.cos(la1) * math.sin(la2) - math.sin(la1) * math.cos(la2) * math.cos(dlng)
    return round((math.degrees(math.atan2(x, y)) + 360) % 360, 1)


simulation_manager = SimulationManager()
