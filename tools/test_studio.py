import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

import beats
import codex_cli
import make_image
import spend
import studio


def row(start, end, shot, kind, key=False, text="", note=""):
    return dict(start=start, end=end, shot=shot, kind=kind, key=key, who="", text=text, note=note)


class StudioTests(unittest.TestCase):
    def test_combined_brief(self):
        roles = studio.plan(["draft", "comedy", "callback"])
        self.assertEqual(roles.count("dialogue-editor"), 1)
        self.assertLess(roles.index("screenwriter"), roles.index("story-editor"))

    def test_independent(self):
        for stage in ["input", "output"]:
            self.assertTrue({"style-reviewer", "production-supervisor"} <= set(studio.plan([stage])))
        with self.assertRaises(ValueError):
            studio.plan(["input", "output"])
        with self.assertRaises(ValueError):
            studio.plan(["autopublish"])

    def test_order(self):
        items = [studio.ROOT / file for file in ("AGENTS.md", "team/roles.json")]
        self.assertNotEqual(studio.stamp(items), studio.stamp(items[::-1]))
        self.assertEqual(studio.stamp(items), studio.stamp(items))

    def test_adapters(self):
        studio.verify()

    def test_script_waits_for_doctor_and_pacing(self):
        script = studio.stage("script")
        waves = [role for wave in script["waves"] for role in wave]
        self.assertLess(waves.index("screenwriter"), waves.index("script-doctor"))
        self.assertEqual(waves[-1], "pacing-editor")
        self.assertEqual(script["gate"], {"script-doctor": "READY", "pacing-editor": "READY"})
        self.assertIn("pacing-editor", studio.stage("cut")["gate"])


class BeatTests(unittest.TestCase):
    def test_rushed_key_line(self):
        rushed = [row(0, 2, "1", "line", True, "I love you."), row(2.2, 4, "2", "line", text="Found it.")]
        self.assertTrue(any("KEY" in message for _, message in beats.check_sheet(rushed)))

    def test_line_with_room(self):
        roomy = [row(0, 2, "1", "line", True, "I love you."), row(2, 3.5, "1", "reaction", note="She smiles"),
                 row(3.5, 5, "2", "line", text="Found it.")]
        self.assertEqual(beats.check_sheet(roomy), [])

    def test_reaction_in_next_shot_counts(self):
        rows = [row(0, 2, "1", "line", True, "I was at the temple."), row(2, 4, "2", "reaction", note="She looks up")]
        self.assertEqual(beats.check_sheet(rows), [])

    def test_fast_subtitle(self):
        rows = [row(0, 1, "1", "line", text="This subtitle is far too long to read in a second.")]
        self.assertTrue(any("characters a second" in message for _, message in beats.check_sheet(rows)))

    def test_even_shots(self):
        self.assertEqual(beats.similar_runs([2.6, 3.0, 2.7, 2.8, 6.0]), [(0, 3)])
        self.assertEqual(beats.similar_runs([1.0, 3.0, 2.0, 5.0]), [])

    def test_holds(self):
        lines = [[0, 2, "I was starting to like it here.", True], [3, 4, "Again?", False], [8, 9, "Yes.", False]]
        rows = beats.measure_holds(lines, [2.5, 4.2, 7.0], 12)
        self.assertEqual([round(row["cut"], 2) for row in rows], [0.5, 0.2, 3.0])
        self.assertEqual([round(row["room"], 2) for row in rows], [0.5, 2.8, 3.0])
        messages = [message for _, message in beats.check_holds(rows)]
        self.assertEqual(len(messages), 2)
        self.assertTrue(messages[0].startswith("KEY") and "5 frames" in messages[1])
        # A clean voice track shows that the voice stopped before the caption did.
        self.assertEqual(beats.measure_holds(lines, [2.5], 12, [0.05, 1.2])[0]["stop"], 1.2)
        # A cut on the listener is fine when that shot gets time.
        self.assertEqual(beats.check_holds(beats.measure_holds([[0, 2, "Go home.", True]], [2.0], 6)), [])

    def test_captions_and_parts(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "a.srt"
            file.write_text("1\n00:01:02,500 --> 00:01:04,000\nGo on\nhome.\n\n2\n00:01:05,000 --> 00:01:06,000\nAgain?\n", encoding="utf-8")
            self.assertEqual(beats.lines_of(file)[0], [62.5, 64.0, "Go on home.", False])
            self.assertEqual(len(beats.lines_of(file)), 2)
            (Path(folder) / "cuts.txt").write_text("1:02.5  the door\n\n4\n", encoding="utf-8")
            with mock.patch.object(beats, "find_cuts", return_value=([9.0], 80.0)):
                self.assertEqual(beats.cuts_of("film.mp4", listed=Path(folder) / "cuts.txt"), ([4.0, 62.5], 80.0))
        self.assertEqual(beats.by_part([(0, 2), (2, 4), (6, 1)], [6], 7), [(0.0, 6, 2, 3.0, 3.0, 4), (6, 7, 1, 1.0, 1, 1)])

    def test_next_line_cuts_in(self):
        rows = [row(0, 2, "1", "line", key=True, text="I lied"), row(1.6, 3, "1", "line", text="What?"), row(3, 4, "1", "reaction")]
        self.assertTrue(any("before the next line" in text for _, text in beats.check_sheet(rows)))

    def test_shot_we_return_to(self):
        rows = [row(0, 2, "A", "line", key=True, text="I lied"), row(2, 4, "B", "action"), row(4, 6.5, "A", "action")]
        self.assertTrue(any("before the cut" in text for _, text in beats.check_sheet(rows)))

    def test_cutaway_during_a_key_line(self):
        rows = [row(0, 3, "A", "line", key=True, text="I lied"), row(1, 2, "B", "action"), row(2, 3, "A", "action"), row(3, 5, "A", "hold")]
        self.assertEqual(beats.check_sheet(rows), [])

    def test_short_word_inside_a_key_line(self):
        rows = [row(0, 3, "A", "line", key=True, text="I lied"), row(1, 2, "A", "line", text="No."), row(3, 5, "A", "hold")]
        self.assertEqual(beats.check_sheet(rows), [])

    def test_template(self):
        self.assertEqual(beats.check_sheet(beats.load(studio.ROOT / "templates/beats.csv")), [])


class PictureTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name) / "pictures"
        self.folder.mkdir()
        (self.folder.parent / "Learning").mkdir()
        make_image.write(self.folder / "settings.json", {
            "size": "1536x864", "quality": "high", "for": "design", "model": "fixture-image",
            "studio": {key: "Fixture evidence " + key for key in studio.prompt_notes()}})
        (self.folder / "prompt.txt").write_text("A clay pot", encoding="utf-8")
        (self.folder / "refs").mkdir()
        (self.folder / "refs/1.png").write_bytes(b"reference")

    def clear(self):
        for role in make_image.REVIEWERS:
            make_image.review(self.folder, role, "PASS", "separate agent " + role, "looks right")

    def test_needs_both_reviews(self):
        make_image.review(self.folder, "style-reviewer", "PASS", "agent", "fine")
        with mock.patch.object(codex_cli, "run") as run, self.assertRaisesRegex(ValueError, "production-supervisor"):
            make_image.make(self.folder, "codex")
        run.assert_not_called()

    def test_any_change_needs_new_reviews(self):
        self.clear()
        (self.folder / "refs/1.png").write_bytes(b"another reference")
        with self.assertRaisesRegex(ValueError, "still needs a PASS"):
            make_image.make(self.folder, "codex")

    def test_later_hold_wins(self):
        self.clear()
        make_image.review(self.folder, "style-reviewer", "HOLD", "agent", "wrong braid")
        with self.assertRaises(ValueError):
            make_image.make(self.folder, "codex")

    def test_codex_runs_once_and_records(self):
        self.clear()

        def fake(prompt, folder, images, **options):
            (Path(folder) / "take-01.png").write_bytes(b"picture")
            return "made"
        with mock.patch.object(codex_cli, "run", side_effect=fake) as run:
            target = make_image.make(self.folder, "codex")
        self.assertEqual(run.call_count, 1)
        self.assertEqual(json.loads(target.with_suffix(".json").read_text(encoding="utf-8"))["status"], "made")

    def test_locked_copy_falls_back_to_the_original(self):
        """On Windows the copy can belong to another user. One request must still end in one picture."""
        self.clear()
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home = Path(temp.name)
        first = home / "generated_images/run/exec-1.png"
        first.parent.mkdir(parents=True)
        first.write_bytes(b"original")
        secret = home / "other.png"
        secret.write_bytes(b"x")

        def fake(prompt, folder, images, **options):
            (Path(folder) / "take-01.png").write_bytes(b"locked")
            return f"Done.\n{first}"
        copy = make_image.shutil.copyfile

        def locked(source, target):
            if Path(source).name == "take-01.png":
                raise PermissionError(13, "Permission denied")
            return copy(source, target)
        with mock.patch.dict(make_image.os.environ, {"CODEX_HOME": str(home)}), mock.patch.object(make_image.shutil, "copyfile", side_effect=locked), \
                mock.patch.object(codex_cli, "run", side_effect=fake) as run:
            target = make_image.make(self.folder, "codex")
            self.assertIsNone(make_image.original(f"Saved at {secret}"))
        self.assertEqual((run.call_count, target.read_bytes()), (1, b"original"))

    def test_picture_run_never_sees_the_reviews(self):
        self.clear()
        seen = []

        def nosy(prompt, folder, images, **options):
            seen.extend(Path(folder).iterdir())
            (Path(folder) / "reviews.json").write_text("[]", encoding="utf-8")
            (Path(folder) / "take-01.png").write_bytes(b"picture")
            return "made"
        with mock.patch.object(codex_cli, "run", side_effect=nosy):
            make_image.make(self.folder, "codex")
        self.assertEqual(seen, [])
        self.assertEqual(len(json.loads((self.folder / "reviews.json").read_text(encoding="utf-8"))), 2)

    def test_separate_reviewer_verdict(self):
        with mock.patch.object(codex_cli, "run", return_value="It looks good to me"), self.assertRaisesRegex(ValueError, "No clear verdict"):
            make_image.ask(self.folder, "style-reviewer", "A plain pot")
        self.assertFalse((self.folder / "reviews.json").exists())
        with mock.patch.object(codex_cli, "run", return_value="HOLD\nThe pot has two spouts.") as run:
            make_image.ask(self.folder, "style-reviewer", "A plain pot")
        self.assertFalse(run.call_args.kwargs.get("write", False))
        self.assertIn("two spouts", (self.folder / "reviews.json").read_text(encoding="utf-8"))

    def test_files_changed_during_the_review(self):
        def fake(*args, **options):
            (self.folder / "prompt.txt").write_text("Never seen", encoding="utf-8")
            return "PASS\nLooks right"
        with mock.patch.object(codex_cli, "run", side_effect=fake), self.assertRaisesRegex(ValueError, "changed during"):
            make_image.ask(self.folder, "style-reviewer", "A plain pot")
        self.assertFalse((self.folder / "reviews.json").exists())
        with self.assertRaisesRegex(ValueError, "files changed"):
            make_image.review(self.folder, "style-reviewer", "PASS", "agent", "fine", seen="0123456789ab")

    def test_codex_picture_needs_an_outside_reviewer(self):
        take = self.folder / "take-01.png"
        take.write_bytes(b"picture")
        make_image.write(take.with_suffix(".json"), {"backend": "codex"})
        digest = make_image.output_key(take, make_image.package(self.folder)[3])
        for role in make_image.REVIEWERS:
            make_image.review(self.folder, role, "PASS", "separate read-only Codex run", "fine", take.name)
        self.assertEqual(make_image.cleared(self.folder, digest, "output", make_image.maker_of(take)), ["one reviewer outside Codex (without Codex in --by)"])
        make_image.review(self.folder, "style-reviewer", "PASS", "the director", "fine", take.name)
        self.assertEqual(make_image.cleared(self.folder, digest, "output", make_image.maker_of(take)), [])

    def test_bad_settings_leave_the_approval_unused(self):
        settings = self.folder / "settings.json"
        settings.write_text('{"size": "1536x864"}', encoding="utf-8")
        self.clear()
        _, prompt, images, _ = make_image.package(self.folder)
        spend.approve([prompt, settings, *images], "openai", 0.25, "USD", "Yes")
        with mock.patch.dict("os.environ", {"OPENAI_API_KEY": "test"}), self.assertRaisesRegex(ValueError, "Add quality"):
            make_image.make(self.folder, "api", 0.2)
        self.assertIsNone(spend.read([prompt])[0]["used"])

    def test_one_yes_pays_once_when_runs_start_together(self):
        _, prompt, _, _ = make_image.package(self.folder)
        spend.approve([prompt], "openai", 1, "USD", "Yes")
        code = "import sys; sys.path.insert(0, sys.argv[1]); import spend; spend.use([sys.argv[2]], 'openai', 1, 'USD')"
        jobs = [subprocess.Popen([sys.executable, "-c", code, str(studio.ROOT / "tools"), str(prompt)], stderr=subprocess.DEVNULL) for _ in range(6)]
        self.assertEqual(sorted(job.wait() for job in jobs), [0, 1, 1, 1, 1, 1])

    def test_a_hold_is_never_lost(self):
        code = ("import sys; sys.path.insert(0, sys.argv[1]); import make_image; "
                "make_image.review(sys.argv[2], sys.argv[3], sys.argv[4], 'agent', 'x')")
        make_image.package(self.folder)
        jobs = [subprocess.Popen([sys.executable, "-c", code, str(studio.ROOT / "tools"), str(self.folder), role, verdict])
                for role, verdict in [("style-reviewer", "HOLD"), ("production-supervisor", "PASS")] * 3]
        self.assertEqual([job.wait() for job in jobs], [0] * 6)
        self.assertEqual(len(json.loads((self.folder / "reviews.json").read_text(encoding="utf-8"))), 6)

    def test_film_material_stays_out_of_the_toolkit(self):
        with self.assertRaisesRegex(ValueError, "outside this toolkit"):
            make_image.package(studio.ROOT / "pictures/face")

    def test_time_up_stops_everything_it_started(self):
        code = "import subprocess, sys; subprocess.run([sys.executable, '-c', 'import time; time.sleep(20)'])"
        begin = time.monotonic()
        with self.assertRaises(subprocess.TimeoutExpired):
            codex_cli.finish([sys.executable, "-c", code], "", 1)
        self.assertLess(time.monotonic() - begin, 10)

    def test_failure_is_recorded_and_not_retried(self):
        self.clear()
        with mock.patch.object(codex_cli, "run", side_effect=ValueError("limit reached")) as run:
            with self.assertRaises(ValueError):
                make_image.make(self.folder, "codex")
        self.assertEqual(run.call_count, 1)
        self.assertEqual(json.loads((self.folder / "take-01.json").read_text(encoding="utf-8"))["status"], "failed")

    def test_api_needs_approval_and_sends_references_in_order(self):
        self.clear()
        with mock.patch("urllib.request.urlopen") as send, self.assertRaisesRegex(ValueError, "expected-cost"):
            make_image.make(self.folder, "api")
        send.assert_not_called()
        reply = mock.MagicMock()
        reply.__enter__.return_value.read.return_value = json.dumps({"data": [{"b64_json": "cGljdHVyZQ=="}]}).encode()
        parts = [self.folder / name for name in ("prompt.txt", "settings.json", "refs/1.png")]
        with mock.patch.dict("os.environ", {"OPENAI_API_KEY": "test"}), \
                mock.patch("urllib.request.urlopen", return_value=reply) as send:
            with self.assertRaisesRegex(ValueError, "No unused approval"):
                make_image.make(self.folder, "api", 0.2)
            send.assert_not_called()
            spend.approve(parts, "openai", 0.25, "USD", "Yes, make this one")
            with self.assertRaisesRegex(ValueError, "No unused approval"):
                make_image.make(self.folder, "api", 0.3)
            target = make_image.make(self.folder, "api", 0.2)
            with self.assertRaisesRegex(ValueError, "No unused approval"):
                make_image.make(self.folder, "api", 0.2)
        self.assertEqual(send.call_count, 1)
        self.assertEqual(target.read_bytes(), b"picture")
        request = send.call_args.args[0]
        self.assertTrue(request.full_url.endswith("/images/edits"))
        self.assertIn(b'name="image[]"; filename="01.png"', request.data)
        self.assertNotIn("test", target.with_suffix(".json").read_text(encoding="utf-8"))

    def test_chatgpt_hand_off(self):
        self.clear()
        self.assertIn("A clay pot", make_image.make(self.folder, "chatgpt").read_text(encoding="utf-8"))
        made = self.folder / "download.png"
        made.write_bytes(b"picture")
        self.assertEqual(make_image.accept(self.folder, made).name, "take-01.png")


if __name__ == "__main__":
    unittest.main()
