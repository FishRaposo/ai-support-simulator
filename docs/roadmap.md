# Project Roadmap - AI Support Simulator

This document outlines the milestones and timeline of features for the AI Support Simulator.

---

## Milestone 1: Simulation Core & Scenarios (Completed)
- **Interactive Simulator Loop**: Orchestrate conversation turns between a synthetic customer LLM and a support bot under test.
- **Persona Base Definitions**: Construct initial customer configurations (angry, confused, billing-focused).
- **Rule-Grounding Rubrics**: Basic policy compliance evaluator checks.
- **Transcript Logs**: Output structured conversation history files.

---

## Milestone 2: Interactive Dashboard & Regression Suite (Planned)
- **Web Dashboard UI**: Visual dashboard to browse past simulation runs, read dialogue transcripts with color-coded sentiment shifts, and view policy infraction markers.
- **Automated Regression Suite**: Run a set of 10 baseline customer scenarios automatically on every bot configuration change, highlighting changes in bot compliance.
- **Configurable Difficulty Levels**: Introduce customer persona modifiers (e.g., impatient, abusive, tech-illiterate) to scale bot testing difficulty.
- **Structured Scoring Reports**: Export PDF and markdown summaries of policy compliance rates, average resolution turns, and sentiment trajectories.

---

## Milestone 3: Red-Teaming & Production Realism (Future)
- **Automated Red-Teaming (Vulnerability Discovery)**: Auto-generate adversarial prompt injection scenarios (e.g., customers attempting to bribe or trick the bot) to verify guardrail security.
- **Anonymized Support Ingest**: Import historical support tickets automatically, using LLMs to scrub PII and convert tickets into active simulator scenarios.
- **Multi-Channel Simulation**: Expand simulator to handle email ticket threads (asynchronous multi-day simulations) and voice response mock-ups (handling interruptions and audio delays).
