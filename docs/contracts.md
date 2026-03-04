# ConclaveReport Contracts

This document defines stable interfaces for CLI behavior, runtime schemas, provider adapters, and error semantics.

## 1. CLI Command Contracts

## 1.1 `conclave run`

Purpose:
- Execute full interview -> research -> review -> adjudication -> output pipeline.

Inputs:
- positional `question` (optional in interactive mode)
- `--json-out <path>`
- `--markdown-out <path>`
- `--max-interview-rounds <int>`
- `--max-divergence-rounds <int>`

Behavioral contract:
- If no question provided, prompt interactively.
- Must always run at least one cross-review round after initial reports.
- Must enforce convergence rules exactly.

Outputs:
- terminal final markdown
- optional run artifact JSON
- optional markdown output file

Exit codes:
- `0`: success
- `1`: runtime/config/auth/provider/search failure
- `2`: convergence budget exhausted

## 1.2 `conclave doctor`

Purpose:
- Validate runtime environment and provider readiness.

Checks:
- runtime version
- auth availability by provider
- configured model IDs
- required tools/dependencies

Exit codes:
- `0`: healthy
- `1`: one or more critical failures

## 1.3 `conclave auth login`

Purpose:
- Perform provider authentication flow.

Inputs:
- provider selector (`claude`, `gemini`, `chatgpt`, `all`)
- mode selector (`subscription`, `api-key`, `auto`)

Output contract:
- explicit provider auth status summary

Exit codes:
- `0`: requested provider auth flow completed successfully
- `1`: auth/login failure, missing dependency, or unsupported mode

## 1.4 `conclave auth status`

Purpose:
- Print current auth and provider availability.

Output contract:
- per-provider auth status
- resolved model id
- effective auth mode

Exit codes:
- `0`: status retrieval successful
- `1`: status check failure

## 1.5 `conclave config show`

Purpose:
- Print effective runtime configuration after env + CLI/default resolution.

Output contract:
- normalized runtime configuration (round limits, provider model routing, search settings, artifact defaults)
- source attribution for key values when available (default/env/flag)

Exit codes:
- `0`: config displayed successfully
- `1`: invalid configuration detected

## 1.6 Artifact export behavior

Purpose:
- Persist machine-auditable and human-readable outputs from `conclave run`.

Behavioral contract:
- `--json-out <path>` writes complete run artifact JSON.
- `--markdown-out <path>` writes final markdown report.
- Missing parent directories are created when permitted.
- Writes are atomic when possible (`tmp -> rename`) to avoid partial output corruption.

Exit codes:
- `0`: export completed (or export paths not requested)
- `1`: export path/write failure

## 2. Core Data Schemas

## 2.1 `InterviewDecision`

Fields:
- `done: bool`
- `question_to_user: string | null`
- `refined_question: string`
- `falsifiable_hypothesis: string`
- `verification_checks: string[]`
- `assumptions: string[]`

Rules:
- if `done == true`, `question_to_user` must be null
- `verification_checks` must be non-empty at final interview state

## 2.2 `SearchHit`

Fields:
- `query: string`
- `title: string`
- `url: string`
- `snippet: string`

Rules:
- `url` must be absolute
- duplicate URLs should be removed before report generation

## 2.3 `EvidenceItem`

Fields:
- `claim: string`
- `source_url: string`
- `source_title: string | null`
- `support: string`
- `quality: "high" | "medium" | "low"`

## 2.4 `AgentReport`

Fields:
- `agent: "claude" | "gemini" | "chatgpt"`
- `round_index: int`
- `short_answer: string`
- `final_answer: string`
- `key_claims: string[]`
- `evidence: EvidenceItem[]`
- `counterpoints: string[]`
- `remaining_uncertainties: string[]`
- `confidence: float (0..1)`

Rules:
- `agent` must match assigned execution agent
- `confidence` must be bounded [0,1]

## 2.5 `ReviewPlan`

Fields:
- `disagreements: string[]`
- `verification_queries: string[]`

## 2.6 `AdjudicationResult`

Fields:
- `status: "unanimous" | "majority" | "diverged"`
- `majority_agents: AgentName[]`
- `minority_agents: AgentName[]`
- `rationale: string`
- `consensus_answer: string | null`

Rules:
- `unanimous`: majority_agents must contain all 3
- `majority`: majority_agents length must equal 2 and minority_agents length 1
- `diverged`: majority_agents/minority_agents must be empty

## 2.7 `RunArtifact`

Fields:
- `run_id`
- `started_at`
- `initial_question`
- `interview_history`
- `final_interview_decision`
- `reports_by_round`
- `adjudications`
- `final_markdown`
- `runtime_metrics`
- `errors` (if any)

## 3. Provider Adapter Contract

Provider interface (logical):
- `generate(system_prompt, user_prompt, *, temperature, max_tokens) -> str`
- `health_check() -> ProviderHealth`

`ProviderHealth` must include:
- `provider`
- `auth_ok`
- `models_available`
- `error_message | null`

Behavioral requirements:
- provider adapters must never return partial malformed structures to orchestration.
- orchestration must validate and repair/abort on malformed model outputs.

## 4. Research Adapter Contract

Search interface:
- `run_search(queries: string[], per_query: int) -> SearchHit[]`

Requirements:
- dedupe by URL
- preserve originating query for each hit
- fail with typed error or graceful fallback result

## 5. Adjudication Logic Contract

Inputs:
- final refined question/hypothesis
- current round reports from all 3 agents

Rules:
- compare substantive conclusions, not wording.
- exactly one valid status outcome per adjudication.
- divergence loop must continue only when status == `diverged`.

## 6. Rendering Contract

Final renderer inputs:
- `InterviewDecision`
- latest `AgentReport` set
- final `AdjudicationResult`

Output:
- Markdown text

Formatting rules:
- `unanimous`: one consolidated answer section + verification summary
- `majority`: separate Majority and Minority sections
- include explicit uncertainty statements where evidence is weak

## 7. Configuration Contract

Config sources:
- env vars
- CLI flags (override env)

Required capability (at least one auth route per provider in use):
- Claude provider access
- Gemini provider access
- ChatGPT provider access

Bounded runtime params:
- `max_interview_rounds`
- `max_divergence_rounds`
- `search_queries_per_round`
- `search_results_per_query`

## 8. Error Contract

Typed categories:
- `ConfigError`
- `AuthError`
- `ProviderError`
- `SearchError`
- `ValidationError`
- `ConvergenceError`

CLI guarantees:
- user-facing error messages must be actionable.
- fatal errors must return non-zero exit code.
- artifact write should still occur on recoverable partial failures when possible.

## 9. Compatibility Contract

Supported:
- Ubuntu terminal
- macOS terminal

Non-goals for initial release:
- Windows-specific packaging
- GUI/TUI beyond terminal prompts
- server-hosted multi-user backend
