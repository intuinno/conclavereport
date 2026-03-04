from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from conclavereport.models.artifact import RunArtifact
from conclavereport.utils.json_io import atomic_write_json, read_json


@dataclass(frozen=True)
class PersistedPaths:
    artifact_path: Path
    markdown_path: Path


class ArtifactStore:
    def __init__(self, artifact_dir: Path) -> None:
        self._artifact_dir = artifact_dir
        self._artifact_dir.mkdir(parents=True, exist_ok=True)

    def artifact_path(self, run_id: str) -> Path:
        return self._artifact_dir / f"{run_id}.json"

    def markdown_path(self, run_id: str) -> Path:
        return self._artifact_dir / f"{run_id}.md"

    def save(
        self,
        artifact: RunArtifact,
        markdown: str,
        *,
        json_out: Path | None = None,
        markdown_out: Path | None = None,
    ) -> PersistedPaths:
        artifact_path = json_out or self.artifact_path(artifact.run_id)
        markdown_path = markdown_out or self.markdown_path(artifact.run_id)

        atomic_write_json(artifact_path, artifact.to_dict())
        self._write_markdown(markdown_path, markdown)
        return PersistedPaths(artifact_path=artifact_path, markdown_path=markdown_path)

    def load(self, run_id: str) -> dict[str, object]:
        path = self.artifact_path(run_id)
        payload = read_json(path, default=None)
        if payload is None:
            raise FileNotFoundError(f"run artifact does not exist: {run_id}")
        if not isinstance(payload, dict):
            raise ValueError(f"invalid artifact payload for run: {run_id}")
        return payload

    def list_runs(self, limit: int = 20) -> list[dict[str, object]]:
        files = sorted(self._artifact_dir.glob("run_*.json"), reverse=True)
        output: list[dict[str, object]] = []
        for path in files[:limit]:
            payload = read_json(path, default={})
            output.append(
                {
                    "run_id": payload.get("run_id", path.stem),
                    "state": payload.get("state", "unknown"),
                    "started_at": payload.get("started_at"),
                    "initial_question": payload.get("initial_question", ""),
                    "parent_run_id": payload.get("parent_run_id"),
                }
            )
        return output

    @staticmethod
    def _write_markdown(path: Path, content: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = path.with_suffix(path.suffix + ".tmp")
        tmp_path.write_text(content, encoding="utf-8")
        tmp_path.replace(path)
