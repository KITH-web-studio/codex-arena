"""Offline workflow tests using isolated local fixtures."""
import argparse
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "arena"))
import bracket
import finish


class FinalReview(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = Path(tmp.name) / "example run"
        self.d.mkdir()
        self.state = bracket.new_state(2, 17, bracket.load_strategies(), self.d)
        (self.d / "task.md").write_text("Выбор реализации", encoding="utf-8")
        (self.d / "r0").mkdir()
        for key in self.state["agents"]:
            (self.d / "r0" / (key + ".md")).write_text("Initial " + key, encoding="utf-8")

    def complete(self):
        bracket.record(self.state, "r1-m01", "a002")
        bracket.advance(self.state)

    def test_coverage_and_revision(self):
        with self.assertRaises(bracket.ArenaError):
            finish.prepare(self.state)
        self.complete()
        phase, brief = finish.prepare(self.state)
        self.assertEqual(phase, "synthesis")
        for key in self.state["agents"]:
            self.assertIn(key + ".md", brief.read_text(encoding="utf-8"))
        (self.d / "synthesis.md").write_text("Design one", encoding="utf-8")
        ledger = self.d / "ideas.json"
        for invalid in ({}, {"a001": {}, "a002": {}}):
            ledger.write_text(json.dumps(invalid), encoding="utf-8")
            with self.assertRaises(bracket.ArenaError):
                finish.prepare(self.state)
        ledger.write_text(json.dumps({key: dict(idea="test", decision="adapt", reason="coverage")
                                      for key in self.state["agents"]}), encoding="utf-8")
        phase, prompt = finish.prepare(self.state)
        self.assertEqual(phase, "audit")
        self.assertEqual(finish.prepare(self.state), (phase, prompt))
        audit = self.d / prompt.name
        audit.write_text("Needs corrections", encoding="utf-8")
        self.assertEqual(finish.prepare(self.state), ("review", audit))
        (self.d / "synthesis.md").write_text("Design two", encoding="utf-8")
        phase, new_prompt = finish.prepare(self.state)
        self.assertEqual(phase, "audit")
        self.assertNotEqual(new_prompt, prompt)
        self.assertEqual(audit.read_text(encoding="utf-8"), "Needs corrections")

    def test_mislabelled_verdict(self):
        m = self.state["rounds"][0]["matches"][0]
        path = Path(bracket.verdict_out(str(self.d), 1, m["id"]))
        path.parent.mkdir()
        path.write_text(json.dumps({"match": "wrong", "winner": "a001", "scores":
            {k: {field: 8 for field, _ in bracket.WEIGHTS} for k in self.state["agents"]}}), encoding="utf-8")
        self.assertEqual(bracket.collect(self.state)[0][1], "unreadable")
        self.assertIsNone(m["winner"])

    def test_roles_do_not_mix(self):
        for n in (2, 3, 7, 16, 100):
            state = bracket.new_state(n, 16, bracket.load_strategies(), self.d)
            for phase in ("attack", "defend", "judge"):
                jobs = bracket.phase_jobs(state, phase)
                for pending in (jobs, jobs[1:], jobs[::3], []):
                    for workers in (1, 2, 3, 8):
                        batches = bracket.group_roles(pending, workers, 6)
                        self.assertCountEqual([j["id"] for b in batches for j in b], [j["id"] for j in pending])
                        for batch in batches:
                            self.assertLessEqual(len(batch), 6)
                            self.assertEqual(len({j["match"] for j in batch}), len(batch))

    def test_foreign_directory(self):
        bracket.save_state(self.state)
        path = self.d / "arena.json"
        obj = json.loads(path.read_text(encoding="utf-8"))
        obj["dir"] = str(self.d.parent)
        path.write_text(json.dumps(obj), encoding="utf-8")
        with self.assertRaises(bracket.ArenaError):
            bracket.load_state(argparse.Namespace(dir=str(self.d)))


if __name__ == "__main__":
    unittest.main()
