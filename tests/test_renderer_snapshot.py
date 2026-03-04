from __future__ import annotations

from conclavereport.models.adjudication import AdjudicationResult, AdjudicationStatus
from conclavereport.models.interview import InterviewDecision
from conclavereport.models.report import AgentName, AgentReport
from conclavereport.output.renderer import render_markdown


def _report(agent: AgentName, answer: str) -> AgentReport:
    return AgentReport(
        agent=agent,
        round_index=2,
        short_answer=answer,
        final_answer=f"Final: {answer}",
        key_claims=[answer],
        evidence=[],
        counterpoints=[],
        remaining_uncertainties=["uncertain"],
        confidence=0.7,
    )


def test_majority_render_contains_required_sections() -> None:
    decision = InterviewDecision(
        done=True,
        question_to_user=None,
        refined_question="Is X true?",
        falsifiable_hypothesis="Hypothesis: X is true",
        verification_checks=["Check A"],
        assumptions=["Assume B"],
    )

    reports = [
        _report(AgentName.CLAUDE, "supports"),
        _report(AgentName.GEMINI, "supports"),
        _report(AgentName.CHATGPT, "does not support"),
    ]

    adjudication = AdjudicationResult(
        status=AdjudicationStatus.MAJORITY,
        majority_agents=[AgentName.CLAUDE, AgentName.GEMINI],
        minority_agents=[AgentName.CHATGPT],
        rationale="Two agree",
        consensus_answer="supports",
    )

    md = render_markdown(decision, reports, adjudication)
    assert "## Majority Report" in md
    assert "## Minority Report" in md
    assert "Status: `majority`" in md
