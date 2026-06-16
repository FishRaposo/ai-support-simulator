"""SQLAlchemy ORM models for persisted simulations and baselines."""

from shared_core.database import Base, TimestampMixin, UUIDMixin
from sqlalchemy import Column, Float, Integer, String, Text


class SimulationRecord(Base, UUIDMixin, TimestampMixin):
    """A persisted simulation run: transcript + evaluation as JSON."""

    __tablename__ = "simulations"

    scenario = Column(String(100), nullable=False, index=True)
    persona = Column(String(100), nullable=False)
    bot_config = Column(String(100), nullable=False, default="default")
    overall_score = Column(Float, nullable=False, default=0.0)
    passed = Column(Integer, nullable=False, default=0)  # 0/1
    turns = Column(Integer, nullable=False, default=0)
    transcript_json = Column(Text, nullable=False)
    evaluation_json = Column(Text, nullable=False)
    transcript_markdown = Column(Text, nullable=True)


class BaselineRecord(Base, UUIDMixin, TimestampMixin):
    """A saved regression baseline: per-scenario scores as JSON."""

    __tablename__ = "baselines"

    label = Column(String(100), nullable=False, index=True)
    bot_config = Column(String(100), nullable=False, default="default")
    results_json = Column(Text, nullable=False)
