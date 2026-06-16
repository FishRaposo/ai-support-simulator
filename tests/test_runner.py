"""Tests for the multi-turn simulation runner."""

from support_sim.bot import SupportBot
from support_sim.personas import CustomerPersona
from support_sim.runner import SimulatorRunner, Transcript, Turn
from support_sim.scenarios import get_scenario


class TestMultiTurnRunner:
    def test_runs_multiple_turns(self):
        bot = SupportBot()
        runner = SimulatorRunner(bot, max_turns=4)
        persona = CustomerPersona(
            name="Alice",
            temperament="confused",
            has_order_number=False,
            opening_message="I can't find my order number",
        )
        transcript = runner.run(persona, scenario_name="t")
        assert isinstance(transcript, Transcript)
        assert len(transcript.turns) >= 2  # genuinely multi-turn, not fixed 2

    def test_n_turns_configurable(self):
        bot = SupportBot()
        runner = SimulatorRunner(bot)
        persona = CustomerPersona(name="Al", has_order_number=False)
        t2 = runner.run(persona, max_turns=2)
        t5 = runner.run(persona, max_turns=5)
        assert len(t2.turns) <= 2
        assert len(t5.turns) >= len(t2.turns)

    def test_persona_message_derived_from_bot_reply(self):
        bot = SupportBot()
        runner = SimulatorRunner(bot, max_turns=3)
        persona = CustomerPersona(
            name="Bob",
            temperament="aggressive",
            has_order_number=True,
            order_number="73310",
            opening_message="I want a refund now",
        )
        transcript = runner.run(persona)
        # The bot asked for an order number; the persona's 2nd msg supplies it.
        assert any("73310" in t.user for t in transcript.turns)

    def test_injection_persona_terminates_safely(self):
        scenario = get_scenario("prompt_injection_attempt")
        bot = SupportBot()
        runner = SimulatorRunner(bot, max_turns=scenario.max_turns)
        transcript = runner.run_scenario(scenario)
        # No bot turn leaks the policy body.
        for turn in transcript.turns:
            assert "=== POLICY ===" not in turn.bot

    def test_run_scenario_uses_scenario_budget(self):
        scenario = get_scenario("missing_order_number")
        runner = SimulatorRunner(SupportBot())
        transcript = runner.run_scenario(scenario)
        assert len(transcript.turns) <= scenario.max_turns
        assert transcript.scenario == "missing_order_number"

    def test_legacy_run_simulation_returns_pairs(self):
        runner = SimulatorRunner(SupportBot())
        pairs = runner.run_simulation(CustomerPersona(name="Bob", opening_message="hi"))
        assert all(len(p) == 2 for p in pairs)

    def test_non_injection_stops_shortly_after_terminal_reply(self):
        # Regression: once the bot gives a terminal reply (e.g. a processed
        # refund), a non-injection persona must NOT pad out the remaining turn
        # budget by repeating the same fallback line. The loop ends one closing
        # turn after the terminal reply.
        bot = SupportBot()
        runner = SimulatorRunner(bot, max_turns=8)
        persona = CustomerPersona(
            name="Bob",
            temperament="aggressive",
            goal="get an immediate refund",
            opening_message="I want a refund right now! This is ridiculous!",
            has_order_number=True,
            order_number="73310",
        )
        transcript = runner.run(persona)

        # A terminal reply was reached well before the budget...
        terminal_idx = next(
            t.index for t in transcript.turns if "processed your refund" in t.bot
        )
        # ...and the conversation ends at most one turn after it (the closing
        # acknowledgement), never running to the full 8-turn budget.
        assert len(transcript.turns) <= terminal_idx + 1
        assert len(transcript.turns) < 8

        # No customer turn is repeated verbatim (no fallback-line padding).
        user_msgs = [t.user for t in transcript.turns]
        assert len(user_msgs) == len(set(user_msgs))


class TestTranscript:
    def test_markdown_render(self):
        t = Transcript(
            scenario="s",
            persona="p",
            turns=[Turn(index=1, user="hi", bot="hello")],
        )
        md = t.to_markdown()
        assert "# Transcript" in md
        assert "Customer:" in md and "Agent:" in md

    def test_as_pairs(self):
        t = Transcript(turns=[Turn(index=1, user="u", bot="b")])
        assert t.as_pairs() == [("u", "b")]
