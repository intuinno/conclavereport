from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from conclavereport.models.control import EventOrigin
from conclavereport.runtime.manager import RunRequest


@dataclass
class TelegramSessionState:
    active_run_id: str | None = None


class TelegramCommandRouter:
    def __init__(self, manager: Any) -> None:
        self._manager = manager

    def handle(
        self,
        *,
        chat_id: int,
        text: str,
        session: TelegramSessionState,
    ) -> str:
        if not text:
            return "Empty message. Use /help for command usage."

        if not text.startswith("/"):
            started_run_id = self._manager.start_run(
                RunRequest(
                    question=text,
                    origin=EventOrigin.TELEGRAM,
                    operator_id=f"telegram:{chat_id}",
                    use_tmux=False,
                )
            )
            session.active_run_id = started_run_id
            return f"Run started: {started_run_id}. Use /status {started_run_id}."

        tokens = text.split()
        command = tokens[0].lower()
        args = tokens[1:]

        if command in {"/start", "/help"}:
            return self._help_text()
        if command == "/ask":
            if not args:
                return "Usage: /ask <question>"
            started_run_id = self._manager.start_run(
                RunRequest(
                    question=" ".join(args),
                    origin=EventOrigin.TELEGRAM,
                    operator_id=f"telegram:{chat_id}",
                    use_tmux=False,
                )
            )
            session.active_run_id = started_run_id
            return f"Run started: {started_run_id}."
        if command == "/followup":
            if len(args) < 2:
                return "Usage: /followup <run_id> <question>"
            parent_run_id = args[0]
            started_run_id = self._manager.start_run(
                RunRequest(
                    question=" ".join(args[1:]),
                    parent_run_id=parent_run_id,
                    origin=EventOrigin.TELEGRAM,
                    operator_id=f"telegram:{chat_id}",
                    use_tmux=False,
                )
            )
            session.active_run_id = started_run_id
            return f"Follow-up run started: {started_run_id} (parent: {parent_run_id})."
        if command == "/history":
            limit = int(args[0]) if args else 10
            runs = self._manager.artifact_store.list_runs(limit=limit)
            if not runs:
                return "No runs found."
            lines = ["Run history:"]
            for item in runs:
                lines.append(f"{item['run_id']} | {item['state']} | {item.get('started_at')}")
            return "\n".join(lines)
        if command == "/status":
            target_run_id = args[0] if args else session.active_run_id
            if target_run_id is None:
                return "No active run for this chat."
            snapshot = self._manager.status(
                run_id=target_run_id,
                actor_id=f"telegram:{chat_id}",
            )
            lines = [
                f"run_id: {snapshot.run_id}",
                f"state: {snapshot.state.value}",
                f"stage: {snapshot.stage.value}",
                f"elapsed: {snapshot.elapsed_seconds}s",
            ]
            for agent, status in snapshot.active_tasks.items():
                lines.append(f"{agent}: {status}")
            return "\n".join(lines)
        if command == "/update":
            if len(args) < 2:
                return "Usage: /update <run_id> <instruction>"
            target_run_id = args[0]
            instruction = " ".join(args[1:])
            self._manager.update(
                run_id=target_run_id,
                instruction=instruction,
                actor_id=f"telegram:{chat_id}",
            )
            return f"Update queued for {target_run_id}."
        if command == "/cancel":
            if len(args) != 1:
                return "Usage: /cancel <run_id>"
            target_run_id = args[0]
            self._manager.cancel(run_id=target_run_id, actor_id=f"telegram:{chat_id}")
            return f"Cancel requested for {target_run_id}."

        return "Unknown command. Use /help for usage."

    @staticmethod
    def _help_text() -> str:
        return (
            "Commands:\n"
            "/ask <question>\n"
            "/followup <run_id> <question>\n"
            "/history [limit]\n"
            "/status [run_id]\n"
            "/update <run_id> <instruction>\n"
            "/cancel <run_id>"
        )
