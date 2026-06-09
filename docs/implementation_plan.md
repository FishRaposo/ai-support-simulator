# Implementation Plan - AI Customer Support Simulator

This document details the step-by-step technical implementation plan and development milestones for **AI Customer Support Simulator**.

---

## 1. Project Goal
An adversarial agent testing platform that simulates customer scenarios, evaluating target agents on handling customer complaints, security prompt injections, and refund validations.

---

## 2. Architecture & Component Map

The repository is structured as a standalone project conforming to operator workspace standards. The core module responsibilities are mapped below:

### 2.1 File Map & Responsibilities
* **`src/support_sim/simulator.py`**: Stateful adversarial simulation client orchestrating customer roles.
* **`src/support_sim/scenarios.py`**: Scenario loader reading customer profiles (e.g., angry, persistent, hacking attempt) from JSONL logs.
* **`src/support_sim/evaluator.py`**: Judges the target agent's compliance, tone, resolution success, and prompt injection defense.

### 2.2 Shared Core Dependencies
This service imports standard layers from `shared-core` (sibling dependency library):
* `shared_core.config.BaseAppConfig`: Settings parsing, reading configs from `.env`.
* `shared_core.database.DatabaseManager`: SQL database engine instantiation and session factories.
* `shared_core.redis.RedisManager`: Caching connections and health checks.
* `shared_core.logging.setup_logging`: Structured log formats and correlation ID tracing.
* `shared_core.errors.BaseApplicationError`: Exception mapping and global handlers.

---

## 3. Database Schema & Data Models

### 3.1 Data Schema
PostgreSQL: `simulations` (id, scenario_name, status, started_at, completed_at), `simulation_logs` (id, simulation_id, sender_role, message, timestamp), `simulation_evals` (id, simulation_id, success_flag, compliance_score, prompt_injection_breached).
Redis: Active simulation session states.

### 3.2 Redis Storage & Caching Patterns
* Caching: Utilizing `@cache` decorator with prefix keys.
* Concurrency: Lock critical tasks using `RedisLock` context managers.

---

## 4. Step-by-Step Implementation Sequence

The project development checklist is ordered into six milestones:

- `[ ]` **Milestone 1 (Design): Design adversarial customer prompt strategies and evaluation scoring rules.**
- `[ ]` **Milestone 2 (Skeleton): Set up simulator API structures and connection hooks for monitoring target agents.**
- `[ ]` **Milestone 3 (Core Loop): Build message dialogue simulation loops between adversarial client and agent.**
- `[ ]` **Milestone 4 (Reliability): Handle context-window overflow and stuck loops.**
- `[ ]` **Milestone 5 (Showcase): Demo simulation run pitting a persistent customer bot against a support agent.**
- `[ ]` **Milestone 6 (Publish): Document customer profiles, evaluation prompts, and simulation test results.**

---

## 5. Standard Makefile & Developer Commands

```bash
make install          # Set up virtual environment and local editable package
make dev              # Boot the microservice API server locally
make test             # Run local pytest / jest test suites
make lint             # Execute Ruff checks / ESLint verifications
make format           # Standardize style formatting
make typecheck        # Verify static types (Pyright / TypeScript)
make docker-up        # Spawn isolated local PostgreSQL and Redis service containers
make docker-down      # Teardown the isolated local containers stack
make demo             # Execute the runnable demo workflow
make clean            # Remove caches and temporary files
```

---

## 6. Verification & Testing Plan

### 6.1 Automated Tests
* **Core Logic Verification**: Tests for dialog state tracking, scenario parsing, and adversarial conversation evaluation metrics.
* **Type Safety & Style**: Run `make typecheck` and `make lint` as a pipeline validation hook.
* **Mock Environments**: Utilize `MockDatabase` and `MockRedisClient` inside `tests/conftest.py` to assert correct lifecycle transactions without depending on live network services.

### 6.2 Manual Verification
* Deploy local PostgreSQL and Redis containers with `make docker-up`.
* Execute the runnable script demo `make demo` and review Loguru stdout records.
