from __future__ import annotations

from dataclasses import dataclass, field

from conclavereport.models.adjudication import AdjudicationResult
from conclavereport.models.control import ControlEvent, InterfaceEvent
from conclavereport.models.interview import InterviewDecision, InterviewTurn
from conclavereport.models.report import AgentReport, ReviewPlan
from conclavereport.models.state import RunState


@dataclass
class RunArtifact:
    schema_version: str
    run_id: str
    parent_run_id: str | None
    origin: str
    operator_id: str
    started_at: str
    finished_at: str | None
    state: RunState
    initial_question: str
    interview_history: list[InterviewTurn] = field(default_factory=list)
    final_interview_decision: InterviewDecision | None = None
    reports_by_round: list[list[AgentReport]] = field(default_factory=list)
    review_plans_by_round: list[list[ReviewPlan]] = field(default_factory=list)
    adjudications: list[AdjudicationResult] = field(default_factory=list)
    final_output: str | None = None
    runtime_metrics: dict[str, object] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    control_events: list[ControlEvent] = field(default_factory=list)
    interface_events: list[InterfaceEvent] = field(default_factory=list)

    def to_dict(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "run_id": self.run_id,
            "parent_run_id": self.parent_run_id,
            "origin": self.origin,
            "operator_id": self.operator_id,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "state": self.state.value,
            "initial_question": self.initial_question,
            "interview_history": [
                {
                    "round_index": item.round_index,
                    "prompt": item.prompt,
                    "response": item.response,
                }
                for item in self.interview_history
            ],
            "final_interview_decision": self.final_interview_decision.to_dict()
            if self.final_interview_decision
            else None,
            "reports_by_round": [
                [report.to_dict() for report in round_reports]
                for round_reports in self.reports_by_round
            ],
            "review_plans_by_round": [
                [
                    {
                        "agent": plan.agent.value,
                        "peer_reports_seen": [peer.value for peer in plan.peer_reports_seen],
                        "disagreements": list(plan.disagreements),
                        "verification_queries": list(plan.verification_queries),
                    }
                    for plan in round_plans
                ]
                for round_plans in self.review_plans_by_round
            ],
            "adjudications": [item.to_dict() for item in self.adjudications],
            "final_output": self.final_output,
            "runtime_metrics": dict(self.runtime_metrics),
            "errors": list(self.errors),
            "control_events": [event.to_dict() for event in self.control_events],
            "interface_events": [event.to_dict() for event in self.interface_events],
        }
