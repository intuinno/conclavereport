# ConclaveReport Documentation

This document is the operator guide for ConclaveReport.

## 1. What ConclaveReport Is

ConclaveReport is a terminal CLI that orchestrates a structured research process across Claude, Gemini, and ChatGPT Pro.

Workflow summary:
1. Claude interviews the user until the question is falsifiable/verifiable.
2. All three agents produce independent research reports.
3. Each agent reviews peer reports and performs additional verification research.
4. Claude adjudicates convergence.
5. Claude renders the final output.

Convergence outcomes:
- `unanimous` (3/3 agree): unified final answer
- `majority` (2/3 agree): majority and minority reports
- `diverged` (0/3 agree): additional review/research rounds until at least 2 agree, subject to configured bounds

## 2. Repository Status

Current state:
- Planning and documentation phase.
- Runtime implementation is intentionally not present yet.

Use this documentation as the implementation and operation contract.

## 3. Planned Command Surface

Planned commands:
- `conclave run`
- `conclave doctor`
- `conclave auth login`
- `conclave auth status`
- `conclave config show`

## 4. Setup Prerequisites (Target Runtime)

Platform:
- Ubuntu
- macOS

Runtime dependencies (target):
- Python 3.10+
- Network access for provider and search APIs
- Provider auth configured (subscription login primary, API key fallback)

## 5. Authentication Model

Primary:
- subscription login/session-based provider auth

Fallback:
- API key-based provider auth

Operational expectation:
- `conclave auth status` should report provider readiness before `conclave run`.

## 6. Run Workflow (Operator View)

1. Start run:
   - `conclave run "<question>"`
2. Answer Claude interview prompts.
3. Watch progress stages:
   - interview
   - round-1 reports
   - cross-review round(s)
   - adjudication
   - final render
4. Optional artifacts:
   - `--json-out artifacts/run.json`
   - `--markdown-out artifacts/final.md`

## 7. Output Semantics

Final markdown output:
- Must clearly state answer and confidence posture.
- Must include cited evidence links.

When unanimous:
- single final answer + verification summary

When majority:
- Majority Report section
- Minority Report section

## 8. Reliability and Guardrails

Configured bounds prevent infinite loops:
- max interview rounds
- max divergence rounds

Runtime should use:
- retries with backoff for transient failures
- explicit timeouts
- typed error reporting

## 9. Artifact Model

A run artifact should include:
- initial question
- interview history and final interview decision
- per-round reports by agent
- review plans and verification queries
- adjudication outcomes
- final markdown output
- runtime metrics and errors

## 10. Troubleshooting Guide (Target)

## 10.1 Auth failures

Symptoms:
- provider unauthorized
- missing connected provider

Actions:
- run `conclave auth status`
- re-run `conclave auth login` for the failing provider
- switch auth mode to fallback API key if subscription token is restricted

## 10.2 Model unavailable

Symptoms:
- requested model not found or not enabled

Actions:
- run `conclave doctor`
- update provider model mapping config

## 10.3 Search outage or degraded retrieval

Symptoms:
- low/no evidence returned

Actions:
- retry run
- reduce query fan-out or change search provider config
- inspect artifact for failed query groups

## 10.4 Persistent 3-way divergence

Symptoms:
- repeated `diverged` adjudications

Actions:
- increase `max_divergence_rounds`
- refine question specificity through interview
- manually review minority claim quality in artifact output

## 11. Repo Structure Overview

Current docs-first layout:
- `README.md`
- `docs/plans.md`
- `docs/architecture.md`
- `docs/contracts.md`
- `docs/documentation.md`
- `docs/test-matrix.md`
- `docs/index.md`

## 12. Implementation Phase Notes

During implementation, keep this document synchronized with actual command behavior and examples.
