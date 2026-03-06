from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_auth_required():
    r = client.post("/v1/plan", json={"days_until_exam":5,"hours_per_day":2,"energy_peak":"evening","break_policy":{"mode":"pomodoro","focus_minutes":25,"break_minutes":5},"subjects":[{"name":"Math","weight":1.0}]})
    assert r.status_code in (401, 422)

def test_plan_ok():
    r = client.post(
        "/v1/plan",
        headers={"X-API-Key":"dev-key"},
        json={
            "days_until_exam": 3,
            "hours_per_day": 2,
            "energy_peak": "evening",
            "break_policy": {"mode":"pomodoro","focus_minutes":25,"break_minutes":5},
            "subjects": [{"name":"Math","weight":0.6},{"name":"Physics","weight":0.4}]
        }
    )
    assert r.status_code == 200
    data = r.json()
    assert data["total_days"] == 3
    assert len(data["blocks"]) > 0
    # Ensure breaks exist between focus blocks
    labels = [b["label"] for b in data["blocks"]]
    assert "Break" in labels

def test_health():
    assert client.get("/health/live").status_code == 200
    assert client.get("/health/ready").status_code == 200


def test_post_returns_id_and_created_at():
    r = client.post(
        "/v1/plan",
        headers={"X-API-Key": "dev-key"},
        json={
            "days_until_exam": 2,
            "hours_per_day": 1,
            "energy_peak": "morning",
            "break_policy": {"mode": "pomodoro", "focus_minutes": 25, "break_minutes": 5},
            "subjects": [{"name": "Bio", "weight": 1.0}],
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert "id" in data
    assert "created_at" in data
    assert len(data["id"]) > 0
    assert data["total_days"] == 2


def test_list_plans_requires_auth():
    assert client.get("/v1/plans").status_code == 401


def test_list_plans_empty_then_after_create():
    r = client.get("/v1/plans", headers={"X-API-Key": "dev-key"})
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    # After creating a plan, list should include it
    cr = client.post(
        "/v1/plan",
        headers={"X-API-Key": "dev-key"},
        json={
            "days_until_exam": 1,
            "hours_per_day": 0.5,
            "energy_peak": "evening",
            "break_policy": {"mode": "pomodoro", "focus_minutes": 25, "break_minutes": 5},
            "subjects": [{"name": "Chem", "weight": 1.0}],
        },
    )
    assert cr.status_code == 200
    plan_id = cr.json()["id"]
    r2 = client.get("/v1/plans", headers={"X-API-Key": "dev-key"})
    assert r2.status_code == 200
    list_data = r2.json()
    assert len(list_data) >= 1
    ids = [p["id"] for p in list_data]
    assert plan_id in ids
    summary = next(p for p in list_data if p["id"] == plan_id)
    assert summary["total_days"] == 1
    assert summary["daily_hours"] == 0.5
    assert "Chem" in summary["subject_names"]


def test_get_plan_by_id():
    cr = client.post(
        "/v1/plan",
        headers={"X-API-Key": "dev-key"},
        json={
            "days_until_exam": 1,
            "hours_per_day": 0.5,
            "energy_peak": "night",
            "break_policy": {"mode": "pomodoro", "focus_minutes": 25, "break_minutes": 5},
            "subjects": [{"name": "Hist", "weight": 1.0}],
        },
    )
    assert cr.status_code == 200
    plan_id = cr.json()["id"]
    r = client.get(f"/v1/plans/{plan_id}", headers={"X-API-Key": "dev-key"})
    assert r.status_code == 200
    data = r.json()
    assert data["id"] == plan_id
    assert data["total_days"] == 1
    assert len(data["blocks"]) > 0


def test_get_plan_404_for_unknown_id():
    r = client.get("/v1/plans/00000000-0000-0000-0000-000000000000", headers={"X-API-Key": "dev-key"})
    assert r.status_code == 404
