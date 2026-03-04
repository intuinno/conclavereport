# ConclaveReport Architecture

ConclaveReport is a local terminal orchestration tool for multi-model research convergence.

## 1. System Goal

Given one user question, produce a final answer that is:
- falsifiable/verifiable
- evidence-backed
- generated through multi-agent disagreement testing

Core agents:
- Claude (interviewer + adjudicator + final renderer)
- Gemini (independent researcher)
- ChatGPT Pro (independent researcher)

## 2. Design Principles

- Verification before synthesis: unverified claims must lower confidence.
- Structured state at every stage: interview, reports, reviews, adjudication.
- Deterministic orchestration: bounded rounds and explicit stop conditions.
- Human-auditable process: preserve all intermediate artifacts.

## 3. Runtime Components

### 3.1 CLI Runtime

Responsibilities:
- Parse command-line arguments.
- Run interactive prompt loop when needed.
- Print progress and final output.
- Persist artifacts (`json`, `md`).

Target stack:
- Python 3.10+
- Typer/Rich-style command UX

### 3.2 Orchestration Engine

Responsibilities:
- Execute stage machine from interview through final render.
- Track round count and convergence state.
- Trigger retries and fail-safe exits.

### 3.3 Provider Layer

Responsibilities:
- Uniform interface for Claude/Gemini/ChatGPT model calls.
- Support auth backends:
  - Primary: subscription login/session auth.
  - Fallback: API key credentials.
- Expose provider capability checks (model availability, auth validity).

### 3.4 Research Layer

Responsibilities:
- Generate targeted web queries.
- Ingest and normalize search results.
- Deduplicate sources and generate evidence candidate pool.

### 3.5 Review and Adjudication Layer

Responsibilities:
- Compute disagreements among reports.
- Plan verification queries per agent.
- Determine status: `unanimous`, `majority`, `diverged`.

### 3.6 Artifact and Persistence Layer

Responsibilities:
- Save full run record for replay and audit.
- Save final markdown result.
- Store enough metadata to replay adjudication decisions.

## 4. End-to-End Stage Flow

### Stage A - Intake + Claude Interview

Input:
- raw user question

Output:
- refined question
- falsifiable hypothesis
- verification checklist
- assumptions

Exit:
- done criteria met or max interview rounds reached

### Stage B - Initial Independent Reports (Round 1)

Each agent runs:
1. query planning
2. web research
3. independent report generation

Output:
- `AgentReport` per agent

### Stage C - Cross-Review Verification (Round N)

Each agent:
1. reads peer reports
2. identifies disagreements
3. runs targeted verification search
4. revises own report

Output:
- revised `AgentReport` per agent

### Stage D - Claude Adjudication

Claude classifies results:
- `unanimous`: all three materially agree
- `majority`: exactly two agree
- `diverged`: all three materially disagree

### Stage E - Convergence Loop

If `diverged`, repeat Stage C + Stage D until:
- `unanimous` or `majority`, or
- `max_divergence_rounds` exceeded

### Stage F - Final Rendering

Claude emits:
- unified final report (if unanimous), or
- majority + minority sections (if majority)

## 5. Convergence Algorithm (Contract)

Pseudo-flow:

1. Interview until refined/falsifiable package is ready.
2. Run initial reports for all 3 agents.
3. Run one mandatory cross-review round.
4. Adjudicate.
5. While status == `diverged` and round budget remains:
6.   run another cross-review verification round.
7.   adjudicate again.
8. If still diverged after budget: fail with bounded-error outcome.
9. Render final markdown based on adjudication status.

## 6. Auth Architecture

Primary mode:
- Subscription login/session-based provider access.

Secondary mode:
- API-key access when subscription flow is unavailable or restricted.

Provider readiness check at startup should validate:
- auth state
- reachable model IDs
- usable provider aliases for this run

## 7. Error and Reliability Model

Error classes:
- configuration errors
- auth errors
- provider API/runtime errors
- research/search errors
- schema validation errors
- convergence budget exhaustion

Reliability controls:
- retry with backoff for transient provider/search errors
- per-stage timeout boundaries
- strict JSON/schema validation with repair pass
- bounded rounds for interview and divergence loops

## 8. Security and Privacy Model

- Do not persist secrets in artifacts.
- Redact sensitive prompt fields when logging is enabled.
- Support configurable artifact retention.
- Separate operational logs from report outputs.

## 9. Artifacts and Replayability

Each run artifact should preserve:
- interview history
- all reports by round and agent
- review plans and verification queries
- adjudication results per round
- final markdown
- timings and error events

This enables post-run audit and deterministic replay of workflow decisions.

## 10. Cross-Platform Considerations

Ubuntu/macOS requirements:
- Python runtime and CLI packaging.
- terminal-safe interactive prompts.
- environment-variable based config.
- stable behavior in both interactive and non-interactive shells.
