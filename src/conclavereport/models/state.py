from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class RunState(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    PAUSED = "paused"
    CANCELED = "canceled"
    COMPLETED = "completed"
    FAILED = "failed"


class RunStage(str, Enum):
    INTAKE = "intake"
    INTERVIEW = "interview"
    INITIAL_RESEARCH = "initial_research"
    CROSS_REVIEW = "cross_review"
    ADJUDICATION = "adjudication"
    RENDER = "render"
    PERSIST = "persist"


@dataclass(frozen=True)
class StageStatus:
    run_id: str
    state: RunState
    stage: RunStage
    elapsed_seconds: float
