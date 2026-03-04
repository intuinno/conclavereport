from __future__ import annotations

import getpass
import os
from dataclasses import dataclass

from conclavereport.auth.store import AuthStore

PROVIDERS = ("claude", "gemini", "chatgpt")


@dataclass(frozen=True)
class ProviderAuthStatus:
    provider: str
    ready: bool
    effective_mode: str
    model_id: str
    message: str


class AuthService:
    def __init__(self, store: AuthStore, model_map: dict[str, str]) -> None:
        self._store = store
        self._model_map = model_map

    def login(
        self,
        provider: str,
        mode: str,
        *,
        token: str | None = None,
    ) -> list[ProviderAuthStatus]:
        targets = PROVIDERS if provider == "all" else (provider,)
        statuses: list[ProviderAuthStatus] = []
        for target in targets:
            value = token
            if value is None:
                prompt = f"Enter {mode} credential for {target}: "
                value = getpass.getpass(prompt)
            assert value is not None
            self._store.set(target, mode=mode, value=value)
            statuses.append(self.status_for_provider(target))
        return statuses

    def status_for_provider(self, provider: str) -> ProviderAuthStatus:
        creds = self._store.get(provider)

        env_subscription = os.getenv(f"{provider.upper()}_SESSION_TOKEN")
        env_api_key = os.getenv(f"{provider.upper()}_API_KEY")

        subscription_token = env_subscription or creds.subscription_token
        api_key = env_api_key or creds.api_key

        if subscription_token:
            return ProviderAuthStatus(
                provider=provider,
                ready=True,
                effective_mode="subscription",
                model_id=self._model_map[provider],
                message="subscription auth available",
            )
        if api_key:
            return ProviderAuthStatus(
                provider=provider,
                ready=True,
                effective_mode="api-key",
                model_id=self._model_map[provider],
                message="fallback API key auth available",
            )

        return ProviderAuthStatus(
            provider=provider,
            ready=False,
            effective_mode="none",
            model_id=self._model_map[provider],
            message="missing credentials",
        )

    def status(self) -> list[ProviderAuthStatus]:
        return [self.status_for_provider(provider) for provider in PROVIDERS]
