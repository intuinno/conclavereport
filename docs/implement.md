# ConclaveReport Implementation Execution Guide

This document defines how to execute the roadmap in `docs/plans.md` without drift.

## Non-Negotiable Rule

- Do not stop midway through milestone execution for plan reconfirmation.
- Continue through the current milestone until acceptance criteria and verification are complete.

## Source of Truth

- `docs/plans.md` is authoritative for scope and milestone order.
- `docs/contracts.md` is authoritative for interfaces and behavior.
- `docs/architecture.md` is authoritative for system boundaries and stage flow.

If conflict is discovered:
1. update `docs/plans.md` decision note first
2. implement based on updated plan

## Execution Loop Per Milestone

1. Implement scoped changes only.
2. Add/update tests for milestone behavior.
3. Run verification commands.
4. Fix all failures.
5. Record notable decisions in `docs/plans.md` Implementation Notes.

## Required Verification Commands

Run when code exists:
- `ruff check .`
- `ruff format --check .`
- `mypy .`
- `pytest`

For CLI milestones additionally run:
- `conclave doctor`
- `conclave auth status`
- `conclave run "<sample question>" --json-out artifacts/run.json --markdown-out artifacts/final.md`

## Bug Handling Protocol

When a bug is found:
1. create a failing test first
2. apply fix
3. verify test passes
4. log short root-cause/fix note in `docs/plans.md`

## Determinism Requirements

Must be enforced by tests for:
- structured model output validation/repair
- adjudication outcomes from fixed inputs
- markdown renderer output snapshots
- artifact serialization ordering

## Documentation Sync Rule

After each milestone, keep these docs aligned with reality:
- `docs/plans.md`
- `docs/contracts.md`
- `docs/documentation.md`
- `docs/test-matrix.md`
- `CHANGELOG.md`

## Release Completion Checklist

A release candidate is valid only when:
- all required milestones are checked in `docs/plans.md`
- convergence rules are covered by tests
- auth flows are validated on Ubuntu and macOS terminals
- operator docs are accurate and complete
