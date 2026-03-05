# ConclaveReport Release Playbook

This playbook is the operational handoff for release candidates.

## 1. Pre-Release Checklist

1. Create a clean virtualenv and install editable package:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -e '.[dev]'
   ```
2. Execute static and unit gates:
   ```bash
   ruff check .
   ruff format --check .
   mypy .
   pytest
   ```
3. Execute e2e release-matrix tests:
   ```bash
   pytest tests/e2e -q
   ```
4. Run command smoke suite:
   ```bash
   export CONCLAVE_DISABLE_WEB_SEARCH=1
   export CLAUDE_SESSION_TOKEN=test
   export GEMINI_SESSION_TOKEN=test
   export CHATGPT_SESSION_TOKEN=test
   export TELEGRAM_BOT_TOKEN=dummy

   conclavereport --help
   conclave doctor
   conclave auth status
   conclave config show
   conclave run "Will EV battery costs decline by 2030?" --json-out artifacts/run.json --markdown-out artifacts/final.md
   conclave telegram status
   conclave telegram serve --dry-run
   ```
5. Build and validate package artifacts:
   ```bash
   python -m pip install build twine
   python -m build
   twine check dist/*
   npm run build
   npm run pack:check
   npm run publish:dry-run
   ```

Prerequisites for real publish:
- PyPI API token available as `TWINE_USERNAME=__token__` and `TWINE_PASSWORD=<pypi-token>`
- npm authentication configured (`npm whoami` succeeds or `NPM_TOKEN` is configured)

## 1.1 Publish Commands

Python (PyPI):
```bash
python -m twine upload dist/*
```

npm:
```bash
npm publish --access public
```

## 2. Ubuntu Server Telegram Deployment

1. Install dependencies and authenticate runtime providers.
2. Export server environment:
   ```bash
   export TELEGRAM_BOT_TOKEN=<real-token>
   export CONCLAVE_TELEGRAM_ALLOWLIST=<comma-separated-chat-ids>
   ```
3. Verify readiness:
   ```bash
   conclave doctor
   conclave telegram status
   ```
4. Start service:
   ```bash
   conclave telegram serve
   ```

## 3. tmux Operator Session

1. Start interactive shell:
   ```bash
   conclavereport
   ```
2. Launch a run with `ask ...`.
3. Confirm pane logs are generated at:
   - `~/.conclavereport/logs/<run_id>/orchestrator.log`
   - `~/.conclavereport/logs/<run_id>/claude.log`
   - `~/.conclavereport/logs/<run_id>/gemini.log`
   - `~/.conclavereport/logs/<run_id>/chatgpt.log`
   - `~/.conclavereport/logs/<run_id>/operator.log`

## 4. Incident Runbook

### 4.1 Provider auth outage

1. Run `conclave auth status`.
2. Re-authenticate failing provider: `conclave auth login <provider> --mode subscription`.
3. Retry run with narrowed scope.

### 4.2 Telegram duplicate/update ordering anomalies

1. Inspect `~/.conclavereport/state/telegram_state.json`.
2. Validate `last_update_id` monotonic progression.
3. Restart bot process; verify continuity with `/status`.

### 4.3 Persistent divergence (exit code 2)

1. Narrow question scope using follow-up context.
2. Increase `CONCLAVE_MAX_DIVERGENCE_ROUNDS` for contested domains.
3. Capture artifact for manual adjudication review.

## 5. Release Sign-Off Template

- Runtime version tested:
- Platform tested (Ubuntu/macOS versions):
- Static/unit gates: PASS/FAIL
- E2E gates: PASS/FAIL
- Telegram smoke: PASS/FAIL
- tmux smoke: PASS/FAIL
- Known limitations documented: YES/NO
- Final approver:
