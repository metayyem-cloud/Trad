import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_health_and_settings_endpoints():
    # Trigger lifespan (table creation + seeding) via the transport context.
    async with app.router.lifespan_context(app):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get("/api/health")
            assert resp.status_code == 200
            body = resp.json()
            assert body["order_execution"] == "DISABLED_BY_DESIGN"

            resp = await client.get("/api/settings")
            assert resp.status_code == 200
            keys = {s["key"] for s in resp.json()}
            assert "risk.min_rr" in keys

            resp = await client.put("/api/settings/risk.min_rr", json={"value": 2.5})
            assert resp.status_code == 200
            assert resp.json()["value"] == 2.5

            # Credentials: store then verify only masked value is returned.
            resp = await client.put(
                "/api/credentials",
                json={"name": "TELEGRAM_BOT_TOKEN", "value": "123456:ABC-secret-token"},
            )
            assert resp.status_code == 200
            resp = await client.get("/api/credentials")
            creds = resp.json()
            assert len(creds) == 1
            assert "secret-token" not in str(creds)

            resp = await client.get("/api/signals/stats")
            assert resp.status_code == 200
            assert resp.json()["signals_total"] == 0
