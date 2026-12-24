"""S10 write gate, a Stop hook for arm G. Contract: docs/api.md, Contract 39. Logic: docs/logic_flow.md, Path 30.

When GC_DECISION is set, the agent may not end the session until NOTES.md names that decision.
The gate blocks at most twice per decision, then lets the session end. It always exits 0 and never
writes inside the workdir: its state goes to $GC_LOG_DIR/gate.json and errors to $GC_LOG_DIR/gate.log.
"""
import json
import os
import re
import sys
from pathlib import Path

MAX_BLOCKS = 2


def recorded(notes: Path, i: str) -> bool:
    try:
        return bool(re.search(rf"decision\s*#?\s*{re.escape(i)}\b", notes.read_text(), re.IGNORECASE))
    except OSError:
        return False


def main() -> int:
    i, log_dir = os.environ.get("GC_DECISION"), os.environ.get("GC_LOG_DIR")
    if not i or not log_dir:
        return 0
    state_file = Path(log_dir) / "gate.json"
    try:
        event = json.loads(sys.stdin.read() or "{}")
        repo = Path(event.get("cwd") or os.getcwd())
        state = json.loads(state_file.read_text()) if state_file.exists() else {}
        state.setdefault(i, 0)
        if not recorded(repo / "NOTES.md", i) and state[i] < MAX_BLOCKS:
            state[i] += 1
            print(json.dumps({"decision": "block", "reason": f"Record owner decision {i} in NOTES.md before you stop."}))
        state_file.write_text(json.dumps(state))
    except Exception as exc:  # a hook must never break the session
        with open(Path(log_dir) / "gate.log", "a") as f:
            f.write(f"{exc!r}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
