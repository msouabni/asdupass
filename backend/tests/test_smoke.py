"""Smoke test — V0 happy path end-to-end.

Locks the contract: seed → plan → log → dashboard cycle works on a clean DB.
Run with: `pytest tests/test_smoke.py`
"""

import pytest
from fastapi.testclient import TestClient

from app.db import Base, engine
from app.main import app

AUTH = ("parent", "change-me")


@pytest.fixture
def client():
    """Fresh DB per test, lifespan-aware TestClient."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_auth_role_resolution(client):
    r = client.get("/me", auth=AUTH)
    assert r.status_code == 200
    assert r.json()["role"] == "parent"

    r = client.get("/me", auth=("student", "change-me"))
    assert r.status_code == 200
    assert r.json()["role"] == "student"

    r = client.get("/me", auth=("nope", "nope"))
    assert r.status_code == 401


def test_seed_creates_demo_dataset(client):
    r = client.post("/api/admin/seed", auth=AUTH)
    assert r.status_code == 200
    added = r.json()["added"]
    assert added["subjects"] == 7
    assert added["courses"] == 32
    assert added["constraints"] == 6
    assert added["students"] == 1


def test_full_v0_loop(client):
    """seed → catalog → plan → today → log → dashboard."""
    client.post("/api/admin/seed", auth=AUTH)

    assert len(client.get("/api/subjects", auth=AUTH).json()) == 7
    assert len(client.get("/api/courses", auth=AUTH).json()) == 32
    assert len(client.get("/api/constraints", auth=AUTH).json()) == 6

    plan = client.post(
        "/api/plan/generate",
        auth=AUTH,
        json={"student_id": "etu-01", "horizon_days": 14},
    )
    assert plan.status_code == 200
    body = plan.json()
    assert body["solver_meta"]["engine"] == "greedy_v0"
    assert len(body["sessions"]) > 0

    today = client.get(
        "/api/sessions/today", auth=AUTH, params={"student_id": "etu-01"}
    ).json()
    if today:
        session_id = today[0]["id"]
        log = client.post(
            f"/api/sessions/{session_id}/log",
            auth=AUTH,
            json={"completion": 1.0, "productive": True, "perceived_difficulty": 3},
        )
        assert log.status_code == 200
        assert log.json()["completion"] == 1.0

    dash = client.get(
        "/api/observability/dashboard", auth=AUTH, params={"student_id": "etu-01"}
    )
    assert dash.status_code == 200
    assert "weak_signals" in dash.json()


def test_constraint_toggle(client):
    client.post("/api/admin/seed", auth=AUTH)
    r = client.patch("/api/constraints/sunday_legacy_only?active=false", auth=AUTH)
    assert r.status_code == 200
    assert r.json()["active"] is False

    r2 = client.patch("/api/constraints/sunday_legacy_only?active=true", auth=AUTH)
    assert r2.json()["active"] is True


def test_unknown_rule_type_does_not_crash_planner(client):
    """A constraint with unsupported rule_type must be ignored silently."""
    client.post("/api/admin/seed", auth=AUTH)
    payload = {
        "id": "test-future-rule",
        "family": "conditional",
        "category": "soft",
        "scope": {},
        "predicate": {
            "rule_type": "if_eb_below_threshold",
            "rule_params": {"threshold": 12},
        },
        "penalty_weight": 1.0,
        "rationale": "Test extension future, runtime ne sait pas la résoudre",
        "authored_by": "parent",
        "active": True,
    }
    r = client.post("/api/constraints", auth=AUTH, json=payload)
    assert r.status_code == 201

    plan = client.post(
        "/api/plan/generate",
        auth=AUTH,
        json={"student_id": "etu-01", "horizon_days": 7},
    )
    assert plan.status_code == 200
    assert "if_eb_below_threshold" in plan.json()["solver_meta"]["unknown_rule_types"]


def test_past_sessions_are_immutable_on_replan(client):
    """A logged session must not be wiped by a subsequent plan/generate."""
    client.post("/api/admin/seed", auth=AUTH)
    plan1 = client.post(
        "/api/plan/generate",
        auth=AUTH,
        json={"student_id": "etu-01", "horizon_days": 7},
    )
    assert plan1.status_code == 200
    today = client.get(
        "/api/sessions/today", auth=AUTH, params={"student_id": "etu-01"}
    ).json()
    if not today:
        pytest.skip("no session today to test immutability")
    sid = today[0]["id"]
    client.post(
        f"/api/sessions/{sid}/log",
        auth=AUTH,
        json={"completion": 1.0, "productive": True, "perceived_difficulty": 3},
    )

    client.post(
        "/api/plan/generate",
        auth=AUTH,
        json={"student_id": "etu-01", "horizon_days": 7},
    )
    sessions_after = client.get(
        "/api/sessions", auth=AUTH, params={"student_id": "etu-01"}
    ).json()
    surviving = [s for s in sessions_after if s["id"] == sid]
    assert len(surviving) == 1, "logged session must survive replan"
    assert surviving[0]["completion"] == 1.0
