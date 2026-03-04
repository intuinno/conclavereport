from __future__ import annotations

import pytest

from conclavereport.models.state import RunStage, RunState
from conclavereport.runtime.errors import ValidationError
from conclavereport.runtime.state_machine import RunStateMachine


def test_valid_state_transitions() -> None:
    machine = RunStateMachine(run_id="run_test")
    machine.transition_state(RunState.RUNNING)
    machine.transition_state(RunState.PAUSED)
    machine.transition_state(RunState.RUNNING)
    machine.transition_state(RunState.COMPLETED)
    assert machine.state == RunState.COMPLETED


def test_invalid_state_transition_rejected() -> None:
    machine = RunStateMachine(run_id="run_test")
    with pytest.raises(ValidationError):
        machine.transition_state(RunState.COMPLETED)


def test_stage_loop_transitions_are_supported() -> None:
    machine = RunStateMachine(run_id="run_test")
    machine.transition_stage(RunStage.INTERVIEW)
    machine.transition_stage(RunStage.INITIAL_RESEARCH)
    machine.transition_stage(RunStage.CROSS_REVIEW)
    machine.transition_stage(RunStage.ADJUDICATION)
    machine.transition_stage(RunStage.CROSS_REVIEW)
    machine.transition_stage(RunStage.ADJUDICATION)
    machine.transition_stage(RunStage.RENDER)
    machine.transition_stage(RunStage.PERSIST)
    assert machine.stage == RunStage.PERSIST


def test_invalid_stage_jump_rejected() -> None:
    machine = RunStateMachine(run_id="run_test")
    with pytest.raises(ValidationError):
        machine.transition_stage(RunStage.RENDER)
