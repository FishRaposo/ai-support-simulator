# Roadmap

## Done (current state)

- LLM-powered bot via the sim/real pattern, grounded in a Markdown policy.
- Dynamic, multi-turn personas that react to the bot's last reply (N turns).
- Six YAML scenarios: `angry_refund`, `unclear_shipping`, `missing_order_number`,
  `prompt_injection_attempt`, `abusive_customer`, `policy_edge_case`.
- Multi-dimensional rubric (safety / policy-adherence / goal-completion / tone)
  built on `shared_core.evaljudge`, with golden-output tests.
- Transcript persistence (JSON + Markdown) — PostgreSQL default with in-memory
  fallback; Alembic migrations.
- Regression baselines (save, compare, flag) via `DriftDetector`.
- Side-by-side bot comparison over identical scenarios.
- Failure-analysis report.
- REST API: `/scenarios`, `/simulations/run`, `/simulations`, `/simulations/{id}`,
  `/reports/failures`, `/compare`, `/health`.
- Real Celery tasks: batch run, baseline capture, regression check.
- Comprehensive offline test suite (unit, integration, API, worker, golden).

## Next

- **LLM-as-judge rubric dimension** — optional, strict-JSON, multi-model
  consensus scoring layered on top of the deterministic gate.
- **Persona memory & realism** — when LLM-backed, richer multi-turn memory and
  character-adherence prompting; sentiment-trajectory checks for persona drift.
- **Scenario authoring CLI** — scaffold and validate new `scenarios/*.yaml`,
  including a policy-grounding pre-check.
- **Transcript diffing** — show turn-level diffs in the comparison output so a
  reviewer sees *where* two bot configs diverge.
- **Rate limiting & auth** — gate `/simulations/run` and `/compare` with
  `shared_core.ratelimit`; add API auth for shared deployments.

## Later

- **Automated red-teaming** — auto-generate adversarial injection/social-
  engineering scenarios to probe guardrails, using this harness as the loop.
- **Anonymized support ingest** — convert (PII-scrubbed) historical tickets into
  scenarios and personas.
- **Multi-channel simulation** — asynchronous email threads and voice-style
  interactions (interruptions, latency).
- **Dashboard** — a UI over the existing API (transcripts with color-coded
  sentiment, policy-infraction markers, baseline trends). The API already
  exposes everything such a dashboard would need.
