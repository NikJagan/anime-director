"""First-session and local handoff checks. No network, provider or real director data."""
import contextlib
import io
import json
import os
from pathlib import Path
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
        self.assertEqual(motion.missing(self.take, output), list(motion.ROLES))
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
        (self.take / "ref.png").write_bytes(b"\x89PNG\r\n\x1a\nfixture")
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
