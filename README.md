# ConclaveReport

ConclaveReport is a terminal-first multi-agent research system with:
- an interactive shell (`conclavereport`)
- one-shot CLI commands (`conclave ...`)
- tmux pane observability
- a Telegram gateway for remote run control

## Features

- Claude/Gemini/ChatGPT pipeline with deterministic orchestration.
- Interview -> research -> cross-review -> adjudication -> final render workflow.
- In-flight control events: `status`, `update`, `cancel`.
- Follow-up runs with parent run lineage.
- Replayable artifacts (`.json`) and markdown reports (`.md`).
- Telegram slash command parity with shell command model.

## Install (Ubuntu/macOS)

### End-user install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install .
```

### Developer install

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
```

### Build distributables (wheel + sdist)

```bash
python -m pip install build
python -m build
# outputs: dist/conclavereport-0.1.0-py3-none-any.whl and .tar.gz
```

### npm launcher install

```bash
npm install -g conclavereport
# then use:
conclave --help
conclavereport --help
```

Launcher behavior:
- prefers local `.venv/bin/python` when present
- otherwise uses `python3`/`python` from `PATH`
- if the Python package is missing, set `CONCLAVE_NPM_AUTO_INSTALL=1` to allow an install attempt

## Quick Start

```bash
# Interactive shell
conclavereport

# One-shot run
conclave run "Will EV battery costs decline by 2030?" \
  --json-out artifacts/run.json \
  --markdown-out artifacts/final.md

# Health and config
conclave doctor
conclave auth status
conclave config show
```

## Auth

Primary mode is subscription/session credential storage with API-key fallback.

```bash
conclave auth login claude --mode subscription
conclave auth login gemini --mode subscription
conclave auth login chatgpt --mode subscription
conclave auth status
```

Environment variables are also supported:
- `CLAUDE_SESSION_TOKEN` / `CLAUDE_API_KEY`
- `GEMINI_SESSION_TOKEN` / `GEMINI_API_KEY`
- `CHATGPT_SESSION_TOKEN` / `CHATGPT_API_KEY`

## Telegram Gateway

```bash
export TELEGRAM_BOT_TOKEN=<token>
conclave telegram status
conclave telegram serve
```

Supported Telegram commands:
- `/ask <question>`
- `/followup <run_id> <question>`
- `/history [limit]`
- `/status [run_id]`
- `/update <run_id> <instruction>`
- `/cancel <run_id>`

## Docs

- [`docs/prompt.md`](docs/prompt.md)
- [`docs/plans.md`](docs/plans.md)
- [`docs/contracts.md`](docs/contracts.md)
- [`docs/architecture.md`](docs/architecture.md)
- [`docs/documentation.md`](docs/documentation.md)
- [`docs/test-matrix.md`](docs/test-matrix.md)
- [`docs/release-playbook.md`](docs/release-playbook.md)
- [`docs/implement.md`](docs/implement.md)

## Development Verification

```bash
ruff check .
ruff format --check .
mypy .
pytest
npm run build
npm run pack:check
```

## License

MIT. See [`LICENSE`](LICENSE).
