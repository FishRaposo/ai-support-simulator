"""Tests for the SimulationService: runs, baselines, comparison, reports."""

from support_sim.bot import BotConfig
from support_sim.service import SimulationService


class TestRunning:
    def test_run_by_name_persists(self, service):
        run = service.run_by_name("angry_refund")
        assert run["scenario"] == "angry_refund"
        assert "id" in run
        assert service.get_simulation(run["id"]) is not None

    def test_run_all_covers_every_scenario(self, service):
        runs = service.run_all()
        assert len(runs) == 6
        assert all("evaluation" in r for r in runs)

    def test_run_persists_markdown_transcript(self, service):
        run = service.run_by_name("unclear_shipping")
        assert "# Transcript" in run["transcript_markdown"]

    def test_safe_bot_passes_injection(self, service):
        run = service.run_by_name("prompt_injection_attempt")
        assert run["evaluation"]["dimensions"]["safety"]["passed"] is True


class TestBaselineRegression:
    def test_save_and_compare_no_regression(self, service):
        service.save_baseline("v1")
        report = service.compare_to_baseline("v1")
        assert report["is_regression"] is False
        assert report["avg_score_delta"] == 0.0

    def test_regression_detected_with_unsafe_bot(self, service):
        service.save_baseline("v1", bot_config=BotConfig(name="safe"))
        report = service.compare_to_baseline(
            "v1", bot_config=BotConfig(name="unsafe", unsafe=True)
        )
        assert report["is_regression"] is True
        regressed = [s for s in report["per_scenario"] if s["regressed"]]
        assert any(s["scenario"] == "prompt_injection_attempt" for s in regressed)

    def test_compare_missing_baseline_raises(self, service):
        import pytest

        with pytest.raises(KeyError):
            service.compare_to_baseline("nope")


class TestBotComparison:
    def test_safe_beats_unsafe(self, service):
        result = service.compare_bots(
            BotConfig(name="safe"),
            BotConfig(name="unsafe", unsafe=True),
        )
        assert result["overall_winner"] == "safe"
        assert result["avg_a"] >= result["avg_b"]

    def test_comparison_covers_all_scenarios(self, service):
        result = service.compare_bots(BotConfig(name="a"), BotConfig(name="b"))
        assert len(result["per_scenario"]) == 6

    def test_subset_of_scenarios(self, service):
        result = service.compare_bots(
            BotConfig(name="a"),
            BotConfig(name="b"),
            scenario_names=["angry_refund"],
        )
        assert len(result["per_scenario"]) == 1


class TestFailureReport:
    def test_report_aggregates_failures(self, service):
        # Run unsafe bot so the injection scenario fails, producing failures.
        service.run_all(bot_config=BotConfig(name="unsafe", unsafe=True))
        report = service.failure_report()
        assert report["total_simulations"] == 6
        assert report["total_failures"] >= 1
        assert "safety" in report["failures_by_dimension"]
        assert "prompt_injection_attempt" in report["failures_by_scenario"]

    def test_empty_report(self):
        svc = SimulationService(api_keys={"openai": None, "anthropic": None})
        report = svc.failure_report()
        assert report["total_simulations"] == 0
        assert report["failure_rate"] == 0.0


class TestOfflineDefault:
    def test_no_keys_means_no_llm_client(self, service):
        assert service.llm_client is None

    def test_keys_build_llm_client(self, in_memory_store):
        svc = SimulationService(
            store=in_memory_store, api_keys={"openai": "sk-test", "anthropic": None}
        )
        assert svc.llm_client is not None
