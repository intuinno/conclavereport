from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from conclavereport.adjudication.engine import Adjudicator
from conclavereport.interview.engine import InterviewEngine
from conclavereport.models.adjudication import AdjudicationStatus
from conclavereport.models.artifact import RunArtifact
from conclavereport.models.control import EventOrigin, InterfaceEvent
from conclavereport.models.state import RunStage, RunState
from conclavereport.output.renderer import render_markdown
from conclavereport.persistence.store import ArtifactStore, PersistedPaths
from conclavereport.reports.generator import ReportGenerator
from conclavereport.review.planner import build_review_plans
from conclavereport.review.revision import apply_revision_notes
from conclavereport.runtime.control import RunControlPlane
from conclavereport.runtime.errors import CanceledError, ConvergenceError
from conclavereport.runtime.progress import ProgressSink
from conclavereport.runtime.state_machine import RunStateMachine
from conclavereport.utils.clock import now_utc_iso
from conclavereport.utils.ids import new_event_id

StatusCallback = Callable[[RunStage, dict[str, str]], None]
QuestionResponder = Callable[[str], str]


@dataclass(frozen=True)
class RunExecutionRequest:
    run_id: str
    question: str
    parent_run_id: str | None
    origin: str
    operator_id: str
    max_divergence_rounds: int
    json_out: Path | None
    markdown_out: Path | None
    responder: QuestionResponder | None
    interface_events: list[InterfaceEvent]


@dataclass
class RunExecutionResult:
    artifact: RunArtifact
    markdown: str
    persisted: PersistedPaths
    convergence_exhausted: bool = False


@dataclass
class Orchestrator:
    interview: InterviewEngine
    reports: ReportGenerator
    adjudicator: Adjudicator
    artifact_store: ArtifactStore
    control: RunControlPlane
    progress: ProgressSink
    stage_callback: StatusCallback | None = None

    _control_sequence_seen: set[int] = field(default_factory=set, init=False)

    def execute(self, request: RunExecutionRequest) -> RunExecutionResult:
        state_machine = RunStateMachine(run_id=request.run_id)
        artifact = RunArtifact(
            schema_version="1.0",
            run_id=request.run_id,
            parent_run_id=request.parent_run_id,
            origin=request.origin,
            operator_id=request.operator_id,
            started_at=now_utc_iso(),
            finished_at=None,
            state=RunState.QUEUED,
            initial_question=request.question,
            interface_events=list(request.interface_events),
        )
        effective_question = request.question
        if request.parent_run_id is not None:
            try:
                parent = self.artifact_store.load(request.parent_run_id)
                prior_question = str(parent.get("initial_question", "")).strip()
                if prior_question:
                    effective_question = (
                        f"{request.question} "
                        f"[follow-up context from {request.parent_run_id}: {prior_question}]"
                    )
                    artifact.runtime_metrics["parent_context_loaded"] = True
                else:
                    artifact.runtime_metrics["parent_context_loaded"] = False
            except Exception:  # noqa: BLE001
                artifact.runtime_metrics["parent_context_loaded"] = False

        self.progress.stage("Run queued")
        started_at = time.monotonic()

        try:
            state_machine.transition_state(RunState.RUNNING)
            artifact.state = state_machine.state
            self.progress.stage("Run started")
            self._emit_stage(state_machine.stage)

            self._check_canceled(request.run_id, artifact)
            state_machine.transition_stage(RunStage.INTERVIEW)
            self._emit_stage(state_machine.stage)
            self.progress.stage("Interview stage")
            interview_history, interview_decision = self.interview.run(
                question=effective_question,
                responder=request.responder,
            )
            artifact.interview_history.extend(interview_history)
            artifact.final_interview_decision = interview_decision
            self._consume_updates(request.run_id, artifact)

            self._check_canceled(request.run_id, artifact)
            state_machine.transition_stage(RunStage.INITIAL_RESEARCH)
            self._emit_stage(state_machine.stage)
            self.progress.stage("Initial research stage")
            updates = self._consume_updates(request.run_id, artifact)
            initial_reports = self.reports.generate_initial_reports(
                interview_decision,
                updates,
                agent_status_callback=self.progress.agent,
            )
            artifact.reports_by_round.append(initial_reports)

            current_reports = initial_reports
            current_round = 2
            while True:
                self._check_canceled(request.run_id, artifact)
                state_machine.transition_stage(RunStage.CROSS_REVIEW)
                self._emit_stage(state_machine.stage)
                self.progress.stage(f"Cross-review round {current_round - 1}")

                plans = build_review_plans(current_reports)
                artifact.review_plans_by_round.append(plans)
                round_updates = self._consume_updates(request.run_id, artifact)
                revised = self.reports.generate_revised_reports(
                    decision=interview_decision,
                    round_index=current_round,
                    updates=round_updates,
                    agent_status_callback=self.progress.agent,
                )
                revised = apply_revision_notes(revised, plans)
                artifact.reports_by_round.append(revised)
                current_reports = revised

                state_machine.transition_stage(RunStage.ADJUDICATION)
                self._emit_stage(state_machine.stage)
                self.progress.stage(f"Adjudication after round {current_round}")
                adjudication = self.adjudicator.adjudicate(current_reports)
                artifact.adjudications.append(adjudication)

                if adjudication.status in {
                    AdjudicationStatus.UNANIMOUS,
                    AdjudicationStatus.MAJORITY,
                }:
                    break

                if current_round - 1 >= request.max_divergence_rounds:
                    raise ConvergenceError(
                        "divergence rounds exhausted before majority/unanimous convergence"
                    )

                current_round += 1

            state_machine.transition_stage(RunStage.RENDER)
            self._emit_stage(state_machine.stage)
            self.progress.stage("Render stage")
            markdown = render_markdown(
                interview=interview_decision,
                reports=current_reports,
                adjudication=artifact.adjudications[-1],
            )
            artifact.final_output = markdown

            state_machine.transition_stage(RunStage.PERSIST)
            self._emit_stage(state_machine.stage)
            self.progress.stage("Persist stage")
            state_machine.transition_state(RunState.COMPLETED)
            artifact.state = state_machine.state
            artifact.finished_at = now_utc_iso()
            artifact.runtime_metrics = {
                "elapsed_seconds": round(time.monotonic() - started_at, 3),
                "report_rounds": len(artifact.reports_by_round),
            }
            self._flush_pending_control_events(request.run_id, artifact)
            persisted = self.artifact_store.save(
                artifact,
                markdown,
                json_out=request.json_out,
                markdown_out=request.markdown_out,
            )
            return RunExecutionResult(artifact=artifact, markdown=markdown, persisted=persisted)

        except CanceledError:
            state_machine.mark_canceled()
            artifact.state = state_machine.state
            artifact.finished_at = now_utc_iso()
            artifact.errors.append("Run canceled by operator request")
            markdown = "# ConclaveReport\n\nRun canceled. Partial artifact persisted.\n"
            artifact.final_output = markdown
            state_machine.transition_stage(RunStage.PERSIST)
            self._emit_stage(state_machine.stage)
            self._flush_pending_control_events(request.run_id, artifact)
            persisted = self.artifact_store.save(
                artifact,
                markdown,
                json_out=request.json_out,
                markdown_out=request.markdown_out,
            )
            return RunExecutionResult(artifact=artifact, markdown=markdown, persisted=persisted)

        except ConvergenceError as exc:
            state_machine.mark_failed()
            artifact.state = state_machine.state
            artifact.finished_at = now_utc_iso()
            artifact.errors.append(str(exc))
            markdown = (
                "# ConclaveReport\n\nConvergence budget exhausted. Partial artifact persisted.\n"
            )
            artifact.final_output = markdown
            state_machine.transition_stage(RunStage.PERSIST)
            self._emit_stage(state_machine.stage)
            self._flush_pending_control_events(request.run_id, artifact)
            persisted = self.artifact_store.save(
                artifact,
                markdown,
                json_out=request.json_out,
                markdown_out=request.markdown_out,
            )
            return RunExecutionResult(
                artifact=artifact,
                markdown=markdown,
                persisted=persisted,
                convergence_exhausted=True,
            )

        except Exception as exc:  # noqa: BLE001
            state_machine.mark_failed()
            artifact.state = state_machine.state
            artifact.finished_at = now_utc_iso()
            artifact.errors.append(str(exc))
            markdown = "# ConclaveReport\n\nRun failed. Partial artifact persisted.\n"
            artifact.final_output = markdown
            try:
                state_machine.transition_stage(RunStage.PERSIST)
            except Exception:  # noqa: BLE001
                pass
            self._emit_stage(RunStage.PERSIST)
            self._flush_pending_control_events(request.run_id, artifact)
            persisted = self.artifact_store.save(
                artifact,
                markdown,
                json_out=request.json_out,
                markdown_out=request.markdown_out,
            )
            return RunExecutionResult(artifact=artifact, markdown=markdown, persisted=persisted)

    def _check_canceled(self, run_id: str, artifact: RunArtifact) -> None:
        if self.control.has_cancel(run_id):
            self._flush_pending_control_events(run_id, artifact)
            raise CanceledError("run canceled")

    def _consume_updates(self, run_id: str, artifact: RunArtifact) -> list[str]:
        updates = self.control.drain_updates(run_id)
        for event in updates:
            if event.sequence_no in self._control_sequence_seen:
                continue
            artifact.control_events.append(event)
            self._control_sequence_seen.add(event.sequence_no)
            self.progress.operator(f"Applied update #{event.sequence_no}: {event.instruction}")
            artifact.interface_events.append(self._interface_from_control(event))
        return [event.instruction or "" for event in updates]

    def _flush_pending_control_events(self, run_id: str, artifact: RunArtifact) -> None:
        for event in self.control.snapshot_events(run_id):
            if event.sequence_no in self._control_sequence_seen:
                continue
            artifact.control_events.append(event)
            self._control_sequence_seen.add(event.sequence_no)
            artifact.interface_events.append(self._interface_from_control(event))

    def _emit_stage(self, stage: RunStage) -> None:
        if self.stage_callback is None:
            return
        self.stage_callback(stage, self.progress.snapshot().agent_lines)

    @staticmethod
    def _interface_from_control(event: object) -> InterfaceEvent:
        from conclavereport.models.control import ControlEvent

        if not isinstance(event, ControlEvent):
            raise TypeError("expected ControlEvent")
        origin = EventOrigin.SYSTEM
        if event.requested_by.startswith("telegram:"):
            origin = EventOrigin.TELEGRAM
        elif event.requested_by.startswith("shell:"):
            origin = EventOrigin.SHELL
        elif event.requested_by.startswith("cli:"):
            origin = EventOrigin.CLI

        return InterfaceEvent(
            event_id=new_event_id(),
            run_id=event.run_id,
            origin=origin,
            actor_id=event.requested_by,
            event_type=f"control_{event.kind.value}",
            payload={
                "instruction": event.instruction,
                "sequence_no": event.sequence_no,
            },
            timestamp_utc=event.requested_at_utc,
        )
