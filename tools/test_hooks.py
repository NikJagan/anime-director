"""Feed the hooks the messages the two apps send. Nothing here can spend."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def hook(check, data, app="claude", script=ROOT / "tools/hooks.py", **env):
    raw = data if isinstance(data, bytes) else json.dumps(data).encode()
    import os
    done = subprocess.run([sys.executable, str(script), check, app], input=raw, capture_output=True, timeout=60,
                          env={**os.environ, "ANIME_FILM": "", **env})
    return done.returncode, json.loads(done.stdout) if done.stdout.strip() else None


def shell(command, tool="Bash"):
    return {"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": {"command": command}}


class SpendTests(unittest.TestCase):
    def verdict(self, data, app="claude"):
        code, answer = hook("spend", data, app)
        self.assertEqual(code, 0)
        return answer and answer["hookSpecificOutput"]["permissionDecision"]

    def test_only_the_director_approves(self):
        for command in ('python tools/spend.py approve a.txt --service x', 'python "D:/my tools/spend.py" approve a.txt'):
            self.assertEqual(self.verdict(shell(command)), "ask")
            self.assertEqual(self.verdict(shell(command), "codex"), "deny")
        self.assertEqual(self.verdict(shell("python tools/spend.py approve a.txt", "PowerShell")), "ask")
        for command in ("python tools/benchmarks.py --film x approve B1 --words y", "python tools/references.py waive shot --words y"):
            self.assertEqual(self.verdict(shell(command)), "ask", command)
        self.assertIsNone(self.verdict(shell("python tools/references.py check shots.md")))

    def test_paid_call_outside_the_tools(self):
        self.assertEqual(self.verdict(shell("curl -X POST https://api.kie.ai/api/v1/jobs/createTask -d @a.json")), "deny")
        self.assertEqual(self.verdict(shell("Invoke-RestMethod https://api.openai.com/v1/images/edits -Method POST", "PowerShell")), "deny")

    def test_paid_connector(self):
        for name in ("studio__generate_video", "1a2b__text_to_video", "1a2b__image-to-video", "x__text_to_speech", "fal__run",
                     "KlingAI__submit", "x__create_new_song_music", "kie__task", "x__generate_veo3_video", "x__create_4k_video", "x__music_generation", "x__video_generate", "x__create_voice"):
            self.assertEqual(self.verdict({"tool_name": "mcp__" + name, "tool_input": {}}), "ask", name)
        self.assertEqual(self.verdict({"tool_name": "mcp__studio__generate_video", "tool_input": {}}, "codex"), "deny")

    def test_normal_work_is_left_alone(self):
        for command in ("git status", "python tools/spend.py show prompt.txt", "python tools/studio.py check",
                        "ffmpeg -i a.mp4 b.mp4", "rg createTask docs"):
            self.assertIsNone(self.verdict(shell(command)), command)
        for name in ("calendar__list_events", "x__get_cookies", "x__get_render_status", "x__create_view", "x__create_project", "x__create_invoice"):
            self.assertIsNone(self.verdict({"tool_name": "mcp__" + name, "tool_input": {}}), name)

    def test_broken_message_is_held(self):
        self.assertEqual(self.verdict(b"not json"), "deny")


class StopTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name in ("tools", "team", "skills", "docs", ".claude", ".codex", ".agents"):
            shutil.copytree(ROOT / name, self.root / name, ignore=shutil.ignore_patterns("__pycache__", "vendor"))
        for name in ("AGENTS.md", "CLAUDE.md", "README.md"):
            shutil.copyfile(ROOT / name, self.root / name)
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)

    def stop(self, active=False):
        return hook("stop", {"stop_hook_active": active}, script=self.root / "tools/hooks.py")

    def test_sends_back_once(self):
        self.assertEqual(self.stop(), (0, None))
        role = next((self.root / ".claude/agents").glob("*.md"))
        role.write_text("changed by hand", encoding="utf-8")
        code, answer = self.stop()
        self.assertEqual((code, answer["decision"]), (0, "block"))
        self.assertIn("drift", answer["reason"])
        self.assertEqual(self.stop(active=True), (0, None))


class StartTests(unittest.TestCase):
    def test_newest_note(self):
        with tempfile.TemporaryDirectory() as temp:
            notes = Path(temp) / "Progress"
            notes.mkdir()
            (notes / "20260101-090000 - A.md").write_text("old", encoding="utf-8")
            (notes / "20260102-090000 - B.md").write_text("newest పని", encoding="utf-8")
            script = Path(temp) / "toolkit/tools/hooks.py"  # A copy, so the film chosen on this computer doesn't count
            script.parent.mkdir(parents=True)
            shutil.copyfile(ROOT / "tools/hooks.py", script)
            code, answer = hook("start", {"cwd": temp}, script=script)
            text = answer["hookSpecificOutput"]["additionalContext"]
            self.assertIn("newest పని", text)
            self.assertIn("approves nothing", text)

    def test_quiet_without_a_film_or_when_broken(self):
        with tempfile.TemporaryDirectory() as temp:
            self.assertEqual(hook("start", b"not json"), (0, None))
            script = Path(temp) / "tools/hooks.py"
            script.parent.mkdir()
            shutil.copyfile(ROOT / "tools/hooks.py", script)
            self.assertEqual(hook("start", {"cwd": temp}, script=script), (0, None))


class MemoryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.film = Path(temp.name)
        (self.film / "State").mkdir()
        (self.film / "Progress").mkdir()

    def page(self, name, text, session):
        (self.film / "State" / name).write_text(f"<!-- session: {session} -->\n\n{text}", encoding="utf-8")

    def start(self, source, session="one", app="claude"):
        _, answer = hook("start", {"cwd": str(self.film), "source": source, "session_id": session, "transcript_path": "talk.jsonl"}, app,
                         ANIME_FILM=str(self.film))
        return answer and answer["hookSpecificOutput"]["additionalContext"]

    def test_the_summary_is_told_what_to_keep(self):
        done = subprocess.run([sys.executable, str(ROOT / "tools/hooks.py"), "keep", "claude"], input=b'{"trigger": "auto"}', capture_output=True)
        text = done.stdout.decode()
        self.assertEqual(done.returncode, 0)  # Anything else could stop the app from making room.
        for word in ("rejected", "spending approval", "torn", "Exact paths", "never checked"[6:]):
            self.assertIn(word, text)
        self.assertLess(len(text), 10000)

    def test_own_page_comes_back_even_when_another_is_newer(self):
        self.page("Claude - fight.md", "MY FIGHT", "one")
        self.page("Claude - research.md", "THEIR RESEARCH", "two")
        self.page("Codex.md", "CODEX WORK", "three")
        text = self.start("compact")
        self.assertIn("MY FIGHT", text)
        self.assertNotIn("THEIR RESEARCH", text)
        self.assertIn("talk.jsonl", text)
        self.assertIn("CODEX WORK", self.start("compact", "three", "codex"))

    def test_a_page_that_may_be_someone_elses_says_so(self):
        self.page("Claude - research.md", "THEIR RESEARCH", "two")
        self.assertIn("may belong to another session", self.start("compact"))

    def test_without_a_page_it_asks_for_one(self):
        self.assertIn("no saved page", self.start("compact"))
        self.assertIsNone(self.start("startup"))

    def test_never_longer_than_the_apps_allow(self):
        self.page("Claude.md", "x" * 7000, "one")
        (self.film / "Progress/20260101-090000 - A.md").write_text("y" * 5000, encoding="utf-8")
        self.assertLess(len(self.start("compact")), 10000)


class SettingsTests(unittest.TestCase):
    def test_both_apps_use_the_same_checks(self):
        claude = json.loads((ROOT / ".claude/settings.json").read_text(encoding="utf-8"))["hooks"]
        codex = json.loads((ROOT / ".codex/hooks.json").read_text(encoding="utf-8"))["hooks"]
        self.assertEqual(set(codex), {"PreToolUse", "Stop", "SessionStart"})
        self.assertEqual(set(claude) - set(codex), {"PreCompact"})  # Codex ignores what a hook says at that moment.
        for app in (claude, codex):
            self.assertIn("compact", app["SessionStart"][0]["matcher"])
        self.assertEqual(claude["PreToolUse"][0]["hooks"][0]["onFailure"], "block")


if __name__ == "__main__":
    unittest.main()
