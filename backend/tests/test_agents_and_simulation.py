import pytest
from httpx import ASGITransport, AsyncClient
from app.core.database import AsyncSessionLocal, init_db
from app.main import app
from app.services.routing_service import compute_safe_route, haversine_km
from app.services.seed_service import reset_database_to_seed
from app.services.simulation_engine import simulation_manager
from app.services.weather_service import evaluate_region_weather, make_circle_polygon


def test_haversine_and_polygon_geometry():
    dist = haversine_km(13.0732, 80.2609, 12.9815, 80.2180)
    assert 9.0 < dist < 14.0

    poly = make_circle_polygon(13.02, 80.23, radius_deg=0.02, points=16)
    assert poly["type"] == "Polygon"
    ring = poly["coordinates"][0]
    assert len(ring) == 17
    assert ring[0] == ring[-1]


@pytest.mark.asyncio
async def test_weather_evaluation_modes():
    flood_wx = await evaluate_region_weather(13.019, 80.232, disaster_type="FLOOD", is_simulated=True)
    assert flood_wx["risk_score"] >= 85
    assert flood_wx["rainfall_mm_hr"] >= 90.0

    cyclone_wx = await evaluate_region_weather(13.025, 80.268, disaster_type="CYCLONE", is_simulated=True)
    assert cyclone_wx["risk_score"] >= 90
    assert cyclone_wx["wind_speed_kmh"] >= 100.0


@pytest.mark.asyncio
async def test_multi_hazard_route_avoidance():
    z1 = {"id": "z1", "polygon_geojson": make_circle_polygon(13.03, 80.24, radius_deg=0.015)}
    z2 = {"id": "z2", "polygon_geojson": make_circle_polygon(13.01, 80.23, radius_deg=0.015)}
    route = await compute_safe_route(13.0732, 80.2609, 12.9815, 80.2180, [z1, z2])
    assert route["is_safe"] is True
    assert route["distance_km"] > 0
    assert len(route["polyline_geojson"]["coordinates"]) >= 3


@pytest.mark.asyncio
async def test_inventory_fleet_orders_and_analytics_lifecycle():
    await init_db()
    async with AsyncSessionLocal() as db:
        await reset_database_to_seed(db)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Trigger low-stock alert via inventory delta
        inv_list = (await client.get("/api/v1/inventory")).json()
        target_item = next(i for i in inv_list if i["quantity_available"] > 150)
        upd = await client.patch(
            f"/api/v1/inventory/{target_item['id']}",
            json={"quantity_on_hand": target_item["min_threshold"] - 10},
        )
        assert upd.status_code == 200
        assert upd.json()["is_low_stock"] is True

        # 2. Create new supply item
        add_r = await client.post(
            "/api/v1/inventory",
            json={
                "supplier_id": target_item["supplier_id"],
                "item_name": "Emergency Solar Kits",
                "category": "OTHER",
                "unit": "kits",
                "quantity_on_hand": 180,
                "min_threshold": 40,
            },
        )
        assert add_r.status_code == 200
        assert add_r.json()["quantity_available"] == 180

        # 3. Vehicle maintenance toggle
        vehicles = (await client.get("/api/v1/vehicles")).json()
        avail_veh = next(v for v in vehicles if v["status"] == "AVAILABLE")
        veh_r = await client.patch(
            f"/api/v1/vehicles/{avail_veh['id']}/status",
            json={"status": "MAINTENANCE"},
        )
        assert veh_r.status_code == 200
        assert veh_r.json()["status"] == "MAINTENANCE"

        # Restore vehicle back to AVAILABLE
        await client.patch(f"/api/v1/vehicles/{avail_veh['id']}/status", json={"status": "AVAILABLE"})

        # 4. Simulation speed clamping
        spd_r = await client.post("/api/v1/simulation/speed", json={"speed": 99})
        assert spd_r.status_code == 200
        assert spd_r.json()["speed"] == 10
        simulation_manager.set_speed(2)

        # 5. Manual order rejection path
        emg_r = await client.post(
            "/api/v1/emergencies",
            json={
                "title": "Test Cyclone Warning",
                "disaster_type": "CYCLONE",
                "severity": "HIGH",
                "epicenter_lat": 13.025,
                "epicenter_lng": 80.268,
                "is_simulated": True,
            },
        )
        emg_id = emg_r.json()["id"]
        req_r = await client.post(
            "/api/v1/orders/request",
            json={
                "emergency_id": emg_id,
                "shelter_id": "shl-adyar",
                "requested_items": [{"category": "WATER", "quantity": 100}],
                "urgency": "HIGH",
                "auto_coordinate": True,
                "auto_approve": False,
            },
        )
        order_id = req_r.json()["order_id"]
        rej_r = await client.post(
            f"/api/v1/orders/{order_id}/approve",
            json={"decision": "rejected", "notes": "Test rejection"},
        )
        assert rej_r.status_code == 200
        assert rej_r.json()["status"] == "CANCELLED"

        # 6. Emergency report & map state
        rep_r = await client.get(f"/api/v1/analytics/emergencies/{emg_id}/report")
        assert rep_r.status_code == 200
        assert rep_r.json()["generated_for"] == "Test Cyclone Warning"

        map_r = await client.get("/api/v1/map/state")
        assert map_r.status_code == 200
        assert len(map_r.json()["suppliers"]) == 5
        assert len(map_r.json()["shelters"]) == 5

        await client.post("/api/v1/simulation/reset")
