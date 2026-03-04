from __future__ import annotations

import os
from pathlib import Path

import pytest

from conclavereport.config import ConfigLoader, ensure_runtime_dirs
from conclavereport.models.control import EventOrigin
from conclavereport.runtime.manager import RunManager, RunRequest


def test_run_manager_executes_pipeline(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CONCLAVE_ARTIFACT_DIR", str(tmp_path / "artifacts"))
    monkeypatch.setenv("CONCLAVE_STATE_DIR", str(tmp_path / "state"))
    monkeypatch.setenv("CONCLAVE_LOG_DIR", str(tmp_path / "logs"))
    monkeypatch.setenv("CONCLAVE_DISABLE_WEB_SEARCH", "1")
    monkeypatch.setenv("CLAUDE_SESSION_TOKEN", "token")
    monkeypatch.setenv("GEMINI_SESSION_TOKEN", "token")
    monkeypatch.setenv("CHATGPT_SESSION_TOKEN", "token")

    config = ConfigLoader.from_env()
    ensure_runtime_dirs(config)
    manager = RunManager(config)

    run_id = manager.start_run(
        RunRequest(
            question="Will battery prices decrease by 2030?",
            origin=EventOrigin.CLI,
            operator_id="cli:test",
            use_tmux=False,
        )
    )
    result = manager.wait(run_id)

    assert result.artifact.run_id == run_id
    assert result.artifact.final_output is not None
    assert result.persisted.artifact_path.exists()
    assert result.persisted.markdown_path.exists()

    artifact_text = result.persisted.artifact_path.read_text(encoding="utf-8")
    assert "interface_events" in artifact_text

    for name in [
        "CONCLAVE_ARTIFACT_DIR",
        "CONCLAVE_STATE_DIR",
        "CONCLAVE_LOG_DIR",
        "CONCLAVE_DISABLE_WEB_SEARCH",
        "CLAUDE_SESSION_TOKEN",
        "GEMINI_SESSION_TOKEN",
        "CHATGPT_SESSION_TOKEN",
    ]:
        os.environ.pop(name, None)
