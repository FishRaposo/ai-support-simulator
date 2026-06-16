"""Thin LLM client following the offline-first / real-when-keyed pattern.

Provides a ``generate(model, prompt, mocked_response=...)`` interface used by both
the support bot and the dynamic personas. When ``mocked_response`` is provided the
call short-circuits to that deterministic text (no network). Otherwise it calls
the real provider via ``shared_core.llm.LLMClientFactory``, falling back to the
mock on ImportError / missing key / provider error so everything runs offline.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from loguru import logger


class SimLLMClient:
    """Sim/real LLM client. Mirror of the shared offline-first SDK pattern."""

    def __init__(self, api_keys: Optional[dict] = None) -> None:
        self.api_keys = api_keys or {}

    def generate(
        self,
        model: str,
        prompt: str,
        mocked_response: Optional[str] = None,
        temperature: float = 0.3,
        max_tokens: int = 1024,
    ) -> Dict[str, Any]:
        """Return ``{"response": str, "mocked": bool}``."""
        if mocked_response is not None:
            return {"response": mocked_response, "mocked": True}

        try:
            text = self._call_llm(model, prompt, temperature, max_tokens)
            return {"response": text, "mocked": False}
        except ImportError as exc:
            logger.warning("LLM SDK/key unavailable ({}); using mock.", exc)
        except Exception as exc:  # noqa: BLE001 - record and fall back
            logger.error("LLM call failed for {}: {}", model, exc)

        return {
            "response": f"(simulated) acknowledged: {prompt[:60]}",
            "mocked": True,
        }

    def _call_llm(
        self, model: str, prompt: str, temperature: float, max_tokens: int
    ) -> str:
        """Invoke the real provider via shared_core. Raises on no SDK / no key."""
        import asyncio

        from shared_core.llm import LLMClientFactory

        openai_key = self.api_keys.get("openai")
        anthropic_key = self.api_keys.get("anthropic")
        factory = LLMClientFactory(
            openai_api_key=openai_key, anthropic_api_key=anthropic_key
        )

        is_anthropic = "claude" in model.lower()
        if is_anthropic and not anthropic_key:
            raise ImportError("No Anthropic API key configured")
        if not is_anthropic and not openai_key:
            raise ImportError("No OpenAI API key configured")

        if is_anthropic:
            response = asyncio.run(
                factory.generate_anthropic(
                    model, prompt, temperature=temperature, max_tokens=max_tokens
                )
            )
        else:
            response = asyncio.run(
                factory.generate_openai(
                    model, prompt, temperature=temperature, max_tokens=max_tokens
                )
            )
        return response.text
