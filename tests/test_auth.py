import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.anyio
async def test_register_login_and_protected_user_flow():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        register_response = await client.post(
            "/auth/register",
            json={"email": "user@example.com", "password": "StrongPassword123!"},
        )

        assert register_response.status_code == 201
        body = register_response.json()
        assert body["email"] == "user@example.com"
        assert body["role"] == "user"
        assert "password" not in body
        assert "password_hash" not in body

        duplicate_response = await client.post(
            "/auth/register",
            json={"email": "user@example.com", "password": "StrongPassword123!"},
        )
        assert duplicate_response.status_code == 409

        login_response = await client.post(
            "/auth/login",
            json={"email": "user@example.com", "password": "StrongPassword123!"},
        )
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]

        protected_response = await client.get(
            "/users/me",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert protected_response.status_code == 200
        assert protected_response.json()["email"] == "user@example.com"


@pytest.mark.anyio
async def test_login_wrong_password_returns_401():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        await client.post(
            "/auth/register",
            json={"email": "wrong-password@example.com", "password": "StrongPassword123!"},
        )

        response = await client.post(
            "/auth/login",
            json={"email": "wrong-password@example.com", "password": "bad-password"},
        )

        assert response.status_code == 401


@pytest.mark.anyio
async def test_users_me_rejects_missing_and_malformed_tokens():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        missing_response = await client.get("/users/me")
        malformed_response = await client.get(
            "/users/me",
            headers={"Authorization": "Bearer not-a-jwt"},
        )

        assert missing_response.status_code == 401
        assert malformed_response.status_code == 401
