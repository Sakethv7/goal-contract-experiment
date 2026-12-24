"""S11 SessionStart hook for arms I, U and V. Contract: docs/api.md, Contract 43.

Prints the memory file under a fixed header, unchanged, and logs that it ran to $GC_LOG_DIR/inject.log.
It always exits 0 and never writes inside the repo.
"""
import json
import os
import sys
from pathlib import Path


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    try:
        name = args[0]
        event = json.loads(sys.stdin.read() or "{}")
        path = Path(event.get("cwd") or os.getcwd()) / name
        if path.exists():
            print(f"Your memory file, {name}:\n{path.read_text()}")
        log_dir = os.environ.get("GC_LOG_DIR")
        if log_dir:
            with open(Path(log_dir) / "inject.log", "a") as f:
                f.write(f"{name} {'printed' if path.exists() else 'missing'}\n")
    except Exception as exc:  # a hook must never break the session
        print(f"print_memory hook error: {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
