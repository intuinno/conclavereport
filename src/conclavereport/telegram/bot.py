from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, cast
from urllib import parse, request

from conclavereport.config import AppConfig
from conclavereport.runtime.manager import RunManager
from conclavereport.telegram.router import TelegramCommandRouter, TelegramSessionState
from conclavereport.telegram.security import is_chat_authorized
from conclavereport.utils.json_io import atomic_write_json, read_json


@dataclass
class TelegramGatewayState:
    last_update_id: int
    sessions: dict[str, dict[str, str | None]]


class TelegramGateway:
    def __init__(self, config: AppConfig, manager: RunManager) -> None:
        if not config.telegram_token:
            raise RuntimeError("TELEGRAM_BOT_TOKEN is not set")
        self._config = config
        self._manager = manager
        self._router = TelegramCommandRouter(manager)
        self._state_path = config.state_dir / "telegram_state.json"
        self._state = self.load_state(self._state_path)

    @staticmethod
    def load_state(path: Path) -> TelegramGatewayState:
        payload = read_json(path, default={})
        return TelegramGatewayState(
            last_update_id=int(payload.get("last_update_id", 0)),
            sessions=dict(payload.get("sessions", {})),
        )

    def save_state(self) -> None:
        atomic_write_json(
            self._state_path,
            {
                "last_update_id": self._state.last_update_id,
                "sessions": self._state.sessions,
            },
        )

    def serve(self, *, dry_run: bool = False, poll_seconds: int = 30) -> None:
        if dry_run:
            print("telegram gateway dry run: configuration is valid")
            return

        while True:
            updates = self._get_updates(
                offset=self._state.last_update_id + 1,
                timeout_seconds=poll_seconds,
            )
            for update in updates:
                self._process_update(update)
            time.sleep(0.2)

    def _process_update(self, update: dict[str, Any]) -> None:
        update_id = int(update.get("update_id", 0))
        if update_id <= self._state.last_update_id:
            return

        message = update.get("message") or update.get("edited_message")
        if not isinstance(message, dict):
            self._state.last_update_id = update_id
            self.save_state()
            return

        chat = message.get("chat", {})
        chat_id = int(chat.get("id"))

        if not is_chat_authorized(chat_id, self._config.telegram_allowlist):
            self._send_message(chat_id, "Unauthorized chat.")
            self._state.last_update_id = update_id
            self.save_state()
            return

        text = str(message.get("text", "")).strip()
        session_raw = self._state.sessions.get(str(chat_id), {"active_run_id": None})
        session = TelegramSessionState(active_run_id=session_raw.get("active_run_id"))

        try:
            response = self._router.handle(chat_id=chat_id, text=text, session=session)
        except Exception as exc:  # noqa: BLE001
            response = f"Command failed: {exc}"

        self._send_message(chat_id, response)

        self._state.sessions[str(chat_id)] = {"active_run_id": session.active_run_id}
        self._state.last_update_id = update_id
        self.save_state()

    def _get_updates(self, *, offset: int, timeout_seconds: int) -> list[dict[str, Any]]:
        payload = {
            "offset": offset,
            "timeout": timeout_seconds,
            "allowed_updates": json.dumps(["message", "edited_message"]),
        }
        data = self._api_call("getUpdates", payload)
        result = data.get("result", [])
        if not isinstance(result, list):
            return []
        return [item for item in result if isinstance(item, dict)]

    def _send_message(self, chat_id: int, text: str) -> None:
        max_len = 3900
        chunks = [text[i : i + max_len] for i in range(0, len(text), max_len)] or [""]
        for chunk in chunks:
            self._api_call(
                "sendMessage",
                {
                    "chat_id": chat_id,
                    "text": chunk,
                    "disable_web_page_preview": "true",
                },
            )

    def _api_call(self, method: str, payload: dict[str, Any]) -> dict[str, Any]:
        token = self._config.telegram_token
        assert token is not None
        endpoint = f"https://api.telegram.org/bot{token}/{method}"
        encoded = parse.urlencode(payload).encode("utf-8")
        req = request.Request(endpoint, data=encoded, method="POST")
        with request.urlopen(req, timeout=40) as response:  # noqa: S310
            body = response.read().decode("utf-8")
        parsed = json.loads(body)
        if not isinstance(parsed, dict):
            raise RuntimeError(f"invalid telegram API response for {method}")
        if not parsed.get("ok", False):
            raise RuntimeError(f"telegram API error for {method}: {parsed}")
        return cast(dict[str, Any], parsed)
