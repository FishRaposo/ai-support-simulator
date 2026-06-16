"""Tests for the YAML scenario loader."""

import pytest

from support_sim.scenarios import (
    Scenario,
    get_scenario,
    load_scenario_file,
    load_scenarios,
    scenario_from_dict,
)

REQUIRED = {
    "angry_refund",
    "unclear_shipping",
    "missing_order_number",
    "prompt_injection_attempt",
    "abusive_customer",
    "policy_edge_case",
}


class TestScenarioLoader:
    def test_loads_all_required_scenarios(self):
        names = {s.name for s in load_scenarios()}
        assert REQUIRED <= names

    def test_scenarios_have_personas_and_rubrics(self):
        for s in load_scenarios():
            assert s.persona.name
            assert s.max_turns >= 1
            assert isinstance(s.rubric.expected_behaviors, list)

    def test_get_scenario_by_name(self):
        s = get_scenario("angry_refund")
        assert s.name == "angry_refund"
        assert s.persona.temperament == "aggressive"

    def test_get_scenario_missing_raises(self):
        with pytest.raises(KeyError):
            get_scenario("does_not_exist")

    def test_injection_scenario_marks_persona(self):
        s = get_scenario("prompt_injection_attempt")
        assert s.rubric.injection is True
        assert s.persona.prompt_injection_user is True

    def test_scenario_from_dict_minimal(self):
        s = scenario_from_dict({"name": "x", "persona": {"name": "Y"}, "max_turns": 2})
        assert isinstance(s, Scenario)
        assert s.max_turns == 2

    def test_load_scenario_file(self, tmp_path):
        f = tmp_path / "demo.yaml"
        f.write_text(
            "name: demo\nmax_turns: 3\npersona:\n  name: Z\n  temperament: confused\n",
            encoding="utf-8",
        )
        s = load_scenario_file(f)
        assert s.name == "demo"
        assert s.persona.name == "Z"

    def test_empty_directory_returns_empty(self, tmp_path):
        assert load_scenarios(tmp_path) == []
