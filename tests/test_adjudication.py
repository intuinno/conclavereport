from __future__ import annotations

from conclavereport.adjudication.engine import Adjudicator
from conclavereport.models.adjudication import AdjudicationStatus
from conclavereport.models.report import AgentName, AgentReport


def _report(agent: AgentName, short: str) -> AgentReport:
    return AgentReport(
        agent=agent,
        round_index=1,
        short_answer=short,
        final_answer=short,
        key_claims=[short],
        evidence=[],
        counterpoints=[],
        remaining_uncertainties=[],
        confidence=0.8,
    )


def test_unanimous_result() -> None:
    adjudicator = Adjudicator()
    result = adjudicator.adjudicate(
        [
            _report(AgentName.CLAUDE, "supports"),
            _report(AgentName.GEMINI, "supports"),
            _report(AgentName.CHATGPT, "supports"),
        ]
    )
    assert result.status == AdjudicationStatus.UNANIMOUS


def test_majority_result() -> None:
    adjudicator = Adjudicator()
    result = adjudicator.adjudicate(
        [
            _report(AgentName.CLAUDE, "supports"),
            _report(AgentName.GEMINI, "supports"),
            _report(AgentName.CHATGPT, "does not support"),
        ]
    )
    assert result.status == AdjudicationStatus.MAJORITY
    assert len(result.majority_agents) == 2


def test_diverged_result() -> None:
    adjudicator = Adjudicator()
    result = adjudicator.adjudicate(
        [
            _report(AgentName.CLAUDE, "supports"),
            _report(AgentName.GEMINI, "partially supports"),
            _report(AgentName.CHATGPT, "does not support"),
        ]
    )
    assert result.status == AdjudicationStatus.DIVERGED
