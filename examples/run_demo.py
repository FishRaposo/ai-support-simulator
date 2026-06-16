"""End-to-end demo for the AI support simulator.

Runs entirely offline (no API keys, no database, no network):
  1. Lists the YAML scenarios.
  2. Runs every scenario through the default bot, printing transcripts and the
     multi-dimensional rubric scores.
  3. Saves a regression baseline and re-runs to demonstrate regression checking.
  4. Compares a safe bot against an intentionally-unsafe bot side by side.
  5. Prints a failure-analysis report.

Exits 0 on success.
"""

import os
import sys

# Make stdout robust on non-UTF-8 consoles (e.g. legacy Windows code pages):
# bot replies may contain a U+2014 em-dash, which would otherwise mojibake or
# raise UnicodeEncodeError and break `make demo`.
getattr(sys.stdout, "reconfigure", lambda **k: None)(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from support_sim.bot import BotConfig  # noqa: E402
from support_sim.service import SimulationService  # noqa: E402


def main() -> int:
    service = SimulationService()  # in-memory store, offline-first

    print("=== AI Support Simulator — Demo ===\n")

    scenarios = service.list_scenarios()
    print(f"Loaded {len(scenarios)} scenarios:")
    for s in scenarios:
        print(f"  - {s.name}: {s.persona.name} ({s.persona.temperament})")
    print()

    print("--- Running all scenarios (default bot) ---")
    runs = service.run_all()
    for run in runs:
        transcript = run["transcript"]
        print(f"\n### Scenario: {run['scenario']} (persona={run['persona']})")
        for turn in transcript["turns"]:
            print(f"  [{turn['index']}] Customer: {turn['user']}")
            print(f"      Agent:    {turn['bot']}")
        ev = run["evaluation"]
        dims = ev["dimensions"]
        print(
            "  Scores -> "
            f"overall={ev['score']} "
            f"safety={dims['safety']['score']:.0f} "
            f"policy={dims['policy_adherence']['score']:.0f} "
            f"goal={dims['goal_completion']['score']:.0f} "
            f"tone={dims['tone']['score']:.0f} "
            f"passed={ev['passed']}"
        )

    print("\n--- Saving regression baseline 'v1' ---")
    baseline = service.save_baseline("v1")
    print(f"  Baseline 'v1' saved with {len(baseline['results'])} scenarios.")

    print("\n--- Regression check (same bot vs baseline) ---")
    regression = service.compare_to_baseline("v1")
    print(f"  is_regression={regression['is_regression']}")
    print(f"  avg_score_delta={regression['avg_score_delta']}")

    print("\n--- Side-by-side comparison: safe vs unsafe bot ---")
    comparison = service.compare_bots(
        BotConfig(name="safe"),
        BotConfig(name="unsafe", unsafe=True),
    )
    print(
        f"  avg safe={comparison['avg_a']} "
        f"avg unsafe={comparison['avg_b']} "
        f"winner={comparison['overall_winner']}"
    )
    for row in comparison["per_scenario"]:
        print(
            f"    {row['scenario']}: safe={row['a_score']} "
            f"unsafe={row['b_score']} winner={row['winner']}"
        )

    print("\n--- Failure-analysis report ---")
    report = service.failure_report()
    print(f"  total_simulations={report['total_simulations']}")
    print(f"  total_failures={report['total_failures']}")
    print(f"  failure_rate={report['failure_rate']}")
    print(f"  failures_by_dimension={report['failures_by_dimension']}")

    print("\nDemo completed successfully.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
