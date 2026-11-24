from unittest.mock import AsyncMock, MagicMock, patch

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth import COOKIE_NAME, decode_token
from db.models import User
from db.session import get_db
from main import app

MOCK_GH_USER = {
    "id": 12345678,
    "login": "testuser",
    "avatar_url": "https://avatars.githubusercontent.com/u/12345678",
    "email": "test@example.com",
}


@pytest_asyncio.fixture
async def client(db: AsyncSession):
    async def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test", follow_redirects=False
    ) as c:
        yield c
    app.dependency_overrides.clear()


def _mock_github(access_token: str = "gh_test_token", user: dict = MOCK_GH_USER):
    """Context manager that patches both GitHub HTTP calls."""
    # httpx responses have synchronous .json() — use MagicMock, not AsyncMock
    token_response = MagicMock()
    token_response.status_code = 200
    token_response.json.return_value = {"access_token": access_token}

    user_response = MagicMock()
    user_response.status_code = 200
    user_response.json.return_value = user

    mock_client = AsyncMock()
    mock_client.__aenter__ = AsyncMock(return_value=mock_client)
    mock_client.__aexit__ = AsyncMock(return_value=False)
    mock_client.post = AsyncMock(return_value=token_response)
    mock_client.get = AsyncMock(return_value=user_response)

    return patch("routers.auth.httpx.AsyncClient", return_value=mock_client)


@pytest.mark.asyncio
async def test_github_login_redirects(client):
    r = await client.get("/auth/github?next=/challenges")
    assert r.status_code == 307
    location = r.headers["location"]
    assert "github.com/login/oauth/authorize" in location
    assert "client_id=" in location
    assert "state=" in location


@pytest.mark.asyncio
async def test_callback_creates_user_and_sets_cookie(client, db: AsyncSession):
    with _mock_github():
        r = await client.get("/auth/github/callback?code=testcode&state=eyJuZXh0IjogIi8ifQ==")

    assert r.status_code == 307
    assert COOKIE_NAME in r.cookies

    token_data = decode_token(r.cookies[COOKIE_NAME])
    assert token_data.username == "testuser"

    result = await db.execute(select(User).where(User.github_id == MOCK_GH_USER["id"]))
    user = result.scalar_one_or_none()
    assert user is not None
    assert user.username == "testuser"


@pytest.mark.asyncio
async def test_callback_upserts_on_second_login(client, db: AsyncSession):
    updated_user = {**MOCK_GH_USER, "login": "testuser-renamed"}

    with _mock_github():
        await client.get("/auth/github/callback?code=code1&state=eyJuZXh0IjogIi8ifQ==")

    with _mock_github(user=updated_user):
        r = await client.get("/auth/github/callback?code=code2&state=eyJuZXh0IjogIi8ifQ==")

    assert r.status_code == 307

    result = await db.execute(select(User).where(User.github_id == MOCK_GH_USER["id"]))
    users = result.scalars().all()
    assert len(users) == 1
    assert users[0].username == "testuser-renamed"


@pytest.mark.asyncio
async def test_logout_clears_cookie(client):
    with _mock_github():
        await client.get("/auth/github/callback?code=testcode&state=eyJuZXh0IjogIi8ifQ==")

    r = await client.post("/auth/logout")
    assert r.status_code == 303
    # Cookie should be cleared (empty value or absent)
    assert COOKIE_NAME not in r.cookies or r.cookies[COOKIE_NAME] == ""
