"""Shot references, benchmarks and saved pages. Nothing here can spend or go online."""
import json
from pathlib import Path
import tempfile
import unittest

import benchmarks
import make_image
import references
import state
import story
import studio


class Film(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.film = Path(temp.name) / "Riverbend"
        (self.film / "Learning").mkdir(parents=True)


class ReferenceTests(Film):
    def add(self, shot="The leap", kind="anime", checked="Opened the still, she leaves the frame at the top", **more):
        fields = {"title": "A show", "where": "episode 3, 12:04", "link": "https://example.com/a", "takes": {"framing": "low, behind the knee"},
                  "change": "Ours is at dusk", "by": "Claude", **more}
        return references.add(self.film, shot, kind, checked=checked, **fields)["id"]

    def test_only_a_checked_anime_or_manga_moment_counts(self):
        self.assertIn("no anime or manga", references.problem(self.film, "The leap"))
        self.add(kind="own", link=None)
        self.assertIn("only other kinds", references.problem(self.film, "The leap"))
        self.add(checked=" ")
        self.assertIn("nobody has checked", references.problem(self.film, "The leap"))
        self.add(kind="manga")
        self.assertIsNone(references.problem(self.film, " the  LEAP "))

    def test_a_dropped_reference_stops_counting(self):
        one = self.add()
        references.drop(self.film, one, "Wrong episode")
        self.assertIsNotNone(references.problem(self.film, "The leap"))

    def test_a_vague_record_is_refused(self):
        for bad in ({"takes": {}}, {"takes": {"vibe": "cool"}}, {"where": " "}, {"link": "somewhere"}, {"change": ""}):
            with self.assertRaises(ValueError, msg=bad):
                self.add(**bad)

    def test_the_director_can_let_one_go(self):
        with self.assertRaises(ValueError):
            references.waive(self.film, "The leap", " ")
        references.waive(self.film, "The leap", "Fine, this one is ours")
        self.assertIsNone(references.problem(self.film, "The leap"))
        self.assertIn("Fine, this one is ours", references.page(self.film).read_text(encoding="utf-8"))

    def test_reads_a_shot_list(self):
        page = self.film / "shots.md"
        page.write_text("| Other |\n|---|\n| no |\n\n| Shot | Job |\n|---|---|\n| **The leap** | x |\n| Landing | y |\n\nLater.\n\n| Shot | Time |\n|---|---|\n| The leap | 2+0 |\n", encoding="utf-8")
        self.assertEqual(references.shots(page), ["The leap", "Landing"])
        self.add()
        self.assertEqual([name for name, _ in references.check(self.film, references.shots(page))], ["Landing"])
        page.write_text((studio.ROOT / "templates/shots.md").read_text(encoding="utf-8"), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "No shots found"):
            references.shots(page)

    def test_a_board_without_one_is_never_drawn(self):
        folder = self.film / "pictures/leap"
        folder.mkdir(parents=True)
        (folder / "prompt.txt").write_text("She leaps", encoding="utf-8")
        make_image.write(folder / "settings.json", {"size": "1536x864", "quality": "high", "shot": ["The leap", "Landing"]})
        with self.assertRaisesRegex(ValueError, "can't be drawn yet"):
            make_image.check_settings(folder)
        self.add()
        with self.assertRaisesRegex(ValueError, "Landing"):
            make_image.check_settings(folder)
        self.add("Landing")
        make_image.check_settings(folder)
        make_image.write(folder / "settings.json", {"size": "1536x864", "quality": "high", "for": "design"})
        make_image.check_settings(folder)


class BenchmarkTests(Film):
    def card(self, **more):
        for name in ("take.mp4", "prompt.txt", "board.png"):
            (self.film / name).write_bytes(b"x")
        return {"scene": "action", "beat": "Near miss", "clip": "take.mp4", "from": 0.25, "to": 6, "prompt": "prompt.txt", "references": ["board.png"],
                "settings": {"seconds": 9}, "timing": [{"part": "Blade passes", "asked": [1, 2], "got": [1.1, 1.3]}], "works": ["Distance first"],
                "avoid": [], **more}

    def test_only_the_director_makes_one(self):
        one = benchmarks.add(self.film, self.card(), "Claude")["id"]
        self.assertEqual(benchmarks.cards(self.film)[0]["status"], "suggested")
        self.assertIn("action", benchmarks.gaps(self.film))
        self.assertIn("not a benchmark", benchmarks.page(self.film).read_text(encoding="utf-8"))
        with self.assertRaises(ValueError):
            benchmarks.decide(self.film, one, "approve", " ")
        benchmarks.decide(self.film, one, "approve", "I liked it")
        self.assertNotIn("action", benchmarks.gaps(self.film))
        self.assertIn("I liked it", benchmarks.show(self.film, benchmarks.cards(self.film, "action", "miss")[0]))
        benchmarks.decide(self.film, one, "retire", "Not any more")
        self.assertIn("action", benchmarks.gaps(self.film))

    def test_a_card_needs_real_files_and_real_times(self):
        for bad in ({"clip": "gone.mp4"}, {"scene": "party"}, {"timing": []}, {"timing": [{"part": "a", "asked": [1, 2], "got": None}]},
                    {"timing": [{"part": "a", "got": [3, 2]}]}, {"works": []}):
            with self.assertRaises(ValueError, msg=bad):
                benchmarks.add(self.film, self.card(**bad), "Claude")

    def test_a_changed_file_shows(self):
        item = benchmarks.add(self.film, self.card(), "Claude")
        (self.film / "prompt.txt").write_text("new", encoding="utf-8")
        self.assertEqual(benchmarks.changed(self.film, item), ["prompt.txt"])

    def test_the_template_has_every_part(self):
        template = json.loads((studio.ROOT / "templates/benchmark.json").read_text(encoding="utf-8"))
        self.assertEqual(set(template), set(benchmarks.NEEDED))


class StoryTests(Film):
    def scene(self, **more):
        return {**json.loads((studio.ROOT / "templates/scene-record.json").read_text(encoding="utf-8")), **more}

    def test_threads_need_a_start_and_an_end(self):
        story.save(self.film, self.scene())
        self.assertIn("The broken cup is planted, but never pays off yet", story.holes(self.film))
        thread = {"thread": "The broken cup", "role": "pays off", "how": "x", "certain": "our reading"}
        story.save(self.film, self.scene(name="5 · The river", order=5, threads=[thread], shots=[]))
        self.assertFalse([text for text in story.holes(self.film) if "cup is" in text or "cup pays" in text])
        story.save(self.film, self.scene(status="replaced"))
        self.assertIn("The broken cup pays off, but nothing prepares it", story.holes(self.film))

    def test_every_scene_says_why(self):
        for bad in ({"why": []}, {"why": [{"text": "x", "who": "y"}]}, {"type": "party"}, {"status": "done"}, {"shots": [{"name": "A"}, {"name": "a"}]}):
            with self.assertRaises(ValueError, msg=bad):
                story.save(self.film, self.scene(**bad))
        story.save(self.film, self.scene(why=[{"text": "-", "who": "Not written down", "source": "-"}]))
        self.assertTrue([text for text in story.holes(self.film) if "nobody wrote down why" in text])

    def test_the_page_shows_examples_and_is_safe(self):
        story.save(self.film, self.scene(happens="<script>bad()</script>"))
        text = story.page(self.film).read_text(encoding="utf-8")
        self.assertIn("No anime or manga reference", text)
        self.assertNotIn("<script>bad", text)
        self.assertNotIn("{{", text)
        references.add(self.film, "2 · The cup behind the jar", "manga", "A book", "page 8", "https://example.com/8", {"framing": "from the shelf"}, "Evening", "Claude", "Opened page 8")
        text = story.page(self.film).read_text(encoding="utf-8")
        self.assertIn("A book, page 8", text)
        self.assertNotIn("No anime or manga reference", text)

    def test_the_earlier_record_is_kept(self):
        story.save(self.film, self.scene())
        story.save(self.film, self.scene(happens="Now she says it"))
        self.assertEqual(len(list((self.film / "Story board/earlier").glob("*.json"))), 1)


class StateTests(Film):
    def filled(self, **parts):
        return "\n\n".join(f"# {name}\n\n{parts.get(name, 'none')}" for name in state.parts(state.TEMPLATE.read_text(encoding="utf-8")))

    def test_every_part_must_be_filled(self):
        with self.assertRaisesRegex(ValueError, "Money"):
            state.save(self.film, "Claude - fight", state.TEMPLATE.read_text(encoding="utf-8"))
        with self.assertRaisesRegex(ValueError, "Money"):
            state.save(self.film, "Claude - fight", self.filled(Money=""))
        with self.assertRaisesRegex(ValueError, "under"):
            state.save(self.film, "Claude - fight", self.filled(Now="x" * 9000))

    def test_the_earlier_page_is_kept(self):
        first = state.save(self.film, "Claude - fight", self.filled(Now="first"), "one")
        state.save(self.film, "Claude - fight", first.read_text(encoding="utf-8").replace("first", "second"), "one")
        self.assertEqual(first.read_text(encoding="utf-8").count("session: one"), 1)
        self.assertIn("second", first.read_text(encoding="utf-8"))
        self.assertIn("first", next((self.film / "State/Earlier").glob("*.md")).read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
