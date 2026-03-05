# Changelog

## [Unreleased]

### Added
- npm launcher package (`package.json`, `bin/conclave.js`, `bin/conclavereport.js`) that invokes the Python runtime and supports optional auto-install of the pip package.
- Full Python runtime implementation under `src/conclavereport`.
- Interactive shell entrypoint `conclavereport` with command router:
  - `ask`, `followup`, `history`, `status`, `update`, `cancel`.
- Typer CLI `conclave` commands:
  - `run`, `doctor`, `auth login`, `auth status`, `config show`, `telegram serve`, `telegram status`.
- Deterministic orchestration pipeline:
  - interview stage
  - independent per-agent reports
  - cross-review rounds
  - convergence adjudication (`unanimous`, `majority`, `diverged`)
  - final markdown rendering
- Artifact and history persistence with replayable JSON + markdown outputs.
- Thread-safe control plane for in-flight `status/update/cancel` operations.
- tmux pane supervisor and per-run progress logs.
- Telegram gateway with:
  - slash command parity
  - per-chat session mapping
  - duplicate update idempotency
  - restart continuity via persisted state
  - allowlist-based authorization controls
- Security utilities for secret redaction and Telegram authorization checks.
- Test suite covering state machine, adjudication, rendering, control plane, routers, artifact ordering, and run manager integration.
- E2E release matrix tests in `tests/e2e/test_cli_release_matrix.py`.
- Release handoff playbook in `docs/release-playbook.md`.

### Changed
- Repository transitioned from docs-only planning state to runnable implementation state.
- Documentation synchronized with implemented behavior (`README.md`, `docs/documentation.md`, `docs/test-matrix.md`, `docs/plans.md`, `docs/contracts.md`).

### Verified
- `ruff check .`
- `ruff format --check .`
- `mypy .`
- `pytest` (16 passed)
- CLI smoke commands:
  - `conclavereport --help`
  - `conclave doctor`
  - `conclave auth status`
  - `conclave config show`
  - `conclave run ... --json-out ... --markdown-out ...`
  - `conclave telegram status`
- `conclave telegram serve --dry-run`
- `npm run build`
- `npm run pack:check`
- `npm run publish:dry-run`
