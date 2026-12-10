import asyncio
import pytest
from httpx import ASGITransport, AsyncClient
from app.core.database import AsyncSessionLocal, init_db
from app.main import app
from app.services.routing_service import compute_safe_route
from app.services.seed_service import reset_database_to_seed
from app.services.simulation_engine import simulation_manager
from app.services.weather_service import make_circle_polygon


@pytest.mark.asyncio
async def test_routing_avoids_flood_polygon():
    # Flood polygon directly between Central Depot (13.0732, 80.2609) and Velachery Shelter (12.9815, 80.2180)
    flood_poly = make_circle_polygon(13.025, 80.238, radius_deg=0.022)
    zones = [{"id": "zone-test-flood", "polygon_geojson": flood_poly}]
    res = await compute_safe_route(
        origin_lat=13.0732,
        origin_lng=80.2609,
        dest_lat=12.9815,
        dest_lng=80.2180,
        hazard_zones=zones,
    )
    assert res["is_safe"] is True
    assert len(res["polyline_geojson"]["coordinates"]) >= 3
    assert res["distance_km"] > 0


@pytest.mark.asyncio
async def test_full_api_and_multi_agent_workflow():
    await init_db()
    async with AsyncSessionLocal() as db:
        await reset_database_to_seed(db)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Dashboard summary
        r = await client.get("/api/v1/dashboard/summary")
        assert r.status_code == 200
        data = r.json()
        assert data["kpis"]["available_vehicles"] >= 4
        assert data["kpis"]["total_available_units"] > 1000

        # 2. Agents endpoint (6 specialized agents)
        ag_r = await client.get("/api/v1/agents")
        assert ag_r.status_code == 200
        assert len(ag_r.json()) == 6

        # 3. Create emergency + run manual relief request with auto_coordinate
        emg_r = await client.post(
            "/api/v1/emergencies",
            json={
                "title": "Test Monsoon Flood",
                "disaster_type": "FLOOD",
                "severity": "CRITICAL",
                "epicenter_lat": 13.0190,
                "epicenter_lng": 80.2320,
                "is_simulated": True,
            },
        )
        assert emg_r.status_code == 200
        emg_id = emg_r.json()["id"]

        req_r = await client.post(
            "/api/v1/orders/request",
            json={
                "emergency_id": emg_id,
                "shelter_id": "shl-velachery",
                "requested_items": [
                    {"category": "WATER", "quantity": 200},
                    {"category": "FOOD", "quantity": 150},
                ],
                "urgency": "CRITICAL",
                "auto_coordinate": True,
                "auto_approve": False,
            },
        )
        assert req_r.status_code == 200
        order_id = req_r.json()["order_id"]
        assert order_id is not None
        assert req_r.json()["status"] == "awaiting_approval"

        # 4. Approve order -> transitions to IN_TRANSIT
        app_r = await client.post(
            f"/api/v1/orders/{order_id}/approve",
            json={"decision": "approved", "approved_by": "Test Commander"},
        )
        assert app_r.status_code == 200
        assert app_r.json()["status"] == "IN_TRANSIT"

        # 5. Advance simulation delivery ticks until DELIVERED
        simulation_manager.set_speed(10)
        for _ in range(5):
            await simulation_manager._advance_active_deliveries()

        orders_after = (await client.get("/api/v1/orders")).json()
        target_ord = next(o for o in orders_after if o["id"] == order_id)
        assert target_ord["status"] == "DELIVERED"

        # 6. Check agent logs recorded & analytics updated
        logs_r = await client.get("/api/v1/agents/logs")
        assert logs_r.status_code == 200
        assert len(logs_r.json()) >= 6

        ana_r = await client.get("/api/v1/analytics/overview")
        assert ana_r.status_code == 200
        assert ana_r.json()["summary"]["successful_deliveries"] >= 2

        # 7. Reset simulation cleanly
        rst_r = await client.post("/api/v1/simulation/reset")
        assert rst_r.status_code == 200
        assert rst_r.json()["status"] == "reset"
