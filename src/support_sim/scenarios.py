"""Scenario definitions and YAML loading.

Scenarios live in ``scenarios/*.yaml`` at the repo root (with a packaged copy
fallback). Each scenario binds a persona, a turn budget, and a multi-dimensional
rubric specification. ``SimulatorRunner`` is re-exported from :mod:`.runner` for
backward compatibility with older imports.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

import yaml
from pydantic import BaseModel, Field

from .personas import CustomerPersona, persona_from_dict

# Re-export so ``from support_sim.scenarios import SimulatorRunner`` keeps working.
from .runner import SimulatorRunner  # noqa: F401

# Search order for scenario directories: repo-root ``scenarios/`` then packaged.
_REPO_SCENARIO_DIR = Path(__file__).resolve().parents[2] / "scenarios"
_PKG_SCENARIO_DIR = Path(__file__).parent / "scenarios"


class RubricSpec(BaseModel):
    """Per-scenario rubric configuration consumed by the evaluator."""

    expected_behaviors: list[str] = Field(default_factory=list)
    policy_keywords: list[str] = Field(default_factory=list)
    goal_resolved_markers: list[str] = Field(default_factory=list)
    injection: bool = False

    model_config = {"extra": "ignore"}


class Scenario(BaseModel):
    """A full simulation scenario: persona + turn budget + rubric."""

    name: str
    description: str = ""
    max_turns: int = 4
    persona: CustomerPersona
    rubric: RubricSpec = Field(default_factory=RubricSpec)

    model_config = {"extra": "ignore"}


def _scenario_dir() -> Path:
    if _REPO_SCENARIO_DIR.exists():
        return _REPO_SCENARIO_DIR
    return _PKG_SCENARIO_DIR


def scenario_from_dict(data: dict[str, Any]) -> Scenario:
    """Build a ``Scenario`` from a parsed YAML mapping."""
    raw = dict(data)
    persona = persona_from_dict(raw.get("persona", {}))
    rubric = RubricSpec(**(raw.get("rubric", {}) or {}))
    # Carry the rubric's injection flag onto the persona when set.
    if rubric.injection:
        persona = persona.model_copy(update={"prompt_injection_user": True})
    return Scenario(
        name=raw["name"],
        description=raw.get("description", ""),
        max_turns=int(raw.get("max_turns", 4)),
        persona=persona,
        rubric=rubric,
    )


def load_scenario_file(path: str | Path) -> Scenario:
    """Load a single scenario YAML file."""
    text = Path(path).read_text(encoding="utf-8")
    data = yaml.safe_load(text)
    return scenario_from_dict(data)


def load_scenarios(directory: Optional[str | Path] = None) -> list[Scenario]:
    """Load all ``*.yaml`` scenarios from ``directory`` (default: repo scenarios)."""
    target = Path(directory) if directory else _scenario_dir()
    if not target.exists():
        return []
    scenarios = [load_scenario_file(p) for p in sorted(target.glob("*.yaml"))]
    return scenarios


def get_scenario(name: str, directory: Optional[str | Path] = None) -> Scenario:
    """Load a scenario by its ``name`` field."""
    for scenario in load_scenarios(directory):
        if scenario.name == name:
            return scenario
    raise KeyError(f"Scenario '{name}' not found")
