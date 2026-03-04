# ConclaveReport Test Matrix

This matrix tracks implemented deterministic coverage and release-gate checks.

## 1. Automated Test Coverage (Implemented)

### 1.1 State Machine

- `tests/test_state_machine.py`
- validates legal/illegal run-state transitions
- validates stage-loop transitions (`cross_review <-> adjudication`)

### 1.2 Adjudication Determinism

- `tests/test_adjudication.py`
- validates deterministic output classes:
  - unanimous
  - majority
  - diverged

### 1.3 Rendering Structure

- `tests/test_renderer_snapshot.py`
- validates majority/minority markdown sections and adjudication status rendering

### 1.4 Control Plane Ordering

- `tests/test_control_plane.py`
- validates monotonic event sequence and update draining behavior

### 1.5 Artifact Determinism

- `tests/test_artifact_ordering.py`
- validates stable key ordering for artifact serialization

### 1.6 Command Routing

- `tests/test_shell_router.py`
- `tests/test_telegram_router.py`
- validates command parsing and command-to-runtime routing behavior

### 1.7 End-to-End Runtime Smoke (Unit-Tested)

- `tests/test_run_manager.py`
- launches run through full pipeline with deterministic offline search fallback
- validates artifact and markdown persistence

### 1.8 Release Matrix E2E

- `tests/e2e/test_cli_release_matrix.py`
- validates release command gates:
  - `doctor`, `auth status`, `config show`, `telegram status`, `telegram serve --dry-run`
- validates one-shot run artifact/markdown export
- validates follow-up lineage (`--parent-run-id`) and Telegram status continuity

## 2. Static Gates

Required gates:
- `ruff check .`
- `ruff format --check .`
- `mypy .`
- `pytest`

Current status (executed 2026-03-04):
- passed (`24 passed`)

## 3. CLI/Service Smoke Gates

Executed commands (2026-03-04):
- `conclavereport --help`
- `conclave doctor`
- `conclave auth status`
- `conclave config show`
- `conclave run "Will EV battery costs decline by 2030?" --json-out artifacts/run.json --markdown-out artifacts/final.md`
- `conclave telegram status`
- `conclave telegram serve --dry-run`

All commands completed successfully in local validation.

## 4. Platform and Auth Matrix (Release Expectations)

### 4.1 Platforms

- Ubuntu latest LTS: required
- macOS latest stable: required

### 4.2 Auth modes

- subscription-only credentials
- API-key-only fallback
- mixed credentials across providers

### 4.3 Convergence classes

- unanimous
- majority
- divergence with bounded failure

## 5. Manual/Operational Gates

Still required before production rollout:
- Ubuntu server Telegram soak test (long-poll reconnect, restart continuity)
- tmux pane readability and long-run noise check
- provider real-auth execution using production credentials
- contested-topic convergence behavior review with operators

## 6. Known Gaps

- Live external-provider integration tests are not yet in CI (current adapters are deterministic simulation).
- Cross-platform automation for Ubuntu/macOS is still a release-process responsibility, not CI-enforced.
- Security validation is functional but not penetration-grade.
