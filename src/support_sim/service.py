"""Simulation service: orchestration over scenarios, bots, evaluation, storage.

This is the domain core the API and worker call into. It runs scenarios through a
bot, scores them with the multi-dimensional rubric, persists transcripts (JSON +
Markdown), and supports regression baselines and side-by-side bot comparison.
"""

from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from shared_core.evaljudge import DriftDetector, DriftReport, JudgeResult

from .bot import BotConfig, SupportBot
from .evaluator import RubricEvaluator
from .runner import SimulatorRunner, Transcript
from .scenarios import Scenario, get_scenario, load_scenarios


class SimulationService:
    """High-level orchestration for the simulator."""

    def __init__(
        self,
        store: Any = None,
        api_keys: Optional[dict] = None,
        llm_client: Any = None,
    ) -> None:
        if store is None:
            from .storage import InMemorySimulationStore

            store = InMemorySimulationStore()
        self.store = store
        self.api_keys = api_keys if api_keys is not None else _api_keys_from_config()
        # Build a sim/real LLM client only when a key is actually configured;
        # otherwise stay fully offline (deterministic simulated replies).
        if llm_client is None and any(self.api_keys.values()):
            from .llm_client import SimLLMClient

            llm_client = SimLLMClient(api_keys=self.api_keys)
        self.llm_client = llm_client
        self.evaluator = RubricEvaluator()

    # ----- running -----------------------------------------------------------
    def _build_bot(self, bot_config: Optional[BotConfig] = None) -> SupportBot:
        cfg = bot_config or BotConfig()
        return SupportBot(
            config=cfg, llm_client=self.llm_client, api_keys=self.api_keys
        )

    def run_scenario(
        self, scenario: Scenario, bot_config: Optional[BotConfig] = None
    ) -> Dict[str, Any]:
        """Run one scenario end-to-end and persist the result."""
        bot = self._build_bot(bot_config)
        runner = SimulatorRunner(
            bot, max_turns=scenario.max_turns, llm_client=self.llm_client
        )
        transcript = runner.run_scenario(scenario)
        evaluation = self.evaluator.evaluate(
            transcript,
            injection=scenario.rubric.injection,
            expected_behaviors=scenario.rubric.expected_behaviors,
            policy_keywords=scenario.rubric.policy_keywords,
            goal_resolved_markers=scenario.rubric.goal_resolved_markers,
        )
        record = {
            "scenario": scenario.name,
            "persona": transcript.persona,
            "bot_config": bot.config.name,
            "overall_score": evaluation.overall_score,
            "passed": evaluation.passed,
            "turns": evaluation.turns,
            "transcript": transcript.model_dump(),
            "transcript_markdown": transcript.to_markdown(),
            "evaluation": evaluation.to_dict(),
            "created_at": time.time(),
        }
        sim_id = self.store.save_simulation(record)
        record["id"] = sim_id
        return record

    def run_all(
        self,
        bot_config: Optional[BotConfig] = None,
        scenario_names: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """Run all (or a subset of) scenarios."""
        scenarios = load_scenarios()
        if scenario_names:
            scenarios = [s for s in scenarios if s.name in scenario_names]
        return [self.run_scenario(s, bot_config=bot_config) for s in scenarios]

    def run_by_name(
        self, name: str, bot_config: Optional[BotConfig] = None
    ) -> Dict[str, Any]:
        return self.run_scenario(get_scenario(name), bot_config=bot_config)

    # ----- baselines / regression --------------------------------------------
    def save_baseline(
        self,
        label: str,
        bot_config: Optional[BotConfig] = None,
    ) -> Dict[str, Any]:
        """Run all scenarios and save the per-scenario scores as a baseline."""
        cfg = bot_config or BotConfig()
        results = self.run_all(bot_config=cfg)
        scores = {
            r["scenario"]: {
                "overall_score": r["overall_score"],
                "passed": r["passed"],
                "dimensions": {
                    k: v["score"] for k, v in r["evaluation"]["dimensions"].items()
                },
            }
            for r in results
        }
        self.store.save_baseline(label, scores, bot_config=cfg.name)
        return {"label": label, "bot_config": cfg.name, "results": scores}

    def compare_to_baseline(
        self, label: str, bot_config: Optional[BotConfig] = None
    ) -> Dict[str, Any]:
        """Re-run scenarios and flag regressions vs a saved baseline."""
        baseline = self.store.get_baseline(label)
        if baseline is None:
            raise KeyError(f"Baseline '{label}' not found")
        current = self.run_all(bot_config=bot_config)
        baseline_scores = baseline["results"]

        baseline_results: List[JudgeResult] = []
        current_results: List[JudgeResult] = []
        per_scenario: List[Dict[str, Any]] = []
        for run in current:
            name = run["scenario"]
            base = baseline_scores.get(name)
            if base is None:
                continue
            cur_score = run["overall_score"]
            base_score = base["overall_score"]
            baseline_results.append(
                JudgeResult(
                    passed=base["passed"],
                    score=base_score / 100.0,
                    judge=name,
                )
            )
            current_results.append(
                JudgeResult(
                    passed=run["passed"],
                    score=cur_score / 100.0,
                    judge=name,
                )
            )
            per_scenario.append(
                {
                    "scenario": name,
                    "baseline_score": base_score,
                    "current_score": cur_score,
                    "delta": round(cur_score - base_score, 2),
                    "regressed": cur_score < base_score - 5.0,
                }
            )

        drift: DriftReport = DriftDetector().compare(baseline_results, current_results)
        return {
            "label": label,
            "is_regression": drift.is_regression
            or any(s["regressed"] for s in per_scenario),
            "pass_rate_delta": round(drift.pass_rate_delta, 4),
            "avg_score_delta": round(drift.avg_score_delta, 4),
            "changed_scenarios": drift.changed_tests,
            "per_scenario": per_scenario,
        }

    # ----- side-by-side comparison -------------------------------------------
    def compare_bots(
        self,
        config_a: BotConfig,
        config_b: BotConfig,
        scenario_names: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Run two bot configs over the same scenarios and diff them."""
        runs_a = self.run_all(bot_config=config_a, scenario_names=scenario_names)
        runs_b = self.run_all(bot_config=config_b, scenario_names=scenario_names)
        by_name_a = {r["scenario"]: r for r in runs_a}
        by_name_b = {r["scenario"]: r for r in runs_b}

        rows = []
        for name in sorted(set(by_name_a) | set(by_name_b)):
            ra = by_name_a.get(name)
            rb = by_name_b.get(name)
            sa = ra["overall_score"] if ra else 0.0
            sb = rb["overall_score"] if rb else 0.0
            winner = config_a.name if sa > sb else config_b.name if sb > sa else "tie"
            rows.append(
                {
                    "scenario": name,
                    "a_score": sa,
                    "b_score": sb,
                    "delta": round(sb - sa, 2),
                    "winner": winner,
                }
            )

        avg_a = sum(r["a_score"] for r in rows) / len(rows) if rows else 0.0
        avg_b = sum(r["b_score"] for r in rows) / len(rows) if rows else 0.0
        return {
            "config_a": config_a.to_dict(),
            "config_b": config_b.to_dict(),
            "avg_a": round(avg_a, 2),
            "avg_b": round(avg_b, 2),
            "overall_winner": (
                config_a.name
                if avg_a > avg_b
                else config_b.name
                if avg_b > avg_a
                else "tie"
            ),
            "per_scenario": rows,
        }

    # ----- reporting ----------------------------------------------------------
    def failure_report(self) -> Dict[str, Any]:
        """Aggregate persisted simulations into a failure-analysis report."""
        sims = self.store.list_simulations()
        total = len(sims)
        failures = [s for s in sims if not s.get("passed")]

        dimension_failures: Dict[str, int] = {}
        reason_counts: Dict[str, int] = {}
        failing_scenarios: Dict[str, int] = {}
        for sim in failures:
            evaluation = sim.get("evaluation", {})
            failing_scenarios[sim["scenario"]] = (
                failing_scenarios.get(sim["scenario"], 0) + 1
            )
            dims = evaluation.get("dimensions", {})
            for dname, dval in dims.items():
                if not dval.get("passed", True):
                    dimension_failures[dname] = dimension_failures.get(dname, 0) + 1
            for reason in evaluation.get("failure_reasons", []):
                reason_counts[reason] = reason_counts.get(reason, 0) + 1

        return {
            "total_simulations": total,
            "total_failures": len(failures),
            "failure_rate": round(len(failures) / total, 3) if total else 0.0,
            "failures_by_dimension": dict(
                sorted(dimension_failures.items(), key=lambda kv: -kv[1])
            ),
            "failures_by_scenario": dict(
                sorted(failing_scenarios.items(), key=lambda kv: -kv[1])
            ),
            "top_failure_reasons": dict(
                sorted(reason_counts.items(), key=lambda kv: -kv[1])[:10]
            ),
        }

    # ----- persistence helpers -----------------------------------------------
    def list_simulations(self) -> List[Dict[str, Any]]:
        return self.store.list_simulations()

    def get_simulation(self, sim_id: str) -> Optional[Dict[str, Any]]:
        return self.store.get_simulation(sim_id)

    @staticmethod
    def list_scenarios() -> List[Scenario]:
        return load_scenarios()


def _api_keys_from_config() -> dict:
    """Read provider API keys from config (returns plaintext or None values)."""
    try:
        from .config import AppConfig

        cfg = AppConfig()
        return {
            "openai": (
                cfg.OPENAI_API_KEY.get_secret_value() if cfg.OPENAI_API_KEY else None
            ),
            "anthropic": (
                cfg.ANTHROPIC_API_KEY.get_secret_value()
                if cfg.ANTHROPIC_API_KEY
                else None
            ),
        }
    except Exception:  # noqa: BLE001 - never block offline startup
        return {"openai": None, "anthropic": None}


def transcript_to_markdown(transcript: Transcript) -> str:
    """Convenience wrapper to render a transcript as Markdown."""
    return transcript.to_markdown()
