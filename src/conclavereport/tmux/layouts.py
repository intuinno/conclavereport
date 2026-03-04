from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PaneFiles:
    orchestrator: Path
    claude: Path
    gemini: Path
    chatgpt: Path
    operator: Path


def pane_files_for_run(log_dir: Path, run_id: str) -> PaneFiles:
    run_dir = log_dir / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    return PaneFiles(
        orchestrator=run_dir / "orchestrator.log",
        claude=run_dir / "claude.log",
        gemini=run_dir / "gemini.log",
        chatgpt=run_dir / "chatgpt.log",
        operator=run_dir / "operator.log",
    )
