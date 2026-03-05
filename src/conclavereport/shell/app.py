from __future__ import annotations

import sys

from rich.console import Console

from conclavereport.runtime.container import get_manager
from conclavereport.shell.router import ShellRouter


def run_shell() -> int:
    console = Console()
    router = ShellRouter(get_manager())

    console.print("ConclaveReport interactive shell")
    console.print("Type `help` for commands. Type `exit` to quit.")

    while True:
        try:
            line = input("conclave> ").strip()
        except (EOFError, KeyboardInterrupt):
            console.print("\nExiting.")
            return 0

        parsed = router.parse(line)
        output = router.handle(parsed)
        if output == "EXIT":
            return 0
        if output:
            console.print(output)


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] in {"-h", "--help"}:
        print("Usage: conclavereport")
        print("Starts the interactive ConclaveReport shell.")
        raise SystemExit(0)
    raise SystemExit(run_shell())


if __name__ == "__main__":
    main()
