from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_ARTIFACT_DIR = Path.home() / ".conclavereport" / "runs"
DEFAULT_STATE_DIR = Path.home() / ".conclavereport" / "state"
DEFAULT_LOG_DIR = Path.home() / ".conclavereport" / "logs"


def _env_int(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError as exc:
        raise ValueError(f"Environment variable {name} must be an int") from exc


@dataclass(frozen=True)
class ProviderModelConfig:
    claude: str = "claude-sonnet"
    gemini: str = "gemini-2.0-flash"
    chatgpt: str = "gpt-4.1"


@dataclass(frozen=True)
class AppConfig:
    artifact_dir: Path
    state_dir: Path
    log_dir: Path
    max_interview_rounds: int
    max_divergence_rounds: int
    search_results_per_query: int
    provider_models: ProviderModelConfig
    telegram_token: str | None
    telegram_allowlist: set[int]


class ConfigLoader:
    @staticmethod
    def from_env() -> AppConfig:
        artifact_dir = Path(
            os.getenv("CONCLAVE_ARTIFACT_DIR", str(DEFAULT_ARTIFACT_DIR))
        ).expanduser()
        state_dir = Path(os.getenv("CONCLAVE_STATE_DIR", str(DEFAULT_STATE_DIR))).expanduser()
        log_dir = Path(os.getenv("CONCLAVE_LOG_DIR", str(DEFAULT_LOG_DIR))).expanduser()

        max_interview_rounds = _env_int("CONCLAVE_MAX_INTERVIEW_ROUNDS", 3)
        max_divergence_rounds = _env_int("CONCLAVE_MAX_DIVERGENCE_ROUNDS", 2)
        search_results_per_query = _env_int("CONCLAVE_SEARCH_RESULTS_PER_QUERY", 5)

        allowlist_raw = os.getenv("CONCLAVE_TELEGRAM_ALLOWLIST", "").strip()
        allowlist: set[int] = set()
        if allowlist_raw:
            for token in allowlist_raw.split(","):
                stripped = token.strip()
                if stripped:
                    allowlist.add(int(stripped))

        return AppConfig(
            artifact_dir=artifact_dir,
            state_dir=state_dir,
            log_dir=log_dir,
            max_interview_rounds=max_interview_rounds,
            max_divergence_rounds=max_divergence_rounds,
            search_results_per_query=search_results_per_query,
            provider_models=ProviderModelConfig(
                claude=os.getenv("CONCLAVE_MODEL_CLAUDE", "claude-sonnet"),
                gemini=os.getenv("CONCLAVE_MODEL_GEMINI", "gemini-2.0-flash"),
                chatgpt=os.getenv("CONCLAVE_MODEL_CHATGPT", "gpt-4.1"),
            ),
            telegram_token=os.getenv("TELEGRAM_BOT_TOKEN"),
            telegram_allowlist=allowlist,
        )


def ensure_runtime_dirs(config: AppConfig) -> None:
    config.artifact_dir.mkdir(parents=True, exist_ok=True)
    config.state_dir.mkdir(parents=True, exist_ok=True)
    config.log_dir.mkdir(parents=True, exist_ok=True)
