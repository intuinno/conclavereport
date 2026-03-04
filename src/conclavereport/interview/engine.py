from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from conclavereport.models.interview import InterviewDecision, InterviewTurn

QuestionResponder = Callable[[str], str]


@dataclass(frozen=True)
class InterviewConfig:
    max_rounds: int


class InterviewEngine:
    def __init__(self, config: InterviewConfig) -> None:
        self._config = config

    def run(
        self,
        question: str,
        responder: QuestionResponder | None,
    ) -> tuple[list[InterviewTurn], InterviewDecision]:
        rounds: list[InterviewTurn] = []
        refined = question.strip()
        assumptions = ["Answer should rely on publicly retrievable sources."]
        checks = ["At least two evidence links should support the final claim."]

        if self._is_falsifiable(refined):
            decision = InterviewDecision(
                done=True,
                question_to_user=None,
                refined_question=refined,
                falsifiable_hypothesis=f"Hypothesis: {refined}",
                verification_checks=checks,
                assumptions=assumptions,
            )
            decision.validate()
            return rounds, decision

        prompt = "Clarify measurable success criteria, timeframe, and target population."
        for round_index in range(1, self._config.max_rounds + 1):
            if responder is None:
                response = "Use current-year metrics and cite at least two independent sources."
            else:
                response = responder(prompt)
            rounds.append(InterviewTurn(round_index=round_index, prompt=prompt, response=response))
            refined = f"{question.strip()} ({response.strip()})"
            checks = [
                "Validation must include date-bounded evidence.",
                "Final answer must identify uncertainties.",
            ]
            assumptions.append("Time horizon is the current calendar year.")
            decision = InterviewDecision(
                done=True,
                question_to_user=None,
                refined_question=refined,
                falsifiable_hypothesis=f"Hypothesis: {refined}",
                verification_checks=checks,
                assumptions=assumptions,
            )
            decision.validate()
            return rounds, decision

        # Defensive fallback: max rounds exhausted without explicit responder data.
        decision = InterviewDecision(
            done=True,
            question_to_user=None,
            refined_question=refined,
            falsifiable_hypothesis=f"Hypothesis: {refined}",
            verification_checks=checks,
            assumptions=assumptions,
        )
        decision.validate()
        return rounds, decision

    @staticmethod
    def _is_falsifiable(question: str) -> bool:
        lowered = question.lower()
        signals = ["by ", "vs", "compared", "increase", "decrease"]
        return "?" in question or any(token in lowered for token in signals)
