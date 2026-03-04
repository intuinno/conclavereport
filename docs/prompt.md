You are Codex acting as a senior staff engineer and tech lead. Build a polished, locally runnable "ConclaveReport" interactive terminal CLI from scratch, with a clawdbot-inspired Telegram interface.

Core goals

* This must be impressive to non-engineers in a live demo (clear interview flow, transparent multi-agent research, majority/minority synthesis, live progress view, Telegram access).
* This must also be impressive to engineers (clean architecture, strong schemas, deterministic orchestration, robust failure handling, reproducible artifacts).
* You will run for hours: plan first, then implement milestone by milestone. Do not skip the planning phase.

Hard requirements

* Local run experience: one install flow and clear commands. Must run on Ubuntu and macOS terminals.
* Tech stack: Python 3.10+ CLI (Typer/Rich/Textual/prompt-toolkit equivalent), open source dependencies only.
* Terminal-first UX: running `conclavereport` opens an interactive shell session (oh-my-opencode style), no GUI required.
* tmux integration is required: dedicated panes show per-agent progress (Claude/Gemini/ChatGPT), orchestrator state, and current run status.
* Add a clawdbot-style Telegram interface for remote operation on Ubuntu server:

  * users can access and operate the same service through Telegram chat
  * Telegram commands map to the same orchestration engine as CLI/TUI
  * Telegram mode must support interviews, follow-ups, run history, and run control (`status`, `update`, `cancel`)
* Supports Claude, Gemini, and ChatGPT Pro in one orchestration pipeline.
* Authentication strategy:

  * primary: subscription login/session-based auth
  * fallback: API key auth where needed
* Every milestone must include verification steps (lint, typecheck, tests, deterministic snapshot checks where relevant).

Deliverable
A repo that contains:

* A working interactive CLI/TUI and Telegram interface implementing the workflow below
* A complete documentation set (`plans.md`, `architecture.md`, `contracts.md`, `documentation.md`, `test-matrix.md`)
* A `prompt.md` and `implement.md` to drive future autonomous implementation runs
* Commands/scripts for shell launch, doctor, auth status/login, config display, run history, artifact export, and Telegram bot service management
* A `plans.md` file capturing the full implementation plan and ongoing notes

Product spec (build this)

A) Interactive shell entry + control model

* User launches `conclavereport` and enters an interactive shell.
* User can also interact remotely via Telegram (clawdbot-inspired command model) against the same Ubuntu-hosted service.
* Shell supports natural question entry and command mode.
* Shell must support run control during execution:

  * `status` (show current stage, active agent tasks, retries/timeouts, elapsed time)
  * `update` (submit clarification or scope update to an in-flight run)
  * `cancel` (gracefully stop an in-flight run and persist partial artifact)
* Shell supports follow-up workflows:

  * user asks follow-up questions against a previous run context
  * system can reuse or extend prior evidence/artifacts with clear lineage
* Shell supports run history retrieval on demand:

  * list previous questions/runs
  * inspect and reopen a prior run by run id

B) tmux live observability

* Provide tmux layout management for interactive sessions.
* At minimum, panes show:

  * orchestrator/stage machine status
  * Claude progress/output stream
  * Gemini progress/output stream
  * ChatGPT progress/output stream
  * user command input and summarized notifications
* Pane updates should be structured and readable, not noisy.

C) Telegram interface (clawdbot-inspired)

* Provide `conclave telegram serve` for Ubuntu server deployment.
* Telegram bot supports command and conversational flows:

  * start or resume a run
  * respond to interview questions
  * ask follow-up questions
  * request run history
  * request run status
  * send `update` instructions
  * cancel active run
* Telegram chat sessions are mapped to isolated run contexts with explicit run IDs.
* Telegram users can request current tmux/TUI status snapshots (stage summary + per-agent progress snippets).
* Bot must handle reconnect/restart safely and preserve conversation/run continuity.

D) Question intake + interview

* User asks one question (or follow-up).
* Claude interviews user until the question becomes falsifiable/verifiable.
* Output interview package includes:

  * refined question
  * falsifiable hypothesis
  * verification checks
  * assumptions

E) Initial independent research

* Claude, Gemini, and ChatGPT Pro each:

  * plan targeted web queries
  * run research
  * generate independent report
* Reports must include evidence links, confidence, uncertainties, and key claims.

F) Cross-review verification

* Each agent reviews the other two reports.
* Each agent identifies disagreements and runs additional verification research.
* Each agent updates its report based on evidence.

G) Convergence adjudication

* Claude adjudicates report alignment:

  * `unanimous`: all three materially agree
  * `majority`: exactly two agree
  * `diverged`: all three materially disagree

H) Final output policy

* If unanimous: Claude outputs one consolidated final report.
* If majority: Claude outputs majority + minority reports.
* If diverged: rerun cross-review + research rounds until at least two agree, subject to configured max divergence rounds.

I) Artifacting and replayability

* Persist full run artifact as JSON:

  * interview history
  * reports by round
  * review plans and verification queries
  * adjudication history
  * final output
  * runtime metrics/errors
  * interactive control events (`status`, `update`, `cancel`, follow-ups)
  * interface event stream (CLI/TUI/Telegram origin, command payloads, timestamps, operator identity)
* Persist final markdown report.
* Keep artifact structured so results are auditable and replayable.

J) CLI, shell, and Telegram surface

* `conclavereport` (start interactive shell)
* `conclave run [question]` (optional non-interactive one-shot mode)
* `conclave doctor`
* `conclave auth login`
* `conclave auth status`
* `conclave config show`
* `conclave telegram serve`
* `conclave telegram status`
* Interactive shell commands at minimum:

  * `ask <question>`
  * `followup <run_id> <question>`
  * `history [--limit N]`
  * `status [run_id]`
  * `update <run_id> <instruction>`
  * `cancel <run_id>`
* Telegram commands (clawdbot-style slash commands) at minimum:

  * `/ask <question>`
  * `/followup <run_id> <question>`
  * `/history [limit]`
  * `/status [run_id]`
  * `/update <run_id> <instruction>`
  * `/cancel <run_id>`

K) Reliability and safety

* Bounded interview rounds and divergence rounds.
* Retry + timeout handling for provider/search failures.
* Typed, actionable user-facing errors.
* Confidence should degrade explicitly when evidence quality is weak.
* Cancel/update operations must be race-safe and leave artifacts consistent.
* Telegram integration must handle API/network interruptions, duplicate delivery, and command idempotency.

L) Determinism and quality

* Structured schemas for all core outputs (interview, report, review plan, adjudication, artifact, interactive events).
* Deterministic adjudication and renderer tests on fixed inputs.
* Snapshot tests for markdown output and artifact ordering where feasible.
* Deterministic tests for command routing and run-state transitions (`queued/running/paused/canceled/completed/failed`).
* Deterministic tests for Telegram command parsing, session mapping, and event ordering.

Process requirements (follow strictly)

1. PLANNING FIRST (write this before coding):

   * Create `docs/plans.md` with milestone plan (at least 14 milestones).
   * For each milestone include: scope, key files/modules, acceptance criteria, and verification commands.
   * Include risk register and mitigation plan.
   * Include architecture overview section covering:

     * stage machine
     * provider/auth architecture
     * research and evidence flow
     * adjudication and convergence loop
     * artifact model and replayability
     * interactive shell + tmux pane orchestration model
     * Telegram gateway architecture (clawdbot-style commands -> run control -> artifacted events)

2. CONTRACTS SECOND:

   * Create `docs/contracts.md` with explicit contracts for:

     * CLI commands, shell commands, and exit codes
     * provider adapters
     * schema models
     * adjudication rules
     * error categories
     * run-control events (`status`, `update`, `cancel`) and follow-up semantics
     * Telegram command/update contracts, identity mapping, and idempotency handling

3. IMPLEMENT THIRD:

   * Implement one milestone at a time.
   * After each milestone: run verification commands, fix all failures, and log decisions in `docs/plans.md`.
   * Keep diffs small and reviewable.

4. DOCS ALWAYS IN SYNC:

   * Update `docs/documentation.md` and `CHANGELOG.md` as behavior evolves.
   * Keep `docs/test-matrix.md` current with real coverage and release gates.

5. If complexity tradeoffs appear:

   * Prefer correctness and verifiability over speed/features.
   * Document tradeoffs in `docs/plans.md` Implementation Notes.

Start now.
First, create/verify `docs/plans.md` is coherent and complete for the interactive-shell + tmux + Telegram model on Ubuntu server. Do NOT start coding runtime before planning and contracts are complete.
