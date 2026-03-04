from __future__ import annotations

from dataclasses import dataclass

from conclavereport.models.state import RunStage, RunState
from conclavereport.runtime.errors import ValidationError

ALLOWED_STATE_TRANSITIONS: dict[RunState, set[RunState]] = {
    RunState.QUEUED: {RunState.RUNNING, RunState.CANCELED, RunState.FAILED},
    RunState.RUNNING: {
        RunState.PAUSED,
        RunState.CANCELED,
        RunState.COMPLETED,
        RunState.FAILED,
    },
    RunState.PAUSED: {RunState.RUNNING, RunState.CANCELED, RunState.FAILED},
    RunState.CANCELED: set(),
    RunState.COMPLETED: set(),
    RunState.FAILED: set(),
}

ALLOWED_STAGE_TRANSITIONS: dict[RunStage, set[RunStage]] = {
    RunStage.INTAKE: {RunStage.INTERVIEW, RunStage.PERSIST},
    RunStage.INTERVIEW: {RunStage.INITIAL_RESEARCH, RunStage.PERSIST},
    RunStage.INITIAL_RESEARCH: {RunStage.CROSS_REVIEW, RunStage.PERSIST},
    RunStage.CROSS_REVIEW: {RunStage.ADJUDICATION, RunStage.PERSIST},
    RunStage.ADJUDICATION: {RunStage.CROSS_REVIEW, RunStage.RENDER, RunStage.PERSIST},
    RunStage.RENDER: {RunStage.PERSIST},
    RunStage.PERSIST: set(),
}


@dataclass
class RunStateMachine:
    run_id: str
    state: RunState = RunState.QUEUED
    stage: RunStage = RunStage.INTAKE

    def transition_state(self, target: RunState) -> None:
        if target not in ALLOWED_STATE_TRANSITIONS[self.state]:
            raise ValidationError(
                f"invalid state transition for {self.run_id}: {self.state.value} -> {target.value}"
            )
        self.state = target

    def transition_stage(self, target: RunStage) -> None:
        if target not in ALLOWED_STAGE_TRANSITIONS[self.stage]:
            raise ValidationError(
                f"invalid stage transition for {self.run_id}: {self.stage.value} -> {target.value}"
            )
        self.stage = target

    def mark_failed(self) -> None:
        if self.state in {RunState.COMPLETED, RunState.CANCELED, RunState.FAILED}:
            return
        if self.state == RunState.QUEUED:
            self.state = RunState.FAILED
            return
        self.transition_state(RunState.FAILED)

    def mark_canceled(self) -> None:
        if self.state in {RunState.CANCELED, RunState.COMPLETED, RunState.FAILED}:
            return
        self.transition_state(RunState.CANCELED)
