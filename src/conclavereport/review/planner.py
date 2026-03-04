from __future__ import annotations

from conclavereport.models.report import AgentName, AgentReport, ReviewPlan


def build_review_plans(reports: list[AgentReport]) -> list[ReviewPlan]:
    by_agent = {report.agent: report for report in reports}
    plans: list[ReviewPlan] = []

    for agent in AgentName:
        own = by_agent[agent]
        peers = [peer for peer in AgentName if peer != agent]
        disagreements: list[str] = []
        verification_queries: list[str] = []

        for peer in peers:
            peer_report = by_agent[peer]
            if _normalize_answer(own.short_answer) != _normalize_answer(peer_report.short_answer):
                disagreements.append(
                    f"{agent.value} disagrees with {peer.value} on {peer_report.short_answer}"
                )
                verification_queries.append(
                    f"verify disagreement between {agent.value} and {peer.value}"
                )

        plans.append(
            ReviewPlan(
                agent=agent,
                peer_reports_seen=peers,
                disagreements=disagreements,
                verification_queries=verification_queries,
            )
        )

    return plans


def _normalize_answer(text: str) -> str:
    return " ".join(text.lower().split())
