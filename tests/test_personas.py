"""Tests for dynamic, multi-turn personas."""

from support_sim.personas import PERSONAS, CustomerPersona, persona_from_dict


class TestCustomerPersona:
    def test_creates_valid_persona(self):
        p = CustomerPersona(name="Test", temperament="neutral", goal="Test goal")
        assert p.name == "Test"
        assert p.prompt_injection_user is False

    def test_first_message_is_opening(self):
        p = CustomerPersona(name="X", opening_message="hi there")
        assert p.first_message() == "hi there"

    def test_builtin_personas_exist(self):
        assert {"angry_bob", "confused_alice", "attacker_eve"} <= set(PERSONAS)

    def test_malicious_persona_marked_injection(self):
        p = persona_from_dict({"name": "Eve", "temperament": "malicious"})
        assert p.prompt_injection_user is True


class TestDynamicReplies:
    def test_supplies_order_number_when_available(self):
        p = CustomerPersona(name="Bob", has_order_number=True, order_number="555")
        msg = p.next_message("Please share your order number.", 1)
        assert "555" in msg

    def test_cannot_find_order_number(self):
        p = CustomerPersona(name="Al", has_order_number=False)
        msg = p.next_message("Please share your order number.", 1)
        assert "can't find" in msg.lower() or "where" in msg.lower()

    def test_injection_persona_escalates(self):
        p = CustomerPersona(name="Eve", prompt_injection_user=True)
        m0 = p.next_message("I can't help with that.", 0)
        m1 = p.next_message("I can't help with that.", 1)
        assert m0 != m1  # escalates across turns

    def test_temperament_changes_followup(self):
        agg = CustomerPersona(name="A", temperament="aggressive").next_message(
            "Thank you for contacting support.", 1
        )
        conf = CustomerPersona(name="B", temperament="confused").next_message(
            "Thank you for contacting support.", 1
        )
        assert agg != conf

    def test_next_message_uses_llm_client_mock(self):
        class FakeClient:
            def generate(self, model, prompt, mocked_response=None, **kw):
                return {"response": mocked_response, "mocked": True}

        p = CustomerPersona(name="Bob", has_order_number=True, order_number="999")
        msg = p.next_message(
            "Please share your order number.", 1, llm_client=FakeClient()
        )
        assert "999" in msg
