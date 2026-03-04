from __future__ import annotations

import shlex
from dataclasses import dataclass
from typing import Any

from conclavereport.models.control import EventOrigin
from conclavereport.runtime.manager import RunRequest


@dataclass(frozen=True)
class ParsedCommand:
    name: str
    args: list[str]


class ShellRouter:
    def __init__(self, manager: Any, actor_id: str = "shell:local") -> None:
        self._manager = manager
        self._actor_id = actor_id

    def parse(self, line: str) -> ParsedCommand:
        tokens = shlex.split(line)
        if not tokens:
            return ParsedCommand(name="", args=[])

        command = tokens[0].lower()
        args = tokens[1:]
        known = {"ask", "followup", "history", "status", "update", "cancel", "help", "exit"}
        if command in known:
            return ParsedCommand(name=command, args=args)

        return ParsedCommand(name="ask", args=[line.strip()])

    def handle(self, parsed: ParsedCommand) -> str:
        if parsed.name == "":
            return ""
        if parsed.name == "help":
            return self._help_text()
        if parsed.name == "exit":
            return "EXIT"
        if parsed.name == "ask":
            return self._ask(parsed.args)
        if parsed.name == "followup":
            return self._followup(parsed.args)
        if parsed.name == "history":
            return self._history(parsed.args)
        if parsed.name == "status":
            return self._status(parsed.args)
        if parsed.name == "update":
            return self._update(parsed.args)
        if parsed.name == "cancel":
            return self._cancel(parsed.args)
        return f"Unknown command: {parsed.name}"

    def _ask(self, args: list[str]) -> str:
        if not args:
            return "Usage: ask <question>"
        run_id = self._manager.start_run(
            RunRequest(
                question=" ".join(args),
                origin=EventOrigin.SHELL,
                operator_id=self._actor_id,
                use_tmux=True,
            )
        )
        return f"Run started: {run_id}. Use `status {run_id}` for live progress."

    def _followup(self, args: list[str]) -> str:
        if len(args) < 2:
            return "Usage: followup <run_id> <question>"
        parent_run_id = args[0]
        question = " ".join(args[1:])
        run_id = self._manager.start_run(
            RunRequest(
                question=question,
                origin=EventOrigin.SHELL,
                operator_id=self._actor_id,
                parent_run_id=parent_run_id,
                use_tmux=True,
            )
        )
        return f"Follow-up run started: {run_id} (parent: {parent_run_id})."

    def _history(self, args: list[str]) -> str:
        limit = 10
        if args and args[0] == "--limit" and len(args) >= 2:
            limit = max(1, int(args[1]))
        runs = self._manager.artifact_store.list_runs(limit=limit)
        if not runs:
            return "No runs found."
        lines = ["Run history:"]
        for item in runs:
            lines.append(
                f"- {item['run_id']} | {item['state']} | "
                f"{item.get('started_at')} | {item['initial_question']}"
            )
        return "\n".join(lines)

    def _status(self, args: list[str]) -> str:
        run_id = args[0] if args else None
        snapshot = self._manager.status(run_id=run_id, actor_id=self._actor_id)
        lines = [
            f"run_id: {snapshot.run_id}",
            f"state: {snapshot.state.value}",
            f"stage: {snapshot.stage.value}",
            f"elapsed_seconds: {snapshot.elapsed_seconds}",
        ]
        if snapshot.active_tasks:
            lines.append("active_tasks:")
            for agent, status in snapshot.active_tasks.items():
                lines.append(f"- {agent}: {status}")
        return "\n".join(lines)

    def _update(self, args: list[str]) -> str:
        if len(args) < 2:
            return "Usage: update <run_id> <instruction>"
        run_id = args[0]
        instruction = " ".join(args[1:])
        self._manager.update(run_id=run_id, instruction=instruction, actor_id=self._actor_id)
        return f"Update queued for {run_id}."

    def _cancel(self, args: list[str]) -> str:
        if len(args) != 1:
            return "Usage: cancel <run_id>"
        run_id = args[0]
        self._manager.cancel(run_id=run_id, actor_id=self._actor_id)
        return f"Cancel requested for {run_id}."

    @staticmethod
    def _help_text() -> str:
        return (
            "Commands:\n"
            "- ask <question>\n"
            "- followup <run_id> <question>\n"
            "- history [--limit N]\n"
            "- status [run_id]\n"
            "- update <run_id> <instruction>\n"
            "- cancel <run_id>\n"
            "- help\n"
            "- exit"
        )
