from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum

from conclavereport.models.report import AgentName


class AdjudicationStatus(str, Enum):
    UNANIMOUS = "unanimous"
    MAJORITY = "majority"
    DIVERGED = "diverged"


@dataclass(frozen=True)
class AdjudicationResult:
    status: AdjudicationStatus
    majority_agents: list[AgentName]
    minority_agents: list[AgentName]
    rationale: str
    consensus_answer: str | None

    def validate(self) -> None:
        if self.status == AdjudicationStatus.UNANIMOUS:
            if set(self.majority_agents) != {AgentName.CLAUDE, AgentName.GEMINI, AgentName.CHATGPT}:
                raise ValueError("unanimous majority_agents must include all agents")
            if self.minority_agents:
                raise ValueError("unanimous cannot have minority agents")
        if self.status == AdjudicationStatus.MAJORITY:
            if len(self.majority_agents) != 2 or len(self.minority_agents) != 1:
                raise ValueError("majority requires 2 majority and 1 minority agent")
        if self.status == AdjudicationStatus.DIVERGED:
            if self.majority_agents or self.minority_agents:
                raise ValueError("diverged cannot include majority/minority agent lists")

    def to_dict(self) -> dict[str, object]:
        return asdict(self)
