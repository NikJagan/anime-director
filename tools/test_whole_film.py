import tempfile
import unittest
from pathlib import Path

import records
import story
import studio


class WholeFilmTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.film = Path(temp.name)
        for order, status in enumerate(("in the cut", "boards only", "idea only", "replaced", "script only")):
            story.save(self.film, dict(name=f"Scene {order}", order=order, type="comedy",
                status=status, time=None, happens="A small choice", story="Changes the next beat",
                why=[dict(text="Let us suspect", who="Editor", source="Draft")],
                threads=[], shots=[], tags=[], benchmarks=[]))
        self.path, _ = story.review(self.film, "script", "v1", True)

    def issues(self):
        return story.review(self.film, "script", "v1")[1]

    def test_coverage(self):
        self.assertEqual(set(records.read(self.path)["scenes"]), {"Scene 0", "Scene 1", "Scene 4"})
        self.assertTrue(any("setup_and_payoff" in msg for msg in self.issues()))
        with records.change(self.path, {}) as data:
            del data["scenes"]["Scene 0"]
        self.assertTrue(any("every active" in msg for msg in self.issues()))

    def test_no_overwrite_or_traversal(self):
        with self.assertRaises(FileExistsError):
            story.review(self.film, "script", "v1", True)
        with self.assertRaises(ValueError):
            story.review(self.film, "script", "../v2", True)
        self.assertTrue(story.review(self.film, "cut", "v1")[1])

    def test_rework_and_stale_review(self):
        with records.change(self.path, {}) as data:
            for row in [data["whole_film"], *data["scenes"].values()]:
                row.update(dict.fromkeys(row, "Evidence from page 3"))
            for row in data["scenes"].values():
                row["decision"] = "KEEP"
            data["scenes"]["Scene 1"]["decision"] = "REWORK"
        self.assertTrue(any("REWORK" in msg for msg in self.issues()))
        with records.change(self.path, {}) as data:
            data["scenes"]["Scene 1"]["decision"] = "KEEP"
        self.assertEqual(self.issues(), [])
        scene = story.scenes(self.film)[0]
        scene["happens"] = "She leaves instead"
        story.save(self.film, scene)
        self.assertTrue(any("changed" in msg for msg in self.issues()))

    def test_lead_owns_review_and_score_reaches_animatic(self):
        for name in ("script", "shots", "animatic", "motion", "cut"):
            self.assertIn("Whole-film", studio.describe(studio.stage(name)))
        for name in ("shots", "animatic"):
            waves = studio.stage(name)["waves"]
            roles = [item for wave in waves for item in wave]
            self.assertLess(roles.index("music-director"), roles.index("pacing-editor"))
