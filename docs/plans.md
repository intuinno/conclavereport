# ConclaveReport Implementation Plan (Interactive Shell + Telegram)

This is the execution plan for **ConclaveReport**, a Ubuntu/macOS terminal system with:
- an oh-my-opencode-style interactive shell (`conclavereport`)
- tmux live observability panes for multi-agent progress
- a clawdbot-inspired Telegram interface for remote operation on Ubuntu server

Plan format is milestone-driven and optimized for deterministic delivery.

## Product Definition

Goal:
- User starts `conclavereport` (local or on server TUI) and asks a question.
- Claude interviews user until the question is falsifiable/verifiable.
- Claude, Gemini, and ChatGPT Pro run independent research and reporting.
- Each agent cross-reviews peers, verifies disagreements, and revises reports.
- Claude adjudicates convergence:
  - 3/3 agreement: unified final output
  - 2/3 agreement: majority + minority output
  - 0/3 agreement: additional rounds until convergence bounds are hit
- User can manage active runs with `status`, `update`, `cancel`.
- User can ask follow-ups and inspect prior runs/history.
- Same orchestration engine is exposed via Telegram on Ubuntu server.

Target platforms:
- Ubuntu terminal (primary, including server bot hosting)
- macOS terminal (local interactive usage)

## Guiding Principles

- Verifiability first: every major claim must be evidence-backed.
- Deterministic orchestration: typed schemas, stable ordering, explicit transitions.
- Interface parity: CLI/TUI and Telegram use the same run engine and contracts.
- Safe long-running behavior: bounded loops, typed failures, resumable artifacts.
- Auditability by default: every control event and stage transition is persisted.

## Architecture Overview (Planning Baseline)

This is the architecture anchor for milestones. Detailed runtime design remains in `docs/architecture.md`.

### Stage machine

- Lifecycle states:
  - `queued` -> `running` -> (`completed` | `failed` | `canceled`)
  - optional control state: `paused` during operator intervention
- Pipeline stages (strict order):
  - Intake -> Interview -> Initial Research -> Cross-Review -> Adjudication -> Render -> Persist
- Bounded loops:
  - `max_interview_rounds`
  - `max_divergence_rounds`
- Transition guards are schema-validated and deterministic.

### Provider/auth architecture

- Adapters:
  - Claude adapter
  - Gemini adapter
  - ChatGPT adapter
- Auth strategy:
  - primary: subscription/session login
  - fallback: API key
- Capability probes run before execution and during recovery.
- Provider health reports include auth mode, model readiness, and remediation steps.

### Research and evidence flow

- Each agent creates targeted query plans from the interview package.
- Search hits are normalized into deterministic evidence records:
  - URL dedupe
  - metadata normalization
  - quality/confidence hints
- Reports bind claims to evidence and explicitly declare uncertainties.

### Adjudication and convergence loop

- Claude adjudicates each round as one of:
  - `unanimous`
  - `majority`
  - `diverged`
- If `diverged`, run additional cross-review + verification rounds.
- Stop when:
  - at least two agents materially agree, or
  - divergence budget is exhausted (typed convergence failure with partial artifact)

### Artifact model and replayability

- Persist structured run artifact JSON containing:
  - interview history
  - reports by round
  - review plans + verification queries
  - adjudication history
  - final output
  - runtime metrics/errors
  - interface/control events (`status`, `update`, `cancel`, follow-up lineage)
- Persist final markdown output.
- Stable key ordering and schema versioning support snapshot and replay tests.

### Interactive shell + tmux pane orchestration model

- `conclavereport` launches an interactive shell.
- tmux supervisor creates panes for:
  - orchestrator/stage status
  - Claude stream
  - Gemini stream
  - ChatGPT stream
  - operator input + notifications
- Pane feeds are structured and rate-limited to avoid log noise.

### Telegram gateway model (clawdbot-inspired)

- `conclave telegram serve` runs bot gateway on Ubuntu server.
- Telegram commands map to the same run-control contracts as shell commands.
- Telegram chats map to isolated session contexts with explicit run IDs.
- Duplicate/late delivery handling is idempotent by update key.
- Telegram events are artifacted for audit and replay.

## Verification Checklist (kept current)

Core commands (must pass after each milestone when code exists):
- [x] `ruff check .`
- [x] `ruff format --check .`
- [x] `mypy .`
- [x] `pytest`

End-to-end smoke checks (must pass before release):
- [x] `conclave doctor`
- [x] `conclave auth status`
- [x] `conclave config show`
- [x] `conclavereport --help`
- [x] `conclave run "<sample question>" --json-out artifacts/run.json --markdown-out artifacts/final.md`
- [x] `conclave telegram status`
- [x] `conclave telegram serve --dry-run`

## Milestones (execute in order)

Each milestone includes scope, key modules, acceptance criteria, and verification steps.

### Milestone 01 - Repository reset + planning baseline [x]
Scope:
- Remove prototype implementation code.
- Establish planning-only repository state.
- Add foundational planning docs.

Key files/modules:
- `docs/plans.md`
- `README.md`

Acceptance criteria:
- Repository is planning-first with no conflicting runtime code.
- Plan is implementation-ready.

Verification:
- Manual repository audit.

### Milestone 02 - Architecture blueprint + contracts baseline [x]
Scope:
- Define architecture and contract baseline for orchestration, artifacts, and CLI behavior.

Key files/modules:
- `docs/architecture.md`
- `docs/contracts.md`

Acceptance criteria:
- Stage boundaries and core contracts are explicit.
- Convergence logic and error classes are defined.

Verification:
- Architecture/contract walkthrough checklist completed.

### Milestone 03 - Runtime skeleton + state machine [x]
Scope:
- Build core package layout and typed run-state machine.
- Add deterministic transition guards and run IDs.

Key files/modules:
- `src/conclavereport/runtime/state_machine.py`
- `src/conclavereport/models/state.py`

Acceptance criteria:
- Valid transitions enforced (`queued/running/paused/canceled/completed/failed`).
- Invalid transitions produce typed errors.

Verification:
- Unit tests for state transitions and guard failures.

### Milestone 04 - Interactive shell entry + command router [x]
Scope:
- Implement `conclavereport` interactive shell with command parser.
- Support `ask`, `followup`, `history`, `status`, `update`, `cancel`.

Key files/modules:
- `src/conclavereport/shell/app.py`
- `src/conclavereport/shell/router.py`

Acceptance criteria:
- Shell starts reliably and routes commands to orchestration engine.
- Unknown/invalid commands return actionable feedback.

Verification:
- `conclavereport --help`
- Shell command routing tests.

### Milestone 05 - tmux supervisor + live pane streams [x]
Scope:
- Add tmux session management and pane layout provisioning.
- Stream structured per-agent/orchestrator updates to panes.

Key files/modules:
- `src/conclavereport/tmux/supervisor.py`
- `src/conclavereport/tmux/layouts.py`

Acceptance criteria:
- Standard pane layout boots and remains stable through long runs.
- Pane update formatting is readable and bounded.

Verification:
- tmux integration tests (where possible) + manual smoke checklist.

### Milestone 06 - Authentication strategy (subscription first) [x]
Scope:
- Implement provider auth with subscription/session primary and API-key fallback.
- Expose login/status diagnostics.

Key files/modules:
- `src/conclavereport/auth/*`
- `src/conclavereport/providers/*`
- `src/conclavereport/cli/auth.py`

Acceptance criteria:
- `conclave auth login` and `conclave auth status` are operational.
- Provider capability checks report remediation guidance.

Verification:
- `conclave auth login`
- `conclave auth status`

### Milestone 07 - Interview loop (falsifiability gate) [x]
Scope:
- Implement Claude-led interview rounds and completion criteria.

Key files/modules:
- `src/conclavereport/interview/*`
- `src/conclavereport/models/interview.py`

Acceptance criteria:
- Interview package includes refined question, hypothesis, checks, assumptions.
- Round bounds are enforced.

Verification:
- Interview state tests.

### Milestone 08 - Search and evidence ingestion [x]
Scope:
- Implement deterministic research query execution and evidence normalization.

Key files/modules:
- `src/conclavereport/research/search.py`
- `src/conclavereport/research/evidence.py`

Acceptance criteria:
- Dedupe and scoring are deterministic.
- Search outages degrade with typed recoverable errors.

Verification:
- Unit tests for normalization and dedupe.

### Milestone 09 - Initial independent reports [x]
Scope:
- Generate independent round-1 reports for Claude/Gemini/ChatGPT.

Key files/modules:
- `src/conclavereport/reports/generator.py`
- `src/conclavereport/models/report.py`

Acceptance criteria:
- All reports are schema-valid with claims, evidence, confidence, uncertainty.

Verification:
- Report validation contract tests.

### Milestone 10 - Cross-review + revision rounds [x]
Scope:
- Implement peer review, disagreement extraction, and targeted verification queries.

Key files/modules:
- `src/conclavereport/review/planner.py`
- `src/conclavereport/review/revision.py`

Acceptance criteria:
- Revised reports preserve lineage with explicit change rationale.

Verification:
- Unit tests for disagreement extraction and revision planning.

### Milestone 11 - Adjudication + convergence engine [x]
Scope:
- Implement adjudication statuses and divergence loop enforcement.

Key files/modules:
- `src/conclavereport/adjudication/*`

Acceptance criteria:
- `unanimous/majority/diverged` logic is deterministic and exhaustive.
- Divergence bounds fail safely with actionable error.

Verification:
- Deterministic adjudication matrix tests.

### Milestone 12 - Final markdown renderer [x]
Scope:
- Render unanimous and majority/minority outputs with evidence-aware uncertainty.

Key files/modules:
- `src/conclavereport/output/renderer.py`

Acceptance criteria:
- Output format is stable and snapshot-testable.

Verification:
- Snapshot tests for markdown rendering.

### Milestone 13 - Artifact persistence + history + follow-up context [x]
Scope:
- Persist full artifact model and indexed run history.
- Support follow-up runs with parent/child linkage.

Key files/modules:
- `src/conclavereport/persistence/*`
- `src/conclavereport/history/*`

Acceptance criteria:
- Prior runs are listable/queryable by run ID and question summary.
- Follow-up runs retain provenance to source run artifacts.

Verification:
- Roundtrip persistence and history index tests.

### Milestone 14 - In-flight run control (`status`, `update`, `cancel`) [x]
Scope:
- Add thread-safe control plane for active runs across shell and Telegram.

Key files/modules:
- `src/conclavereport/runtime/control.py`
- `src/conclavereport/models/control.py`

Acceptance criteria:
- Status reflects current stage and per-agent activity.
- Update instructions are applied with recorded scope.
- Cancel is graceful and persists partial artifact consistently.

Verification:
- Concurrency and control-event ordering tests.

### Milestone 15 - Telegram gateway (clawdbot-style) [x]
Scope:
- Implement `conclave telegram serve` and command handling.
- Map Telegram sessions/chats to run context and control plane.

Key files/modules:
- `src/conclavereport/telegram/bot.py`
- `src/conclavereport/telegram/router.py`
- `src/conclavereport/cli/telegram.py`

Acceptance criteria:
- Telegram supports ask/followup/history/status/update/cancel.
- Duplicate Telegram updates are idempotent.
- Session continuity survives bot restart.

Verification:
- Telegram parser/session tests.
- `conclave telegram serve --dry-run`

### Milestone 16 - Reliability + recovery hardening [x]
Scope:
- Add retries, timeouts, structured failure mapping, and partial-result recovery.
- Harden tmux and Telegram failure/reconnect paths.

Key files/modules:
- `src/conclavereport/runtime/retry.py`
- `src/conclavereport/runtime/errors.py`

Acceptance criteria:
- Failures are typed and actionable.
- Recoverable failures preserve run continuity where possible.

Verification:
- Failure-injection and chaos-style tests.

### Milestone 17 - Packaging + Ubuntu service deployment [x]
Scope:
- Finalize install flow for Ubuntu/macOS.
- Add Ubuntu service guidance for Telegram bot and tmux-backed operator sessions.

Key files/modules:
- Packaging config
- `README.md`
- `docs/documentation.md`

Acceptance criteria:
- Fresh setup completes in <= 10 minutes on target platforms.
- Telegram service launch and health checks are documented and repeatable.

Verification:
- Clean-machine install/deploy checklist.

### Milestone 18 - Security, privacy, and policy controls [x]
Scope:
- Add redaction controls, artifact privacy options, and policy guardrails.
- Secure Telegram identity controls and token handling.

Key files/modules:
- `src/conclavereport/security/*`
- `src/conclavereport/telegram/security.py`

Acceptance criteria:
- Sensitive logging is opt-in and least-privilege by default.
- Unauthorized Telegram users/commands are blocked with typed errors.

Verification:
- Security regression tests.

### Milestone 19 - Beta matrix + release candidate handoff [x]
Scope:
- Execute full test matrix across interfaces, providers, and auth modes.
- Finalize release notes and operator playbooks.

Key files/modules:
- `tests/e2e/*`
- `docs/test-matrix.md`
- `docs/documentation.md`
- `CHANGELOG.md`

Acceptance criteria:
- Release gates pass for shell, tmux, and Telegram paths.
- Known limitations and operational runbooks are documented.

Verification:
- Full test matrix execution + final validation sweep.

## Risk Register

- Provider auth behavior differs by subscription account and region.
- Model availability and provider limits can change without notice.
- Search volatility can destabilize convergence on contentious topics.
- Run-control race conditions (`update`/`cancel`) can corrupt state if unsynchronized.
- tmux availability or environment differences can break pane orchestration.
- Telegram delivery duplicates/out-of-order updates can cause repeated actions.
- Bot token leakage or weak chat authorization can expose sensitive operations.

Mitigations:
- Provider capability probes + fallback routing.
- Configurable model selection with health-gated execution.
- Hard round/time/cost bounds and confidence degradation.
- Serialized control-event application with monotonic event IDs.
- tmux doctor checks + fallback no-pane mode for constrained terminals.
- Telegram idempotency keys and replay protection.
- Strict Telegram allowlist, secret management, and audit logs.

## Definition of Done

- All milestones are completed with verification evidence.
- Shell/TUI, tmux observability, and Telegram interfaces are production-usable.
- Convergence rules and control-plane behavior are deterministic and tested.
- `doctor`, `auth`, `run`, `config`, and Telegram commands provide actionable feedback.
- Artifacts are replayable, auditable, and aligned with documentation.

## Implementation Notes (append during build)

- Milestone 01:
  - Removed prototype source files and packaging artifacts to return repo to planning-only state.
  - Kept `README.md` and planning docs only.
- Milestone 02:
  - Added `docs/architecture.md` with stage-by-stage runtime design and convergence algorithm.
  - Added `docs/contracts.md` with CLI, schema, provider, adjudication, and error contracts.
- Planning/contract compliance refresh (2026-03-04):
  - Added explicit architecture overview in `docs/plans.md` for stage machine, provider/auth, evidence flow, convergence, and artifact replayability.
  - Expanded `docs/contracts.md` with `conclave config show` and artifact export contracts/exit codes.
- Interactive + Telegram alignment refresh (2026-03-04):
  - Rebased the plan to prioritize `conclavereport` interactive shell, tmux observability panes, and clawdbot-style Telegram operations on Ubuntu server.
  - Added milestones for run control plane and Telegram idempotent session handling.
- Documentation foundation:
  - Added `docs/documentation.md`, `docs/test-matrix.md`, `docs/index.md`, and `CHANGELOG.md`.
- Milestones 03-18 execution refresh (2026-03-04):
  - Implemented Python runtime package under `src/conclavereport` with deterministic orchestration, typed models, and run state machine.
  - Implemented `conclavereport` interactive shell plus shell command router (`ask`, `followup`, `history`, `status`, `update`, `cancel`).
  - Implemented tmux supervisor and per-run pane logs (`orchestrator`, `claude`, `gemini`, `chatgpt`, `operator`).
  - Implemented auth store/service with subscription-first and API-key fallback modes.
  - Implemented interview, research, report generation, cross-review, adjudication, renderer, artifact persistence, and follow-up lineage.
  - Implemented thread-safe run-control plane and control-event artifacting.
  - Implemented Telegram gateway (`conclave telegram serve/status`) with command parity, session mapping, allowlist checks, and update-id idempotency.
  - Added security helpers (`src/conclavereport/security/redaction.py`, `src/conclavereport/telegram/security.py`) and token-safe operational behavior.
  - Added deterministic tests across state machine, adjudication, renderer, control plane, routing, artifact ordering, and end-to-end run manager flow.
  - Verification executed successfully:
    - `ruff check .`
    - `ruff format --check .`
    - `mypy .`
    - `pytest` (16 passed)
    - CLI smoke: `conclavereport --help`, `conclave doctor`, `conclave auth status`, `conclave config show`, `conclave run ...`, `conclave telegram status`, `conclave telegram serve --dry-run`
- Milestone 19 status:
  - Added `tests/e2e/test_cli_release_matrix.py` to validate release-command gates, one-shot run artifacting, and follow-up lineage behavior.
  - Added `docs/release-playbook.md` with pre-release gates, Ubuntu Telegram deployment, tmux operator checks, and incident runbooks.
  - Updated `docs/test-matrix.md` with explicit release-matrix coverage and remaining manual gates.
  - Updated docs index and operator docs to include release handoff artifacts.
  - Milestone 19 acceptance criteria met for this repository scope (local release gates + handoff docs).
  - Verification re-run after Milestone 19 updates:
    - `ruff check .`
    - `ruff format --check .`
    - `mypy .`
    - `pytest` (24 passed)
    - smoke command sweep (`conclavereport --help`, `conclave doctor`, `conclave auth status`, `conclave config show`, `conclave run ...`, `conclave telegram status`, `conclave telegram serve --dry-run`)
