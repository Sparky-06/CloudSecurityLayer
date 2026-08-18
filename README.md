# Cloud Security Layer Backend

Review 1 backend for the cloud security layer project. It covers registration,
Argon2 password hashing, login, JWT creation/validation, protected APIs, and a
small User/Admin RBAC demo.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000` by default. Interactive docs are at
`http://localhost:8000/docs`.

## Environment

Create `.env` when you want to override defaults:

```env
DATABASE_URL=sqlite:///./cloud_security.db
JWT_SECRET_KEY=replace-this-with-a-strong-secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

SQLite is the default for Review 1 demos. Replace `DATABASE_URL` with a
PostgreSQL URL when the team DB is ready.

## Review 1 API Contract

### `POST /auth/register`

Request:

```json
{
  "email": "user@example.com",
  "password": "StrongPassword123!",
  "role": "user"
}
```

`role` defaults to `user`; use `admin` only for the Review 1 RBAC demo.

Success: `201 Created`

```json
{
  "id": 1,
  "email": "user@example.com",
  "role": "user",
  "is_active": true,
  "created_at": "2026-08-18T10:00:00"
}
```

Duplicate email: `409 Conflict`

### `POST /auth/login`

Request:

```json
{
  "email": "user@example.com",
  "password": "StrongPassword123!"
}
```

Success: `200 OK`

```json
{
  "access_token": "<jwt>",
  "token_type": "bearer"
}
```

Invalid credentials or inactive user: `401 Unauthorized`

### `GET /users/me`

Header:

```http
Authorization: Bearer <jwt>
```

Success: `200 OK` with the current user's safe fields. Missing, malformed,
invalid, expired, or inactive-user tokens return `401 Unauthorized`.

### `GET /admin/test`

Header:

```http
Authorization: Bearer <jwt>
```

Admin token: `200 OK`

```json
{
  "message": "Admin access granted"
}
```

Normal user token: `403 Forbidden`

## Tests

```bash
pytest
```
