"""The jobs that work without the studio: one page each, copied to both apps, and every command on it runs."""
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest import mock

import studio


class Wiring(unittest.TestCase):
    def test_film_entry_points_route_boards_and_prompts(self):
        for path in ("AGENTS.md", "skills/anime-studio/SKILL.md"):
            page = studio.ROOT / path
            text = page.read_text(encoding="utf-8")
            for skill in ("anime-board", "anime-prompt"):
                with self.subTest(path=path, skill=skill):
                    link = re.search(r"\[`/" + skill + r"`\]\(([^)]+)\)", text)
                    self.assertIsNotNone(link)
                    self.assertEqual((page.parent / link[1]).resolve(),
                                     studio.ROOT / "skills" / skill / "SKILL.md")

    def test_shot_approval_instructions_reach_both_hosts(self):
        guide = studio.ROOT / "skills/anime-studio/references/director-loop.md"
        section = guide.read_text(encoding="utf-8").split("## Shot approval in chat\n", 1)[1].split("\n## ", 1)[0]
        for requirement in ("same chat message", "Embed the actual numbered image",
                            "Timed script", "finished duration", "seconds generated"):
            self.assertIn(requirement, section)

        generated = dict(studio.adapters())
        pages = ["AGENTS.md", "skills/anime-studio/SKILL.md", "docs/kie.md",
                 "skills/anime-studio/references/scene-and-production.md"]
        pages.extend(f"{host}/skills/{skill}/SKILL.md" for host in (".agents", ".claude")
                     for skill in ("anime-board", "anime-prompt"))
        for path in pages:
            with self.subTest(path=path):
                page = studio.ROOT / path
                text = generated[path] if path in generated else page.read_text(encoding="utf-8")
                link = re.search(r"\(([^)]+)#shot-approval-in-chat\)", text)
                self.assertIsNotNone(link)
                self.assertEqual((page.parent / link[1]).resolve(), guide)

    def test_both_apps_get_every_job(self):
        made, jobs = dict(studio.adapters()), studio.workflows()
        self.assertGreaterEqual(len(jobs), 7)
        for name, job in jobs.items():
            claude, codex = (made[f"{host}/skills/{name}/SKILL.md"] for host in (".claude", ".agents"))
            for text in (claude, codex):
                self.assertTrue(text.startswith(f"---\nname: {name}\ndescription: {job['description']}\n"))
                self.assertIn("(../../../skills/anime-studio/references/one-workflow.md)", text)
                self.assertIn(f"skills/{name}/SKILL.md", text)  # Says which page to edit.
            self.assertEqual("disallowed-tools: Edit" in claude, name.endswith("-check"))
            self.assertNotIn("tools:", codex.split("---")[1])
            self.assertIn(f"Use ${name}", made[f".agents/skills/{name}/agents/openai.yaml"])
            self.assertIn(f"`/{name}`", studio.readme())
            self.assertIn(f"skills/{name}/SKILL.md", studio.charts())

    def test_front_door(self):
        for host in (".claude", ".agents"):
            door = dict(studio.adapters())[f"{host}/skills/anime-studio/SKILL.md"]
            self.assertIn("Show this list and wait", door)
            for name in studio.workflows():
                self.assertIn(f"(../{name}/SKILL.md)", door)

    def test_somebody_else_looks_second(self):
        for job in studio.workflows().values():
            if job["first"] != studio.ANY:
                self.assertIn(job["second"], studio.GATES)
                self.assertNotEqual(job["first"], job["second"])

    def test_every_role_can_be_called_alone(self):
        job = studio.workflows()["anime-ask"]
        rows = [row.split("|") for row in job["body"].splitlines() if row.startswith("| ") and "`anime-" in row]
        self.assertGreater(len(rows), 12)
        for row in rows:  # Who answers never checks their own work.
            answers, checks = (set(re.findall(r"`anime-([a-z-]+)`", cell)) for cell in row[2:4])
            self.assertFalse(answers & set(studio.GATES), row[1])
            self.assertLessEqual(checks, set(studio.GATES), row[1])
        with self.assertRaisesRegex(ValueError, "every role.*mix-checker"):
            studio.check_workflow("anime-ask", {**job, "body": job["body"].replace("`anime-mix-checker`", "")})
        with self.assertRaises(ValueError):
            studio.check_workflow("anime-ask", {**job, "second": "mix-checker"})

    def test_silent_mistakes_are_caught(self):
        name, good = next(iter(studio.workflows().items()))
        studio.check_workflow(name, good)
        for change in ({"name": "anime-other"}, {"description": "Check it: now"}, {"description": "x" * 1025}, {"short": "Too short"},
                       {"short": "x" * 65}, {"second": "sound-director"}, {"second": good["first"]}, {"first": "nobody"}, {"order": ""},
                       {"body": good["body"] + "\npython tools/kie.py submit x"}, {"body": good["body"].replace("one-workflow", "other")},
                       {"body": good["body"] + "\n`anime-nobody` looks"}):
            with self.assertRaises(ValueError, msg=str(change)[:60]):
                studio.check_workflow(name, {**good, **change})

    def test_two_pages_never_write_the_same_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            shutil.copytree(studio.ROOT / "skills/anime-pacing-check", root / "skills/anime-pacing-check")
            shutil.copytree(studio.ROOT / "skills/anime-pacing-check", root / "skills/anime-subtitle-check")
            page = root / "skills/anime-subtitle-check/SKILL.md"
            page.write_text(page.read_text(encoding="utf-8").replace("name: anime-pacing-check", "name: anime-subtitle-check"), encoding="utf-8")
            with mock.patch.object(studio, "ROOT", root):
                with self.assertRaisesRegex(ValueError, "both write to Checks/"):
                    studio.workflows()
                page.write_text(page.read_text(encoding="utf-8").replace("Checks/", "Checks/subtitle "), encoding="utf-8")
                self.assertEqual(len(studio.workflows()), 2)

    def test_a_removed_job_leaves_nothing_behind(self):
        jobs = studio.workflows()
        gone = next(iter(jobs))
        with mock.patch.object(studio, "workflows", return_value={name: job for name, job in jobs.items() if name != gone}):
            self.assertTrue(any(gone in str(path) for path in studio.leftovers()))
        still = [(path, body) for path, body in studio.adapters() if "anime-music-director" not in path]
        with mock.patch.object(studio, "adapters", return_value=still):
            self.assertEqual({path.name for path in studio.leftovers()}, {"anime-music-director.md", "anime-music-director.toml"})

    def test_a_skill_or_agent_of_your_own_is_left_alone(self):
        self.assertEqual(studio.leftovers(), [])
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in (".claude", ".agents", ".codex"):
                shutil.copytree(studio.ROOT / name, root / name)
            (root / ".claude/skills/anime-my-lettering").mkdir()
            (root / ".claude/skills/anime-my-lettering/SKILL.md").write_text("---\nname: anime-my-lettering\n---\nMine.\n", encoding="utf-8")
            # A copy of one of ours, made to start something new, is yours too.
            shutil.copytree(root / ".claude/skills/anime-sound-check", root / ".claude/skills/anime-my-sound")
            shutil.copyfile(root / ".claude/agents/anime-music-director.md", root / ".claude/agents/anime-my-music.md")
            found = list(studio.adapters())
            with mock.patch.object(studio, "ROOT", root), mock.patch.object(studio, "adapters", return_value=found):
                self.assertEqual(studio.leftovers(), [])


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
class Commands(unittest.TestCase):
    def test_every_command_on_the_pages_runs(self):
        with tempfile.TemporaryDirectory() as temp:
            film = Path(temp).resolve() / "My film"
            film.mkdir()

            def make(name, *options):
                subprocess.run(["ffmpeg", "-v", "error", *options, "-y", str(film / name)], check=True)
            colours = [part for colour in ("red", "lime", "blue") for part in ("-f", "lavfi", "-i", f"color={colour}:s=320x180:r=24:d=4")]
            for name in ("cut.mp4", "take.mp4"):
                make(name, *colours, "-f", "lavfi", "-i", "anoisesrc=a=0.1:d=12", "-filter_complex", "[0][1][2]concat=n=3[v]", "-map", "[v]", "-map", "3:a", "-pix_fmt", "yuv420p")
            for name in ("voices.wav", "music and effects.wav", "music.wav"):
                make(name, "-f", "lavfi", "-i", "anoisesrc=a=0.1:d=12")
            for name in ("one", "two", "three", "four", "kitchen"):
                make(name + ".png", "-f", "lavfi", "-i", "color=red:s=320x180", "-frames:v", "1")
            (film / "lines.srt").write_text("1\n00:00:01,000 --> 00:00:02,000\nHello.\n", encoding="utf-8")
            shutil.copyfile(studio.ROOT / "templates/beats.csv", film / "beats.csv")
            found = [line for job in studio.workflows().values() for line in re.findall(r"^python (tools/.+)$", job["body"], re.M)]
            self.assertGreater(len(found), 8)

            def run(line):
                words = [word.replace("../My film", str(film)) for word in shlex.split(line)]
                return line, subprocess.run([sys.executable, *words], cwd=studio.ROOT, capture_output=True, text=True, encoding="utf-8", timeout=100)
            with ThreadPoolExecutor(4) as pool:
                for line, done in pool.map(run, found):
                    self.assertEqual(done.returncode, 0, f"{line}\n{done.stderr[-600:]}")


if __name__ == "__main__":
    unittest.main()
