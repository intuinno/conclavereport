from __future__ import annotations

from conclavereport.telegram.router import TelegramCommandRouter, TelegramSessionState


class FakeStore:
    def list_runs(self, limit: int = 20) -> list[dict[str, object]]:
        _ = limit
        return []


class FakeSnapshot:
    run_id = "run_a"
    state = type("State", (), {"value": "running"})()
    stage = type("Stage", (), {"value": "cross_review"})()
    elapsed_seconds = 3.5
    active_tasks = {"claude": "working"}


class FakeManager:
    def __init__(self) -> None:
        self.artifact_store = FakeStore()

    def start_run(self, _request: object) -> str:
        return "run_new"

    def status(self, run_id: str | None, actor_id: str) -> FakeSnapshot:
        _ = (run_id, actor_id)
        return FakeSnapshot()

    def update(self, run_id: str, instruction: str, actor_id: str) -> None:
        _ = (run_id, instruction, actor_id)

    def cancel(self, run_id: str, actor_id: str) -> None:
        _ = (run_id, actor_id)


def test_ask_updates_session() -> None:
    router = TelegramCommandRouter(FakeManager())
    session = TelegramSessionState(active_run_id=None)
    output = router.handle(chat_id=123, text="/ask test question", session=session)
    assert "Run started" in output
    assert session.active_run_id == "run_new"


def test_status_uses_session_run() -> None:
    router = TelegramCommandRouter(FakeManager())
    session = TelegramSessionState(active_run_id="run_new")
    output = router.handle(chat_id=123, text="/status", session=session)
    assert "run_id" in output
