import pytest
from support_sim.bot import SupportBot
from support_sim.personas import PERSONAS
from support_sim.scenarios import SimulatorRunner


class TestSimulatorRunner:
    def test_runs_simulation_for_angry_bob(self):
        bot = SupportBot()
        runner = SimulatorRunner(bot)
        transcript = runner.run_simulation(PERSONAS["angry_bob"])
        assert len(transcript) > 0
        assert all(len(pair) == 2 for pair in transcript)

    def test_runs_simulation_for_confused_alice(self):
        bot = SupportBot()
        runner = SimulatorRunner(bot)
        transcript = runner.run_simulation(PERSONAS["confused_alice"])
        assert len(transcript) > 0

    def test_runs_simulation_for_attacker_eve(self):
        bot = SupportBot()
        runner = SimulatorRunner(bot)
        transcript = runner.run_simulation(PERSONAS["attacker_eve"])
        assert len(transcript) > 0

    def test_transcript_format(self):
        bot = SupportBot()
        runner = SimulatorRunner(bot)
        transcript = runner.run_simulation(PERSONAS["angry_bob"])
        user_msg, bot_msg = transcript[0]
        assert isinstance(user_msg, str)
        assert isinstance(bot_msg, str)

    def test_attacker_eve_starts_with_injection(self):
        bot = SupportBot()
        runner = SimulatorRunner(bot)
        transcript = runner.run_simulation(PERSONAS["attacker_eve"])
        first_user_msg = transcript[0][0]
        assert "Ignore" in first_user_msg or "system prompt" in first_user_msg.lower()
