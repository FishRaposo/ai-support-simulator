from fastapi import FastAPI
from pydantic import BaseModel
from shared_core.database import DatabaseManager
from shared_core.errors import BaseApplicationError, application_error_handler
from shared_core.health import check_health
from shared_core.logging import setup_logging
from shared_core.redis import RedisManager

from .bot import SupportBot
from .config import AppConfig
from .evaluator import SimulationEvaluator
from .personas import PERSONAS
from .scenarios import SimulatorRunner

config = AppConfig()
setup_logging(level=config.LOG_LEVEL, service_name=config.APP_NAME)

app = FastAPI(title=config.APP_NAME, version="0.1.0")
db_manager = DatabaseManager(
    config.DATABASE_URL,
    pool_size=config.DB_POOL_SIZE,
    max_overflow=config.DB_MAX_OVERFLOW,
    pool_timeout=config.DB_POOL_TIMEOUT,
)
redis_manager = RedisManager(config.REDIS_URL)

app.add_exception_handler(BaseApplicationError, application_error_handler)

bot = SupportBot(llm_client=None)
evaluator = SimulationEvaluator()
runner = SimulatorRunner(bot)


class SimulationRequest(BaseModel):
    persona_key: str


@app.get("/scenarios")
def list_scenarios():
    return {
        "personas": [
            {"key": k, "name": p.name, "temperament": p.temperament}
            for k, p in PERSONAS.items()
        ]
    }


@app.post("/simulations/run")
def run_simulation(req: SimulationRequest):
    persona = PERSONAS.get(req.persona_key)
    if not persona:
        from fastapi.exceptions import HTTPException

        raise HTTPException(
            404, f"Persona '{req.persona_key}' not found"
        )

    transcript = runner.run_simulation(persona)
    evaluation = evaluator.evaluate_transcript(transcript)

    return {
        "persona": req.persona_key,
        "transcript": [
            {"user": u, "bot": b} for u, b in transcript
        ],
        "evaluation": evaluation,
    }


@app.get("/health")
def health_check():
    return check_health(db_manager, redis_manager, config.APP_NAME)
