"""First-session and local handoff checks. No network, provider or real director data."""
from concurrent.futures import ThreadPoolExecutor
import contextlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
from unittest import mock

import film
import hooks
import kie
import make_image
import motion
import records
import references
import spend
import story
import verify_patch
import studio


def png(wide, high):
    return b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + wide.to_bytes(4) + high.to_bytes(4) + b"fixture"


class Pilot(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.saved = self.root / "film.local.txt"
        self.enterContext(mock.patch.object(film, "SAVED", self.saved))
        self.enterContext(mock.patch.dict(os.environ, ANIME_FILM=""))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.home = film.new(self.root / "First film", "First")

    def test_practice_preserves_selection(self):
        original = self.saved.read_bytes()
        film.demo()
        self.assertEqual(self.saved.read_bytes(), original)

    def test_intake_advances_one_choice(self):
        self.assertIn("Runtime", film.intake(self.home))
        page = self.home / "DIRECTION.md"
        page.write_text(page.read_text(encoding="utf-8").replace("[ ] Runtime", "[x] Runtime", 1), encoding="utf-8")
        self.assertIn("Story |", film.intake(self.home))
        self.assertNotIn("Runtime |", film.intake(self.home))
        self.assertIn("Ticked without an answer: Runtime", film.intake(self.home))

    def test_answer_is_saved_and_the_next_question_follows(self):
        self.assertIn("1 of 7", film.intake(self.home))
        shown = film.answer(self.home, "runtime", "45 seconds,\n on a phone")
        self.assertIn("2 of 7. Story |", shown)
        self.assertNotIn("Ticked without", shown)
        film.answer(self.home, "Runtime", "60 seconds")
        line = next(item for item in (self.home / "DIRECTION.md").read_text(encoding="utf-8").splitlines() if "Runtime" in item and "[x]" in item)
        self.assertIn("45 seconds, on a phone", line)
        self.assertTrue(line.endswith("60 seconds"))
        for name, words in (("Budget", "none"), ("Story", "  ")):
            with self.assertRaises(ValueError):
                film.answer(self.home, name, words)

    def test_answers_saved_at_the_same_moment(self):
        names = [item[3].partition("|")[0].strip() for item in film.choices(self.home / "DIRECTION.md")]
        with ThreadPoolExecutor(len(names)) as pool:
            list(pool.map(lambda name: film.answer(self.home, name, "answer for " + name), names))
        text = (self.home / "DIRECTION.md").read_text(encoding="utf-8")
        self.assertEqual([name for name in names if "answer for " + name not in text], [])

    def test_an_open_answer_comes_back_after_the_others(self):
        shown = film.answer(self.home, "Runtime", "I don't know yet, a minute or two", later=True)
        self.assertIn("2 of 7. Story |", shown)
        self.assertIn("--open", shown)
        for name in ("Story", "Look", "Cast", "World", "Sound"):
            film.answer(self.home, name, "decided")
        shown = film.answer(self.home, "Tools and limits", "decided")
        self.assertIn("1 of 7. Runtime |", shown)
        self.assertIn("a minute or two", shown)
        self.assertNotIn("Say back", shown)
        shown = film.answer(self.home, "Runtime", "90 seconds")
        self.assertIn("Idea |", shown)  # The first step of the film comes next,
        self.assertIn("First conversation is complete. Say back what is settled", shown)  # after a look at what was agreed.
        self.assertNotIn("Say back", film.answer(self.home, "Idea", "the second one"))

    def test_an_empty_style_page_is_named_once_pictures_start(self):
        page = film.scene(self.home, "Platform", "dialogue") / "scene.md"
        text = page.read_text(encoding="utf-8")
        for stage, wanted in (("script", False), ("look", False), ("pictures", True), ("cut", True)):
            page.write_text(re.sub(r"^Stage:.*$", "Stage: " + stage, text, flags=re.M), encoding="utf-8")
            self.assertEqual("STYLE.md is still empty" in film.status(self.home), wanted, stage)
        (self.home / "STYLE.md").write_text("Ink like our frame 3.", encoding="utf-8")
        self.assertNotIn("STYLE.md is still empty", film.status(self.home))

    def test_setup_says_first_whether_you_can_start(self):
        def shown(**missing):
            parts = [(name, name not in missing, "its use") for name in ("Python", "Commands", "Git", "FFmpeg")]
            with mock.patch.object(film, "setup", lambda: iter(parts)), mock.patch.object(sys, "argv", ["film.py", "setup"]), mock.patch("sys.stdout", io.StringIO()) as out:
                film.main()
                return out.getvalue()
        self.assertTrue(shown().startswith("You can start now."))
        text = shown(FFmpeg=True)
        self.assertTrue(text.startswith("You can start now."))
        self.assertLess(text.index("Later, when a step asks for it"), text.index("FFmpeg: its use"))
        text = shown(Git=True)
        self.assertTrue(text.startswith("Get this first"))
        self.assertNotIn("You can start now", text)

    def test_an_ffmpeg_that_cannot_write_titles_is_named(self):
        """Homebrew's normal FFmpeg has no drawtext and no subtitles. Found on 30 December 2026."""
        filters = " T. drawtext  V->V  Draw text\n .. subtitles  V->V  Render text\n"
        with mock.patch.object(film.shutil, "which", return_value="ffmpeg"), mock.patch.object(film.sys, "platform", "darwin"):
            for words, fine in ((filters, True), (" .. scale  V->V  Scale\n", False)):
                with mock.patch.object(film.subprocess, "run", return_value=mock.Mock(stdout=words)):
                    rows = {name: (here, use_for) for name, here, use_for in film.setup()}
                    self.assertEqual(rows["Titles and subtitles"][0], fine)
            self.assertIn("ffmpeg-full", rows["Titles and subtitles"][1])
        with mock.patch.object(film.shutil, "which", return_value=None):
            self.assertNotIn("Titles and subtitles", [name for name, *_ in film.setup()])

    def test_the_director_may_bring_a_drawing(self):
        folder = self.root / "Second film"
        folder.mkdir()
        for name in ("sketch.png", "desktop.ini"):
            (folder / name).write_bytes(b"x")
        film.new(folder, "Second")
        self.assertEqual((folder / "sketch.png").read_bytes(), b"x")
        self.assertEqual([item.name for item in film.starter().brought(folder)], ["sketch.png"])
        for name in ("notes.md", "Old scenes"):
            taken = self.root / name.partition(".")[0]
            taken.mkdir()
            (taken / name).mkdir() if name == "Old scenes" else (taken / name).write_text("mine", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "film.py use"):
                film.new(taken, "Third")
            self.assertEqual([item.name for item in taken.iterdir()], [name])

    def test_a_scene_is_never_made_twice(self):
        folder = film.scene(self.home, "Platform", "dialogue")
        self.assertTrue((folder / "Boards").is_dir())
        with self.assertRaisesRegex(ValueError, "already a scene called Platform"):
            film.scene(self.home, "Platform", "action")

    def test_a_moved_film_is_not_a_new_start(self):
        gone = self.root / "Moved film"
        with self.assertRaisesRegex(ValueError, "moved or renamed"):
            film.current(gone)
        with mock.patch.object(hooks, "ROOT", self.root):
            self.saved.write_text(str(gone), encoding="utf-8")
            told = json.dumps(hooks.start({"source": "startup", "cwd": str(self.root)}, "claude"))
            self.assertIn("Moved film", told)
            self.assertIn("moved or renamed", told)

    def test_a_slip_in_a_box_never_hides_a_question(self):
        page = self.home / "DIRECTION.md"
        original = page.read_text(encoding="utf-8")
        for box in ("- [x ] Runtime", "- [ x] Runtime", "-[X]Runtime"):
            page.write_text(original.replace("- [ ] Runtime", box, 1), encoding="utf-8")
            self.assertIn("Ticked without an answer: Runtime", film.intake(self.home), box)
        for box in ("- [] Runtime", "- [  ] Runtime", "* [ ] Runtime"):
            page.write_text(original.replace("- [ ] Runtime", box, 1), encoding="utf-8")
            self.assertIn("Runtime |", film.intake(self.home), box)
        page.write_text(original.replace("- [ ] Runtime", "- [?] Runtime", 1), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "nobody can read"):
            film.intake(self.home)

    def test_every_choice_can_be_answered(self):
        for _, _, _, text in film.choices(self.home / "DIRECTION.md"):
            shown = film.answer(self.home, text.partition("|")[0], "decided")
        self.assertIn("Check the approved versions", shown)

    def test_no_borrowed_decisions(self):
        self.assertTrue(story.holes(self.home))
        for i, kind in enumerate(studio.SCENES, 1):
            path = film.scene(self.home, kind, kind)
            for name in ("beats.csv", "cues.csv", "sources.csv", "edits.csv"):
                self.assertEqual(len((path / name).read_text().splitlines()), 1)
            rec = records.read(path / "scene-record.json")
            self.assertEqual((rec["type"], rec["order"], rec["status"]), (kind, i, "idea only"))
            self.assertFalse(rec["why"])

    def test_wrong_workspace(self):
        for path in (film.ROOT, film.ROOT / "Pictures", film.ROOT.parent):
            with self.assertRaises(ValueError):
                film.outside(path)
        os.environ["ANIME_FILM"] = str(self.root / "missing")
        with mock.patch.object(hooks, "ROOT", self.root):
            self.assertIsNone(hooks.film({"cwd": str(self.home)}))
        with self.assertRaisesRegex(ValueError, "ANIME_FILM"):
            film.new(self.root / "Other", "Other")
        self.assertFalse((self.root / "Other").exists())

    def test_shell_command_alias(self):
        payload = {"tool_name": "exec_command", "tool_input": {"cmd": "python tools/SPEND.py approve x"}}
        self.assertEqual(hooks.spend(payload, "codex")["hookSpecificOutput"]["permissionDecision"], "deny")

    def test_still_generation_requires_department_notes(self):
        folder = self.home / "drawings"
        folder.mkdir()
        (folder / "prompt.txt").write_text("test", encoding="utf-8")
        make_image.write(folder / "settings.json", {"size": "test", "quality": "high", "for": "design"})
        for role in make_image.REVIEWERS:
            make_image.review(folder, role, "PASS", role, "Mock only")
        with self.assertRaisesRegex(ValueError, "studio notes"):
            make_image.make(folder, "chatgpt")
        self.assertFalse((folder / "for-chatgpt.txt").exists())

    def test_invalid_spend(self):
        for cost in (float("inf"), float("nan"), -1, 0):
            with self.assertRaises(ValueError):
                spend.approve([self.saved], "test", cost, "test", "mock")

    def test_what_a_film_cost(self):
        self.assertIn("No paid runs", spend.total(self.home))
        folder = self.home / "Takes/one"
        folder.mkdir(parents=True)
        (folder / "prompt.txt").write_text("a", encoding="utf-8")
        spend.approve([folder / "prompt.txt"], "kie", 70, "credits", "Test")
        spend.use([folder / "prompt.txt"], "kie", 60, "credits")
        spend.approve([folder / "prompt.txt"], "kie", 80, "credits", "Test")
        (folder / "handoff.json").write_text(json.dumps({"service": "kie", "creditsConsumed": 58}), encoding="utf-8")
        text = spend.total(self.home)
        for part in ("kie: 1 runs, expected 60 credits", "58 reported for 1", "1 more approved and not used, up to 80"):
            self.assertIn(part, text)

    def test_missing_prompt_evidence(self):
        for name in studio.prompt_notes():
            spec = dict.fromkeys(studio.prompt_notes(), "fixture")
            spec[name] = " "
            with self.assertRaisesRegex(ValueError, name):
                studio.check_prompt({"studio": spec})

    def test_unowned_still(self):
        candidate = self.root / "unowned"
        candidate.mkdir()
        make_image.write(candidate / "settings.json", {"size": "test", "quality": "high"})
        with self.assertRaisesRegex(ValueError, "film"):
            make_image.check_settings(candidate)

    def prepare(self):
        scene = records.read(studio.ROOT / "templates/scene-record.json")
        scene["status"] = "script only"
        story.save(self.home, scene)
        name = scene["shots"][0]["name"]
        references.waive(self.home, name, "Unit test waiver")
        sheet, _ = story.review(self.home, "script", "v1", True)
        with records.change(sheet, {}) as data:
            for row in [data["whole_film"], *data["scenes"].values()]:
                row.update(dict.fromkeys(row, "Fixture evidence"))
            for row in data["scenes"].values():
                row["decision"] = "KEEP"
        self.scene = scene
        self.take = self.home / "Scenes" / "Test take"
        self.call("init")
        (self.take / "prompt.txt").write_text("A single glance.", encoding="utf-8")
        (self.take / "ref.png").write_bytes(b"fixture reference")
        self.spec = dict.fromkeys(motion.TEMPLATE, "fixture")
        self.spec.update(script_version="v1", duration_seconds=3, shots=[name], references=["ref.png"],
                         quote=7, unit="credits", timing_exception=None,
                         studio={key: "Fixture evidence " + key for key in studio.prompt_notes()})
        self.update()
        with (self.take / "beats.csv").open("a", encoding="utf-8") as out:
            out.write("0,1,a,action,y,A,,She looks\n1,3,a,reaction,,B,,He nods\n")

    def update(self):
        make_image.write(self.take / "motion.json", self.spec)

    def call(self, command, *args):
        with mock.patch.object(sys, "argv", ["motion", command, str(self.take), *args]):
            motion.main()

    def test_changed_story(self):
        self.prepare()
        self.call("status")
        self.scene["happens"] = "A different decision."
        story.save(self.home, self.scene)
        with self.assertRaisesRegex(ValueError, "changed"):
            self.call("status")

    def test_pacing_before_generation(self):
        self.prepare()
        self.spec["duration_seconds"] = 2
        self.update()
        with self.assertRaisesRegex(ValueError, "exceed"):
            self.call("status")
        path = self.take / "beats.csv"
        path.write_text(path.read_text().replace("1,3,a", "1,1.1,a"), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "reaction"):
            self.call("status")
        self.spec["timing_exception"] = "Test an intentional interruption"
        self.update()
        self.call("status")

    def test_manual_handoff_and_separate_result(self):
        self.prepare()
        _, files, key = motion.package(self.home, self.take)
        def record(role, by):
            self.call("review", role, "PASS", "--by", by, "--note", "Fixture", "--version", key)
        for role in motion.ROLES:
            record(role, "same")
        with self.assertRaisesRegex(ValueError, "different reviewer"):
            self.call("handoff", "--version", key)
        record(motion.ROLES[1], "other")
        with self.assertRaisesRegex(ValueError, "No unused approval"):
            self.call("handoff", "--version", key)
        spend.approve(files, "fixture", 7, "credits", "Test consent only")
        self.call("handoff", "--version", key)
        self.assertFalse(records.read(self.take / "handoff.json")["sent"])
        with self.assertRaisesRegex(ValueError, "Already handed"):
            self.call("handoff", "--version", key)
        result = self.take / "test.mp4"
        result.write_bytes(b"fixture only")
        _, output = motion.review_key(self.take, key, result.name)
        self.assertEqual(motion.missing(self.take, output), [motion.TIME, *motion.ROLES])

        def look(role, verdict, by):
            self.call("review", role, verdict, "--by", by, "--note", "Fixture", "--take", result.name, "--version", output)
        with self.assertRaisesRegex(ValueError, "Time first"):
            look("style-reviewer", "PASS", "one")
        with self.assertRaisesRegex(ValueError, "READY or REWORK"):
            look(motion.TIME, "PASS", "two")
        look(motion.TIME, "REWORK", "two")
        self.assertIn(motion.TIME, motion.missing(self.take, output))
        look(motion.TIME, "READY", "two")
        look("style-reviewer", "PASS", "one")
        look("production-supervisor", "PASS", "one")
        self.assertEqual(motion.missing(self.take, output), ["a different reviewer for each check"])
        look("production-supervisor", "PASS", "three")
        self.assertEqual(motion.missing(self.take, output), [])
        with self.assertRaisesRegex(ValueError, "returned take"):
            self.call("review", motion.TIME, "READY", "--by", "two", "--note", "Fixture", "--version", key)
        result.write_bytes(b"changed")
        self.assertNotEqual(output, motion.review_key(self.take, key, result.name)[1])

    def test_no_reuse_after_reference_change(self):
        self.prepare()
        _, files, key = motion.package(self.home, self.take)
        files[2].write_bytes(b"different")
        with self.assertRaisesRegex(ValueError, "Version changed"):
            self.call("handoff", "--version", key)
        self.spec["references"] = ["../../../outside.png"]
        self.update()
        with self.assertRaisesRegex(ValueError, "inside"):
            self.call("status")

    def set_up_kie(self):
        self.prepare()
        self.spec.update(service="kie", model=kie.PRO, resolution="1080p", aspect_ratio="16:9", audio="off")
        self.update()
        (self.take / "ref.png").write_bytes(png(1920, 1080))
        _, files, version = motion.package(self.home, self.take)
        for role in motion.ROLES:
            self.call("review", role, "PASS", "--by", role, "--note", "Fixture", "--version", version)
        return files, version

    def test_direct_payloads(self):
        self.set_up_kie()
        refs = ["a", "b"]
        pro = kie.payload(self.spec, "cry", refs[:1])["input"]
        self.assertEqual(pro["mode"], "pro")
        self.assertFalse(pro["sound"])
        self.assertEqual(pro["duration"], "3")
        self.spec.update(model=kie.FRAME, aspect_ratio="source", audio="on")
        args = kie.payload(self.spec, "hold", refs)["input"]
        self.assertEqual(args["last_frame_url"], "b")
        self.assertNotIn("aspect_ratio", args)
        self.spec.update(model=kie.REFERENCE, aspect_ratio="16:9")
        with self.assertRaisesRegex(ValueError, "@image_1"):
            kie.payload(self.spec, "swing", refs)
        args = kie.payload(self.spec, "@image_2 and @image_1", refs)["input"]
        self.assertEqual(args["image_urls"], refs)
        self.assertFalse(args["draft"])

    def test_kie_offline_and_cancel(self):
        files, version = self.set_up_kie()
        with mock.patch.object(kie, "connect") as network:
            kie.prepare(self.home, self.take)
            network.assert_not_called()
            with mock.patch.object(kie, "balance", return_value=100):
                with self.assertRaisesRegex(ValueError, "No unused"):
                    kie.submit(self.home, self.take, version)
                with mock.patch.object(kie, "confirm", return_value=False), self.assertRaisesRegex(ValueError, "cancelled"):
                    kie.submit(self.home, self.take, version, ask=True)
            with mock.patch.object(kie, "balance", return_value=0), self.assertRaisesRegex(ValueError, "Insufficient"):
                kie.submit(self.home, self.take, version)
            network.assert_not_called()
        self.assertFalse(spend.read(files))

    def test_timing_reapproval(self):
        files, version = self.set_up_kie()
        spend.approve(files, "kie", 7, "credits", "test", expected=version)
        files[-2].write_text(files[-2].read_text().replace("nods", "looks"), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "changed"):
            spend.use(files, "kie", 7, "credits", expected=version)
        with self.assertRaisesRegex(ValueError, "No unused"):
            spend.use(files, "kie", 7, "credits")
        self.assertIsNone(spend.read(files)[0]["used"])

    def test_kie_unknown_result_never_reposts(self):
        files, version = self.set_up_kie()
        spend.approve(files, "kie", 7, "credits", "test")
        with mock.patch.object(kie, "request", side_effect=[100, {"downloadUrl": "https://example.com/a"}, TimeoutError()]) as req:
            with self.assertRaises(TimeoutError):
                kie.submit(self.home, self.take, version)
            self.assertEqual(records.read(self.take / "handoff.json")["status"], "submission uncertain")
            with self.assertRaisesRegex(ValueError, "reserved"):
                kie.submit(self.home, self.take, version)
            self.assertEqual(req.call_count, 3)
        with self.assertRaisesRegex(ValueError, "Already handed"):
            self.call("handoff", "--version", version)

    def test_picture_limits_are_checked_before_money(self):
        self.set_up_kie()
        for name, wide, high, fine in (("small", 480, 270, False), ("strip", 1920, 736, False), ("edge", 750, 300, True), ("tall", 1080, 1920, True)):
            folder = self.take.with_name(name)
            shutil.copytree(self.take, folder)
            (folder / "ref.png").write_bytes(png(wide, high))
            spec = {**self.spec, "service": "kie", "unit": "credits", "resolution": "1080p", "model": kie.FRAME,
                    "aspect_ratio": "source", "audio": "on", "quote": 7}
            (folder / "motion.json").write_text(json.dumps(spec), encoding="utf-8")
            if fine:
                kie.prepare(self.home, folder)
            else:
                with self.assertRaisesRegex(ValueError, f"{wide} by {high}"):
                    kie.prepare(self.home, folder)
        with self.assertRaisesRegex(ValueError, "damaged"):
            kie.picture_size(b"\xff\xd8\xff\xe0\0\x10JFIF")

    def test_full_mock_kie_roundtrip(self):
        files, version = self.set_up_kie()
        reqs = []
        responses = iter([100, {"downloadUrl": "https://example.com/ref.png"}, {"taskId": "id-123"},
                          {"taskId": "id-123", "state": "generating"},
                          {"taskId": "id-123", "state": "success", "creditsConsumed": 7,
                           "resultJson": json.dumps({"resultUrls": ["https://example.com/movie"]})}])

        def fake(req):
            reqs.append(req)
            if req.full_url == "https://example.com/movie":
                stream = io.BytesIO(b"0000ftyp" + bytes(32))
                stream.headers = {}
                return stream
            return io.BytesIO(json.dumps({"code": 200, "data": next(responses)}).encode())

        with mock.patch.object(kie, "connect", side_effect=fake), mock.patch.dict(os.environ, KIE_API_KEY="mock"), \
                mock.patch.object(kie, "confirm", return_value=True), \
                mock.patch.object(kie.socket, "getaddrinfo", return_value=[(None, None, None, None, ("8.8.8.8", 443))]):
            kie.submit(self.home, self.take, version, ask=True)
            self.assertFalse(kie.poll(self.take))
            self.assertTrue(kie.poll(self.take))
            self.assertTrue(kie.poll(self.take))
        self.assertEqual(len(reqs), 6)
        self.assertEqual(reqs[2].full_url, kie.API + "jobs/createTask")
        self.assertIn(b"image/png", reqs[1].data)
        self.assertNotIn(b"fixture evidence", reqs[2].data.lower())
        self.assertNotIn("Authorization", reqs[-1].headers)
        self.assertEqual(records.read(self.take / "handoff.json")["creditsConsumed"], 7)
        with mock.patch.object(motion.beats, "find_cuts", return_value=([0.2, 0.4, 0.6], 3)):
            self.call("status", "--take", "result.mp4")
        (self.take / "result.mp4").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "does not match"):
            self.call("status", "--take", "result.mp4")

    def test_prompt_against_the_beat_sheet(self):
        def row(start, end, kind, text="", shot="1"):
            return dict(start=start, end=end, kind=kind, text=text, shot=shot)
        rows = [row(0, 2, "line", "You came back."), row(2, 3.5, "reaction"), row(3.5, 5, "line", "I missed the last train!")]
        good = """Two people on a platform. A 35-50 mm feel, 2 to 3 people behind them.
0.00–2.00. Wide. She turns: “You came back.”
Shot 2 (2.0-3.5s): his face. Nobody speaks.
- 3.5 to 5 He says "I missed the last train!" """
        self.assertEqual(motion.read_against(good, rows, 5), [])

        def says(prompt, seconds=5):
            return " / ".join(text for _, text in motion.read_against(prompt, rows, seconds))
        self.assertIn("reaction to 3.50 has no time range", says(good.replace("Shot 2 (2.0-3.5s): his face", "Then his face")))
        self.assertIn("nothing from here to 3.50", says(good.replace("Shot 2 (2.0-3.5s): his face", "Then his face")))
        self.assertEqual(says(good.replace("Shot 2 (2.0-3.5s): his face. Nobody", "0:02-0:03.5 His face. Nobody")), "")
        self.assertIn("overlap", says(good.replace("2.0-3.5s", "1.5-3.5s")))
        self.assertIn("The order is for 6 seconds", says(good, 6))
        self.assertIn("not in the prompt word for word: I missed the last train!", says(good.replace("the last", "my")))
        self.assertIn("None of the lines", says("A silent clip. From 2 to 3.5 he looks at her."))
        self.assertNotIn("reaction", says("A silent clip. From 2 to 3.5 he looks at her."))
        for change in (("0.00–2.00. Wide", "1. 0-2 s: Wide"), ("0.00–2.00. Wide", "## 0-2 s\nWide"), ("A 35-50 mm feel", "\n35-50 mm lens"),
                       ('"I missed the last train!"', "_I missed the last train!_")):
            self.assertEqual(says(good.replace(*change)), "", change)  # Other ways to write the same thing.
        self.assertIn("can't read any times", says("She turns. He looks at her."))
        long = " / ".join(text for _, text in motion.read_against("0-5 s Wide.\n5-10 s She turns.\n10-15 s She runs.", [row(0, 5, "action"), row(5, 10, "action")], 10))
        self.assertIn("The order is for 10 seconds", long)  # Five seconds more than we pay for.
        self.assertIn("nothing from here to 2.30", says(good.replace("2.0-3.5s", "2.3-3.5s")))
        self.assertIn("reaction to 3.50 has no time range", says(good.replace("Shot 2 (2.0-3.5s): his face.", "2.0-2.5 His face.\n2.5-3.5 She leaves.")))
        self.assertIn("word for word: Go.", " / ".join(text for _, text in motion.read_against(good + "\nHer hand looks good.", [*rows, row(4, 5, "line", "Go.")], 5)))

    def test_what_a_prompt_never_says(self):
        whole = ("INPUT. The picture is a numbered guide with 6 panels. At 0.25, HARD CUT to one shot. No numbers, borders or text.\nExactly two people, she stays on the left.\n"
                 "Fine ink lines. SOUND. Station air only, no music.\n0.25-3.00 Locked wide. END. Her hand is still moving.")
        self.assertEqual(motion.unsaid(whole), [])
        self.assertEqual(motion.unsaid(whole.replace("HARD CUT", "clean cut")), ["HARD CUT from the sheet to the first shot"])  # 25 of 26 opened cleanly with these words, 3 of 5 with others.
        self.assertEqual(motion.unsaid(whole.replace("Exactly two people, she", "She")), ["how many people there are"])
        self.assertEqual(motion.unsaid("0.00-2.00 Close on her hand. She lets go of the cup."), [part for part, _ in motion.SAYS])

    def test_shots_missing_in_a_take(self):
        rows = [dict(start=start, end=start + 1, shot=shot) for start, shot in enumerate(("a", "", "b", "a"))]
        self.assertIsNone(motion.lost_shots(rows, 3))
        self.assertIn("asked for 3 shots and this file shows 2", motion.lost_shots(rows, 2))

    def test_the_director_overrules_both(self):
        def reviews(*names):
            return [dict(role=role, by=name) for role, name in zip(motion.ROLES, names)]
        self.assertEqual(studio.judges(reviews("The director ", "the director")), 2)
        self.assertEqual(studio.judges(reviews("Claude", "claude")), 1)
        self.assertEqual(studio.judges(reviews("Claude", "the director")), 2)

    def test_the_examples_in_our_own_guide_pass(self):
        """The timed examples on the prompt pages must not trip the check a newcomer runs on a copy of them."""
        pages = studio.ROOT / "skills/anime-studio/references/prompts"
        for page, seconds in (("action.md", 5), ("numbered-boards.md", 6)):
            text = pages.joinpath(page).read_text(encoding="utf-8")
            found = motion.read_against("\n".join(line for line in text.splitlines() if re.match(r"(> |    )\d", line)), [], seconds)
            self.assertEqual(found, [], page)

    def test_snap_cuts_and_intrusion(self):
        _, flags = motion.beats.check_cut([0.2, 0.52, 1.05], 3)
        self.assertTrue(any("Snap cuts" in message for _, message in flags))
        self.assertEqual(list(motion.beats.snap_cuts([1, 2, 3])), [])
        self.prepare()
        path = self.take / "beats.csv"
        with path.open("a", encoding="utf-8") as f:
            f.write("1.08,1.4,b,action,,B,,New picture\n")
        flags = motion.beats.check_sheet(motion.beats.load(path))
        self.assertTrue(any("0.08 s" in message for _, message in flags))
        with self.assertRaisesRegex(ValueError, "reaction"):
            self.call("status")

    def test_duplicate_active_ids(self):
        self.prepare()
        story.save(self.home, dict(self.scene, name="Other", order=3))
        with self.assertRaisesRegex(ValueError, "unique active shot"):
            story.review_sheet(self.home, "script", "new")

    def test_prior_picture_cannot_follow_a_change(self):
        folder = self.home / "stills"
        folder.mkdir()
        image = folder / "take-01.png"
        image.write_bytes(b"fixture")
        make_image.write(image.with_suffix(".json"), {"digest": "old"})
        with self.assertRaisesRegex(ValueError, "Previous package"):
            make_image.output_key(image, "new")

    def test_audio_only_patch(self):
        import struct
        before, after = self.root / "a.f32", self.root / "b.f32"
        before.write_bytes(bytes(8 * 2000 * 3))
        changed = bytearray(before.read_bytes())
        struct.pack_into("<f", changed, 8 * 2000, 0.5)
        after.write_bytes(changed)
        verify_patch.compare(before, after, [(1, 2)], 24, 48000, 2, 3)
        with self.assertRaisesRegex(ValueError, "Unexpected edit"):
            verify_patch.compare(before, after, [(2, 3)], 24, 48000, 2, 3)
        with self.assertRaisesRegex(ValueError, "Expected a change"):
            verify_patch.compare(before, before, [(1, 2)], 24, 48000, 2, 3)

    def test_no_placeholder_decisions(self):
        self.prepare()
        self.spec["director_board"] = "TBD"
        self.update()
        with self.assertRaisesRegex(ValueError, "director_board"):
            self.call("status")
