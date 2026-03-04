from __future__ import annotations

from dataclasses import dataclass

from conclavereport.shell.router import ShellRouter


@dataclass
class FakeStore:
    def list_runs(self, limit: int = 20) -> list[dict[str, object]]:
        _ = limit
        return [
            {
                "run_id": "run_1",
                "state": "completed",
                "started_at": "2026-01-01",
                "initial_question": "Q",
            }
        ]


@dataclass
class FakeSnapshot:
    run_id: str = "run_1"
    state: object = type("State", (), {"value": "running"})()
    stage: object = type("Stage", (), {"value": "interview"})()
    elapsed_seconds: float = 1.23
    active_tasks: dict[str, str] = None  # type: ignore[assignment]
    retries: dict[str, int] = None  # type: ignore[assignment]
    timeout_flags: dict[str, bool] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.active_tasks is None:
            self.active_tasks = {"claude": "working"}
        if self.retries is None:
            self.retries = {}
        if self.timeout_flags is None:
            self.timeout_flags = {}


class FakeManager:
    def __init__(self) -> None:
        self.artifact_store = FakeStore()
        self.last_update: tuple[str, str, str] | None = None

    def start_run(self, _request: object) -> str:
        return "run_abc"

    def status(self, run_id: str | None, actor_id: str) -> FakeSnapshot:
        _ = (run_id, actor_id)
        return FakeSnapshot()

    def update(self, run_id: str, instruction: str, actor_id: str) -> None:
        self.last_update = (run_id, instruction, actor_id)

    def cancel(self, run_id: str, actor_id: str) -> None:
        self.last_update = (run_id, "cancel", actor_id)


def test_unknown_line_routes_to_ask() -> None:
    router = ShellRouter(FakeManager())
    parsed = router.parse("What is inflation outlook?")
    assert parsed.name == "ask"


def test_history_command_output() -> None:
    router = ShellRouter(FakeManager())
    output = router.handle(router.parse("history"))
    assert "Run history" in output


def test_update_command_calls_manager() -> None:
    manager = FakeManager()
    router = ShellRouter(manager)
    output = router.handle(router.parse("update run_1 narrow scope"))
    assert "Update queued" in output
    assert manager.last_update == ("run_1", "narrow scope", "shell:local")
