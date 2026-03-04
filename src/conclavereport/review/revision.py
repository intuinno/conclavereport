from __future__ import annotations

from conclavereport.models.report import AgentReport, ReviewPlan


def apply_revision_notes(
    reports: list[AgentReport],
    plans: list[ReviewPlan],
) -> list[AgentReport]:
    plan_map = {plan.agent: plan for plan in plans}
    revised: list[AgentReport] = []

    for report in reports:
        plan = plan_map[report.agent]
        amended_counterpoints = list(report.counterpoints)
        if plan.disagreements:
            amended_counterpoints.append(f"Reviewed disagreements: {len(plan.disagreements)}")
        revised.append(
            AgentReport(
                agent=report.agent,
                round_index=report.round_index,
                short_answer=report.short_answer,
                final_answer=report.final_answer,
                key_claims=list(report.key_claims),
                evidence=list(report.evidence),
                counterpoints=amended_counterpoints,
                remaining_uncertainties=list(report.remaining_uncertainties),
                confidence=report.confidence,
            )
        )

    return revised
