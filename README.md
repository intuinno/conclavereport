# ConclaveReport

ConclaveReport is an open-source multi-agent research CLI project.

## Status

This repository is currently in a documentation-first planning phase. The runtime implementation is not yet complete.

## Vision

ConclaveReport will provide:
- an interactive terminal shell experience (`conclavereport`)
- transparent multi-agent research orchestration (Claude, Gemini, ChatGPT)
- tmux-based live observability panes for agent progress and orchestration status
- a Telegram interface for remote run control on Ubuntu servers
- auditable artifacts and deterministic adjudication outputs

## Repository Layout

- [`docs/index.md`](docs/index.md): documentation index
- [`docs/prompt.md`](docs/prompt.md): product and execution prompt
- [`docs/plans.md`](docs/plans.md): milestone-by-milestone implementation plan
- [`docs/architecture.md`](docs/architecture.md): system architecture blueprint
- [`docs/contracts.md`](docs/contracts.md): command, schema, and error contracts
- [`docs/documentation.md`](docs/documentation.md): operator and user-facing documentation draft
- [`docs/test-matrix.md`](docs/test-matrix.md): quality gates and test coverage plan
- [`docs/implement.md`](docs/implement.md): implementation execution guide

## Quick Start (Current Phase)

1. Clone the repository.
2. Read [`docs/prompt.md`](docs/prompt.md) for scope.
3. Follow [`docs/plans.md`](docs/plans.md) milestones in order.

## Contributing

Issues and pull requests are welcome. Prefer small, reviewable changes that keep docs and implementation in sync.

## License

This project is licensed under the MIT License. See [`LICENSE`](LICENSE).
