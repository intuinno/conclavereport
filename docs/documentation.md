# ConclaveReport Documentation

This guide covers installation, operations, and troubleshooting for the implemented ConclaveReport runtime.

## 1. Runtime Summary

ConclaveReport runs a deterministic multi-agent workflow:
1. Interview to refine a falsifiable question.
2. Independent reports from Claude, Gemini, and ChatGPT.
3. Mandatory cross-review and revision rounds.
4. Claude adjudication (`unanimous`, `majority`, `diverged`).
5. Final markdown rendering + full artifact persistence.

Interfaces:
- interactive shell: `conclavereport`
- CLI command mode: `conclave ...`
- Telegram bot gateway: `conclave telegram serve`

## 2. Install and Setup

### 2.1 Ubuntu/macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install .
```

Developer setup:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
```

Build package artifacts:

```bash
python -m pip install build
python -m build
```

npm launcher package checks:

```bash
npm run build
npm run pack:check
```

npm launcher runtime notes:
- uses local `.venv/bin/python` first when present
- otherwise uses `python3`/`python` in `PATH`
- optional auto-install behavior can be enabled with `CONCLAVE_NPM_AUTO_INSTALL=1`

### 2.2 Runtime directories

Defaults:
- artifacts: `~/.conclavereport/runs`
- state: `~/.conclavereport/state`
- logs: `~/.conclavereport/logs`

Override with:
- `CONCLAVE_ARTIFACT_DIR`
- `CONCLAVE_STATE_DIR`
- `CONCLAVE_LOG_DIR`

## 3. Authentication

Primary mode: subscription/session token.
Fallback mode: API key.

Interactive login:
```bash
conclave auth login claude --mode subscription
conclave auth login gemini --mode subscription
conclave auth login chatgpt --mode subscription
```

Status:
```bash
conclave auth status
```

Environment variables (supported):
- `CLAUDE_SESSION_TOKEN`, `CLAUDE_API_KEY`
- `GEMINI_SESSION_TOKEN`, `GEMINI_API_KEY`
- `CHATGPT_SESSION_TOKEN`, `CHATGPT_API_KEY`

## 4. Command Surface

### 4.1 CLI

- `conclave run [question] [--json-out PATH] [--markdown-out PATH] [--parent-run-id RUN_ID]`
- `conclave doctor`
- `conclave auth login ...`
- `conclave auth status`
- `conclave config show`
- `conclave telegram status`
- `conclave telegram serve [--dry-run]`

### 4.2 Interactive Shell

Start shell:
```bash
conclavereport
```

Supported shell commands:
- `ask <question>`
- `followup <run_id> <question>`
- `history [--limit N]`
- `status [run_id]`
- `update <run_id> <instruction>`
- `cancel <run_id>`
- `help`, `exit`

Natural text without a command prefix is treated as `ask ...`.

## 5. tmux Observability

When runs are launched from shell (`ask`/`followup`), ConclaveReport attempts tmux pane provisioning when tmux is available.

Per-run log files:
- `orchestrator.log`
- `claude.log`
- `gemini.log`
- `chatgpt.log`
- `operator.log`

Stored under: `~/.conclavereport/logs/<run_id>/`.

## 6. Telegram Gateway

### 6.1 Required env

- `TELEGRAM_BOT_TOKEN=<bot token>`

Optional allowlist:
- `CONCLAVE_TELEGRAM_ALLOWLIST=12345,67890`

### 6.2 Commands

- `/ask <question>`
- `/followup <run_id> <question>`
- `/history [limit]`
- `/status [run_id]`
- `/update <run_id> <instruction>`
- `/cancel <run_id>`

Gateway behavior:
- chat sessions map to isolated active-run context
- duplicate/out-of-order updates are dropped by `update_id`
- restart continuity via persisted `telegram_state.json`

## 7. Artifacts and History

Per run, ConclaveReport writes:
- `run_<id>.json` full artifact
- `run_<id>.md` markdown report

Artifact includes:
- interview history and final interview decision
- per-round reports and review plans
- adjudication history
- runtime metrics and errors
- control events (`status`, `update`, `cancel`)
- interface events (`cli`, `shell`, `telegram` origins)

History retrieval:
- shell: `history [--limit N]`
- Telegram: `/history [limit]`

## 8. Reliability and Safety

Implemented controls:
- bounded interview rounds and divergence rounds
- retry policy helper for transient steps
- typed error categories (`AuthError`, `ProviderError`, `ConvergenceError`, etc.)
- graceful cancel with partial artifact persistence
- Telegram allowlist enforcement when configured
- no plaintext secret echo in auth/status output

## 9. Troubleshooting

### 9.1 Auth missing

Symptoms:
- `conclave doctor` warns/fails on provider auth checks
- run fails with provider authentication error

Fix:
- run `conclave auth login <provider> --mode subscription`
- or set env token/API key variables

### 9.2 Telegram startup fails

Symptoms:
- `conclave telegram serve` exits with token error

Fix:
- set `TELEGRAM_BOT_TOKEN`
- verify network access to Telegram API

### 9.3 No tmux panes

Symptoms:
- shell run starts but no tmux session appears

Fix:
- install tmux and re-run `ask ...`
- pane logs still exist under `~/.conclavereport/logs/<run_id>/`

### 9.4 Divergence budget exhausted

Symptoms:
- run exits with convergence budget message/exit code 2

Fix:
- tighten question scope with follow-up
- increase `CONCLAVE_MAX_DIVERGENCE_ROUNDS`

## 10. Validation Commands

```bash
ruff check .
ruff format --check .
mypy .
pytest

conclave doctor
conclave auth status
conclave config show
conclavereport --help
conclave run "Will EV battery costs decline by 2030?" --json-out artifacts/run.json --markdown-out artifacts/final.md
conclave telegram status
conclave telegram serve --dry-run
```

## 11. Release Handoff

For release-candidate execution and operator sign-off, use:
- `docs/release-playbook.md`

The playbook includes:
- pre-release gates
- Ubuntu Telegram deployment steps
- tmux operator checks
- incident runbooks
- release sign-off template
