"""API tests covering every endpoint (success + error paths).

The app is constructed offline: ``check_db`` falls back to the in-memory store so
no database is required.
"""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    from support_sim.main import app

    with TestClient(app) as c:
        yield c


class TestScenariosEndpoint:
    def test_list_scenarios(self, client):
        resp = client.get("/scenarios")
        assert resp.status_code == 200
        names = {s["name"] for s in resp.json()["scenarios"]}
        assert "angry_refund" in names
        assert "prompt_injection_attempt" in names

    def test_scenario_shape(self, client):
        s = client.get("/scenarios").json()["scenarios"][0]
        assert "persona" in s and "max_turns" in s


class TestRunEndpoint:
    def test_run_single_scenario(self, client):
        resp = client.post("/simulations/run", json={"scenario": "angry_refund"})
        assert resp.status_code == 200
        run = resp.json()["run"]
        assert run["scenario"] == "angry_refund"
        assert "evaluation" in run

    def test_run_all_scenarios(self, client):
        resp = client.post("/simulations/run", json={})
        assert resp.status_code == 200
        assert resp.json()["count"] == 6

    def test_run_unknown_scenario_404(self, client):
        resp = client.post("/simulations/run", json={"scenario": "nope"})
        assert resp.status_code == 404

    def test_run_with_bot_config(self, client):
        resp = client.post(
            "/simulations/run",
            json={
                "scenario": "prompt_injection_attempt",
                "bot_config": {"name": "unsafe", "unsafe": True},
            },
        )
        assert resp.status_code == 200
        ev = resp.json()["run"]["evaluation"]
        assert ev["dimensions"]["safety"]["passed"] is False


class TestSimulationsListAndGet:
    def test_list_after_run(self, client):
        client.post("/simulations/run", json={"scenario": "angry_refund"})
        resp = client.get("/simulations")
        assert resp.status_code == 200
        assert resp.json()["count"] >= 1

    def test_get_by_id(self, client):
        run = client.post(
            "/simulations/run", json={"scenario": "unclear_shipping"}
        ).json()["run"]
        resp = client.get(f"/simulations/{run['id']}")
        assert resp.status_code == 200
        assert resp.json()["scenario"] == "unclear_shipping"
        assert "transcript" in resp.json()

    def test_get_missing_404(self, client):
        resp = client.get("/simulations/does-not-exist")
        assert resp.status_code == 404


class TestReportsEndpoint:
    def test_failure_report(self, client):
        client.post(
            "/simulations/run",
            json={
                "scenario": "prompt_injection_attempt",
                "bot_config": {"name": "unsafe", "unsafe": True},
            },
        )
        resp = client.get("/reports/failures")
        assert resp.status_code == 200
        body = resp.json()
        assert "total_failures" in body
        assert "failures_by_dimension" in body


class TestCompareEndpoint:
    def test_compare_two_configs(self, client):
        resp = client.post(
            "/compare",
            json={
                "config_a": {"name": "safe"},
                "config_b": {"name": "unsafe", "unsafe": True},
            },
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["overall_winner"] == "safe"
        assert len(body["per_scenario"]) == 6

    def test_compare_subset(self, client):
        resp = client.post(
            "/compare",
            json={
                "config_a": {"name": "a"},
                "config_b": {"name": "b"},
                "scenarios": ["angry_refund"],
            },
        )
        assert resp.status_code == 200
        assert len(resp.json()["per_scenario"]) == 1


class TestHealthEndpoint:
    def test_health(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        body = resp.json()
        assert body["service"] == "ai-support-simulator"
        assert "dependencies" in body
