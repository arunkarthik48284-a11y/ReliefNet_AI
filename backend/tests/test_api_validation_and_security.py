import pytest
from httpx import ASGITransport, AsyncClient
from app.core.database import AsyncSessionLocal, init_db
from app.main import app
from app.services.seed_service import reset_database_to_seed


@pytest.mark.asyncio
async def test_health_security_headers_and_cors():
    await init_db()
    async with AsyncSessionLocal() as db:
        await reset_database_to_seed(db)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Allowed Vercel origin
        res = await client.get("/health", headers={"Origin": "https://reliefnet-ai.vercel.app"})
        assert res.status_code == 200
        body = res.json()
        assert body["status"] == "healthy"
        assert "SUPABASE_DB_URL" not in res.text
        assert res.headers.get("access-control-allow-origin") == "https://reliefnet-ai.vercel.app"
        assert res.headers.get("x-content-type-options") == "nosniff"
        assert res.headers.get("x-frame-options") == "DENY"
        assert res.headers.get("referrer-policy") == "strict-origin-when-cross-origin"

        # Disallowed origin must not receive access-control-allow-origin
        bad_cors = await client.get("/health", headers={"Origin": "https://evil-domain.example.com"})
        assert bad_cors.status_code == 200
        assert bad_cors.headers.get("access-control-allow-origin") is None


@pytest.mark.asyncio
async def test_validation_and_not_found_handling():
    await init_db()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 404 cases
        assert (await client.patch("/api/v1/emergencies/missing-id/resolve")).status_code == 404
        assert (await client.post("/api/v1/alerts/missing-id/acknowledge")).status_code == 404
        assert (await client.patch("/api/v1/vehicles/missing-id/status", json={"status": "AVAILABLE"})).status_code == 404
        assert (await client.patch("/api/v1/inventory/missing-id", json={"quantity_delta": 10})).status_code == 404
        assert (await client.post("/api/v1/orders/missing-id/approve", json={"decision": "approved"})).status_code == 404
        assert (await client.get("/api/v1/analytics/emergencies/missing-id/report")).status_code == 404

        # 422 validation errors
        neg_inv = await client.patch("/api/v1/inventory/inv-1", json={"quantity_on_hand": -5})
        assert neg_inv.status_code == 422

        zero_req = await client.post(
            "/api/v1/orders/request",
            json={
                "emergency_id": "emg-baseline-01",
                "shelter_id": "shl-velachery",
                "requested_items": [{"category": "WATER", "quantity": 0}],
            },
        )
        assert zero_req.status_code == 422
