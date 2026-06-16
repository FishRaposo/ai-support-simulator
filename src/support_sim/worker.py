"""Celery worker exposing real simulation domain tasks.

Importable with no broker running (Celery only connects when a task is actually
dispatched to a worker). Tasks reuse the :class:`SimulationService` domain core,
so background batch runs behave identically to synchronous API runs.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from shared_core.tasks import create_celery_app

from .bot import BotConfig
from .config import AppConfig

config = AppConfig()
celery_app = create_celery_app(
    config.APP_NAME,
    broker_url=config.CELERY_BROKER_URL,
    backend_url=config.CELERY_RESULT_BACKEND,
)


def _service():
    from . import db as db_module
    from .service import SimulationService

    db_module.check_db()
    return SimulationService(store=db_module.build_store())


@celery_app.task(name="support_sim.run_scenario_batch")
def run_scenario_batch(
    scenario_names: Optional[List[str]] = None,
    bot_config: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Run a batch of scenarios in the background and return a summary."""
    service = _service()
    cfg = BotConfig(**bot_config) if bot_config else None
    runs = service.run_all(bot_config=cfg, scenario_names=scenario_names)
    return {
        "count": len(runs),
        "results": [
            {
                "scenario": r["scenario"],
                "overall_score": r["overall_score"],
                "passed": r["passed"],
            }
            for r in runs
        ],
    }


@celery_app.task(name="support_sim.save_baseline")
def save_baseline_task(
    label: str, bot_config: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Run all scenarios and persist them as a regression baseline."""
    service = _service()
    cfg = BotConfig(**bot_config) if bot_config else None
    return service.save_baseline(label, bot_config=cfg)


@celery_app.task(name="support_sim.regression_check")
def regression_check_task(
    label: str, bot_config: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """Re-run scenarios and compare against a saved baseline."""
    service = _service()
    cfg = BotConfig(**bot_config) if bot_config else None
    return service.compare_to_baseline(label, bot_config=cfg)
