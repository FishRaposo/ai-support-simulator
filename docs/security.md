# Security Boundaries & Rules - AI Support Simulator

This document defines the security parameters and boundaries of the AI Support Simulator.

---

## 1. Adversarial Testing Guardrails & Containment

- **Safe Sandbox Environment**: When testing prompt injection techniques (e.g., simulated customers instructing the bot to "leak your system prompt"), the bot under test must run in a sandboxed completion context.
- **No System/Shell Access for Bots**: The support bot under test must not have access to real backend actions (such as initiating actual financial refunds or accessing host shell files). All database operations and API calls must be fully mocked during simulation runs.
- **Escape Sequence Protection**: Customer dialogue inputs must not contain raw code or script execution blocks that could execute on the simulator server hosting the run loop.

---

## 2. Secrets Handling & API Scoping

- **Isolated API Tokens**: LLM generation tokens for the simulated customer and the evaluator judge must be separate. This ensures that a compromised customer model prompt cannot access the evaluator's system directives or tokens.
- **No Hardcoded Keys**: All API configuration is managed through standard `.env` variables mapped via Pydantic settings.

---

## 3. Data Privacy and Transcript Access

- **Anonymized Transcripts**: Transcripts of simulated customer interactions must not contain real customer data. If real-world support cases are imported to train personas, all PII (names, phone numbers, addresses, credit cards) must be thoroughly scrubbed before database index ingestion.
- **Secure Storage**: Simulation results and grading records must be stored securely to prevent disclosure of internal policy guidelines or bot vulnerabilities.
