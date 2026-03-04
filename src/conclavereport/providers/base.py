from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from conclavereport.auth.service import ProviderAuthStatus
from conclavereport.models.report import AgentName


@dataclass(frozen=True)
class ProviderHealth:
    provider: AgentName
    auth_ok: bool
    models_available: bool
    latency_ms: int
    error_message: str | None


@dataclass(frozen=True)
class PromptEnvelope:
    system_prompt: str
    user_prompt: str
    temperature: float = 0.2
    max_tokens: int = 1200


class ProviderAdapter(Protocol):
    def name(self) -> AgentName: ...

    def auth_status(self) -> ProviderAuthStatus: ...

    def health_check(self) -> ProviderHealth: ...

    def generate(self, prompt: PromptEnvelope) -> str: ...
