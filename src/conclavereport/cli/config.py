from __future__ import annotations

import json

import typer

from conclavereport.config import ConfigLoader

app = typer.Typer(help="Configuration commands")


@app.command("show")
def show() -> None:
    config = ConfigLoader.from_env()
    payload = {
        "artifact_dir": str(config.artifact_dir),
        "state_dir": str(config.state_dir),
        "log_dir": str(config.log_dir),
        "max_interview_rounds": config.max_interview_rounds,
        "max_divergence_rounds": config.max_divergence_rounds,
        "search_results_per_query": config.search_results_per_query,
        "provider_models": {
            "claude": config.provider_models.claude,
            "gemini": config.provider_models.gemini,
            "chatgpt": config.provider_models.chatgpt,
        },
        "telegram_token_configured": config.telegram_token is not None,
        "telegram_allowlist": sorted(config.telegram_allowlist),
    }
    typer.echo(json.dumps(payload, indent=2, sort_keys=True))
