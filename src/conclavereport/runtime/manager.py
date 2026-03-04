from __future__ import annotations

import time
from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from threading import Lock

from conclavereport.adjudication.engine import Adjudicator
from conclavereport.auth.service import AuthService
from conclavereport.auth.store import AuthStore
from conclavereport.config import AppConfig
from conclavereport.interview.engine import InterviewConfig, InterviewEngine
from conclavereport.models.control import EventOrigin, InterfaceEvent
from conclavereport.models.state import RunStage, RunState
from conclavereport.persistence.store import ArtifactStore
from conclavereport.providers.registry import ProviderRegistry
from conclavereport.reports.generator import ReportGenerator
from conclavereport.research.search import SearchClient, SearchConfig
from conclavereport.runtime.control import RunControlPlane, RunControlSnapshot
from conclavereport.runtime.orchestrator import (
    Orchestrator,
    RunExecutionRequest,
    RunExecutionResult,
)
from conclavereport.runtime.progress import ProgressSink
from conclavereport.tmux.layouts import pane_files_for_run
from conclavereport.tmux.supervisor import TmuxSupervisor
from conclavereport.utils.clock import now_utc_iso
from conclavereport.utils.ids import new_event_id, new_run_id


@dataclass(frozen=True)
class RunRequest:
    question: str
    origin: EventOrigin
    operator_id: str
    parent_run_id: str | None = None
    json_out: Path | None = None
    markdown_out: Path | None = None
    use_tmux: bool = False
    responder: Callable[[str], str] | None = None


@dataclass
class ActiveRun:
    run_id: str
    state: RunState
    stage: RunStage
    started_mono: float
    progress: ProgressSink
    retries: dict[str, int]
    timeout_flags: dict[str, bool]


class RunManager:
    def __init__(self, config: AppConfig) -> None:
        self._config = config
        self._artifact_store = ArtifactStore(config.artifact_dir)
        auth_store = AuthStore(config.state_dir)
        model_map = {
            "claude": config.provider_models.claude,
            "gemini": config.provider_models.gemini,
            "chatgpt": config.provider_models.chatgpt,
        }
        self._auth = AuthService(auth_store, model_map=model_map)
        self._providers = ProviderRegistry(self._auth)
        self._search = SearchClient(SearchConfig(per_query=config.search_results_per_query))

        self._control = RunControlPlane()
        self._executor = ThreadPoolExecutor(max_workers=4)
        self._lock = Lock()
        self._active: dict[str, ActiveRun] = {}
        self._futures: dict[str, Future[RunExecutionResult]] = {}
        self._latest_by_actor: dict[str, str] = {}

    @property
    def auth_service(self) -> AuthService:
        return self._auth

    @property
    def artifact_store(self) -> ArtifactStore:
        return self._artifact_store

    def start_run(self, request: RunRequest) -> str:
        run_id = new_run_id()
        pane_files = pane_files_for_run(self._config.log_dir, run_id)
        for path in [
            pane_files.orchestrator,
            pane_files.claude,
            pane_files.gemini,
            pane_files.chatgpt,
            pane_files.operator,
        ]:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch(exist_ok=True)

        progress = ProgressSink(
            {
                "orchestrator": pane_files.orchestrator,
                "claude": pane_files.claude,
                "gemini": pane_files.gemini,
                "chatgpt": pane_files.chatgpt,
                "operator": pane_files.operator,
            }
        )

        if request.use_tmux and TmuxSupervisor.is_available():
            TmuxSupervisor(self._config.log_dir).start(run_id)

        active = ActiveRun(
            run_id=run_id,
            state=RunState.QUEUED,
            stage=RunStage.INTAKE,
            started_mono=time.monotonic(),
            progress=progress,
            retries={},
            timeout_flags={},
        )

        with self._lock:
            self._active[run_id] = active
            self._latest_by_actor[request.operator_id] = run_id

        event = InterfaceEvent(
            event_id=new_event_id(),
            run_id=run_id,
            origin=request.origin,
            actor_id=request.operator_id,
            event_type="run_start",
            payload={"question": request.question, "parent_run_id": request.parent_run_id},
            timestamp_utc=now_utc_iso(),
        )

        orchestrator = Orchestrator(
            interview=InterviewEngine(
                InterviewConfig(max_rounds=self._config.max_interview_rounds)
            ),
            reports=ReportGenerator(self._providers, self._search),
            adjudicator=Adjudicator(),
            artifact_store=self._artifact_store,
            control=self._control,
            progress=progress,
            stage_callback=lambda stage, tasks: self._update_stage(run_id, stage, tasks),
        )

        execution_request = RunExecutionRequest(
            run_id=run_id,
            question=request.question,
            parent_run_id=request.parent_run_id,
            origin=request.origin.value,
            operator_id=request.operator_id,
            max_divergence_rounds=self._config.max_divergence_rounds,
            json_out=request.json_out,
            markdown_out=request.markdown_out,
            responder=request.responder,
            interface_events=[event],
        )

        future = self._executor.submit(orchestrator.execute, execution_request)
        future.add_done_callback(lambda done: self._finalize_active(run_id, done))
        with self._lock:
            self._futures[run_id] = future

        return run_id

    def wait(self, run_id: str) -> RunExecutionResult:
        future = self._futures[run_id]
        return future.result()

    def maybe_wait(self, run_id: str) -> RunExecutionResult | None:
        future = self._futures.get(run_id)
        if future is None or not future.done():
            return None
        return future.result()

    def status(self, run_id: str | None, actor_id: str) -> RunControlSnapshot:
        resolved = run_id or self._resolve_actor_run(actor_id)
        with self._lock:
            active = self._active.get(resolved)
        if active is None:
            artifact = self._artifact_store.load(resolved)
            return RunControlSnapshot(
                run_id=resolved,
                state=RunState(artifact.get("state", "failed")),
                stage=RunStage.PERSIST,
                elapsed_seconds=0.0,
                active_tasks={},
                retries={},
                timeout_flags={},
            )

        self._control.record_status(active.run_id, requested_by=actor_id)
        snapshot = active.progress.snapshot()
        elapsed = time.monotonic() - active.started_mono
        return RunControlSnapshot(
            run_id=active.run_id,
            state=active.state,
            stage=active.stage,
            elapsed_seconds=round(elapsed, 2),
            active_tasks=dict(snapshot.agent_lines),
            retries=dict(active.retries),
            timeout_flags=dict(active.timeout_flags),
        )

    def update(self, run_id: str, instruction: str, actor_id: str) -> None:
        self._control.record_update(run_id=run_id, instruction=instruction, requested_by=actor_id)

    def cancel(self, run_id: str, actor_id: str) -> None:
        self._control.record_cancel(run_id=run_id, requested_by=actor_id)

    def _update_stage(self, run_id: str, stage: RunStage, _tasks: dict[str, str]) -> None:
        with self._lock:
            active = self._active.get(run_id)
            if active is None:
                return
            active.stage = stage
            if active.state == RunState.QUEUED:
                active.state = RunState.RUNNING

    def _finalize_active(self, run_id: str, done: Future[RunExecutionResult]) -> None:
        result = done.result()
        with self._lock:
            active = self._active.get(run_id)
            if active is not None:
                active.state = result.artifact.state
                active.stage = RunStage.PERSIST
            # Keep active runs visible for status after completion until process exits.

    def _resolve_actor_run(self, actor_id: str) -> str:
        with self._lock:
            run_id = self._latest_by_actor.get(actor_id)
        if run_id is None:
            raise KeyError("no run is associated with actor")
        return run_id
