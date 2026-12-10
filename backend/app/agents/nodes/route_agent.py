import asyncio
from app.agents.llm import generate_agent_reasoning
from app.agents.state import ReliefGraphState
from app.agents.tools import Timer, log_agent_event, set_agent_status
from app.core.database import AsyncSessionLocal
from app.services.routing_service import compute_safe_route


async def route_agent_node(state: ReliefGraphState) -> dict:
    """Computes hazard-avoiding OSRM delivery routes for each matched supplier->shelter leg."""
    timer = Timer()
    matches = state.get("inventory_matches", [])
    shelter = state["shelter_context"]
    hazards = state.get("hazard_polygons", [])

    async with AsyncSessionLocal() as db:
        await set_agent_status(
            db,
            "route_agent",
            "PROCESSING",
            f"Calculating OSRM safe routes avoiding {len(hazards)} hazard zone(s)",
        )

        route_plans: list[dict] = []
        for match in matches:
            route_data = await compute_safe_route(
                origin_lat=match["lat"],
                origin_lng=match["lng"],
                dest_lat=shelter["lat"],
                dest_lng=shelter["lng"],
                hazard_zones=hazards,
            )
            route_plans.append(
                {
                    "supplier_id": match["supplier_id"],
                    "supplier_name": match["supplier_name"],
                    "origin_lat": match["lat"],
                    "origin_lng": match["lng"],
                    "dest_lat": shelter["lat"],
                    "dest_lng": shelter["lng"],
                    **route_data,
                }
            )

        detour_total = round(sum(r["detour_km"] for r in route_plans), 2)
        avoided_total = sum(len(r["avoided_zone_ids"]) for r in route_plans)
        fallback_msg = (
            f"Computed {len(route_plans)} safe OSRM route(s) to {shelter['name']}. "
            + (
                f"Avoided {avoided_total} flooded zone intersection(s) via +{detour_total} km safe bypass."
                if avoided_total > 0
                else "Direct corridors clear of active flood polygons."
            )
        )
        summary = await generate_agent_reasoning(
            "Route Optimization Agent",
            f"Routes={[{'from': r['supplier_name'], 'km': r['distance_km'], 'min': r['duration_min'], 'detour_km': r['detour_km'], 'avoided': r['avoided_zone_ids']} for r in route_plans]}",
            fallback_msg,
        )

        await log_agent_event(
            db,
            run_id=state["run_id"],
            agent_key="route_agent",
            message_type="FINDING",
            target_agent="order_agent",
            summary=summary,
            payload={
                "route_count": len(route_plans),
                "detour_km": detour_total,
                "avoided_zones": avoided_total,
            },
            emergency_id=state["emergency_id"],
            duration_ms=timer.ms(),
        )
        await set_agent_status(
            db,
            "route_agent",
            "IDLE",
            f"Safe routes verified ({len(route_plans)} leg(s))",
            increment_tasks=True,
        )
        await asyncio.sleep(0.35)

    return {
        "route_plans": route_plans,
        "messages": [{"from": "route_agent", "to": "order_agent", "type": "FINDING", "text": summary}],
    }
