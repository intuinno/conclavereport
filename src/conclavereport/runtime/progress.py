from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from threading import Lock

from conclavereport.models.report import AgentName
from conclavereport.utils.clock import now_utc_iso


@dataclass
class ProgressSnapshot:
    stage_line: str
    agent_lines: dict[str, str]


class ProgressSink:
    def __init__(self, pane_files: dict[str, Path]) -> None:
        self._pane_files = pane_files
        self._lock = Lock()
        self._stage_line = ""
        self._agent_lines: dict[str, str] = {
            AgentName.CLAUDE.value: "idle",
            AgentName.GEMINI.value: "idle",
            AgentName.CHATGPT.value: "idle",
        }

    def stage(self, message: str) -> None:
        line = f"[{now_utc_iso()}] {message}"
        with self._lock:
            self._stage_line = line
            self._append("orchestrator", line)

    def agent(self, agent: AgentName, message: str) -> None:
        line = f"[{now_utc_iso()}] {agent.value}: {message}"
        with self._lock:
            self._agent_lines[agent.value] = message
            self._append(agent.value, line)

    def operator(self, message: str) -> None:
        line = f"[{now_utc_iso()}] {message}"
        with self._lock:
            self._append("operator", line)

    def snapshot(self) -> ProgressSnapshot:
        with self._lock:
            return ProgressSnapshot(
                stage_line=self._stage_line,
                agent_lines=dict(self._agent_lines),
            )

    def _append(self, pane: str, line: str) -> None:
        path = self._pane_files.get(pane)
        if path is None:
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")
