from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum


class AgentName(str, Enum):
    CLAUDE = "claude"
    GEMINI = "gemini"
    CHATGPT = "chatgpt"


class EvidenceQuality(str, Enum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


@dataclass(frozen=True)
class SearchHit:
    query: str
    title: str
    url: str
    snippet: str


@dataclass(frozen=True)
class EvidenceItem:
    claim: str
    source_url: str
    source_title: str | None
    support: str
    quality: EvidenceQuality


@dataclass(frozen=True)
class AgentReport:
    agent: AgentName
    round_index: int
    short_answer: str
    final_answer: str
    key_claims: list[str]
    evidence: list[EvidenceItem]
    counterpoints: list[str]
    remaining_uncertainties: list[str]
    confidence: float

    def validate(self) -> None:
        if self.confidence < 0 or self.confidence > 1:
            raise ValueError("confidence must be between 0 and 1")

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class ReviewPlan:
    agent: AgentName
    peer_reports_seen: list[AgentName]
    disagreements: list[str]
    verification_queries: list[str]
