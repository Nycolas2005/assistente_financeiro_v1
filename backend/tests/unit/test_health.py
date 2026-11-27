from httpx import ASGITransport, AsyncClient

from app.main import app


async def test_health_returns_service_status() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.headers["x-request-id"]


async def test_api_info_returns_public_metadata() -> None:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/api/v1/info")

    assert response.status_code == 200
    assert response.json()["version"] == "0.1.0"
    assert "database" not in response.text.lower()
