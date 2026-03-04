from __future__ import annotations

from conclavereport.models.adjudication import AdjudicationResult, AdjudicationStatus
from conclavereport.models.interview import InterviewDecision
from conclavereport.models.report import AgentReport


def render_markdown(
    interview: InterviewDecision,
    reports: list[AgentReport],
    adjudication: AdjudicationResult,
) -> str:
    report_by_agent = {report.agent: report for report in reports}

    lines: list[str] = [
        "# ConclaveReport",
        "",
        "## Refined Question",
        interview.refined_question,
        "",
    ]
    lines.extend(["## Hypothesis", interview.falsifiable_hypothesis, ""])

    lines.append("## Verification Checks")
    for check in interview.verification_checks:
        lines.append(f"- {check}")
    lines.append("")

    lines.append("## Adjudication")
    lines.append(f"- Status: `{adjudication.status.value}`")
    lines.append(f"- Rationale: {adjudication.rationale}")
    lines.append("")

    if adjudication.status == AdjudicationStatus.UNANIMOUS:
        lines.append("## Consolidated Answer")
        lines.append(adjudication.consensus_answer or "No answer available.")
        lines.append("")
    elif adjudication.status == AdjudicationStatus.MAJORITY:
        lines.append("## Majority Report")
        for agent in adjudication.majority_agents:
            report = report_by_agent[agent]
            lines.append(f"### {agent.value.title()}")
            lines.append(report.final_answer)
            lines.append("")

        lines.append("## Minority Report")
        for agent in adjudication.minority_agents:
            report = report_by_agent[agent]
            lines.append(f"### {agent.value.title()}")
            lines.append(report.final_answer)
            lines.append("")
    else:
        lines.append("## Divergence Note")
        lines.append("Agents remained materially divergent within configured round limits.")
        lines.append("")

    lines.append("## Evidence Links")
    seen_urls: set[str] = set()
    for report in reports:
        for item in report.evidence:
            if item.source_url in seen_urls:
                continue
            seen_urls.add(item.source_url)
            title = item.source_title or item.source_url
            lines.append(f"- [{title}]({item.source_url})")
    lines.append("")

    lines.append("## Uncertainties")
    for report in reports:
        for uncertainty in report.remaining_uncertainties:
            lines.append(f"- {report.agent.value}: {uncertainty}")

    return "\n".join(lines).strip() + "\n"
