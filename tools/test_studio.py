import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import shutil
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
        [message] = [message for _, message in beats.check_holds(rows)]  # The quick cut after "Again?" is fine. That shot lasts almost three seconds.
        self.assertTrue(message.startswith("KEY"))
        # A clean voice track shows that the voice stopped before the caption did. A breath inside the line isn't the end of it.
        self.assertEqual(beats.measure_holds(lines, [2.5], 12, [(0.05, 0.1), (1.2, 3)])[0]["stop"], 1.2)
        self.assertEqual(beats.measure_holds(lines, [2.5], 12, [(1.2, 1.5)])[0]["stop"], 2)
        # A cut on the listener is fine when that shot gets time.
        self.assertEqual(beats.check_holds(beats.measure_holds([[0, 2, "Go home.", True]], [2.0], 6)), [])

    def test_talk_that_races(self):
        lines = [[0, 2, "How many?", False], [2.2, 4, "Did she tell you?", False], [4.7, 6, "Did he?", False], [9, 10, "We'll see.", False]]
        said = [message for _, message in beats.check_holds(beats.measure_holds(lines, [4.4], 10.3))]
        for message, part in zip(said, ("the next line comes 5 frames", "no shot lasts half a second", "the film ends 0.30 s after it"), strict=True):
            self.assertIn(part, message)

    def test_lines_typed_into_the_command(self):
        self.assertEqual(beats.spoken(None, ["0:04-0:05.5 KEY Go home.", "1-2,5 Again?"], 10), [[1, 2.5, "Again?", False], [4, 5.5, "Go home.", True]])
        for typed, says in ((["0:04 Go home."], "Not this: 0:04 Go home."), (["5-4 Go home."], "Not this"), (None, "Which words are said"),
                            (["1-2 Again?", "0:12-0:13 Late."], "1 of 2 lines start after this film ends")):
            with self.assertRaisesRegex(ValueError, says):
                beats.spoken(None, typed, 10)

    def test_a_list_that_cannot_belong_to_the_film(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(beats, "find_cuts", return_value=([9.0], 10.0)):
            file = Path(folder) / "cuts.txt"
            for text, says in (("36\n84\n", "2 of 2 times"), ("00:00:01:12\n", "takes times such as"), ("", "no times in")):
                file.write_text(text, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, says):
                    beats.cuts_of("film.mp4", listed=file)
            (Path(folder) / "empty.srt").write_text("Go home.\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "no spoken line"):
                beats.spoken(Path(folder) / "empty.srt", None, 10)

    def test_more_cuts_than_anybody_makes(self):
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            beats.warn_cuts([1, 2, 3], 4)
            self.assertEqual(said.getvalue(), "")
            beats.warn_cuts([1, 1.2, 2, 3, 3.5], 4)
        self.assertIn("may be new drawings", said.getvalue())

    def test_sheets_as_excel_saves_them(self):
        with tempfile.TemporaryDirectory() as folder:
            file = Path(folder) / "beats.csv"
            file.write_bytes("\ufeffstart;end;shot;kind;key;who;text;note\r\n0;1,5;1;line;y;Mina;Go, now.;\r\n".encode("utf-8"))
            [found] = beats.load(file)
            self.assertEqual((found["end"], found["key"], found["text"]), (1.5, True, "Go, now."))
            file.write_bytes("start,end,shot,kind,key,who,text,note\n0,1,1,line,,Zo\xe9,Go.,\n".encode("latin-1"))
            with self.assertRaisesRegex(ValueError, "CSV UTF-8"):
                beats.load(file)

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

    def test_cut_times_written_in_the_command(self):
        self.assertEqual(beats.checked_times("0:05.4, 0:02.1"), [2.1, 5.4])
        with self.assertRaisesRegex(ValueError, "Not this: soon"):
            beats.checked_times("soon")
        for text in ("0:02.1 0:05.4,", "0:02.1,0:05.4", "0:02.1, 0:05.4", "0:02,1; 0:05,4", "0:02,1 0:05,4", "2.1,5.4", "5.4;2.1"):
            self.assertEqual(beats.checked_times(text), [2.1, 5.4], text)
        self.assertEqual(beats.checked_times("2,5"), [2, 5])
        with self.assertRaises(ValueError):
            beats.checked_times("0:02,1,0:05,4")  # Two times or four? Better to ask.
        self.assertEqual([beats.clock(text) for text in ("12.3", "12,3", "0:12.3", "1:02:03", ".5")], [12.3, 12.3, 12.3, 3723, .5])
        for text in ("abc", "inf", "-3", "1.2.3", "00:00:01:12", ""):
            with self.assertRaisesRegex(ValueError, "as seconds or m:ss", msg=text):
                beats.clock(text)

    def test_three_shots_nobody_can_read(self):
        def flags(*lengths):
            edges = [sum(lengths[:number]) for number in range(len(lengths) + 1)]
            return [text for _, text in beats.packed([[str(number), start, end] for number, (start, end) in enumerate(zip(edges, edges[1:]))])]
        self.assertIn("3 shots in 2.4 s", flags(3, .8, .8, .8, 3)[0])
        self.assertEqual(len(flags(3, .5, .5, .5, .5, .5, 3)), 1)  # One burst is one place to look at.
        self.assertEqual(flags(3, 1, 1, 1, 3), [])

    def test_black_and_frozen_pictures(self):
        seen = beats.Film([], [], 9.0, [(2.0, 3.0), (8.5, 9.0)], [(5.0, 5.25), (8.5, 9.0)])
        flags = beats.check_stills(seen)
        self.assertEqual([when for when, _ in flags], [2.0, 5.0, 8.5])  # Black at the end isn't also called frozen.
        for (_, text), part in zip(flags, ("Nothing at all moves for 1.0 s", "Black for 0.25 s", "Is that the ending you chose?")):
            self.assertIn(part, text)

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs FFmpeg")
    def test_a_film_that_ends_on_black(self):
        with tempfile.TemporaryDirectory() as folder:
            film = Path(folder) / "film.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=24:d=2", "-f", "lavfi", "-i", "color=white:s=320x180:r=24:d=1",
                            "-f", "lavfi", "-i", "color=black:s=320x180:r=24:d=0.5", "-f", "lavfi", "-i", "sine=d=6",
                            "-filter_complex", "[0][1][2]concat=n=3[v]", "-map", "[v]", "-map", "3:a", str(film)], check=True)
            seen = beats.scan(film)
        self.assertAlmostEqual(seen.end, 3.5, delta=.05)  # The picture, although the sound lasts longer.
        (_, still), (when, black) = beats.check_stills(seen)
        self.assertIn("Nothing at all moves for 1.0 s", still)
        self.assertIn("Black for the last 0.50 s", black)
        self.assertAlmostEqual(when, 3, delta=.05)

    def test_cuts_between_dark_pictures(self):
        still = [(number / 24, .01) for number in range(48)]
        dark = [(when, .12 if number in (12, 16, 30) else size) for number, (when, size) in enumerate(still)]
        self.assertEqual(beats.pick_cuts(dark), [12 / 24, 16 / 24, 30 / 24])
        busy = [(when, .15 if number == 12 else .1) for number, (when, _) in enumerate(still)]
        self.assertEqual(beats.pick_cuts(busy), [])  # Everything moves, so a little more isn't a cut.
        odd = [(when, {20: .5, 21: .45}.get(number, size)) for number, (when, size) in enumerate(still)]
        self.assertEqual(beats.pick_cuts(odd), [20 / 24])  # One strange frame, not two cuts.
        self.assertEqual(beats.pick_cuts(still), [])

    def test_answer_that_comes_too_soon(self):
        rows = beats.measure_holds([[0, 2, "Who are you?", False], [2.2, 4, "Nobody.", False], [5, 6, "Then leave.", False]], [], 9)
        self.assertEqual(["5 frames" in message for _, message in beats.check_holds(rows)], [True])
        rows = beats.measure_holds([[0, 2, "Who are you?", True], [2.2, 4, "Nobody.", False]], [2.1], 9)
        self.assertTrue(any("the next line comes 5 frames after it" in message for _, message in beats.check_holds(rows)))  # Another warning never hides it.

    def test_line_straight_after_a_burst_of_cuts(self):
        lines = [[0, 1, "Run!", False], [4, 5, "I saw them burn.", False]]
        self.assertEqual(len(beats.check_starts(lines, [3.0, 3.3, 3.6])), 1)
        self.assertEqual(beats.check_starts(lines, [1.5, 1.8, 2.1]), [])
        self.assertEqual(beats.check_starts(lines, [3.0, 3.6]), [])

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
