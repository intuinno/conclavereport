from __future__ import annotations

import hashlib
from dataclasses import dataclass

from conclavereport.auth.service import AuthService, ProviderAuthStatus
from conclavereport.models.report import AgentName
from conclavereport.providers.base import PromptEnvelope, ProviderAdapter, ProviderHealth


@dataclass
class SimulatedProviderAdapter(ProviderAdapter):
    provider: AgentName
    auth_service: AuthService

    def name(self) -> AgentName:
        return self.provider

    def auth_status(self) -> ProviderAuthStatus:
        return self.auth_service.status_for_provider(self.provider.value)

    def health_check(self) -> ProviderHealth:
        status = self.auth_status()
        return ProviderHealth(
            provider=self.provider,
            auth_ok=status.ready,
            models_available=True,
            latency_ms=30,
            error_message=None if status.ready else status.message,
        )

    def generate(self, prompt: PromptEnvelope) -> str:
        status = self.auth_status()
        if not status.ready:
            raise RuntimeError(f"{self.provider.value} is not authenticated")
        # Deterministic synthesis for repeatable tests and snapshots.
        digest = hashlib.sha1(prompt.user_prompt.encode("utf-8")).hexdigest()[:8]
        return (
            f"{self.provider.value.upper()} analysis ({digest}): "
            f"{prompt.user_prompt.strip()} | mode={status.effective_mode}"
        )
