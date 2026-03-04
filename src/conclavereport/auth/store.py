from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from conclavereport.utils.json_io import atomic_write_json, read_json


@dataclass(frozen=True)
class CredentialRecord:
    subscription_token: str | None
    api_key: str | None


class AuthStore:
    def __init__(self, state_dir: Path) -> None:
        self._path = state_dir / "auth.json"

    def get(self, provider: str) -> CredentialRecord:
        payload = read_json(self._path, default={})
        provider_payload = payload.get(provider, {})
        return CredentialRecord(
            subscription_token=provider_payload.get("subscription_token"),
            api_key=provider_payload.get("api_key"),
        )

    def set(self, provider: str, *, mode: str, value: str) -> None:
        payload = read_json(self._path, default={})
        provider_payload = payload.get(provider, {})
        if mode == "subscription":
            provider_payload["subscription_token"] = value
        elif mode == "api-key":
            provider_payload["api_key"] = value
        else:
            raise ValueError(f"unsupported auth mode: {mode}")
        payload[provider] = provider_payload
        atomic_write_json(self._path, payload)
