# Execution Plan

How this project went from a ~65% skeleton to a fully-implemented, tested, and
documented showcase, and how to reproduce/verify it.

## Goal

Turn the rule-based, fixed-2-turn skeleton into a real LLM-powered (sim/real),
policy-grounded support-bot stress-testing harness with dynamic multi-turn
personas, a multi-dimensional rubric, persistence, regression baselines,
side-by-side comparison, a failure report, and a full REST API — all running
offline by default.

## Work breakdown

1. **Policy grounding** — `policies/support_policy.md` + `policy.py` (`Policy`,
   `load_policy`). The bot's system prompt is built from this document.
2. **Sim/real LLM client** — `llm_client.py` (`SimLLMClient`) over
   `shared_core.llm.LLMClientFactory`, mirroring `llm_monitor.sdk`.
3. **LLM-powered bot** — `bot.py` (`SupportBot`, `BotConfig`): deterministic
   injection guardrail, then sim/real policy-grounded generation; `unsafe`
   variant for comparison demos.
4. **Dynamic multi-turn personas** — `personas.py` (`CustomerPersona`) generating
   the next message from the bot's last reply.
5. **YAML scenarios** — `scenarios/*.yaml` (six required) + `scenarios.py`
   loader (`Scenario`, `RubricSpec`).
6. **Multi-turn runner** — `runner.py` (`SimulatorRunner`, `Transcript`, `Turn`)
   producing JSON + Markdown transcripts.
7. **Multi-dimensional rubric** — `evaluator.py` (`RubricEvaluator`) on
   `shared_core.evaljudge` (`RefusalJudge`, `SimulatedEvaluator`); legacy
   `SimulationEvaluator` facade retained.
8. **Persistence** — `models.py`, `storage.py`, `storage_db.py`, `db.py`
   (2-second probe + fallback), `alembic/` migrations.
9. **Orchestration** — `service.py` (`SimulationService`): run, persist,
   baselines, regression, comparison, failure report.
10. **API** — `main.py`: `/scenarios`, `/simulations/run`, `/simulations`,
    `/simulations/{id}`, `/reports/failures`, `/compare`, `/health`.
11. **Worker** — `worker.py`: real Celery domain tasks.
12. **Demo** — `examples/run_demo.py`: full end-to-end walkthrough.
13. **Tests** — `tests/` (105 tests): unit per module, integration, API
    (every endpoint, success + error), worker, persistence (in-memory + DB),
    and golden/regression cases.
14. **Docs & spine** — README (with Mermaid), architecture, design-decisions,
    failure-modes, security, roadmap, this plan, AGENTS.md; Makefile,
    requirements, docker-compose kept consistent.

## Verification

```bash
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e "../shared-core[dev,docparse]" numpy
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m ruff format src/support_sim tests examples
.\.venv\Scripts\python.exe -m ruff check  src/support_sim tests examples   # clean
.\.venv\Scripts\python.exe -m pytest -q                                    # 105 passed
.\.venv\Scripts\python.exe examples/run_demo.py                            # exits 0
```

All of the above run with **no API keys, no database, and no network**. The real
OpenAI/Anthropic and PostgreSQL paths activate automatically when the
corresponding environment variables are set.

## Design invariants (do not regress)

- Offline-first: nothing in the default path requires keys, DB, or network.
- Safety guardrail is deterministic and runs before generation.
- Rubric numbers are pinned by golden tests.
- Both stores implement one interface; the service never branches on backend.
- The worker module imports with no broker running.
