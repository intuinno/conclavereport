from __future__ import annotations

import typer

from conclavereport.runtime.container import get_manager

app = typer.Typer(help="Authentication commands")


@app.command("login")
def login(
    provider: str = typer.Argument(..., help="claude|gemini|chatgpt|all"),
    mode: str = typer.Option("subscription", "--mode", help="subscription|api-key|auto"),
) -> None:
    manager = get_manager()
    if mode == "auto":
        mode = "subscription"
    statuses = manager.auth_service.login(provider=provider, mode=mode)
    for status in statuses:
        ready = "ready" if status.ready else "missing"
        typer.echo(
            f"{status.provider}: {ready} "
            f"mode={status.effective_mode} "
            f"model={status.model_id} "
            f"msg={status.message}"
        )


@app.command("status")
def status() -> None:
    manager = get_manager()
    statuses = manager.auth_service.status()
    for item in statuses:
        readiness = "ready" if item.ready else "missing"
        typer.echo(
            f"{item.provider}: {readiness} "
            f"mode={item.effective_mode} "
            f"model={item.model_id} "
            f"msg={item.message}"
        )
