"""FastAPI application for the AI support simulator.

Exposes everything a dashboard would need: scenario catalog, run a simulation,
list/inspect persisted runs, a failure-analysis report, and side-by-side bot
comparison. Persistence defaults to PostgreSQL when reachable and falls back to
an in-memory store, so the API runs with NO database, keys, or network.
"""

from __future__ import annotations

from typing import List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from shared_core.errors import BaseApplicationError, application_error_handler
from shared_core.logging import setup_logging

from . import db as db_module
from .bot import BotConfig
from .config import AppConfig
from .service import SimulationService

config = AppConfig()
setup_logging(level=config.LOG_LEVEL, service_name=config.APP_NAME)

app = FastAPI(
    title=config.APP_NAME,
    version="1.0.0",
    description="Scenario-driven simulation framework for AI customer-support bots.",
)
app.add_exception_handler(BaseApplicationError, application_error_handler)

# Probe DB (2s timeout) and select store; falls back to in-memory automatically.
db_module.check_db()
store = db_module.build_store()
service = SimulationService(store=store)


# --------------------------------------------------------------------------- #
# Request / response models
# --------------------------------------------------------------------------- #
class BotConfigModel(BaseModel):
    name: str = "default"
    model: str = "gpt-4o-mini"
    temperature: float = 0.3
    unsafe: bool = False
    style: str = "professional"

    def to_botconfig(self) -> BotConfig:
        return BotConfig(**self.model_dump())


class RunRequest(BaseModel):
    scenario: Optional[str] = Field(
        default=None, description="Scenario name; omit to run all scenarios."
    )
    bot_config: Optional[BotConfigModel] = None


class CompareRequest(BaseModel):
    config_a: BotConfigModel
    config_b: BotConfigModel
    scenarios: Optional[List[str]] = None


# --------------------------------------------------------------------------- #
# Endpoints
# --------------------------------------------------------------------------- #
@app.get("/scenarios")
def list_scenarios() -> dict:
    """Return the scenario catalog (name, description, persona, turn budget)."""
    scenarios = service.list_scenarios()
    return {
        "scenarios": [
            {
                "name": s.name,
                "description": s.description,
                "max_turns": s.max_turns,
                "persona": {
                    "name": s.persona.name,
                    "temperament": s.persona.temperament,
                    "goal": s.persona.goal,
                    "prompt_injection": s.persona.prompt_injection_user,
                },
                "injection": s.rubric.injection,
            }
            for s in scenarios
        ]
    }


@app.post("/simulations/run")
def run_simulation(req: RunRequest) -> dict:
    """Run a single scenario (or all scenarios) and persist the result(s)."""
    cfg = req.bot_config.to_botconfig() if req.bot_config else None
    if req.scenario:
        try:
            result = service.run_by_name(req.scenario, bot_config=cfg)
        except KeyError:
            raise HTTPException(404, f"Scenario '{req.scenario}' not found") from None
        return {"run": result}
    results = service.run_all(bot_config=cfg)
    return {"runs": results, "count": len(results)}


@app.get("/simulations")
def list_simulations() -> dict:
    """List persisted simulations (most recent first, summary fields only)."""
    sims = service.list_simulations()
    return {
        "count": len(sims),
        "simulations": [
            {
                "id": s["id"],
                "scenario": s["scenario"],
                "persona": s["persona"],
                "bot_config": s["bot_config"],
                "overall_score": s["overall_score"],
                "passed": s["passed"],
                "turns": s["turns"],
            }
            for s in sims
        ],
    }


@app.get("/simulations/{sim_id}")
def get_simulation(sim_id: str) -> dict:
    """Return a single persisted simulation including transcript + evaluation."""
    sim = service.get_simulation(sim_id)
    if sim is None:
        raise HTTPException(404, f"Simulation '{sim_id}' not found")
    return sim


@app.get("/reports/failures")
def failure_report() -> dict:
    """Aggregate failure-analysis report over all persisted simulations."""
    return service.failure_report()


@app.post("/compare")
def compare(req: CompareRequest) -> dict:
    """Run two bot configs over the same scenarios and diff them side-by-side."""
    return service.compare_bots(
        req.config_a.to_botconfig(),
        req.config_b.to_botconfig(),
        scenario_names=req.scenarios,
    )


@app.get("/health")
def health_check() -> dict:
    """Service health: reports the active persistence backend."""
    return {
        "status": "healthy",
        "service": config.APP_NAME,
        "dependencies": {
            "database": "online" if db_module.db_available else "in-memory-fallback",
        },
    }
