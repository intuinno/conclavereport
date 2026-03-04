from __future__ import annotations

from conclavereport.runtime.control import RunControlPlane


def test_control_events_sequence_and_update_drain() -> None:
    plane = RunControlPlane()
    run_id = "run_test"

    plane.record_status(run_id, requested_by="shell:local")
    plane.record_update(run_id, instruction="narrow scope", requested_by="shell:local")
    plane.record_cancel(run_id, requested_by="shell:local")

    updates = plane.drain_updates(run_id)
    assert len(updates) == 1
    assert updates[0].sequence_no == 2
    assert updates[0].instruction == "narrow scope"
    assert plane.has_cancel(run_id)
