from unittest.mock import patch

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_db
from main import app

SLUG = "sum-list"


@pytest_asyncio.fixture
async def client(db: AsyncSession):
    async def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()


async def _post(client: AsyncClient, code: str, mock_verdicts: list[dict]):
    with patch("routers.run.run_submission", return_value=mock_verdicts):
        return await client.post(f"/api/challenges/{SLUG}/run", json={"code": code})


@pytest.mark.asyncio
async def test_correct_code(client):
    r = await _post(client, "f:{[x] sum x}", [
        {"passed": True,  "actual": "15",   "expected": "15"},
        {"passed": True,  "actual": "0",    "expected": "0"},
        {"passed": True,  "actual": "4950", "expected": "4950"},
        {"passed": True,  "actual": "6000", "expected": "6000"},
    ])
    assert r.status_code == 200
    assert all(v["passed"] for v in r.json())


@pytest.mark.asyncio
async def test_wrong_answer(client):
    r = await _post(client, "f:{[x] x}", [
        {"passed": False, "actual": "1 2 3 4 5",     "expected": "15"},
        {"passed": False, "actual": "0 0 0",          "expected": "0"},
        {"passed": False, "actual": "0 1 2 3",        "expected": "4950"},
        {"passed": False, "actual": "1000 2000 3000", "expected": "6000"},
    ])
    assert r.status_code == 200
    verdicts = r.json()
    assert not any(v["passed"] for v in verdicts)
    assert "actual" in verdicts[0] and "expected" in verdicts[0]


@pytest.mark.asyncio
async def test_runtime_error(client):
    r = await _post(client, "f:{[x] x+`sym}", [
        {"passed": False, "error": "runtime error: 'type'"},
        {"passed": False, "error": "runtime error: 'type'"},
        {"passed": False, "error": "runtime error: 'type'"},
        {"passed": False, "error": "runtime error: 'type'"},
    ])
    assert r.status_code == 200
    visible = [v for v in r.json() if not v.get("hidden")]
    assert all("error" in v for v in visible)


@pytest.mark.asyncio
async def test_hidden_pass_masked(client):
    r = await _post(client, "f:{[x] sum x}", [
        {"passed": True, "actual": "15",   "expected": "15"},
        {"passed": True, "actual": "0",    "expected": "0"},
        {"passed": True, "actual": "4950", "expected": "4950"},
        {"passed": True, "actual": "6000", "expected": "6000"},
    ])
    assert r.status_code == 200
    verdicts = r.json()
    hidden = [v for v in verdicts if v.get("hidden")]
    assert len(hidden) == 2
    assert all(v["passed"] for v in hidden)
    assert all("actual" not in v and "expected" not in v for v in hidden)


@pytest.mark.asyncio
async def test_hidden_fail_revealed(client):
    r = await _post(client, "f:{[x] x}", [
        {"passed": True,  "actual": "15",    "expected": "15"},
        {"passed": True,  "actual": "0",     "expected": "0"},
        {"passed": False, "actual": "wrong", "expected": "4950"},
        {"passed": False, "actual": "wrong", "expected": "6000"},
    ])
    assert r.status_code == 200
    verdicts = r.json()
    revealed = [v for v in verdicts if not v["passed"] and not v.get("hidden") and "actual" in v]
    masked   = [v for v in verdicts if not v["passed"] and v.get("hidden")]
    assert len(revealed) == 1
    assert len(masked) == 1


@pytest.mark.asyncio
async def test_404_nonexistent(client):
    r = await client.post("/api/challenges/nonexistent/run", json={"code": "f:{[x] x}"})
    assert r.status_code == 404
