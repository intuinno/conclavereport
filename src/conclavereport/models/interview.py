from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class InterviewTurn:
    round_index: int
    prompt: str
    response: str


@dataclass(frozen=True)
class InterviewDecision:
    done: bool
    question_to_user: str | None
    refined_question: str
    falsifiable_hypothesis: str
    verification_checks: list[str]
    assumptions: list[str]

    def validate(self) -> None:
        if self.done and self.question_to_user is not None:
            raise ValueError("question_to_user must be null when done is true")
        if self.done and not self.verification_checks:
            raise ValueError("verification_checks must be non-empty at final interview state")

    def to_dict(self) -> dict[str, object]:
        return asdict(self)
