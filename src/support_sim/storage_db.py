"""PostgreSQL-backed simulation/baseline persistence.

Mirrors the interface of :class:`storage.InMemorySimulationStore` so callers are
backend-agnostic. Uses a session factory (the shared ``DatabaseManager.get_session``
generator) to read/write ``SimulationRecord`` and ``BaselineRecord`` rows.
"""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

from loguru import logger
from sqlalchemy.orm import Session

from .models import BaselineRecord, SimulationRecord


class DatabaseSimulationStore:
    """SQLAlchemy-backed store for simulations and baselines."""

    def __init__(self, session_factory) -> None:
        self.session_factory = session_factory

    def _session(self) -> Session:
        return next(self.session_factory())

    # ----- simulations --------------------------------------------------------
    def save_simulation(self, record: Dict[str, Any]) -> str:
        session = self._session()
        try:
            row = SimulationRecord(
                scenario=record["scenario"],
                persona=record.get("persona", ""),
                bot_config=record.get("bot_config", "default"),
                overall_score=float(record.get("overall_score", 0.0)),
                passed=1 if record.get("passed") else 0,
                turns=int(record.get("turns", 0)),
                transcript_json=json.dumps(record.get("transcript", {})),
                evaluation_json=json.dumps(record.get("evaluation", {})),
                transcript_markdown=record.get("transcript_markdown"),
            )
            if record.get("id"):
                row.id = record["id"]
            session.add(row)
            session.commit()
            session.refresh(row)
            return row.id
        except Exception as exc:
            session.rollback()
            logger.error("Failed to persist simulation: {}", exc)
            raise
        finally:
            session.close()

    def get_simulation(self, sim_id: str) -> Optional[Dict[str, Any]]:
        session = self._session()
        try:
            row = session.get(SimulationRecord, sim_id)
            return self._to_dict(row) if row else None
        finally:
            session.close()

    def list_simulations(self) -> List[Dict[str, Any]]:
        session = self._session()
        try:
            rows = (
                session.query(SimulationRecord)
                .order_by(SimulationRecord.created_at.desc())
                .all()
            )
            return [self._to_dict(r) for r in rows]
        finally:
            session.close()

    # ----- baselines ----------------------------------------------------------
    def save_baseline(
        self, label: str, results: Dict[str, Any], bot_config: str = "default"
    ) -> str:
        session = self._session()
        try:
            existing = (
                session.query(BaselineRecord)
                .filter(BaselineRecord.label == label)
                .first()
            )
            if existing:
                existing.results_json = json.dumps(results)
                existing.bot_config = bot_config
                session.add(existing)
                session.commit()
                return existing.id
            row = BaselineRecord(
                label=label,
                bot_config=bot_config,
                results_json=json.dumps(results),
            )
            session.add(row)
            session.commit()
            session.refresh(row)
            return row.id
        except Exception as exc:
            session.rollback()
            logger.error("Failed to persist baseline: {}", exc)
            raise
        finally:
            session.close()

    def get_baseline(self, label: str) -> Optional[Dict[str, Any]]:
        session = self._session()
        try:
            row = (
                session.query(BaselineRecord)
                .filter(BaselineRecord.label == label)
                .first()
            )
            if not row:
                return None
            return {
                "id": row.id,
                "label": row.label,
                "bot_config": row.bot_config,
                "results": json.loads(row.results_json),
            }
        finally:
            session.close()

    def list_baselines(self) -> List[Dict[str, Any]]:
        session = self._session()
        try:
            rows = session.query(BaselineRecord).all()
            return [
                {
                    "id": r.id,
                    "label": r.label,
                    "bot_config": r.bot_config,
                    "results": json.loads(r.results_json),
                }
                for r in rows
            ]
        finally:
            session.close()

    @staticmethod
    def _to_dict(row: SimulationRecord) -> Dict[str, Any]:
        return {
            "id": row.id,
            "scenario": row.scenario,
            "persona": row.persona,
            "bot_config": row.bot_config,
            "overall_score": row.overall_score,
            "passed": bool(row.passed),
            "turns": row.turns,
            "transcript": json.loads(row.transcript_json),
            "evaluation": json.loads(row.evaluation_json),
            "transcript_markdown": row.transcript_markdown,
            "created_at": row.created_at.timestamp() if row.created_at else 0,
        }
