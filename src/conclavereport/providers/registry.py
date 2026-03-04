from __future__ import annotations

from conclavereport.auth.service import AuthService
from conclavereport.models.report import AgentName
from conclavereport.providers.base import ProviderAdapter
from conclavereport.providers.simulated import SimulatedProviderAdapter


class ProviderRegistry:
    def __init__(self, auth_service: AuthService) -> None:
        self._providers: dict[AgentName, ProviderAdapter] = {
            AgentName.CLAUDE: SimulatedProviderAdapter(AgentName.CLAUDE, auth_service),
            AgentName.GEMINI: SimulatedProviderAdapter(AgentName.GEMINI, auth_service),
            AgentName.CHATGPT: SimulatedProviderAdapter(AgentName.CHATGPT, auth_service),
        }

    def get(self, agent: AgentName) -> ProviderAdapter:
        return self._providers[agent]

    def all(self) -> list[ProviderAdapter]:
        return [self._providers[agent] for agent in AgentName]
