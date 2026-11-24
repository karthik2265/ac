import uuid

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from auth import COOKIE_NAME, create_token
from db.models import Completion, User
from db.session import get_db
from main import app


@pytest_asyncio.fixture
async def client(db: AsyncSession):
    async def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


async def _create_user(db: AsyncSession, github_id: int = 99999) -> User:
    user = User(github_id=github_id, username="testuser", avatar_url="https://example.com/avatar.png")
    db.add(user)
    await db.flush()
    return user


@pytest.mark.asyncio
async def test_me_no_cookie_returns_401(client):
    r = await client.get("/api/me")
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_me_invalid_jwt_returns_401(client):
    r = await client.get("/api/me", cookies={COOKIE_NAME: "not.a.valid.jwt"})
    assert r.status_code == 401


@pytest.mark.asyncio
async def test_me_new_user_no_completions(client, db: AsyncSession):
    user = await _create_user(db)
    token = create_token(user.id, user.username, user.avatar_url)

    r = await client.get("/api/me", cookies={COOKIE_NAME: token})
    assert r.status_code == 200
    data = r.json()
    assert data["username"] == "testuser"
    assert data["avatar_url"] == "https://example.com/avatar.png"
    assert data["total_points"] == 0
    assert data["solved_slugs"] == []


@pytest.mark.asyncio
async def test_me_total_points_sums_completions(client, db: AsyncSession):
    user = await _create_user(db)
    token = create_token(user.id, user.username, user.avatar_url)

    # Look up the seeded challenges by slug
    from sqlalchemy import select
    from db.models import Challenge
    result = await db.execute(select(Challenge).where(Challenge.slug.in_(["sum-list", "running-sum"])))
    challenges = {c.slug: c for c in result.scalars()}

    for challenge in challenges.values():
        db.add(Completion(user_id=user.id, challenge_id=challenge.id))
    await db.flush()

    r = await client.get("/api/me", cookies={COOKIE_NAME: token})
    assert r.status_code == 200
    data = r.json()
    assert data["total_points"] == 2  # both are Easy = 1 point each
    assert set(data["solved_slugs"]) == {"sum-list", "running-sum"}
