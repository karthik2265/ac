import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_db
from main import app

ADMIN_KEY = "dev-admin-key"
HEADERS = {"X-Admin-Key": ADMIN_KEY}

NEW_CHALLENGE = {
    "slug": "test-challenge",
    "order_number": 99,
    "title": "Test Challenge",
    "difficulty": "Easy",
    "description": "A test challenge.",
    "starter_code": "f:{[x] x}",
    "points": 1,
    "test_cases": [
        {"input": "1 2 3", "expected": "6", "hidden": False, "order_number": 1},
        {"input": "0",     "expected": "0", "hidden": True,  "order_number": 2},
    ],
}


@pytest_asyncio.fixture
async def client(db: AsyncSession):
    async def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_create_challenge(client):
    r = await client.post("/api/admin/challenges", json=NEW_CHALLENGE, headers=HEADERS)
    assert r.status_code == 201
    assert r.json()["slug"] == "test-challenge"


@pytest.mark.asyncio
async def test_created_challenge_appears_in_list(client):
    await client.post("/api/admin/challenges", json=NEW_CHALLENGE, headers=HEADERS)
    r = await client.get("/api/challenges")
    slugs = [c["slug"] for c in r.json()]
    assert "test-challenge" in slugs


@pytest.mark.asyncio
async def test_create_challenge_no_key(client):
    r = await client.post("/api/admin/challenges", json=NEW_CHALLENGE)
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_create_challenge_wrong_key(client):
    r = await client.post("/api/admin/challenges", json=NEW_CHALLENGE, headers={"X-Admin-Key": "wrong"})
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_add_test_cases(client):
    await client.post("/api/admin/challenges", json=NEW_CHALLENGE, headers=HEADERS)
    r = await client.post(
        "/api/admin/challenges/test-challenge/test-cases",
        json=[{"input": "10", "expected": "10", "hidden": False, "order_number": 3}],
        headers=HEADERS,
    )
    assert r.status_code == 201
    assert r.json()["added"] == 1


@pytest.mark.asyncio
async def test_add_test_cases_unknown_slug(client):
    r = await client.post(
        "/api/admin/challenges/does-not-exist/test-cases",
        json=[{"input": "1", "expected": "1", "hidden": False, "order_number": 1}],
        headers=HEADERS,
    )
    assert r.status_code == 404
