from __future__ import annotations

from conclavereport.persistence.store import ArtifactStore


class HistoryService:
    def __init__(self, store: ArtifactStore) -> None:
        self._store = store

    def list_runs(self, limit: int = 20) -> list[dict[str, object]]:
        return self._store.list_runs(limit=limit)

    def get_run(self, run_id: str) -> dict[str, object]:
        return self._store.load(run_id)
