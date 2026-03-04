from __future__ import annotations

import os
import subprocess
import sys
from collections.abc import Mapping
from pathlib import Path

import pytest


def _base_env(tmp_path: Path) -> dict[str, str]:
    return {
        "CONCLAVE_ARTIFACT_DIR": str(tmp_path / "artifacts"),
        "CONCLAVE_STATE_DIR": str(tmp_path / "state"),
        "CONCLAVE_LOG_DIR": str(tmp_path / "logs"),
        "CONCLAVE_DISABLE_WEB_SEARCH": "1",
        "CLAUDE_SESSION_TOKEN": "test",
        "GEMINI_SESSION_TOKEN": "test",
        "CHATGPT_SESSION_TOKEN": "test",
        "TELEGRAM_BOT_TOKEN": "dummy",
    }


def _run_cli(args: list[str], env: Mapping[str, str]) -> subprocess.CompletedProcess[str]:
    cmd = [sys.executable, "-m", "conclavereport.cli.main", *args]
    merged_env = os.environ.copy()
    merged_env.update(env)
    return subprocess.run(cmd, check=False, text=True, capture_output=True, env=merged_env)


@pytest.mark.parametrize(
    ("args", "expect_code", "expect_text"),
    [
        (["doctor"], 0, "python>=3.10"),
        (["auth", "status"], 0, "claude:"),
        (["config", "show"], 0, "max_divergence_rounds"),
        (["telegram", "status"], 0, "last_update_id"),
        (["telegram", "serve", "--dry-run"], 0, "dry run"),
    ],
)
def test_release_gate_commands(
    tmp_path: Path,
    args: list[str],
    expect_code: int,
    expect_text: str,
) -> None:
    base_env = _base_env(tmp_path)

    result = _run_cli(args, env=base_env)
    assert result.returncode == expect_code, result.stderr
    assert expect_text in (result.stdout + result.stderr)


@pytest.mark.parametrize(
    "question",
    [
        "Will EV battery costs decline by 2030?",
        "Compared with 2024, will US inflation be lower by year-end 2026?",
    ],
)
def test_one_shot_run_writes_artifacts(
    tmp_path: Path,
    question: str,
) -> None:
    base_env = _base_env(tmp_path)

    json_out = tmp_path / "exports" / "run.json"
    md_out = tmp_path / "exports" / "final.md"
    result = _run_cli(
        [
            "run",
            question,
            "--json-out",
            str(json_out),
            "--markdown-out",
            str(md_out),
        ],
        env=base_env,
    )

    assert result.returncode == 0, result.stderr
    assert "run_id:" in result.stdout
    assert json_out.exists()
    assert md_out.exists()

    artifact_text = json_out.read_text(encoding="utf-8")
    assert '"interface_events"' in artifact_text
    assert '"control_events"' in artifact_text


def test_followup_lineage_and_history(tmp_path: Path) -> None:
    base_env = _base_env(tmp_path)

    parent_json = tmp_path / "exports" / "parent.json"
    parent_md = tmp_path / "exports" / "parent.md"
    parent = _run_cli(
        [
            "run",
            "Will EV battery costs decline by 2030?",
            "--json-out",
            str(parent_json),
            "--markdown-out",
            str(parent_md),
        ],
        env=base_env,
    )
    assert parent.returncode == 0, parent.stderr

    parent_run_id = ""
    for line in parent.stdout.splitlines():
        if line.startswith("run_id:"):
            parent_run_id = line.split(":", 1)[1].strip()
            break
    assert parent_run_id

    child_json = tmp_path / "exports" / "child.json"
    child_md = tmp_path / "exports" / "child.md"
    child = _run_cli(
        [
            "run",
            "What changed since the previous run?",
            "--parent-run-id",
            parent_run_id,
            "--json-out",
            str(child_json),
            "--markdown-out",
            str(child_md),
        ],
        env=base_env,
    )
    assert child.returncode == 0, child.stderr

    child_artifact_text = child_json.read_text(encoding="utf-8")
    assert f'"parent_run_id": "{parent_run_id}"' in child_artifact_text

    status = _run_cli(["telegram", "status"], env=base_env)
    assert status.returncode == 0
    assert "sessions:" in status.stdout
