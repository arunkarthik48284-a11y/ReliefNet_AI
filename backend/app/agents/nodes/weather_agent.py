import asyncio
from sqlalchemy import select
from app.agents.llm import generate_agent_reasoning
from app.agents.state import ReliefGraphState
from app.agents.tools import Timer, log_agent_event, set_agent_status
from app.core.database import AsyncSessionLocal
from app.models import AffectedZone
from app.services.weather_service import evaluate_region_weather


async def weather_agent_node(state: ReliefGraphState) -> dict:
    """Evaluates live Open-Meteo telemetry + active disaster hazard polygons."""
    timer = Timer()
    emg = state["emergency_context"]

    async with AsyncSessionLocal() as db:
        await set_agent_status(
            db,
            "weather_agent",
            "PROCESSING",
            f"Analyzing weather & flood polygons near {emg['title']}",
        )

        assessment = await evaluate_region_weather(
            lat=emg["epicenter_lat"],
            lng=emg["epicenter_lng"],
            disaster_type=emg["disaster_type"],
            is_simulated=emg["is_simulated"],
        )

        # Load all active hazard zones for active emergencies
        zone_res = await db.execute(select(AffectedZone))
        zones = [
            {
                "id": z.id,
                "name": z.name,
                "zone_type": z.zone_type,
                "risk_score": z.risk_score,
                "polygon_geojson": z.polygon_geojson,
            }
            for z in zone_res.scalars().all()
        ]

        fallback_msg = (
            f"Weather Agent confirmed {assessment['rainfall_mm_hr']} mm/h rainfall, "
            f"{assessment['wind_speed_kmh']} km/h winds (Risk {assessment['risk_score']}/100). "
            f"Flagged {len(zones)} active hazard zone(s) for routing avoidance."
        )
        summary = await generate_agent_reasoning(
            "Weather Intelligence Agent",
            f"Assessment={assessment}, ActiveZones={[z['name'] for z in zones]}",
            fallback_msg,
        )

        await log_agent_event(
            db,
            run_id=state["run_id"],
            agent_key="weather_agent",
            message_type="FINDING",
            target_agent="inventory_agent",
            summary=summary,
            payload={"assessment": assessment, "hazard_zone_count": len(zones)},
            emergency_id=state["emergency_id"],
            duration_ms=timer.ms(),
        )
        await set_agent_status(
            db,
            "weather_agent",
            "ACTIVE",
            f"Risk {assessment['risk_score']}/100 • {len(zones)} hazard zone(s) active",
            increment_tasks=True,
        )
        await asyncio.sleep(0.35)

    return {
        "weather_assessment": assessment,
        "hazard_polygons": zones,
        "messages": [{"from": "weather_agent", "to": "inventory_agent", "type": "FINDING", "text": summary}],
    }
