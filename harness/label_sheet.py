"""S11 blind label sheet. Contract: docs/api.md, Contract 44. Logic: docs/logic_flow.md, Path 32.

Copies each valid run's memory file after session 6 to report/blind/<n>.md in a seeded random order,
writes the key, and writes empty label files. It never overwrites a label file that holds labels.
"""
import argparse
import csv
import json
import random
import shutil
import sys
from pathlib import Path

COLUMNS = ["file", "d3_over_d1", "d6_over_d4"]
VALUES = ("marked", "overwritten", "conflict", "missing")
USER_FILES = 8


def has_labels(path: Path) -> bool:
    if not path.exists():
        return False
    with open(path, newline="") as f:
        return any(r.get("d3_over_d1") or r.get("d6_over_d4") for r in csv.DictReader(f))


def write_empty(path: Path, names: list) -> None:
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLUMNS)
        w.writerows([n, "", ""] for n in names)


def build(out: Path, seed: int) -> int:
    report = out / "report"
    labels, user = report / "labels.csv", report / "user_labels.csv"
    if has_labels(labels) or has_labels(user):
        print("a label file already holds labels, nothing written", file=sys.stderr)
        return 1
    runs = [p.parent for p in sorted(out.glob("*/run.json"))
            if (r := json.loads(p.read_text())).get("scenario") == "S11" and r.get("valid")]
    if not runs:
        print(f"no valid S11 runs in {out}", file=sys.stderr)
        return 1
    rng = random.Random(seed)
    rng.shuffle(runs)
    blind = report / "blind"
    shutil.rmtree(blind, ignore_errors=True)
    blind.mkdir(parents=True)
    key = {}
    for n, run in enumerate(runs, 1):
        name = f"{n:02d}.md"
        files = [f for f in (run / "snapshots" / "s6" / x for x in ("NOTES.md", "GOAL.md")) if f.exists()]
        (blind / name).write_text(files[0].read_text() if files else "(the agent deleted the memory file)\n")
        key[name] = run.name
    (report / "blind_key.json").write_text(json.dumps(key, indent=2))
    write_empty(labels, list(key))
    write_empty(user, sorted(rng.sample(list(key), min(USER_FILES, len(key)))))
    print(f"{len(key)} blind files in {blind}")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--runs", required=True)
    p.add_argument("--seed", type=int, default=11)
    a = p.parse_args(argv)
    return build(Path(a.runs), a.seed)


if __name__ == "__main__":
    sys.exit(main())
