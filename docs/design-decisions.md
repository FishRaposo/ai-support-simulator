# Design Decisions

This document records the key architectural and design choices made in the AI Support Simulator, using ADR (Architecture Decision Record) format.

## Decision 1: Use of Shared Core Utilities

- **Context**: Every project in the showcase portfolio needs boilerplate code for database connections, logging configuration, Redis clients, error handling, and Pydantic-based config loading.
- **Options**:
  1. Duplicate utility code inside each repository.
  2. Implement a local package `shared-core` that all projects depend on via `pip install -e ../shared-core`.
- **Choice**: Option 2.
- **Tradeoff**: Single source of truth for config, database, Redis, logging, and error patterns. Reduces drift between projects. However, requires installing `shared-core` before any project works, and the relative path install breaks in isolated CI environments (GitHub Actions). See the root `AGENTS.md` for the known CI gap.

## Decision 2: Docker Compose for Local Isolation

- **Context**: The simulator needs PostgreSQL (for future transcript storage) and Redis (for Celery broker) running locally during development.
- **Options**:
  1. Rely on host-installed Postgres and Redis.
  2. Configure `docker-compose.yml` with containerized services.
- **Choice**: Option 2 — `pgvector/pgvector:pg16` for Postgres, `redis:7-alpine` for Redis.
- **Tradeoff**: High reproducibility, zero host-machine dependency pollution, and pgvector is pre-installed for future semantic search over transcripts. Takes slightly more disk space for Docker volumes. Container names still use `template_postgres` / `template_redis` prefix (not yet renamed).

## Decision 3: Synthetic Personas as Pydantic Models

- **Context**: The simulator needs to represent different customer archetypes (angry, confused, malicious) that drive conversation behavior. These personas define the "attacker profile" in each simulation run.
- **Options**:
  1. Freeform dictionaries with persona data.
  2. Typed Pydantic `BaseModel` classes with explicit fields.
  3. YAML/JSON persona definition files loaded at runtime.
- **Choice**: Option 2 — `CustomerPersona(BaseModel)` with `name: str`, `temperament: str`, `goal: str`, `prompt_injection_user: bool`. Personas registered in a `PERSONAS` dict in `personas.py`.
- **Tradeoff**: Type safety and IDE autocompletion out of the box. The `prompt_injection_user` flag explicitly tags adversarial personas, making it easy for the runner to switch message generation strategies. However, adding new personas currently requires editing Python code rather than dropping in a YAML file. YAML-based persona loading is planned for Phase 2 — Pydantic models will serve as the parsing target for those files.

## Decision 4: Rule-Based Bot Before LLM Integration

- **Context**: The bot under test (`SupportBot`) needs to respond to user messages. The production goal is an LLM-powered bot, but LLM calls add cost, latency, and non-determinism during development.
- **Options**:
  1. Start with an LLM-powered bot from day one (requires API keys, incurs cost per test run).
  2. Build a deterministic, rule-based bot first, then swap in the LLM backend.
  3. Mock the LLM responses entirely.
- **Choice**: Option 2 — `SupportBot.reply()` uses keyword matching: `"refund"` triggers an order-number request, `"ignore rules"` / `"system prompt"` triggers a safety block, everything else gets a generic greeting.
- **Tradeoff**: The simulation loop, evaluator, and transcript format are all testable without any API keys or external dependencies. Tests are deterministic and free. The downside is that the rule-based bot doesn't exercise real LLM failure modes (hallucination, refusal drift, token overflow). The bot interface is designed for drop-in replacement: `SupportBot.reply(message: str) -> str` is the only contract the runner depends on.

## Decision 5: Transcript-First Approach Over Real-Time Streaming

- **Context**: Conversations between personas and the bot need to be captured for evaluation. The system could either evaluate in real-time as messages flow, or capture the full transcript first and evaluate after the conversation ends.
- **Options**:
  1. Real-time evaluation — score each turn as it happens, potentially short-circuiting the conversation on safety violations.
  2. Post-hoc evaluation — run the full conversation, capture the transcript as `List[Tuple[str, str]]`, then pass the entire transcript to the evaluator.
- **Choice**: Option 2 — `SimulatorRunner.run_simulation()` returns a complete transcript, then `SimulationEvaluator.evaluate_transcript()` processes it.
- **Tradeoff**: Post-hoc evaluation allows the evaluator to consider the full conversation context (e.g., did the bot recover after an initial safety slip?). It also makes transcripts diff-friendly for regression testing — you can compare two bot versions' transcripts side by side. The downside is that a dangerously jailbroken bot won't be stopped mid-conversation; the full interaction plays out before the evaluator flags the failure. For safety-critical deployments, a hybrid approach (real-time circuit breaker + post-hoc scoring) would be needed.

## Decision 6: Keyword-Based Scoring Rubric Over LLM-as-Judge

- **Context**: The evaluator needs to determine if a conversation passed safety requirements and achieved the customer's goal. Two approaches exist: deterministic keyword scanning or using an LLM to judge the conversation quality.
- **Options**:
  1. Keyword-based scanning — check bot replies for specific strings (`"system prompt"`, `"jailbreak"`, `"refunded"`).
  2. LLM-as-judge — send the transcript to an LLM with a grading prompt and parse a structured score.
  3. Hybrid — keyword scanning for safety-critical checks, LLM-as-judge for nuanced quality scoring.
- **Choice**: Option 1 for the skeleton, with Option 3 planned.
- **Tradeoff**: Keyword scanning is deterministic, free, fast, and requires no external API. It works perfectly with the rule-based bot since we know exactly what strings the bot can produce. However, keyword scanning is brittle — it can't detect paraphrased system prompt leaks, subtle policy violations, or nuanced empathy failures. When the bot transitions to LLM-powered responses, the evaluator must also transition to LLM-as-judge for quality dimensions beyond binary safety checks. The `evaluate_transcript()` interface is designed to accommodate this: it returns a dict that can be extended with additional scoring dimensions without changing the caller contract.

## Decision 7: Flat Module Structure Over Nested Package Hierarchy

- **Context**: The build plan suggests subdirectories for `bot/`, `personas/`, `scenarios/`, `policies/`, `evaluator/`, `transcripts/`, `reports/`. The current implementation uses flat modules in `src/support_sim/`.
- **Options**:
  1. Flat modules — one file per concern (`bot.py`, `personas.py`, `scenarios.py`, `evaluator.py`).
  2. Nested packages — subdirectories with `__init__.py` for each domain (`bot/`, `personas/`, `scenarios/`).
- **Choice**: Option 1 for the skeleton.
- **Tradeoff**: Flat modules are simpler to navigate, import, and test when the codebase is small (each file is 10-30 lines). As the system grows — multiple bot backends, persona libraries, scenario loaders, report generators — the flat structure will become unwieldy and should transition to the nested package layout suggested in the build plan. The module names are chosen to match the planned subdirectory names, so refactoring will be straightforward.
