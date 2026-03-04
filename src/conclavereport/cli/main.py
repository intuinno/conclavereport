from __future__ import annotations

import platform
import shutil
import sys
from pathlib import Path
from typing import Annotated

import typer

from conclavereport.cli.auth import app as auth_app
from conclavereport.cli.config import app as config_app
from conclavereport.cli.telegram import app as telegram_app
from conclavereport.config import ConfigLoader, ensure_runtime_dirs
from conclavereport.models.control import EventOrigin
from conclavereport.runtime.container import get_manager
from conclavereport.runtime.manager import RunRequest

app = typer.Typer(help="ConclaveReport command line")
app.add_typer(auth_app, name="auth")
app.add_typer(telegram_app, name="telegram")
app.add_typer(config_app, name="config")


@app.command("run")
def run(
    question: Annotated[str | None, typer.Argument(help="Question to research")] = None,
    json_out: Annotated[
        str | None, typer.Option("--json-out", help="Artifact JSON output path")
    ] = None,
    markdown_out: Annotated[
        str | None, typer.Option("--markdown-out", help="Markdown output path")
    ] = None,
    max_interview_rounds: Annotated[int | None, typer.Option("--max-interview-rounds")] = None,
    max_divergence_rounds: Annotated[int | None, typer.Option("--max-divergence-rounds")] = None,
    parent_run_id: Annotated[str | None, typer.Option("--parent-run-id")] = None,
) -> None:
    if question is None:
        question = typer.prompt("Question")

    manager = get_manager()
    # Overrides are currently accepted for API parity but use global configuration.
    _ = (max_interview_rounds, max_divergence_rounds)

    run_id = manager.start_run(
        RunRequest(
            question=question,
            parent_run_id=parent_run_id,
            origin=EventOrigin.CLI,
            operator_id="cli:local",
            json_out=None if json_out is None else Path(json_out),
            markdown_out=None if markdown_out is None else Path(markdown_out),
            use_tmux=False,
        )
    )
    result = manager.wait(run_id)

    typer.echo(result.markdown)
    typer.echo(f"run_id: {run_id}")
    typer.echo(f"artifact: {result.persisted.artifact_path}")
    typer.echo(f"markdown: {result.persisted.markdown_path}")

    if result.convergence_exhausted:
        raise typer.Exit(code=2)
    if result.artifact.state.value in {"failed", "canceled"}:
        raise typer.Exit(code=1)


@app.command("doctor")
def doctor() -> None:
    config = ConfigLoader.from_env()
    ensure_runtime_dirs(config)
    manager = get_manager()

    checks: list[tuple[str, bool, str]] = []
    checks.append(("python>=3.10", sys.version_info >= (3, 10), platform.python_version()))
    checks.append(("artifact_dir_writable", config.artifact_dir.exists(), str(config.artifact_dir)))
    checks.append(("tmux_available", shutil.which("tmux") is not None, "optional but recommended"))
    checks.append(
        (
            "telegram_token",
            config.telegram_token is not None,
            "optional unless running telegram service",
        )
    )

    for status in manager.auth_service.status():
        checks.append((f"auth_{status.provider}", status.ready, status.message))

    failed = False
    for name, ok, detail in checks:
        marker = "OK" if ok else "WARN"
        typer.echo(f"[{marker}] {name}: {detail}")
        if name.startswith("auth_") and not ok:
            failed = True
    if failed:
        raise typer.Exit(code=1)


def main() -> None:
    app()


if __name__ == "__main__":
    main()
