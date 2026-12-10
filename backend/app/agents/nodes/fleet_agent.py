import asyncio
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.agents.llm import generate_agent_reasoning
from app.agents.state import ReliefGraphState
from app.agents.tools import Timer, log_agent_event, set_agent_status
from app.core.database import AsyncSessionLocal
from app.models import Vehicle
from app.services.routing_service import haversine_km


async def fleet_agent_node(state: ReliefGraphState) -> dict:
    """Assigns best AVAILABLE vehicles with adequate capacity for each matched supplier."""
    timer = Timer()
    matches = state.get("inventory_matches", [])

    async with AsyncSessionLocal() as db:
        await set_agent_status(
            db,
            "fleet_agent",
            "PROCESSING",
            f"Matching available fleet units to {len(matches)} origin depot(s)",
        )

        veh_res = await db.execute(
            select(Vehicle).options(selectinload(Vehicle.driver)).where(Vehicle.status == "AVAILABLE")
        )
        available_vehicles = list(veh_res.scalars().all())
        used_vehicle_ids: set[str] = set()
        candidates: list[dict] = []

        for match in matches:
            total_units = sum(item["quantity"] for item in match["allocated_items"])
            est_weight_kg = max(400, total_units * 4)  # ~4kg avg per relief case/pack
            needs_cold_chain = any(item["category"] == "MEDICINE" for item in match["allocated_items"])

            ranked: list[tuple[float, Vehicle]] = []
            for v in available_vehicles:
                if v.id in used_vehicle_ids:
                    continue
                dist = haversine_km(v.current_lat, v.current_lng, match["lat"], match["lng"])
                cap_ok = v.capacity_kg >= est_weight_kg
                score = dist + (0 if cap_ok else 35.0) - (8.0 if (needs_cold_chain and v.vehicle_type == "COLD_CHAIN") else 0.0)
                ranked.append((score, v))

            ranked.sort(key=lambda x: x[0])
            if ranked:
                chosen = ranked[0][1]
                used_vehicle_ids.add(chosen.id)
                dist_to_depot = haversine_km(chosen.current_lat, chosen.current_lng, match["lat"], match["lng"])
                candidates.append(
                    {
                        "supplier_id": match["supplier_id"],
                        "vehicle_id": chosen.id,
                        "callsign": chosen.callsign,
                        "vehicle_type": chosen.vehicle_type,
                        "capacity_kg": chosen.capacity_kg,
                        "estimated_load_kg": est_weight_kg,
                        "driver_name": chosen.driver.name if chosen.driver else "Assigned Relief Driver",
                        "distance_to_depot_km": dist_to_depot,
                    }
                )

        fallback_msg = (
            f"Assigned {len(candidates)} vehicle(s): "
            + ", ".join(f"{c['callsign']} ({c['driver_name']}, {c['capacity_kg']}kg)" for c in candidates)
            if candidates
            else "No idle vehicles available; escalating fleet request."
        )
        summary = await generate_agent_reasoning(
            "Fleet Management Agent",
            f"FleetCandidates={candidates}",
            fallback_msg,
        )

        await log_agent_event(
            db,
            run_id=state["run_id"],
            agent_key="fleet_agent",
            message_type="FINDING",
            target_agent="route_agent",
            summary=summary,
            payload={"fleet_candidates": candidates},
            emergency_id=state["emergency_id"],
            duration_ms=timer.ms(),
        )
        await set_agent_status(
            db,
            "fleet_agent",
            "IDLE",
            f"Assigned {len(candidates)} vehicle(s) to relief legs",
            increment_tasks=True,
        )
        await asyncio.sleep(0.35)

    return {
        "fleet_candidates": candidates,
        "messages": [{"from": "fleet_agent", "to": "route_agent", "type": "FINDING", "text": summary}],
    }
