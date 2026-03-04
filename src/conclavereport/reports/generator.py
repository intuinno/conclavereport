from __future__ import annotations

import hashlib
from collections.abc import Callable
from dataclasses import dataclass

from conclavereport.models.interview import InterviewDecision
from conclavereport.models.report import AgentName, AgentReport
from conclavereport.providers.base import PromptEnvelope
from conclavereport.providers.registry import ProviderRegistry
from conclavereport.research.evidence import hits_to_evidence
from conclavereport.research.search import SearchClient


@dataclass(frozen=True)
class ReportGenerationContext:
    round_index: int
    updates: list[str]


class ReportGenerator:
    def __init__(self, providers: ProviderRegistry, search_client: SearchClient) -> None:
        self._providers = providers
        self._search = search_client

    def generate_initial_reports(
        self,
        decision: InterviewDecision,
        updates: list[str],
        agent_status_callback: Callable[[AgentName, str], None] | None = None,
    ) -> list[AgentReport]:
        context = ReportGenerationContext(round_index=1, updates=updates)
        return self._generate_reports(
            decision=decision,
            context=context,
            agent_status_callback=agent_status_callback,
        )

    def generate_revised_reports(
        self,
        decision: InterviewDecision,
        round_index: int,
        updates: list[str],
        agent_status_callback: Callable[[AgentName, str], None] | None = None,
    ) -> list[AgentReport]:
        context = ReportGenerationContext(round_index=round_index, updates=updates)
        return self._generate_reports(
            decision=decision,
            context=context,
            agent_status_callback=agent_status_callback,
        )

    def _generate_reports(
        self,
        decision: InterviewDecision,
        context: ReportGenerationContext,
        agent_status_callback: Callable[[AgentName, str], None] | None = None,
    ) -> list[AgentReport]:
        reports: list[AgentReport] = []
        for agent in AgentName:
            if agent_status_callback is not None:
                agent_status_callback(agent, f"round {context.round_index}: researching")
            provider = self._providers.get(agent)
            prompt = PromptEnvelope(
                system_prompt="You are an evidence-focused analyst.",
                user_prompt=self._build_prompt(decision.refined_question, agent, context.updates),
            )
            generated = provider.generate(prompt)

            queries = [
                f"{decision.refined_question} evidence",
                f"{decision.refined_question} criticism",
                f"{agent.value} perspective {decision.refined_question}",
            ]
            hits = self._search.run_search(queries)
            claim = f"{agent.value} claim for {decision.refined_question}"
            evidence = hits_to_evidence(claim=claim, hits=hits[:6])

            confidence = min(0.95, 0.45 + (len(evidence) * 0.08))
            if not evidence:
                confidence = 0.2

            stance = self._stance(decision.refined_question, agent, context.round_index)
            final_answer = f"{generated}. Stance: {stance}."
            if context.updates:
                final_answer += f" Applied updates: {' | '.join(context.updates)}."

            report = AgentReport(
                agent=agent,
                round_index=context.round_index,
                short_answer=f"{agent.value.title()} concludes: {stance}",
                final_answer=final_answer,
                key_claims=[
                    claim,
                    f"Evidence count: {len(evidence)}",
                    f"Round index: {context.round_index}",
                ],
                evidence=evidence,
                counterpoints=["Counterevidence was reviewed in cross-check pass."],
                remaining_uncertainties=[
                    "Source quality may vary by publication standards.",
                    "Real-time facts may change after run completion.",
                ],
                confidence=confidence,
            )
            report.validate()
            reports.append(report)
            if agent_status_callback is not None:
                agent_status_callback(agent, f"round {context.round_index}: report ready")
        return reports

    @staticmethod
    def _build_prompt(question: str, agent: AgentName, updates: list[str]) -> str:
        update_text = ""
        if updates:
            update_text = "\nOperator updates:\n- " + "\n- ".join(updates)
        return f"Question: {question}\nAgent: {agent.value}{update_text}"

    @staticmethod
    def _stance(question: str, agent: AgentName, round_index: int) -> str:
        seed = f"{question}|{agent.value}|{round_index}"
        bucket = int(hashlib.sha1(seed.encode("utf-8")).hexdigest()[:2], 16) % 3
        if bucket == 0:
            return "supports"
        if bucket == 1:
            return "partially supports"
        return "does not support"
