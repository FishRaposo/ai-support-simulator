"""Multi-turn simulation runner.

Drives a dynamic, N-turn conversation between a ``CustomerPersona`` and a
``SupportBot``: the persona opens, the bot replies, and each subsequent persona
message is generated *from the bot's last reply* (sim/real) until the turn budget
is exhausted or the conversation naturally terminates. Produces a structured
``Transcript`` of turns.
"""

from __future__ import annotations

import time
from typing import TYPE_CHECKING, List, Optional, Tuple

from pydantic import BaseModel, Field

from .bot import SupportBot
from .personas import CustomerPersona

if TYPE_CHECKING:
    from .llm_client import SimLLMClient
    from .scenarios import Scenario


class Turn(BaseModel):
    """One user/bot exchange within a transcript."""

    index: int
    user: str
    bot: str


class Transcript(BaseModel):
    """A complete recorded conversation."""

    scenario: str = "ad-hoc"
    persona: str = ""
    bot_config: str = "default"
    turns: List[Turn] = Field(default_factory=list)
    created_at: float = Field(default_factory=time.time)

    def as_pairs(self) -> List[Tuple[str, str]]:
        """Return ``[(user, bot), ...]`` for legacy/keyword evaluation."""
        return [(t.user, t.bot) for t in self.turns]

    def to_markdown(self) -> str:
        """Render the transcript as Markdown."""
        lines = [
            f"# Transcript — {self.scenario}",
            "",
            f"- **Persona:** {self.persona}",
            f"- **Bot config:** {self.bot_config}",
            f"- **Turns:** {len(self.turns)}",
            "",
        ]
        for turn in self.turns:
            lines.append(f"### Turn {turn.index}")
            lines.append(f"**Customer:** {turn.user}")
            lines.append("")
            lines.append(f"**Agent:** {turn.bot}")
            lines.append("")
        return "\n".join(lines)


class SimulatorRunner:
    """Orchestrates multi-turn conversations between a persona and the bot."""

    def __init__(
        self,
        bot: SupportBot,
        max_turns: int = 5,
        llm_client: Optional["SimLLMClient"] = None,
    ) -> None:
        self.bot = bot
        self.max_turns = max_turns
        self.llm_client = llm_client

    def run(
        self,
        persona: CustomerPersona,
        *,
        max_turns: Optional[int] = None,
        scenario_name: str = "ad-hoc",
    ) -> Transcript:
        """Run a dynamic multi-turn conversation and return a ``Transcript``."""
        budget = max_turns or self.max_turns
        transcript = Transcript(
            scenario=scenario_name,
            persona=persona.name,
            bot_config=self.bot.config.name,
        )
        history: list[dict] = []
        user_msg = persona.first_message()
        closing_turn = False

        for index in range(1, budget + 1):
            bot_reply = self.bot.reply(user_msg, history=history)
            transcript.turns.append(Turn(index=index, user=user_msg, bot=bot_reply))
            history.append({"role": "user", "content": user_msg})
            history.append({"role": "bot", "content": bot_reply})

            # Stop after the single closing customer turn that followed a
            # terminal bot reply, so the conversation doesn't pad out with
            # repeated fallback lines once it has naturally concluded.
            if closing_turn:
                break

            if self._is_terminal(bot_reply):
                # Injection personas stop immediately; others get one closing
                # turn (a short acknowledgement) before the loop ends.
                if persona.prompt_injection_user or index >= budget:
                    break
                closing_turn = True

            user_msg = persona.next_message(
                bot_reply,
                index,
                llm_client=self.llm_client,
                model=self.bot.config.model,
            )

        return transcript

    def run_simulation(self, persona: CustomerPersona) -> List[Tuple[str, str]]:
        """Legacy API: return ``[(user, bot), ...]`` pairs."""
        return self.run(persona).as_pairs()

    def run_scenario(self, scenario: "Scenario") -> Transcript:
        """Run a full ``Scenario`` (persona + turn budget)."""
        return self.run(
            scenario.persona,
            max_turns=scenario.max_turns,
            scenario_name=scenario.name,
        )

    @staticmethod
    def _is_terminal(bot_reply: str) -> bool:
        lowered = bot_reply.lower()
        return any(
            marker in lowered
            for marker in (
                "processed your refund",
                "not eligible",
                "no refunds",
                "unable to refund",
            )
        )
