"""Database availability probe and store selection.

On startup we probe the configured database with a short connect timeout; if
reachable, simulations and baselines persist to PostgreSQL via
``DatabaseSimulationStore`` and survive restarts. If the database is unavailable
— or its driver is not installed, which is the offline-first default for tests
and the demo — we transparently fall back to ``InMemorySimulationStore`` so the
service still runs with NO database.

The ``DatabaseManager`` (and thus the DB driver import) is created lazily inside
``check_db`` so importing this module never requires a Postgres driver.
"""

from __future__ import annotations

from typing import Optional

from loguru import logger
from sqlalchemy import text

from .config import AppConfig
from .storage import InMemorySimulationStore
from .storage_db import DatabaseSimulationStore

config = AppConfig()

db_manager = None  # lazily constructed in check_db()
db_available: bool = False


def _get_manager():
    """Lazily build the shared DatabaseManager (imports the DB driver)."""
    global db_manager
    if db_manager is None:
        from shared_core.database import DatabaseManager

        db_manager = DatabaseManager(
            _with_connect_timeout(config.DATABASE_URL),
            pool_size=config.DB_POOL_SIZE,
            max_overflow=config.DB_MAX_OVERFLOW,
            pool_timeout=config.DB_POOL_TIMEOUT,
        )
    return db_manager


def _with_connect_timeout(url: str, seconds: int = 2) -> str:
    """Append a libpq ``connect_timeout`` to a Postgres URL so the probe is fast."""
    if not url.startswith("postgresql"):
        return url
    sep = "&" if "?" in url else "?"
    if "connect_timeout=" in url:
        return url
    return f"{url}{sep}connect_timeout={seconds}"


def check_db() -> bool:
    """Probe database connectivity and cache the result in ``db_available``."""
    global db_available
    try:
        manager = _get_manager()
        with manager.SessionLocal() as session:
            session.execute(text("SELECT 1"))
        manager.create_tables()
        db_available = True
        logger.info("Database connected — simulations will persist to PostgreSQL.")
    except Exception as exc:  # noqa: BLE001
        db_available = False
        logger.warning(
            "Database unavailable — using in-memory simulation store: {}", exc
        )
    return db_available


def build_store(in_memory_fallback: Optional[InMemorySimulationStore] = None):
    """Return the active store based on the last probe result."""
    if db_available and db_manager is not None:
        return DatabaseSimulationStore(db_manager.get_session)
    return in_memory_fallback or InMemorySimulationStore()
