from __future__ import annotations

from pathlib import Path

import typer

from conclavereport.config import ConfigLoader
from conclavereport.runtime.container import get_manager
from conclavereport.telegram.bot import TelegramGateway

app = typer.Typer(help="Telegram bot service commands")


@app.command("serve")
def serve(
    dry_run: bool = typer.Option(False, "--dry-run", help="Validate configuration and exit"),
) -> None:
    config = ConfigLoader.from_env()
    manager = get_manager()
    gateway = TelegramGateway(config, manager)
    gateway.serve(dry_run=dry_run)


@app.command("status")
def status() -> None:
    config = ConfigLoader.from_env()
    state_path = Path(config.state_dir) / "telegram_state.json"
    state = TelegramGateway.load_state(state_path)
    token_status = "configured" if config.telegram_token else "missing"

    typer.echo(f"token: {token_status}")
    typer.echo(f"last_update_id: {state.last_update_id}")
    typer.echo(f"sessions: {len(state.sessions)}")
    for chat_id, session in sorted(state.sessions.items()):
        typer.echo(f"- chat_id={chat_id} active_run_id={session.get('active_run_id')}")
