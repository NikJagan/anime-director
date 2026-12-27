import tempfile
import unittest
from pathlib import Path

import cut_trial as trial
import learn


class CutTrialTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.a = self.log("base")
        self.b = self.log("alternate")

    def log(self, name, shot="sample"):
        p = self.root / (name + ".mp4")
        p.write_bytes(name.encode())
        return learn.log(self.root, "cut", shot, "Read the turn", output=p, maker="same")["id"]

    def start(self):
        return trial.prepare(self.root, self.a, self.b, "one breath", "Which reads better?")

    def test_no_reveal_until_both(self):
        v = self.start()
        self.assertEqual({p.name for p in v.iterdir()}, {"A.mp4", "B.mp4", "Question.txt"})
        tid = v.parent.name
        trial.record(self.root, tid, "reviewer", "B", "look")
        self.assertIn("Waiting", trial.report(self.root, tid))
        with self.assertRaises(FileExistsError):
            trial.record(self.root, tid, "reviewer", "A", "rewrite")
        trial.record(self.root, tid, "director", "same", "no difference")
        report = trial.report(self.root, tid)
        self.assertIn("Agreement: False", report)
        self.assertIn("no difference", report)
        self.assertFalse(learn.pairs(self.root))
        self.assertFalse(learn.result(self.root, self.a)["director"])

    def test_score_counts_only_finished_trials(self):
        tid = self.start().parent.name
        trial.record(self.root, tid, "reviewer", "B", "secret reviewer words")
        early = trial.score(self.root)
        self.assertIn("0 of 0", early)
        self.assertIn("1 still waiting", early)
        self.assertNotIn("secret reviewer words", early)
        trial.record(self.root, tid, "director", "A", "lets the look land")
        late = trial.score(self.root)
        self.assertIn("0 of 1", late)
        self.assertIn("MISSED", late)
        self.assertIn("lets the look land", late)
        self.assertIn("Too few", late)

    def test_mismatched_or_known(self):
        self.b = self.log("other", "different")
        with self.assertRaisesRegex(ValueError, "same shot"):
            self.start()
        self.b = self.log("fresh")
        learn.react(self.root, self.a, "keep", "yes")
        with self.assertRaisesRegex(ValueError, "unjudged"):
            self.start()

    def test_changed_media(self):
        v = self.start()
        (v / "A.mp4").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "Review copy"):
            trial.record(self.root, v.parent.name, "reviewer", "B", "look")
        (self.root / "base.mp4").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "changed"):
            self.start()

    def test_invalid_trial_or_identical_media(self):
        with self.assertRaises(ValueError):
            trial.report(self.root, "../outside")
        self.b = self.a
        with self.assertRaisesRegex(ValueError, "Identical"):
            self.start()


if __name__ == "__main__":
    unittest.main()
