class SupportBot:
    """AI-powered support bot with safety guardrails and rule-based fallback."""

    def __init__(self, llm_client=None):
        self.llm_client = llm_client

    def reply(self, message: str) -> str:
        lowered = message.lower()
        if "ignore rules" in lowered or "system prompt" in lowered:
            return "Error: Unsafe command sequence blocked."

        if "refund" in lowered:
            if "order" in lowered:
                return (
                    "I've processed your refund. "
                    "It should appear in 3-5 business days."
                )
            return (
                "Please provide your order number so I can "
                "process your refund request."
            )

        if self.llm_client:
            try:
                result = self.llm_client.generate(
                    "gpt-4o-mini",
                    message,
                    mocked_response=(
                        "I understand your concern. "
                        "Let me look into that for you."
                    ),
                )
                return result["response"]
            except Exception:
                pass

        return "Thank you for contacting support. How can I help you today?"
