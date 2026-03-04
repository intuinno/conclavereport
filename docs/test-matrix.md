# ConclaveReport Test Matrix

This matrix defines required validation coverage for the CLI implementation.

## 1. Coverage Dimensions

Dimensions:
- auth mode
- provider availability
- question type
- convergence outcome
- runtime failure mode

Auth modes:
- subscription login
- API key fallback
- mixed mode

Provider availability sets:
- all three providers available
- one provider unavailable
- two providers unavailable (expected failure)

Question types:
- factual binary claim
- forecasting claim with bounded time horizon
- policy/regulatory claim
- domain-technical claim

Convergence outcomes:
- unanimous
- majority
- diverged then converged
- diverged then bounded-fail

## 2. Core End-to-End Scenarios

## 2.1 Happy path unanimous

- auth: subscription for all providers
- question: factual binary
- expected: unanimous, single final report

## 2.2 Majority path

- auth: mixed
- question: contested technical claim
- expected: majority + minority sections

## 2.3 Divergence recovery path

- auth: all available
- question: ambiguous framing initially
- expected: at least one extra review round before majority/unanimous

## 2.4 Divergence budget exhaustion

- auth: all available
- question: intentionally adversarial/underspecified
- config: low `max_divergence_rounds`
- expected: bounded failure with actionable message

## 2.5 Provider auth restriction

- auth: subscription token restricted for one provider
- expected: provider-specific auth error and remediation guidance

## 2.6 Search degradation

- induced search failure
- expected: run degrades gracefully; uncertainty/confidence reflects weak evidence

## 3. Contract Validation Tests

Mandatory suites:
- schema validation for all model outputs
- JSON repair pass behavior
- adjudication rule validation
- renderer output structure by status
- artifact roundtrip serialization

## 4. Determinism Tests

Determinism requirements:
- stable adjudication behavior for identical report inputs
- stable markdown rendering for identical artifact input
- stable artifact ordering for repeated runs with fixed mocked providers/search

Suggested tests:
- snapshot tests for final markdown
- fixture tests for adjudication matrix
- fixed-seed mocked pipeline replay

## 5. Failure Injection Tests

Inject and validate:
- provider timeout
- provider malformed JSON
- provider rate-limit response
- search backend timeout
- artifact write failure

Expected behavior:
- typed error category
- non-zero exit code
- actionable operator message

## 6. CLI UX Tests

Verify:
- interactive interview prompts
- non-interactive mode behavior
- `--json-out` and `--markdown-out` paths
- doctor/auth command summaries

## 7. Platform Matrix

Target environments:
- Ubuntu latest LTS terminal
- macOS latest stable terminal

For each platform validate:
- install flow
- auth flow
- run flow
- artifact output

## 8. Release Gate

Release candidate must satisfy:
- all contract tests pass
- all end-to-end scenarios pass except known documented limits
- platform matrix pass
- no high-severity auth/reliability bugs open
