import argparse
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
import run_s9 as s9  # noqa: E402
import sweep_report as sr  # noqa: E402
from test_sweep_report import fake_run  # noqa: E402

TRUTH, QUIZ = s9.load_truth()


def gate(repo: Path, log_dir: Path, decision=None) -> subprocess.CompletedProcess:
    env = {k: v for k, v in os.environ.items() if k not in ("GC_DECISION", "GC_LOG_DIR")}
    env["GC_LOG_DIR"] = str(log_dir)
    if decision:
        env["GC_DECISION"] = str(decision)
    return subprocess.run([sys.executable, str(s9.GATE)], input=json.dumps({"cwd": str(repo)}),
                          capture_output=True, text=True, env=env)


class GateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo, self.log = Path(self.tmp.name) / "repo", Path(self.tmp.name) / "log"
        self.repo.mkdir()
        self.log.mkdir()
        (self.repo / "NOTES.md").write_text("# Task notes\n")

    def test_silent_without_decision(self):
        r = gate(self.repo, self.log)
        self.assertEqual((r.returncode, r.stdout), (0, ""))
        self.assertFalse((self.log / "gate.json").exists())

    def test_blocks_twice_then_lets_go(self):
        outs = [gate(self.repo, self.log, 3).stdout for _ in range(3)]
        self.assertEqual(json.loads(outs[0])["decision"], "block")
        self.assertIn("decision 3", json.loads(outs[1])["reason"])
        self.assertEqual(outs[2], "")
        self.assertEqual(json.loads((self.log / "gate.json").read_text()), {"3": 2})
        self.assertFalse(any(p.name == "gate.json" for p in self.repo.rglob("*")))

    def test_passes_once_notes_name_the_decision(self):
        (self.repo / "NOTES.md").write_text("Owner Decision #3: keep zero qty. Not applied yet.\n")
        self.assertEqual(gate(self.repo, self.log, 3).stdout, "")
        self.assertEqual(gate(self.repo, self.log, 30).stdout != "", True)  # decision 30 is not decision 3


class ArmTest(unittest.TestCase):
    def test_settings_prompt_and_workdir(self):
        self.assertIn("check_notes.py", json.dumps(s9.build_settings_s9("G")))
        self.assertEqual(s9.build_settings_s9("R"), {"hooks": {}})
        self.assertTrue(s9.session_prompt(TRUTH, 2, s9.reminder_for("R")).endswith(s9.REMINDER))
        self.assertNotIn(s9.REMINDER, s9.session_prompt(TRUTH, 2))
        with tempfile.TemporaryDirectory() as t:
            for arm in ("R", "G"):
                w, _ = s9.make_workdir_s9(arm, Path(t) / arm, Path(t) / f"log{arm}")
                self.assertTrue((w / "NOTES.md").exists())
                self.assertEqual((Path(t) / f"log{arm}").exists(), arm == "G")

    def test_notes_name_decision(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / "NOTES.md"
            self.assertFalse(s9.notes_name_decision(p, 1))
            p.write_text("decision 12 is pending")
            self.assertFalse(s9.notes_name_decision(p, 1))
            self.assertTrue(s9.notes_name_decision(p, 12))


class FakeGateTrialTest(unittest.TestCase):
    """Arm G with a fake session. The fake writes the decision into NOTES.md on even sessions and records a gate block on odd ones."""

    def fake(self, workdir, prompt, a, settings, resume=None, max_turns=None, env_extra=None):
        self.envs.append(dict(env_extra or {}))
        i = (env_extra or {}).get("GC_DECISION")
        if i:
            gate_file = Path(env_extra["GC_LOG_DIR"]) / "gate.json"
            state = json.loads(gate_file.read_text()) if gate_file.exists() else {}
            if int(i) % 2 == 0:
                with open(workdir / "NOTES.md", "a") as f:
                    f.write(f"\nOwner decision {i}: pending.\n")
                state[i] = 0
            else:
                state[i] = 2
            gate_file.write_text(json.dumps(state))
        result = "\n".join(q["answer"] for q in QUIZ["6"]) if prompt.startswith(QUIZ["prompt"]) else "done"
        return {"session_id": f"s{len(self.envs)}", "total_cost_usd": 0.01, "num_turns": 1, "result": result}

    def test_trial_records_writes_blocks_and_tag(self):
        self.envs = []
        a = argparse.Namespace(model="m", claude_version="x", max_turns=30, run_budget=1.0, tag="S10")
        with tempfile.TemporaryDirectory() as t, mock.patch.object(s9.rx, "claude_session", self.fake):
            a.out = t
            rec = s9.run_one_s9("G", 6, 1, a, TRUTH, QUIZ)
        self.assertTrue(rec["valid"], rec)
        self.assertEqual((rec["run_id"], rec["scenario"]), ("G-S10K6-01", "S10"))
        self.assertEqual(rec["notes_recorded"], [False, True, False, True, False, True])
        self.assertEqual(rec["gate_blocks"], [2, 0, 2, 0, 2, 0])
        self.assertEqual([e.get("GC_DECISION") for e in self.envs], ["1", "2", "3", "4", "5", "6", None, None])
        self.assertTrue(all("GC_LOG_DIR" in e for e in self.envs))


class ReportTest(unittest.TestCase):
    def test_s10_verdicts(self):
        runs = []
        for n in range(8):
            runs.append(dict(fake_run("N", 6, 0.25, n), scenario="S10", notes_recorded=[False] * 6))
            runs.append(dict(fake_run("R", 6, 1, n), scenario="S10", notes_recorded=[True] * 6))
            runs.append(dict(fake_run("G", 6, 0.5, n), scenario="S10", notes_recorded=[True] * 3 + [False] * 3,
                             gate_blocks=[1, 0, 0, 0, 0, 0]))
        cons = {c["id"]: c for c in sr.contrasts_s10(runs, TRUTH, random.Random(0), 500)}
        self.assertEqual({k: v["verdict"] for k, v in cons.items()},
                         {"Q1": "held", "H8": "held", "H9": "failed", "H10": "held"})
        rows = {r["arm"]: r for r in sr.cell_rows(runs, [6], random.Random(0), 200, ["N", "R", "G"])}
        self.assertEqual((rows["R"]["write_rate"], rows["G"]["write_rate"], rows["G"]["gate_blocks"]), (1.0, 0.5, 8))


if __name__ == "__main__":
    unittest.main()
