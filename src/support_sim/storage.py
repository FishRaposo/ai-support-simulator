"""In-memory simulation/baseline store (offline-first default fallback).

Mirrors the interface of :class:`storage_db.DatabaseSimulationStore` so the API,
comparison, and reporting layers work against either backend unchanged.
"""

from __future__ import annotations

import json
import uuid
from typing import Any, Dict, List, Optional


class InMemorySimulationStore:
    """Process-local store for simulation runs and regression baselines."""

    def __init__(self) -> None:
        self._sims: Dict[str, Dict[str, Any]] = {}
        self._baselines: Dict[str, Dict[str, Any]] = {}

    # ----- simulations --------------------------------------------------------
    def save_simulation(self, record: Dict[str, Any]) -> str:
        sim_id = record.get("id") or str(uuid.uuid4())
        stored = dict(record)
        stored["id"] = sim_id
        self._sims[sim_id] = stored
        return sim_id

    def get_simulation(self, sim_id: str) -> Optional[Dict[str, Any]]:
        return self._sims.get(sim_id)

    def list_simulations(self) -> List[Dict[str, Any]]:
        return sorted(
            self._sims.values(),
            key=lambda r: r.get("created_at", 0),
            reverse=True,
        )

    # ----- baselines ----------------------------------------------------------
    def save_baseline(
        self, label: str, results: Dict[str, Any], bot_config: str = "default"
    ) -> str:
        baseline_id = str(uuid.uuid4())
        self._baselines[label] = {
            "id": baseline_id,
            "label": label,
            "bot_config": bot_config,
            "results": json.loads(json.dumps(results)),
        }
        return baseline_id

    def get_baseline(self, label: str) -> Optional[Dict[str, Any]]:
        return self._baselines.get(label)

    def list_baselines(self) -> List[Dict[str, Any]]:
        return list(self._baselines.values())
