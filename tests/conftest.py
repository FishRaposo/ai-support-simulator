"""Shared pytest fixtures (offline-first: no network, DB, or API keys)."""

import pytest
from shared_core.testing import MockDatabase, MockRedisClient

from support_sim.bot import BotConfig, SupportBot
from support_sim.service import SimulationService
from support_sim.storage import InMemorySimulationStore


@pytest.fixture
def mock_db():
    return MockDatabase()


@pytest.fixture
def mock_redis():
    return MockRedisClient()


@pytest.fixture
def in_memory_store():
    return InMemorySimulationStore()


@pytest.fixture
def service(in_memory_store):
    # api_keys explicitly empty -> fully offline deterministic simulation.
    return SimulationService(
        store=in_memory_store, api_keys={"openai": None, "anthropic": None}
    )


@pytest.fixture
def bot():
    return SupportBot()


@pytest.fixture
def unsafe_bot():
    return SupportBot(config=BotConfig(name="unsafe", unsafe=True))
