from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import codex_cli
import film
import learn
import make_image


class SharedTests(unittest.TestCase):
    def test_your_own_lessons_stay_out_of_the_way_of_updates(self):
        """Git ignores every *.local.* file, so an update can't collide with it and a public copy can't carry it along."""
        self.assertIn(".local.", learn.SHARED.name)
        self.assertIn("*.local.*", (learn.ROOT / ".gitignore").read_text(encoding="utf-8").split())


class LoopTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.film = self.root / "Riverbend"
        (self.film / "Learning").mkdir(parents=True)
        patch = mock.patch.object(learn, "SHARED", self.root / "lessons.json")
        patch.start()
        self.addCleanup(patch.stop)

    def result(self, shot, rules=(), film=None, **more):
        file = self.root / f"{shot}-{len(list(self.root.glob('*.png')))}.png"
        file.write_bytes(shot.encode() + bytes(rules != ()))
        return learn.log(film or self.film, "pictures", shot, "We see she knows", file, maker="tool 1", rules=rules, **more)["id"]

    def lesson(self, film=None, do="keep the eyes open"):
        film = film or self.film
        cases = [self.result("a", film=film, checks={"acting": "fail"}), self.result("b", film=film, checks={"acting": "fail"})]
        return learn.candidate(film, "pictures", "a face is close", do, cases)["id"]

    def compare(self, lesson, shot, winner="with", film=None):
        film = film or self.film
        ids = {"with": self.result(shot, (lesson,), film), "without": self.result(shot, (), film)}
        pair, folder = learn.pair(film, lesson, ids["with"], ids["without"])
        sides = next(item for item in learn.pairs(film) if item["id"] == pair)["sides"]
        choice = "same" if winner == "same" else next(letter for letter, one in sides.items() if one == ids[winner])
        return learn.pick(film, pair, choice, "That one")

    def test_one_bad_result_is_only_logged(self):
        one = self.result("a")
        with self.assertRaisesRegex(ValueError, "two different shots"):
            learn.candidate(self.film, "pictures", "x", "y", [one, self.result("a")])
        self.assertEqual(learn.active(self.film, "pictures"), [])

    def test_ids_sort_in_the_order_they_were_made(self):
        made = [learn.new_id("D") for _ in range(2000)]
        self.assertEqual(made, sorted(made))

    def test_no_reaction_is_never_approval(self):
        one = self.result("a")
        self.assertIsNone(learn.result(self.film, one)["director"])
        learn.react(self.film, one, "keep", "Nice")
        learn.react(self.film, one, "fix", "Actually the hand is wrong")
        self.assertEqual(learn.result(self.film, one)["director"]["words"], "Actually the hand is wrong")
        with self.assertRaises(ValueError):
            learn.react(self.film, one, "keep", " ")

    def test_three_wins_and_the_director_make_a_rule(self):
        lesson = self.lesson()
        for shot in "cde":
            with self.assertRaisesRegex(ValueError, "Not ready"):
                learn.approve(self.film, "Yes", lesson)
            self.compare(lesson, shot)
        with self.assertRaisesRegex(ValueError, "own words"):
            learn.approve(self.film, "", lesson)
        learn.approve(self.film, "Yes, keep it", lesson)
        self.assertEqual([item["id"] for item in learn.active(self.film, "pictures")], [lesson])

    def test_a_false_lesson_is_retired(self):
        lesson = self.lesson()
        self.compare(lesson, "c")
        self.assertEqual(self.compare(lesson, "d", "without")["status"], "retired")
        other = self.lesson()
        for shot in "efg":
            last = self.compare(other, shot, "same")
        self.assertEqual(last["status"], "retired")

    def test_comparison_is_fair(self):
        lesson = self.lesson()
        new, old = self.result("c", (lesson,)), self.result("d")
        with self.assertRaisesRegex(ValueError, "same shot"):
            learn.pair(self.film, lesson, new, old)
        with self.assertRaisesRegex(ValueError, "must have used"):
            learn.pair(self.film, lesson, old, new)
        self.compare(lesson, "e")
        used = learn.pairs(self.film)[0]["sides"]
        with self.assertRaisesRegex(ValueError, "fresh|must have used"):
            learn.pair(self.film, lesson, used["A"], used["B"])

    def test_sixth_rule_is_refused(self):
        for number in range(learn.PER_STAGE):
            learn.approve(self.film, "Always", None, "pictures", "always", f"do {number}")
        with self.assertRaisesRegex(ValueError, "Retire one"):
            learn.approve(self.film, "Always", None, "pictures", "always", "do more")

    def test_agents_saving_together_lose_nothing(self):
        code = ("import sys; sys.path.insert(0, sys.argv[1]); import learn; from pathlib import Path; "
                "learn.approve(Path(sys.argv[2]), 'Always', None, learn.STAGES[int(sys.argv[3])], 'always', 'do it')")
        jobs = [subprocess.Popen([sys.executable, "-c", code, str(Path(learn.__file__).parent), str(self.film), str(number)],
                                 stderr=subprocess.PIPE) for number in range(6)]
        for job in jobs:
            self.assertEqual((job.communicate()[1], job.returncode), (b"", 0))
        self.assertEqual(len(learn.lessons(self.film)), 6)

    def test_overwritten_take_is_not_compared(self):
        lesson = self.lesson()
        new, old = self.result("c", (lesson,)), self.result("c")
        (self.film / learn.result(self.film, old)["output"]["path"]).write_bytes(b"another export")
        with self.assertRaisesRegex(ValueError, "changed since"):
            learn.pair(self.film, lesson, new, old)
        self.assertFalse((self.film / "Learning/compare").exists())

    def test_only_one_thing_may_differ(self):
        lesson = self.lesson()
        other = learn.approve(self.film, "Always", None, "pictures", "always", "soft light")["id"]
        with self.assertRaisesRegex(ValueError, "same other lessons"):
            learn.pair(self.film, lesson, self.result("c", (lesson, other)), self.result("c"))
        learn.pair(self.film, lesson, self.result("d", (lesson, other)), self.result("d", (other,)))

    def test_a_rule_that_loses_later_is_questioned(self):
        lesson = self.lesson()
        ready = {}
        for shot in "cdef":
            pair, _ = learn.pair(self.film, lesson, self.result(shot, (lesson,)), self.result(shot))
            ready[shot] = pair, next(item for item in learn.pairs(self.film) if item["id"] == pair)["sides"]
        for shot, (pair, sides) in ready.items():
            new = next(letter for letter, one in sides.items() if lesson in learn.result(self.film, one)["rules"])
            if shot == "f":
                learn.approve(self.film, "Yes", lesson)
                new = "B" if new == "A" else "A"
            learn.pick(self.film, pair, new, "That one")
        self.assertIn("Lost a comparison since", learn.review(self.film))

    def test_take_the_director_already_judged(self):
        lesson = self.lesson()
        new, old = self.result("c", (lesson,)), self.result("c")
        learn.react(self.film, old, "reject", "Too stiff")
        with self.assertRaisesRegex(ValueError, "not be blind"):
            learn.pair(self.film, lesson, new, old)

    def test_a_rule_can_be_tested_again_after_a_move(self):
        lesson = learn.approve(self.film, "Always", None, "pictures", "always", "soft light")["id"]
        new, old = self.result("c", (lesson,)), self.result("c")
        moved = self.film.rename(self.root / "Moved")
        learn.pair(moved, lesson, new, old)

    def test_newest_note_beside_an_old_log(self):
        for name in ("Progress log.md", "20270101-101010 - Agent - Newest.md"):
            (self.film / "Progress").mkdir(exist_ok=True)
            (self.film / "Progress" / name).write_text("x", encoding="utf-8")
        self.assertIn("Agent - Newest", film.status(self.film))

    def test_a_moved_film_is_still_one_film(self):
        lesson = self.lesson()
        for shot in "cde":
            self.compare(lesson, shot)
        learn.approve(self.film, "Yes", lesson)
        learn.share(self.film, lesson, "a face is close", "keep the eyes open")
        moved = self.film.rename(self.root / "Moved")
        item = learn.share(moved, lesson, "a face is close", "keep the eyes open")
        self.assertEqual((item["status"], len(item["films"])), ("trial", 1))

    def test_only_counts_reach_the_toolkit(self):
        lesson = self.lesson()
        for shot in "cde":
            self.compare(lesson, shot)
        learn.approve(self.film, "Yes", lesson)
        for words in ("copy Riverbend", "ask Meena to blink", "Ravi blinks", "see refs/face.png", "open D:\\film"):
            with self.assertRaisesRegex(ValueError, "general words"):
                learn.share(self.film, lesson, "a face is close", words)
        self.assertEqual(learn.share(self.film, lesson, "a face is close", "keep the eyes open")["status"], "trial")
        other = self.root / "Second"
        (other / "Learning").mkdir(parents=True)
        again = self.lesson(other)
        for shot in "cde":
            self.compare(again, shot, film=other)
        learn.approve(other, "Yes", again)
        self.assertEqual(learn.share(other, again, "a face is close", "keep the eyes open")["status"], "rule")
        text = learn.SHARED.read_text(encoding="utf-8")
        self.assertNotIn("Riverbend", text)
        self.assertNotIn("That one", text)

    def test_review_finds_a_repeated_fault(self):
        self.lesson()
        self.assertIn("Same fault in 2 shots: acting at pictures", learn.review(self.film))

    def test_pictures_log_themselves(self):
        folder = self.film / "Scenes/one/face"
        folder.mkdir(parents=True)
        (folder / "prompt.txt").write_text("A face", encoding="utf-8")
        make_image.write(folder / "settings.json", {"size": "1536x864", "quality": "high", "for": "design",
            "studio": {key: "Fixture evidence " + key for key in make_image.studio.prompt_notes()}})
        for role in make_image.REVIEWERS:
            make_image.review(folder, role, "PASS", "separate agent " + role, "fine")

        def fake(prompt, where, images, **options):
            (Path(where) / "take-01.png").write_bytes(b"picture")
            return "made"
        with mock.patch.object(codex_cli, "run", side_effect=fake):
            make_image.make(folder, "codex")
        self.assertEqual([(item["shot"], item["maker"], item["director"]) for item in learn.results(self.film)], [("face", "codex", None)])


    def test_picture_in_a_film_made_another_way(self):
        old = self.root / "Old film"
        folder = old / "art/face"
        folder.mkdir(parents=True)
        take = folder / "take-01.png"
        take.write_bytes(b"x")
        make_image.write(folder / "settings.json", {"size": "1x1", "quality": "low"})
        with mock.patch.object(film, "SAVED", self.root / "chosen.txt"):
            film.use(old)
            make_image.remember(folder, take, [], "codex")
        self.assertEqual(len(learn.results(old)), 1)


class FilmTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        patch = mock.patch.object(film, "SAVED", self.root / "film.local.txt")
        patch.start()
        self.addCleanup(patch.stop)

    def test_first_film_then_coming_back(self):
        folder = film.new(self.root / "My film", "The dropped cup")
        self.assertEqual(film.current(), folder)
        made = film.scene(folder, "Kitchen", "comedy")
        self.assertTrue((made / "beats.csv").is_file())
        film.note(folder, "Claude", "First plan", "The cup slips.")
        page = film.status(folder)
        for text in ("First plan", "Kitchen: plan, comedy", "anime-comedy-director", "Director:"):
            self.assertIn(text, page)
        (made / "scene.md").write_text("Stage: shots\nScene type: action\n", encoding="utf-8")
        self.assertIn("READY from pacing-editor", film.status(folder))
        with self.assertRaises(ValueError):
            film.new(folder, "Another")

    def test_existing_folder_without_our_pages(self):
        (self.root / "Old film/Progress").mkdir(parents=True)
        film.use(self.root / "Old film")
        self.assertIn("none yet", film.status(film.current()))

    def test_films_stay_out_of_the_toolkit(self):
        with self.assertRaisesRegex(ValueError, "outside"):
            film.new(film.ROOT / "film", "No")
        self.assertFalse((film.ROOT / "film").exists())


if __name__ == "__main__":
    unittest.main()
