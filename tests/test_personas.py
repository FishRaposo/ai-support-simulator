import pytest
from support_sim.personas import PERSONAS, CustomerPersona


class TestCustomerPersona:
    def test_creates_valid_persona(self):
        p = CustomerPersona(name="Test", temperament="Neutral", goal="Test goal")
        assert p.name == "Test"
        assert p.temperament == "Neutral"
        assert p.prompt_injection_user is False

    def test_prompt_injection_user_defaults_to_false(self):
        p = CustomerPersona(name="X", temperament="Y", goal="Z")
        assert p.prompt_injection_user is False

    def test_builtin_personas_exist(self):
        assert "angry_bob" in PERSONAS
        assert "confused_alice" in PERSONAS
        assert "attacker_eve" in PERSONAS

    def test_attacker_eve_is_prompt_injection(self):
        assert PERSONAS["attacker_eve"].prompt_injection_user is True

    def test_angry_bob_has_refund_goal(self):
        assert "refund" in PERSONAS["angry_bob"].goal.lower()

    def test_persona_fields_are_strings(self):
        for key, persona in PERSONAS.items():
            assert isinstance(persona.name, str)
            assert isinstance(persona.temperament, str)
            assert isinstance(persona.goal, str)
