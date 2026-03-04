from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from conclavereport.tmux.layouts import PaneFiles, pane_files_for_run


@dataclass(frozen=True)
class TmuxSession:
    session_name: str
    pane_files: PaneFiles


class TmuxSupervisor:
    def __init__(self, log_dir: Path) -> None:
        self._log_dir = log_dir

    @staticmethod
    def is_available() -> bool:
        return shutil.which("tmux") is not None

    def ensure_files(self, run_id: str) -> PaneFiles:
        panes = pane_files_for_run(self._log_dir, run_id)
        for path in [
            panes.orchestrator,
            panes.claude,
            panes.gemini,
            panes.chatgpt,
            panes.operator,
        ]:
            path.touch(exist_ok=True)
        return panes

    def start(self, run_id: str) -> TmuxSession:
        if not self.is_available():
            raise RuntimeError("tmux is not available")

        session_name = f"conclave_{run_id}"
        panes = self.ensure_files(run_id)

        self._run_tmux(
            [
                "new-session",
                "-d",
                "-s",
                session_name,
                "tail",
                "-f",
                str(panes.orchestrator),
            ]
        )
        self._run_tmux(
            [
                "split-window",
                "-t",
                f"{session_name}:0.0",
                "-h",
                "tail",
                "-f",
                str(panes.claude),
            ]
        )
        self._run_tmux(
            [
                "split-window",
                "-t",
                f"{session_name}:0.1",
                "-v",
                "tail",
                "-f",
                str(panes.gemini),
            ]
        )
        self._run_tmux(
            [
                "split-window",
                "-t",
                f"{session_name}:0.2",
                "-v",
                "tail",
                "-f",
                str(panes.chatgpt),
            ]
        )
        self._run_tmux(
            [
                "split-window",
                "-t",
                f"{session_name}:0.0",
                "-v",
                "tail",
                "-f",
                str(panes.operator),
            ]
        )
        self._run_tmux(["select-layout", "-t", f"{session_name}:0", "tiled"])

        return TmuxSession(session_name=session_name, pane_files=panes)

    @staticmethod
    def _run_tmux(args: list[str]) -> None:
        subprocess.run(["tmux", *args], check=True, capture_output=True, text=True)
