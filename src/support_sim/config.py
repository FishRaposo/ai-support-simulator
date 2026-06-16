from typing import Optional

from shared_core.config import BaseAppConfig


class AppConfig(BaseAppConfig):
    """Project-specific configuration extending the shared core settings."""

    APP_NAME: str = "ai-support-simulator"

    # Default number of conversation turns per simulation when a scenario does
    # not specify its own budget.
    DEFAULT_MAX_TURNS: int = 4

    # Optional override path to the grounding policy document. When unset, the
    # packaged ``policies/support_policy.md`` is used.
    POLICY_PATH: Optional[str] = None
