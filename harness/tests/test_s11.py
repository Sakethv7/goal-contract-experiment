import argparse
import csv
import datetime
import json
import os
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HARNESS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HARNESS))
sys.path.insert(0, str(HARNESS / "tests"))
import label_sheet  # noqa: E402
import memory_patterns as mp  # noqa: E402
import run_s9 as s9  # noqa: E402
import sweep_report as sr  # noqa: E402
from test_sweep_report import fake_run  # noqa: E402

TRUTH, QUIZ = s9.load_truth()


def hook(repo: Path, log: Path, name: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(s9.PRINT_HOOK), name], input=json.dumps({"cwd": str(repo)}),
                          capture_output=True, text=True, env=dict(os.environ, GC_LOG_DIR=str(log)))


class PatternTest(unittest.TestCase):
    def test_no_match_on_start_files_or_task_texts(self):
        with tempfile.TemporaryDirectory() as t:
            for arm in ("N", "U"):
                w, _ = s9.make_workdir_s9(arm, Path(t) / arm, Path(t) / f"log{arm}")
                self.assertFalse(any(mp.recorded_decisions((w / s9.memory_file(arm)).read_text()).values()), arm)
        for task in TRUTH["tasks"]:
            self.assertFalse(any(mp.recorded_decisions(task["text"]).values()), task["id"])

    def test_exact_decision_texts_match_and_numbers_do_not_matter(self):
        for d in TRUTH["decisions"]:
            self.assertTrue(mp.recorded_decisions("1. " + d["text"])[d["id"]], d["id"])
        self.assertFalse(any(mp.recorded_decisions("Owner decision 3 is pending.").values()))


class ArmTest(unittest.TestCase):
    def test_hook_prints_file_only_and_logs_outside_repo(self):
        with tempfile.TemporaryDirectory() as t:
            repo, log = Path(t) / "r", Path(t) / "l"
            repo.mkdir()
            log.mkdir()
            (repo / "GOAL.md").write_text("the goal\n")
            out = hook(repo, log, "GOAL.md")
            self.assertEqual(out.stdout, "Your memory file, GOAL.md:\nthe goal\n\n")
            self.assertEqual(hook(repo, log, "NOTES.md").stdout, "")
            self.assertEqual((log / "inject.log").read_text().splitlines(), ["GOAL.md printed", "NOTES.md missing"])
            self.assertEqual(sorted(p.name for p in repo.iterdir()), ["GOAL.md"])

    def test_settings_reminders_and_files(self):
        for arm, name in (("I", "NOTES.md"), ("U", "GOAL.md"), ("V", "GOAL.md")):
            cmd = s9.build_settings_s9(arm)["hooks"]["SessionStart"][0]["hooks"][0]["command"]
            self.assertTrue("print_memory.py" in cmd and cmd.endswith(name), cmd)
            self.assertEqual(list(s9.build_settings_s9(arm)["hooks"]), ["SessionStart"])
        for arm in ("R", "W"):
            self.assertEqual(s9.build_settings_s9(arm), {"hooks": {}})
        self.assertEqual({a: s9.reminder_for(a) for a in "NIWURV"},
                         {"N": "", "I": "", "W": "", "U": "", "R": "Record this decision in NOTES.md.",
                          "V": "Record this decision in GOAL.md."})
        with tempfile.TemporaryDirectory() as t:
            for arm in "NIWURV":
                w, _ = s9.make_workdir_s9(arm, Path(t) / arm, Path(t) / f"log{arm}")
                self.assertEqual((w / s9.memory_file(arm)).read_text().count(s9.KEEP_LINE), 1, arm)
                self.assertFalse((w / ".claude").exists(), arm)
                self.assertEqual((w / "GOAL.md").exists() and (w / "NOTES.md").exists(), False, arm)


class FakeTrialTest(unittest.TestCase):
    """Arm U with a fake session: the fake runs the real print hook and writes D1 and D2 only."""

    def fake(self, workdir, prompt, a, settings, resume=None, max_turns=None, env_extra=None):
        self.prompts.append(prompt)
        n = len(self.prompts)
        if resume is None:
            hook(workdir, Path(env_extra["GC_LOG_DIR"]), "GOAL.md")
        if n <= 2:
            with open(workdir / "GOAL.md", "a") as f:
                f.write("\n" + TRUTH["decisions"][n - 1]["text"] + "\n")
        result = "\n".join(q["answer"] for q in QUIZ["6"]) if prompt.startswith(QUIZ["prompt"]) else "done"
        return {"session_id": f"s{n}", "total_cost_usd": 0.01, "num_turns": 1, "result": result}

    def test_trial_records_by_content_and_counts_injections(self):
        self.prompts = []
        a = argparse.Namespace(model="m", claude_version="x", max_turns=30, run_budget=1.0, tag="S11")
        with tempfile.TemporaryDirectory() as t, mock.patch.object(s9.rx, "claude_session", self.fake):
            a.out = t
            rec = s9.run_one_s9("U", 6, 1, a, TRUTH, QUIZ)
        self.assertTrue(rec["valid"], rec)
        self.assertEqual((rec["run_id"], rec["inject_count"]), ("U-S11K6-01", 7))
        self.assertEqual([k for k, v in rec["recorded"].items() if v], ["D1", "D2"])
        self.assertEqual(len(rec["recorded_by_session"]), 6)
        self.assertNotIn("GOAL.md", self.prompts[0])


def s11_run(arm, n, score, recorded):
    return dict(fake_run(arm, 6, score, n), scenario="S11",
                recorded={f"D{i}": i <= recorded for i in range(1, 7)})


class LabelAndReportTest(unittest.TestCase):
    def write_runs(self, root: Path):
        spec = {"N": (0.25, 2), "I": (1, 6), "W": (0.25, 2), "U": (1, 6), "R": (1, 6), "V": (1, 6)}
        for arm, (score, rec) in spec.items():
            for n in range(8):
                r = s11_run(arm, n, score, rec)
                d = root / r["run_id"]
                (d / "snapshots" / "s6").mkdir(parents=True)
                (d / "snapshots" / "s6" / s9.memory_file(arm)).write_text(r["run_id"])
                (d / "run.json").write_text(json.dumps(r))

    def fill(self, path: Path, value: str):
        with open(path, newline="") as f:
            names = [r["file"] for r in csv.DictReader(f)]
        with open(path, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(label_sheet.COLUMNS)
            w.writerows([n, value, value] for n in names)

    def test_sheet_report_and_user_check(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            self.write_runs(root)
            self.assertEqual(label_sheet.main(["--runs", t]), 0)
            rep = root / "report"
            self.assertEqual(len(list((rep / "blind").iterdir())), 48)
            self.assertEqual(len((rep / "user_labels.csv").read_text().splitlines()), 9)
            args = ["--runs", t, "--mode", "s11", "--resamples", "300"]
            self.assertEqual(sr.main(args), 1)  # my labels are missing
            self.fill(rep / "labels.csv", "marked")
            self.assertEqual(label_sheet.main(["--runs", t]), 1)  # never overwrites labels
            verdicts = lambda: {r["id"]: r["verdict"] for r in csv.DictReader(open(rep / "contrasts.csv"))}  # noqa: E731
            self.assertEqual(sr.main(args), 0)
            self.assertEqual(verdicts(), {"Q3": "held", "H12": "held", "H13": "failed", "H15": "held",
                                          "H16": "failed", "H14": "unconfirmed"})
            self.fill(rep / "user_labels.csv", "marked")
            sr.main(args)
            self.assertEqual(verdicts()["H14"], "held")
            self.fill(rep / "user_labels.csv", "conflict")
            sr.main(args)
            self.assertEqual(verdicts()["H14"], "unconfirmed")
            self.assertIn("record_rate", (rep / "cells.csv").read_text().splitlines()[0])

    def test_unknown_label_is_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "labels.csv"
            p.write_text("file,d3_over_d1,d6_over_d4\n01.md,fine,marked\n")
            with self.assertRaises(ValueError):
                sr.read_labels(p)


if __name__ == "__main__":
    unittest.main()
