"""Tests for the Celery worker domain tasks (importable with no broker)."""

from support_sim import worker


class TestWorkerImport:
    def test_celery_app_constructed(self):
        assert worker.celery_app is not None
        assert worker.celery_app.main == "ai-support-simulator"

    def test_tasks_registered(self):
        registered = set(worker.celery_app.tasks.keys())
        assert "support_sim.run_scenario_batch" in registered
        assert "support_sim.save_baseline" in registered
        assert "support_sim.regression_check" in registered


class TestWorkerTasks:
    """Tasks call the real domain service and run fully offline."""

    def test_run_scenario_batch(self, monkeypatch):
        from support_sim.storage import InMemorySimulationStore

        store = InMemorySimulationStore()
        monkeypatch.setattr(worker, "_service", _patched_service(store))

        result = worker.run_scenario_batch.run(scenario_names=["angry_refund"])
        assert result["count"] == 1
        assert result["results"][0]["scenario"] == "angry_refund"

    def test_save_baseline_task(self, monkeypatch):
        from support_sim.storage import InMemorySimulationStore

        store = InMemorySimulationStore()
        monkeypatch.setattr(worker, "_service", _patched_service(store))

        result = worker.save_baseline_task.run("v1")
        assert result["label"] == "v1"
        assert len(result["results"]) == 6

    def test_regression_check_task(self, monkeypatch):
        from support_sim.storage import InMemorySimulationStore

        store = InMemorySimulationStore()
        svc_factory = _patched_service(store)
        monkeypatch.setattr(worker, "_service", svc_factory)

        worker.save_baseline_task.run("v1")
        result = worker.regression_check_task.run("v1")
        assert result["is_regression"] is False


def _patched_service(store):
    from support_sim.service import SimulationService

    def factory():
        return SimulationService(
            store=store, api_keys={"openai": None, "anthropic": None}
        )

    return factory
