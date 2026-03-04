from __future__ import annotations

from conclavereport.config import ConfigLoader, ensure_runtime_dirs
from conclavereport.runtime.manager import RunManager

_MANAGER: RunManager | None = None


def get_manager() -> RunManager:
    global _MANAGER
    if _MANAGER is None:
        config = ConfigLoader.from_env()
        ensure_runtime_dirs(config)
        _MANAGER = RunManager(config)
    return _MANAGER


def reset_manager() -> None:
    global _MANAGER
    _MANAGER = None
