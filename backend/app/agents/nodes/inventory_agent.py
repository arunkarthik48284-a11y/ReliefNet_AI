import asyncio
from shapely.geometry import Point, shape
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app.agents.llm import generate_agent_reasoning
from app.agents.state import ReliefGraphState
from app.agents.tools import Timer, log_agent_event, set_agent_status
from app.core.database import AsyncSessionLocal
from app.models import Supplier
from app.services.routing_service import haversine_km


async def inventory_agent_node(state: ReliefGraphState) -> dict:
    """Finds safe, stocked regional suppliers matching the shelter's requested items."""
    timer = Timer()
    shelter = state["shelter_context"]
    requested_items = state["requested_items"]
    polygons = [shape(z["polygon_geojson"]) for z in state.get("hazard_polygons", []) if z.get("polygon_geojson")]

    async with AsyncSessionLocal() as db:
        await set_agent_status(
            db,
            "inventory_agent",
            "PROCESSING",
            f"Scanning regional depots for {len(requested_items)} supply categories",
        )

        sup_res = await db.execute(
            select(Supplier).options(selectinload(Supplier.inventory_items)).where(Supplier.status != "OFFLINE")
        )
        suppliers = list(sup_res.scalars().all())

        # Rank suppliers by safety (outside flood polygon) and proximity to shelter
        scored_suppliers: list[tuple[float, Supplier]] = []
        for sup in suppliers:
            pt = Point(sup.lng, sup.lat)
            inside_hazard = any(poly.contains(pt) for poly in polygons)
            if inside_hazard:
                continue
            dist = haversine_km(sup.lat, sup.lng, shelter["lat"], shelter["lng"])
            # Prefer AVAILABLE over LIMITED
            penalty = 12.0 if sup.status == "LIMITED" else 0.0
            scored_suppliers.append((dist + penalty, sup))

        scored_suppliers.sort(key=lambda x: x[0])

        # Allocate requested items across nearest safe stocked suppliers
        remaining = {item["category"].upper(): int(item["quantity"]) for item in requested_items}
        supplier_allocations: dict[str, dict] = {}

        for dist, sup in scored_suppliers:
            if all(q <= 0 for q in remaining.values()):
                break
            for inv in sup.inventory_items:
                cat = inv.category.upper()
                need = remaining.get(cat, 0)
                if need <= 0 or inv.quantity_available <= 0:
                    continue
                take = min(need, inv.quantity_available)
                remaining[cat] -= take
                if sup.id not in supplier_allocations:
                    supplier_allocations[sup.id] = {
                        "supplier_id": sup.id,
                        "supplier_name": sup.name,
                        "lat": sup.lat,
                        "lng": sup.lng,
                        "distance_km": round(dist, 2),
                        "allocated_items": [],
                    }
                supplier_allocations[sup.id]["allocated_items"].append(
                    {
                        "inventory_id": inv.id,
                        "item_name": inv.item_name,
                        "category": cat,
                        "unit": inv.unit,
                        "quantity": take,
                    }
                )

        matches = list(supplier_allocations.values())
        unfulfilled = {k: v for k, v in remaining.items() if v > 0}

        fallback_msg = (
            f"Matched {len(matches)} safe depot(s): {', '.join(m['supplier_name'] for m in matches)}. "
            + (f"Partial shortage: {unfulfilled}." if unfulfilled else "100% of requested quantities verified available.")
        )
        summary = await generate_agent_reasoning(
            "Inventory Agent",
            f"Requested={requested_items}, Matched={[{m['supplier_name']: len(m['allocated_items'])} for m in matches]}, Unfulfilled={unfulfilled}",
            fallback_msg,
        )

        await log_agent_event(
            db,
            run_id=state["run_id"],
            agent_key="inventory_agent",
            message_type="FINDING",
            target_agent="fleet_agent",
            summary=summary,
            payload={"matches": matches, "unfulfilled": unfulfilled},
            emergency_id=state["emergency_id"],
            duration_ms=timer.ms(),
        )
        await set_agent_status(
            db,
            "inventory_agent",
            "IDLE",
            f"Allocated stock from {len(matches)} regional supplier(s)",
            increment_tasks=True,
        )
        await asyncio.sleep(0.35)

    return {
        "inventory_matches": matches,
        "messages": [{"from": "inventory_agent", "to": "fleet_agent", "type": "FINDING", "text": summary}],
    }
