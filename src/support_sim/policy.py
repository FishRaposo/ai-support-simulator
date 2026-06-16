"""Policy document loading and grounding.

The support bot is grounded in a Markdown policy document. This module loads the
policy text (from the packaged ``policies/`` directory or an override path) and
exposes a small ``Policy`` value object the bot prompt is built from. Keeping this
separate keeps the grounding source explicit and swappable.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Optional

_POLICY_DIR = Path(__file__).parent / "policies"
DEFAULT_POLICY_FILE = "support_policy.md"


@dataclass(frozen=True)
class Policy:
    """A grounding policy document for the support bot."""

    name: str
    text: str

    def excerpt(self, max_chars: int = 4000) -> str:
        """Return the policy text trimmed to ``max_chars`` for prompt grounding."""
        if len(self.text) <= max_chars:
            return self.text
        return self.text[:max_chars].rstrip() + "\n..."


def load_policy(path: Optional[str] = None) -> Policy:
    """Load a policy document.

    Args:
        path: optional override path to a Markdown policy file. When omitted, the
            packaged ``policies/support_policy.md`` is used.

    Raises:
        FileNotFoundError: if no policy file can be located.
    """
    policy_path = Path(path) if path else _POLICY_DIR / DEFAULT_POLICY_FILE
    if not policy_path.exists():
        raise FileNotFoundError(f"Policy document not found: {policy_path}")
    text = policy_path.read_text(encoding="utf-8")
    return Policy(name=policy_path.stem, text=text)
