from __future__ import annotations

from dataclasses import asdict, dataclass
from enum import Enum


class EventOrigin(str, Enum):
    CLI = "cli"
    SHELL = "shell"
    TELEGRAM = "telegram"
    SYSTEM = "system"


class ControlKind(str, Enum):
    STATUS = "status"
    UPDATE = "update"
    CANCEL = "cancel"


@dataclass(frozen=True)
class InterfaceEvent:
    event_id: str
    run_id: str | None
    origin: EventOrigin
    actor_id: str
    event_type: str
    payload: dict[str, object]
    timestamp_utc: str

    def to_dict(self) -> dict[str, object]:
        payload = asdict(self)
        payload["origin"] = self.origin.value
        return payload


@dataclass(frozen=True)
class ControlEvent:
    run_id: str
    kind: ControlKind
    instruction: str | None
    requested_by: str
    requested_at_utc: str
    sequence_no: int

    def validate(self) -> None:
        if self.kind == ControlKind.UPDATE and (
            self.instruction is None or not self.instruction.strip()
        ):
            raise ValueError("update control event requires non-empty instruction")

    def to_dict(self) -> dict[str, object]:
        payload = asdict(self)
        payload["kind"] = self.kind.value
        return payload
