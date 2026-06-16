"""Tests for transcript/baseline persistence (in-memory + DB stores)."""

from support_sim.models import BaselineRecord, SimulationRecord  # noqa: F401
from support_sim.service import SimulationService
from support_sim.storage import InMemorySimulationStore
from support_sim.storage_db import DatabaseSimulationStore

SAMPLE = {
    "scenario": "angry_refund",
    "persona": "Bob",
    "bot_config": "default",
    "overall_score": 88.0,
    "passed": True,
    "turns": 3,
    "transcript": {"turns": [{"index": 1, "user": "u", "bot": "b"}]},
    "transcript_markdown": "# Transcript",
    "evaluation": {"dimensions": {}, "failure_reasons": []},
    "created_at": 123.0,
}


class TestInMemoryStore:
    def test_save_and_get(self):
        store = InMemorySimulationStore()
        sim_id = store.save_simulation(dict(SAMPLE))
        got = store.get_simulation(sim_id)
        assert got["scenario"] == "angry_refund"

    def test_list_sorted_recent_first(self):
        store = InMemorySimulationStore()
        store.save_simulation({**SAMPLE, "created_at": 1.0})
        store.save_simulation({**SAMPLE, "created_at": 2.0})
        sims = store.list_simulations()
        assert sims[0]["created_at"] == 2.0

    def test_baseline_roundtrip(self):
        store = InMemorySimulationStore()
        store.save_baseline("v1", {"angry_refund": {"overall_score": 88.0}})
        b = store.get_baseline("v1")
        assert b["results"]["angry_refund"]["overall_score"] == 88.0


class TestDatabaseStore:
    def _store(self, mock_db):
        return DatabaseSimulationStore(mock_db.get_session)

    def test_save_and_get(self, mock_db):
        store = self._store(mock_db)
        sim_id = store.save_simulation(dict(SAMPLE))
        got = store.get_simulation(sim_id)
        assert got["scenario"] == "angry_refund"
        assert got["passed"] is True
        assert got["transcript"]["turns"][0]["user"] == "u"

    def test_list_simulations(self, mock_db):
        store = self._store(mock_db)
        store.save_simulation(dict(SAMPLE))
        store.save_simulation({**SAMPLE, "scenario": "unclear_shipping"})
        sims = store.list_simulations()
        assert len(sims) == 2

    def test_get_missing_returns_none(self, mock_db):
        store = self._store(mock_db)
        assert store.get_simulation("missing-id") is None

    def test_baseline_roundtrip_and_overwrite(self, mock_db):
        store = self._store(mock_db)
        store.save_baseline("v1", {"s": {"overall_score": 50.0}})
        store.save_baseline("v1", {"s": {"overall_score": 90.0}})  # overwrite
        b = store.get_baseline("v1")
        assert b["results"]["s"]["overall_score"] == 90.0
        assert len(store.list_baselines()) == 1

    def test_service_runs_against_db_store(self, mock_db):
        store = self._store(mock_db)
        svc = SimulationService(
            store=store, api_keys={"openai": None, "anthropic": None}
        )
        run = svc.run_by_name("angry_refund")
        persisted = svc.get_simulation(run["id"])
        assert persisted is not None
        assert persisted["scenario"] == "angry_refund"


class TestDbProbeFallback:
    def test_build_store_falls_back_in_memory(self, monkeypatch):
        import support_sim.db as db_module

        # Force the probe to report no DB; build_store must return in-memory.
        monkeypatch.setattr(db_module, "db_available", False)
        store = db_module.build_store()
        assert isinstance(store, InMemorySimulationStore)

    def test_check_db_handles_unreachable(self, monkeypatch):
        import support_sim.db as db_module

        monkeypatch.setattr(db_module, "db_manager", None)

        def boom():
            raise RuntimeError("no database")

        monkeypatch.setattr(db_module, "_get_manager", boom)
        assert db_module.check_db() is False
