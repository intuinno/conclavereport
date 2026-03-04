# ConclaveReport Contracts

This document defines stable interfaces for CLI behavior, shell routing, Telegram routing, runtime schemas, provider adapters, adjudication, and failures.

## 1. Command Surface Contracts

### 1.1 Binary and Exit-Code Conventions

Binaries:
- `conclavereport`: interactive shell entrypoint
- `conclave`: command-mode entrypoint

Global exit codes:
- `0`: success
- `1`: runtime/config/auth/provider/search/general failure
- `2`: convergence budget exhausted
- `130`: interrupted by user signal

### 1.2 `conclavereport`

Purpose:
- Start terminal-first interactive shell.

Behavioral contract:
- Presents prompt and accepts natural questions and command-form entries.
- If input does not start with known command token, it is treated as `ask <input>`.
- Shares the same orchestration engine as `conclave run` and Telegram.

Interactive command grammar:
- `ask <question>`
- `followup <run_id> <question>`
- `history [--limit N]`
- `status [run_id]`
- `update <run_id> <instruction>`
- `cancel <run_id>`
- `help`
- `exit`

### 1.3 `conclave run [question]`

Purpose:
- Execute interview -> research -> cross-review -> adjudication -> render pipeline once.

Inputs:
- positional `question` (optional; prompts interactively if absent)
- `--json-out <path>`
- `--markdown-out <path>`
- `--max-interview-rounds <int>`
- `--max-divergence-rounds <int>`
- `--parent-run-id <run_id>` (for follow-up lineage)

Behavioral contract:
- Must execute at least one cross-review round after initial reports.
- Must persist control/interface events in artifact.
- Must enforce bounded interview/divergence rounds.

### 1.4 `conclave doctor`

Purpose:
- Validate platform/runtime and provider readiness.

Checks:
- Python version compatibility
- writable artifact directory
- tmux availability (warn-only if missing)
- Telegram token presence (warn-only)
- provider auth availability by mode

### 1.5 `conclave auth login`

Purpose:
- Save or refresh provider auth credentials.

Inputs:
- `provider`: `claude|gemini|chatgpt|all`
- `mode`: `subscription|api-key|auto`

Behavioral contract:
- Primary path is `subscription` token/session storage.
- Fallback path is `api-key` storage.
- Never prints secret values.

### 1.6 `conclave auth status`

Output contract:
- provider
- effective auth mode
- auth readiness (`ready|missing|degraded`)
- configured model id

### 1.7 `conclave config show`

Output contract:
- normalized effective config
- source attribution (default/env/file/flag)

### 1.8 Telegram Commands

Telegram slash command grammar:
- `/ask <question>`
- `/followup <run_id> <question>`
- `/history [limit]`
- `/status [run_id]`
- `/update <run_id> <instruction>`
- `/cancel <run_id>`

Telegram control commands:
- `/start`: greeting + quick usage
- `/help`: command guide

## 2. Runtime and Schema Contracts

### 2.1 Enumerations

- `AgentName`: `claude|gemini|chatgpt`
- `RunState`: `queued|running|paused|canceled|completed|failed`
- `RunStage`: `intake|interview|initial_research|cross_review|adjudication|render|persist`
- `AdjudicationStatus`: `unanimous|majority|diverged`
- `EventOrigin`: `cli|shell|telegram|system`

### 2.2 `InterviewDecision`

Fields:
- `done: bool`
- `question_to_user: str | null`
- `refined_question: str`
- `falsifiable_hypothesis: str`
- `verification_checks: list[str]`
- `assumptions: list[str]`

Rules:
- if `done == true`, `question_to_user == null`
- final state requires non-empty `verification_checks`

### 2.3 `SearchHit`

Fields:
- `query: str`
- `title: str`
- `url: str`
- `snippet: str`

Rules:
- URL must be absolute
- dedupe by canonical URL before evidence conversion

### 2.4 `EvidenceItem`

Fields:
- `claim: str`
- `source_url: str`
- `source_title: str | null`
- `support: str`
- `quality: high|medium|low`

### 2.5 `AgentReport`

Fields:
- `agent: AgentName`
- `round_index: int`
- `short_answer: str`
- `final_answer: str`
- `key_claims: list[str]`
- `evidence: list[EvidenceItem]`
- `counterpoints: list[str]`
- `remaining_uncertainties: list[str]`
- `confidence: float` in `[0.0, 1.0]`

### 2.6 `ReviewPlan`

Fields:
- `agent: AgentName`
- `peer_reports_seen: list[AgentName]`
- `disagreements: list[str]`
- `verification_queries: list[str]`

### 2.7 `AdjudicationResult`

Fields:
- `status: AdjudicationStatus`
- `majority_agents: list[AgentName]`
- `minority_agents: list[AgentName]`
- `rationale: str`
- `consensus_answer: str | null`

Rules:
- `unanimous`: `majority_agents` contains all three, `minority_agents` empty
- `majority`: `majority_agents` length 2, `minority_agents` length 1
- `diverged`: both sets empty

### 2.8 `InterfaceEvent`

Fields:
- `event_id: str`
- `run_id: str | null`
- `origin: EventOrigin`
- `actor_id: str`
- `event_type: str`
- `payload: dict`
- `timestamp_utc: str`

Rules:
- `event_id` must be globally unique
- all control actions must produce `InterfaceEvent`

### 2.9 `ControlEvent`

Fields:
- `run_id: str`
- `kind: status|update|cancel`
- `instruction: str | null`
- `requested_by: str`
- `requested_at_utc: str`
- `sequence_no: int`

Rules:
- `update` requires non-empty instruction
- `sequence_no` monotonic per run

### 2.10 `RunArtifact`

Fields:
- `schema_version`
- `run_id`
- `parent_run_id`
- `origin`
- `operator_id`
- `started_at`
- `finished_at`
- `state`
- `initial_question`
- `interview_history`
- `final_interview_decision`
- `reports_by_round`
- `review_plans_by_round`
- `adjudications`
- `final_output`
- `runtime_metrics`
- `errors`
- `control_events`
- `interface_events`

Rules:
- key ordering must be stable for deterministic snapshots
- canceled/failed runs must still persist partial artifact

## 3. Provider Adapter Contract

Interface:
- `name() -> AgentName`
- `auth_status() -> ProviderAuthStatus`
- `health_check() -> ProviderHealth`
- `generate(prompt: PromptEnvelope) -> str`

Auth strategy contract:
- `subscription` mode is attempted first when configured and credential present
- fallback to `api-key` mode if subscription unavailable
- emitted status must explicitly declare chosen mode

`ProviderAuthStatus` fields:
- `provider`
- `ready: bool`
- `effective_mode: subscription|api-key|none`
- `model_id`
- `message`

`ProviderHealth` fields:
- `provider`
- `auth_ok`
- `models_available`
- `latency_ms`
- `error_message`

## 4. Adjudication and Convergence Contract

Inputs:
- refined interview package
- latest report from each of three agents

Deterministic rules:
- comparison is on substantive claims and conclusion polarity
- exactly one status per round
- one mandatory cross-review round before first adjudication
- if `diverged`, run additional cross-review + adjudication until at least two agree or divergence budget exhausted

Output policy:
- `unanimous`: single consolidated final report
- `majority`: majority and minority sections
- `diverged` at budget limit: fail with typed convergence error and partial report

## 5. Run-Control and Follow-Up Contract

### 5.1 `status`

- Returns state, stage, elapsed time, active per-agent tasks, retry counts, timeout markers.
- If no run id supplied, resolves to latest active run for actor/session.

### 5.2 `update`

- Appends instruction to run control queue with monotonic sequence id.
- Orchestrator applies updates at safe checkpoints between sub-steps.
- Applied instructions must be recorded in artifact with stage context.

### 5.3 `cancel`

- Idempotent request: repeated cancels return same terminal intent.
- Orchestrator transitions run to `canceled` at next cancel-safe checkpoint.
- Partial artifact and markdown summary must be persisted.

### 5.4 Follow-up semantics

- `followup` creates a new run with `parent_run_id` reference.
- Child run may reuse prior evidence but must mark reused items with provenance.
- Parent artifact remains immutable.

## 6. Telegram Gateway Contract

Session mapping:
- `chat_id` maps to one logical operator session.
- active run mapping is tracked per `chat_id`.

Identity contract:
- `actor_id` is `telegram:<chat_id>`.
- optional allowlist controls command authorization.

Update handling:
- each Telegram `update_id` processed at most once.
- duplicate/out-of-order updates are ignored with audit event.
- command execution must be idempotent where feasible (`status`, `cancel`).

Service continuity:
- gateway persists last processed `update_id` and session map.
- on restart, bot resumes polling without reprocessing handled updates.

Status snapshot contract:
- `/status` response includes stage summary and per-agent progress snippets from runtime buffers/tmux logs when available.

## 7. Error Contract

Typed categories:
- `ConfigError`
- `AuthError`
- `ProviderError`
- `SearchError`
- `ValidationError`
- `ConvergenceError`
- `ControlConflictError`
- `PersistenceError`
- `TelegramGatewayError`

Guarantees:
- user-facing errors are actionable
- fatal errors use non-zero exit code
- recoverable partial failures still produce artifact when possible

## 8. Compatibility Contract

Supported:
- Ubuntu terminal (primary server target)
- macOS terminal

Non-goals for initial release:
- Windows-specific packaging
- GUI application outside terminal ecosystem
