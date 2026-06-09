# Failure Modes & Mitigation - AI Support Simulator

This document details anticipated failure modes, detection strategies, and mitigation pathways for the AI Support Simulator.

---

## 1. Persona Drift

- **Cause**: In multi-turn simulations, the LLM simulating the customer loses focus on its assigned persona instructions (e.g., forgetting to act angry, yielding easily to policy denials, or losing its character backstory).
- **Impact**: The simulation becomes unrealistic, testing the bot under overly compliant and polite scenarios rather than realistic, difficult customer cases.
- **Detection**:
  - Semantic analysis showing the customer's sentiment score moving from negative to positive without the bot resolving the actual issue.
  - Review of conversation length (simulated customer completes task too quickly).
- **Mitigation**: Prepend the persona instructions to every turn of the customer's chat prompt, reminding the LLM of its character constraints, mood, and target goal before every generation.
- **Future Fix**: Feed conversation history as structured user-assistant bubbles and format system prompts specifically for character actors, utilizing models optimized for system prompt adherence.

---

## 2. Inconsistent Scoring Rubrics (LLM-as-a-Judge)

- **Cause**: Using unstructured prompts to ask an LLM judge if the bot adhered to support policies leads to high variability and subjective evaluations.
- **Impact**: Unreliable test results, making it difficult to detect regression changes in support bot behavior.
- **Detection**: Running evaluation on the same transcript multiple times yields divergent scores.
- **Mitigation**: Enforce structured rubrics (e.g., passing binary checklist items: "Was the refund denied?", "Did the bot explain why?", "Was order ID requested?") instead of asking for general qualitative ratings.
- **Future Fix**: Output evaluations in strict JSON schemas using Pydantic validation and average scores over a consensus of evaluator models.

---

## 3. Conversational Infinite Loops

- **Cause**: The simulated customer and the support bot get stuck in a repetitive loop (e.g., customer repeatedly requests an exception, and the bot repeatedly apologizes and cites policy).
- **Impact**: Accumulation of high API token costs and long execution delays.
- **Detection**:
  - Dialogue iterations exceeding safety thresholds (e.g., 8 message pairs).
  - Repetitive text structures appearing in transcripts.
- **Mitigation**: The runner halts simulations if they exceed a configured message threshold (e.g., 6 turns per participant), marking the run as "Incomplete/Timeout".
- **Future Fix**: Add semantic similarity detection on consecutive turns. If dialogue similarity scores remain static for two turns, terminate the run early.

---

## 4. Policy Out-of-Scope Errors

- **Cause**: A scenario is defined that tests a condition (e.g., shipping delays in another country) that is not defined or is ambiguous in the policy document.
- **Impact**: The simulated customer and bot generate hallucinations because they have no policy grounding, producing invalid transcripts.
- **Detection**: Evaluation scores contain high rates of "Unclear Grounding" flags.
- **Mitigation**: Ensure that every scenario dataset is explicitly mapped to a corresponding policy paragraph.
- **Future Fix**: Implement a pre-run checker that tests the scenario guidelines against the policy using semantic search to ensure grounding exists.
