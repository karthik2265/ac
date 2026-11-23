from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
CHALLENGE_ID = "sum-list"  # 2 visible + 2 hidden test cases


def _post(code: str, mock_verdicts: list[dict]):
    with patch("routers.run.run_submission", return_value=mock_verdicts):
        return client.post(f"/api/challenges/{CHALLENGE_ID}/run", json={"code": code})


def test_correct_code():
    r = _post("f:{[x] sum x}", [
        {"passed": True,  "actual": "15",   "expected": "15"},
        {"passed": True,  "actual": "0",    "expected": "0"},
        {"passed": True,  "actual": "4950", "expected": "4950"},
        {"passed": True,  "actual": "6000", "expected": "6000"},
    ])
    assert r.status_code == 200
    assert all(v["passed"] for v in r.json())


def test_wrong_answer():
    r = _post("f:{[x] x}", [
        {"passed": False, "actual": "1 2 3 4 5", "expected": "15"},
        {"passed": False, "actual": "0 0 0",     "expected": "0"},
        {"passed": False, "actual": "0 1 2 3",   "expected": "4950"},
        {"passed": False, "actual": "1000 2000 3000", "expected": "6000"},
    ])
    assert r.status_code == 200
    verdicts = r.json()
    assert not any(v["passed"] for v in verdicts)
    assert "actual" in verdicts[0] and "expected" in verdicts[0]


def test_runtime_error():
    r = _post("f:{[x] x+`sym}", [
        {"passed": False, "error": "runtime error: 'type'"},
        {"passed": False, "error": "runtime error: 'type'"},
        {"passed": False, "error": "runtime error: 'type'"},
        {"passed": False, "error": "runtime error: 'type'"},
    ])
    assert r.status_code == 200
    visible = [v for v in r.json() if not v.get("hidden")]
    assert all("error" in v for v in visible)


def test_hidden_pass_masked():
    r = _post("f:{[x] sum x}", [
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


def test_hidden_fail_revealed():
    r = _post("f:{[x] x}", [
        {"passed": True,  "actual": "15",   "expected": "15"},
        {"passed": True,  "actual": "0",    "expected": "0"},
        {"passed": False, "actual": "wrong", "expected": "4950"},
        {"passed": False, "actual": "wrong", "expected": "6000"},
    ])
    assert r.status_code == 200
    verdicts = r.json()
    # First hidden failure is revealed (no hidden flag, has actual/expected)
    # Second hidden failure is masked (hidden flag, no actual/expected)
    revealed = [v for v in verdicts if not v["passed"] and not v.get("hidden") and "actual" in v]
    masked   = [v for v in verdicts if not v["passed"] and v.get("hidden")]
    assert len(revealed) == 1
    assert len(masked) == 1


def test_404_nonexistent():
    r = client.post("/api/challenges/nonexistent/run", json={"code": "f:{[x] x}"})
    assert r.status_code == 404
