import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


async def _register_and_login(client: AsyncClient, email: str, role: str) -> str:
    await client.post(
        "/auth/register",
        json={"email": email, "password": "StrongPassword123!", "role": role},
    )
    response = await client.post(
        "/auth/login",
        json={"email": email, "password": "StrongPassword123!"},
    )
    return response.json()["access_token"]


@pytest.mark.anyio
async def test_user_cannot_access_admin_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token = await _register_and_login(client, "rbac-user@example.com", "user")

        response = await client.get("/admin/test", headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 403


@pytest.mark.anyio
async def test_admin_can_access_admin_endpoint():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        token = await _register_and_login(client, "rbac-admin@example.com", "admin")

        response = await client.get("/admin/test", headers={"Authorization": f"Bearer {token}"})

        assert response.status_code == 200
        assert response.json() == {"message": "Admin access granted"}
