from shared_core.tasks import create_celery_app

from .config import AppConfig

config = AppConfig()
celery_app = create_celery_app(
    config.APP_NAME,
    broker_url=config.CELERY_BROKER_URL,
    backend_url=config.CELERY_RESULT_BACKEND,
)


@celery_app.task
def run_batch_simulation(persona_keys: list[str]) -> dict:
    """Run simulations for multiple personas asynchronously."""
    from .bot import SupportBot
    from .evaluator import SimulationEvaluator
    from .personas import PERSONAS
    from .scenarios import SimulatorRunner

    bot = SupportBot()
    evaluator = SimulationEvaluator()
    runner = SimulatorRunner(bot)
    results = {}

    for key in persona_keys:
        persona = PERSONAS.get(key)
        if persona:
            transcript = runner.run_simulation(persona)
            evaluation = evaluator.evaluate_transcript(transcript)
            results[key] = evaluation

    return results
