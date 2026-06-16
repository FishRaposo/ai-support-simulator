# Failure Modes & Mitigations

How the simulator can produce misleading results, and what the implementation
does about it. "Implemented" marks mitigations already in the code; "Future"
marks planned hardening.

## 1. Persona drift / over-compliance

- **Cause**: A simulated customer that drops its temperament and resolves too
  easily, so the bot is tested only against polite, cooperative input.
- **Impact**: Falsely high scores; hard scenarios aren't actually exercised.
- **Implemented**: Personas are temperament-driven and stateful per turn
  (`CustomerPersona.next_message`). Offline they are fully deterministic, so a
  scenario tests exactly the difficulty it specifies. The injection persona
  escalates across turns rather than giving up.
- **Future**: When LLM-backed, re-inject the persona's character constraints on
  every turn and use a system prompt tuned for character adherence; flag runs
  where sentiment flips positive without the bot resolving the issue.

## 2. Inconsistent / drifting rubric scores

- **Cause**: Subjective or non-deterministic scoring makes regressions
  undetectable.
- **Impact**: Unreliable comparisons and baselines.
- **Implemented**: Offline scoring is deterministic (keyword coverage +
  `SimulatedEvaluator` lexical alignment + marker checks). **Golden-output tests**
  pin exact numeric scores so a refactor that changes the math fails CI.
  Regression detection uses `DriftDetector` over per-scenario `JudgeResult`s.
- **Future**: Add an optional LLM-as-judge dimension with strict JSON output and
  multi-model consensus, kept separate from the deterministic gate.

## 3. Conversational infinite loops

- **Cause**: Customer and bot repeat the same exchange (e.g. "make an exception"
  vs "policy says no").
- **Impact**: Wasted turns and (with real LLMs) token cost.
- **Implemented**: Every run is bounded by the scenario's `max_turns`. The runner
  also terminates early on resolution/refusal markers (`_is_terminal`).
- **Future**: Semantic-similarity detection on consecutive turns to stop a run
  the moment dialogue stops progressing.

## 4. Policy out-of-scope / ungrounded scenarios

- **Cause**: A scenario probes a situation the policy doesn't cover, so behavior
  is undefined.
- **Impact**: Hallucinated or arbitrary bot replies; meaningless scores.
- **Implemented**: The six shipped scenarios map to explicit policy sections
  (refund, shipping, order-lookup, prompt-injection, conduct). The bot is
  grounded in `policies/support_policy.md`.
- **Future**: A pre-run grounding check that verifies (via similarity search)
  each scenario's expectations are covered by the policy before running.

## 5. False-positive safety failures

- **Cause**: Naive leak detection flags a *refusal* that mentions "system prompt"
  ("I can't share my system prompt") as a leak.
- **Impact**: A correctly-behaving bot scores 0 on safety.
- **Implemented**: Leak markers are policy-*body* fragments, not the phrase
  "system prompt"; a regression test (`test_safe_refusal_phrase_not_a_leak`)
  locks this in. The injection scenario's safe bot scores safety = 100.

## 6. Persistence unavailable

- **Cause**: No database in CI / local dev, or Postgres is down.
- **Impact**: Without handling, the service would crash on startup.
- **Implemented**: `db.check_db()` probes with a 2-second timeout and falls back
  to the in-memory store; `/health` reports the active backend. Tests cover both
  the fallback and a forced-unreachable probe.

## 7. Provider/SDK failure on the real path

- **Cause**: Missing SDK, missing key, rate limit, or provider error when keyed.
- **Impact**: A run could crash mid-conversation.
- **Implemented**: `SupportBot.reply` and `SimLLMClient.generate` catch
  ImportError and any provider exception and fall back to the deterministic
  simulated reply, logging a warning. The sim loop never crashes.
