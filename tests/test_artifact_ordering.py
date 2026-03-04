from __future__ import annotations

from conclavereport.models.artifact import RunArtifact
from conclavereport.models.state import RunState


def test_artifact_key_order_stable() -> None:
    artifact = RunArtifact(
        schema_version="1.0",
        run_id="run_test",
        parent_run_id=None,
        origin="cli",
        operator_id="cli:local",
        started_at="2026-01-01T00:00:00+00:00",
        finished_at=None,
        state=RunState.QUEUED,
        initial_question="Question",
    )

    keys = list(artifact.to_dict().keys())
    assert keys == [
        "schema_version",
        "run_id",
        "parent_run_id",
        "origin",
        "operator_id",
        "started_at",
        "finished_at",
        "state",
        "initial_question",
        "interview_history",
        "final_interview_decision",
        "reports_by_round",
        "review_plans_by_round",
        "adjudications",
        "final_output",
        "runtime_metrics",
        "errors",
        "control_events",
        "interface_events",
    ]
