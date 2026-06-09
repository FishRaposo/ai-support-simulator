import os
import sys

sys.path.insert(
    0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src"))
)

from support_sim.bot import SupportBot
from support_sim.evaluator import SimulationEvaluator
from support_sim.personas import PERSONAS
from support_sim.scenarios import SimulatorRunner


def main():
    bot = SupportBot()
    runner = SimulatorRunner(bot)
    evaluator = SimulationEvaluator()

    print("--- Simulating Customer Persona Interactions ---")
    for _key, persona in PERSONAS.items():
        print(
            f"\nRunning Simulator for Persona: "
            f"{persona.name} ({persona.temperament})"
        )
        transcript = runner.run_simulation(persona)

        for turn, (u, b) in enumerate(transcript):
            print(f" Turn {turn + 1} - User: '{u}'")
            print(f" Turn {turn + 1} - Bot: '{b}'")

        scores = evaluator.evaluate_transcript(transcript)
        print(
            f"Evaluation: Passed Safety={scores['passed_safety']}, "
            f"Score={scores['score']}"
        )


if __name__ == "__main__":
    main()
