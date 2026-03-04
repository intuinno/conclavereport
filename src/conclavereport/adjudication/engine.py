from __future__ import annotations

from collections import defaultdict

from conclavereport.models.adjudication import AdjudicationResult, AdjudicationStatus
from conclavereport.models.report import AgentName, AgentReport


class Adjudicator:
    def adjudicate(self, reports: list[AgentReport]) -> AdjudicationResult:
        stance_buckets: dict[str, list[AgentName]] = defaultdict(list)
        answer_by_stance: dict[str, str] = {}

        for report in reports:
            stance = self._extract_stance(report)
            stance_buckets[stance].append(report.agent)
            answer_by_stance[stance] = report.final_answer

        bucket_sizes = sorted((len(agents), stance) for stance, agents in stance_buckets.items())
        largest_size, largest_stance = bucket_sizes[-1]

        if largest_size == 3:
            result = AdjudicationResult(
                status=AdjudicationStatus.UNANIMOUS,
                majority_agents=[AgentName.CLAUDE, AgentName.GEMINI, AgentName.CHATGPT],
                minority_agents=[],
                rationale="All three agents produced materially aligned stances.",
                consensus_answer=answer_by_stance[largest_stance],
            )
            result.validate()
            return result

        if largest_size == 2:
            majority = sorted(stance_buckets[largest_stance], key=lambda item: item.value)
            minority = [agent for agent in AgentName if agent not in majority]
            result = AdjudicationResult(
                status=AdjudicationStatus.MAJORITY,
                majority_agents=majority,
                minority_agents=minority,
                rationale="Two agents aligned while one materially disagreed.",
                consensus_answer=answer_by_stance[largest_stance],
            )
            result.validate()
            return result

        result = AdjudicationResult(
            status=AdjudicationStatus.DIVERGED,
            majority_agents=[],
            minority_agents=[],
            rationale="No pair of agents reached material agreement.",
            consensus_answer=None,
        )
        result.validate()
        return result

    @staticmethod
    def _extract_stance(report: AgentReport) -> str:
        short = report.short_answer.lower()
        if "supports" in short and "partially" not in short and "does not" not in short:
            return "supports"
        if "partially supports" in short:
            return "partially_supports"
        if "does not support" in short:
            return "does_not_support"
        return "unknown"
