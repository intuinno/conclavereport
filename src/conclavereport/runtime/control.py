from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass, field
from threading import Lock

from conclavereport.models.control import ControlEvent, ControlKind
from conclavereport.models.state import RunStage, RunState
from conclavereport.utils.clock import now_utc_iso


@dataclass
class RunControlSnapshot:
    run_id: str
    state: RunState
    stage: RunStage
    elapsed_seconds: float
    active_tasks: dict[str, str]
    retries: dict[str, int]
    timeout_flags: dict[str, bool]


@dataclass
class RunControlBuffer:
    sequence: int = 0
    events: deque[ControlEvent] = field(default_factory=deque)


class RunControlPlane:
    def __init__(self) -> None:
        self._lock = Lock()
        self._buffers: dict[str, RunControlBuffer] = defaultdict(RunControlBuffer)

    def record_status(self, run_id: str, requested_by: str) -> ControlEvent:
        return self._append_event(
            run_id=run_id,
            kind=ControlKind.STATUS,
            instruction=None,
            requested_by=requested_by,
        )

    def record_update(self, run_id: str, instruction: str, requested_by: str) -> ControlEvent:
        return self._append_event(
            run_id=run_id,
            kind=ControlKind.UPDATE,
            instruction=instruction,
            requested_by=requested_by,
        )

    def record_cancel(self, run_id: str, requested_by: str) -> ControlEvent:
        return self._append_event(
            run_id=run_id,
            kind=ControlKind.CANCEL,
            instruction=None,
            requested_by=requested_by,
        )

    def drain_updates(self, run_id: str) -> list[ControlEvent]:
        updates: list[ControlEvent] = []
        with self._lock:
            queue = self._buffers[run_id].events
            retained: deque[ControlEvent] = deque()
            while queue:
                event = queue.popleft()
                if event.kind == ControlKind.UPDATE:
                    updates.append(event)
                else:
                    retained.append(event)
            self._buffers[run_id].events = retained
        return updates

    def has_cancel(self, run_id: str) -> bool:
        with self._lock:
            return any(event.kind == ControlKind.CANCEL for event in self._buffers[run_id].events)

    def snapshot_events(self, run_id: str) -> list[ControlEvent]:
        with self._lock:
            return list(self._buffers[run_id].events)

    def _append_event(
        self,
        run_id: str,
        kind: ControlKind,
        instruction: str | None,
        requested_by: str,
    ) -> ControlEvent:
        with self._lock:
            buffer = self._buffers[run_id]
            buffer.sequence += 1
            event = ControlEvent(
                run_id=run_id,
                kind=kind,
                instruction=instruction,
                requested_by=requested_by,
                requested_at_utc=now_utc_iso(),
                sequence_no=buffer.sequence,
            )
            event.validate()
            buffer.events.append(event)
            return event
