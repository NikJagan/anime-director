"""Feed the hooks the messages the two apps send. Nothing here can spend."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]


def hook(check, data, app="claude", script=ROOT / "tools/hooks.py", **env):
    raw = data if isinstance(data, bytes) else json.dumps(data).encode()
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
        for command in ('cd tools && python -m spend approve p.txt --words yes', 'python -c "import spend; spend.approve([], 1)"',
                        'python tools/spend.py \\\n  approve "../My film/prompt.txt" --words "yes"', 'python tools/learn.py "../Cats & Dogs" approve L1 --words "yes"'):
            self.assertEqual(self.verdict(shell(command)), "ask", command)
        self.assertEqual(self.verdict(shell("python tools/spend.py approve a.txt", "mcp__terminal__run")), "ask")

    def test_the_word_approve_in_the_directors_words(self):
        for command in ("python tools/references.py check shots.md", 'python tools/learn.py react "../My film" R1 love --words "I approve this one"',
                        'python tools/learn.py note "../My film" "Approve boards before motion"', 'grep -n "spend.py approve" docs/tools.md',
                        'git commit -m "Explain how spend.py approve works"'):
            self.assertIsNone(self.verdict(shell(command)), command)

    def test_paid_call_outside_the_tools(self):
        self.assertEqual(self.verdict(shell("curl -X POST https://api.kie.ai/api/v1/jobs/createTask -d @a.json")), "deny")
        self.assertEqual(self.verdict(shell("Invoke-RestMethod https://api.openai.com/v1/images/edits -Method POST", "PowerShell")), "deny")
        for command in ("curl -sd @job.json https://api.replicate.com/v1/predictions", "cat > job.json <<EOF\n{}\nEOF\ncurl https://api.bfl.ai/v1/flux -d @job.json",
                        "python - <<'PY'\nimport requests\nrequests.post('https://api.stability.ai/v2beta/x', files=f)\nPY",
                        """python -c "import replicate; replicate.run('kling', input={})" """, "npx @higgsfield/cli generate --prompt x",
                        "curl -XPOST https://api.kie.ai/x", "curl -T a.png https://api.kie.ai/x", "curl -sT a.png https://api.kie.ai/x", "curl -F file=@a.png https://api.kie.ai/x", "curl https://api.sunoapi.org/v1/make -d @song.json"):
            self.assertEqual(self.verdict(shell(command)), "deny", command)

    def test_a_key_sent_to_a_service_nobody_listed(self):
        call = 'curl https://api.new-video-service.com/v1/make -H "Authorization: Bearer $KEY" -d @job.json'
        self.assertEqual(self.verdict(shell(call)), "ask")
        self.assertEqual(self.verdict(shell(call), "codex"), "deny")
        self.assertIsNone(self.verdict(shell(call.replace("https://api.new-video-service.com", "http://localhost:3000"))))
        self.assertIsNone(self.verdict(shell(call.replace(" -d @job.json", ""))))  # Only reading.

    def test_paid_connector(self):
        for name in ("studio__generate_video", "1a2b__text_to_video", "1a2b__image-to-video", "x__text_to_speech", "fal__run",
                     "KlingAI__submit", "x__create_new_song_music", "kie__task", "x__generate_veo3_video", "x__create_4k_video", "x__music_generation", "x__video_generate", "x__create_voice", "suno__compose", "veo__predict"):
            self.assertEqual(self.verdict({"tool_name": "mcp__" + name, "tool_input": {}}), "ask", name)
        self.assertEqual(self.verdict({"tool_name": "mcp__studio__generate_video", "tool_input": {}}, "codex"), "deny")

    def test_normal_work_is_left_alone(self):
        for command in ('ffmpeg -i "https://v15-kling.klingai.com/a/take.mp4" -t 5 -f mp4 take.mp4', "curl -f -o take.mp4 https://v15-kling.klingai.com/a/take.mp4",
                        "Invoke-RestMethod -Method Get -Uri https://api.kie.ai/api/v1/jobs/recordInfo", 'cp "Music/suno theme.wav" "Post/theme.wav"', 'python tools/film.py note "Post work" "The Suno song now starts at 0:12"',
                        "git status", "python tools/spend.py show prompt.txt", "python tools/studio.py check",
                        "ffmpeg -i a.mp4 b.mp4", "rg createTask docs", 'grep -rn "api.kie.ai" tools | grep POST',
                        "curl -o clip.mp4 https://v3.fal.run/files/videos/abc.mp4", "curl https://api.kie.ai/api/v1/jobs/recordInfo?taskId=1"):
            self.assertIsNone(self.verdict(shell(command)), command)
        for name in ("calendar__list_events", "x__get_cookies", "x__get_render_status", "x__create_view", "x__create_project", "x__create_invoice",
                     "elevenlabs__list_voices", "kie__get_balance", "higgsfield__balance"):
            self.assertIsNone(self.verdict({"tool_name": "mcp__" + name, "tool_input": {}}), name)

    def test_a_finished_file_stays(self):
        with tempfile.TemporaryDirectory() as temp:
            film = Path(temp) / "My film"
            for name in ("Progress", "Cuts", "Checks", "Scenes/Yard"):
                (film / name).mkdir(parents=True)
            old = time.time() - 7200
            for name in ("Cuts/cut 11.mp4", "Cuts/cut 12.mp4", "Checks/try.mp4", "Scenes/Yard/take [1].mp4", "Scenes/Yard/notes.md"):
                (film / name).write_bytes(b"x")
                os.utime(film / name, (old, old))
            session = "test-" + Path(temp).name

            def verdict(command, app="claude", tool="Bash"):
                code, answer = hook("spend", {**shell(command, tool), "session_id": session, "cwd": str(film)}, app, ANIME_FILM=str(film))
                self.assertEqual(code, 0)
                return answer and answer["hookSpecificOutput"]["permissionDecision"]
            hook("words", {"prompt": "make it slower", "session_id": session, "cwd": str(film)}, ANIME_FILM=str(film))
            self.assertEqual(verdict('ffmpeg -v error -y -i "Checks/try.mp4" -c copy "Cuts/cut 11.mp4"'), "deny")
            self.assertEqual(verdict(f'cd "{temp}" && ffmpeg -i a.mp4 "My film/Cuts/cut 11.mp4" -y'), "deny")
            self.assertEqual(verdict(f"ffmpeg -y -i a.mp4 '{film}{os.sep}Cuts{os.sep}cut 11.mp4'", tool="PowerShell"), "deny")
            self.assertEqual(verdict('cp Checks/try.mp4 "Cuts/cut 12.mp4"'), "deny")
            self.assertEqual(verdict('mv "Checks/try.mp4" Checks/../Cuts'), None)
            for command in ('rm "Cuts/cut 11.mp4"', "rm -f Cuts/*.mp4", "rm -rf Scenes", 'rm "Scenes/Yard/take [1].mp4"', "Remove-Item -Recurse -Force Scenes/Yard"):
                self.assertEqual(verdict(command), "ask", command)
                self.assertEqual(verdict(command, "codex"), "deny", command)
            for command in ('ffmpeg -y -i "Cuts/cut 11.mp4" -c copy "Cuts/cut 13.mp4"', 'ffmpeg -y -i a.mp4 Checks/try.mp4', "rm Checks/try.mp4", "rm -rf Checks", "rm Scenes/Yard/notes.md",
                            'mv "Cuts/cut 11.mp4" "Cuts/Archive 11.mp4"', "rm -rf ../somewhere-else", 'grep -rn "rm Cuts" .', 'ffmpeg -y -i a.mp4 "$OUT"'):
                self.assertIsNone(verdict(command), command)
            time.sleep(.05)
            (film / "Cuts/cut 13.mp4").write_bytes(b"x")  # Made after the director's last message, so it may be made again.
            self.assertIsNone(verdict('ffmpeg -y -i "Cuts/cut 11.mp4" "Cuts/cut 13.mp4"'))
            hook("words", {"prompt": "love it", "session_id": session, "cwd": str(film)}, ANIME_FILM=str(film))
            os.utime(film / "Cuts/cut 13.mp4", (time.time() - 5, time.time() - 5))
            self.assertEqual(verdict('ffmpeg -y -i "Cuts/cut 11.mp4" "Cuts/cut 13.mp4"'), "deny")
            (Path(tempfile.gettempdir()) / ("anime-studio-" + session.replace("-", ""))).unlink()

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


class ReactionTests(unittest.TestCase):
    def test_the_newest_result_asks_for_the_directors_words(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            for name in ("Progress", "Learning/results", "Learning/reactions"):
                (folder / name).mkdir(parents=True)

            def say(text, app="claude"):
                _, answer = hook("words", {"cwd": temp, "prompt": text}, app, ANIME_FILM=temp)
                return answer and answer["hookSpecificOutput"]["additionalContext"]
            self.assertIsNone(say("The turn is too fast"))
            (folder / "Learning/results/R1.json").write_text(json.dumps({"id": "R1", "shot": "Final 12", "stage": "cut"}), encoding="utf-8")
            for app in ("claude", "codex"):
                text = say("The turn is too fast", app)
                self.assertIn("Final 12", text)
                self.assertIn("tools/learn.py react", text)
                self.assertNotIn("too fast", text)  # It points at the command. It never stores or repeats what was said.
            for text in ("/anime-sound-check cut.mp4", "$anime-board", "<task-notification>done</task-notification>", ""):
                self.assertIsNone(say(text), text)
            (folder / "Learning/reactions/D1.json").write_text(json.dumps({"result": "R1"}), encoding="utf-8")
            self.assertIsNone(say("The turn is too fast"))

    def test_a_newer_video_that_nobody_logged_comes_first(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp).resolve()
            for name in ("Progress", "Learning/results", "Cuts", "_old", "Shot references", "Checks"):
                (folder / name).mkdir(parents=True)

            def say():
                _, answer = hook("words", {"cwd": temp, "prompt": "The music starts too late"}, ANIME_FILM=temp)
                return answer and answer["hookSpecificOutput"]["additionalContext"]
            record = folder / "Learning/results/R1.json"
            record.write_text(json.dumps({"id": "R1", "shot": "Shot 4", "stage": "cut", "output": None}), encoding="utf-8")
            os.utime(record, (time.time() - 600, time.time() - 600))
            for name in ("_old/Final 9.mp4", "Shot references/duel.mp4", "Checks/slow.mp4"):
                (folder / name).touch()
            self.assertIn("Shot 4", say())  # What was put aside, an example or a check doesn't count.
            (folder / "Cuts/Final 2.mp4").touch()
            self.assertIn("Cuts/Final 2.mp4", say())
            self.assertIn("tools/learn.py log", say())
            self.assertIn("tools/frames.py joins", say())
            record.write_text(json.dumps({"id": "R1", "shot": "Final 2", "stage": "cut", "output": {"path": "Cuts/Final 2.mp4"}}), encoding="utf-8")
            os.utime(record, (time.time() - 600, time.time() - 600))
            self.assertIn("tools/learn.py react", say())
            # Once a cut is liked, the next one is compared with it. A later "fix" on the same cut ends that.
            (folder / "Learning/reactions").mkdir()
            (folder / "Learning/reactions/D1.json").write_text(json.dumps({"id": "D1", "result": "R1", "reaction": "love"}), encoding="utf-8")
            (folder / "Cuts/Final 3.mp4").touch()
            self.assertRegex(say(), r'tools/compare\.py "[^"]*Final 2\.mp4" "[^"]*Final 3\.mp4"')
            (folder / "Learning/reactions/D2.json").write_text(json.dumps({"id": "D2", "result": "R1", "reaction": "fix"}), encoding="utf-8")
            self.assertNotIn("tools/compare.py", say())
            # Of several liked cuts take the newest one that is still there.
            (folder / "Cuts/Final 1.mp4").touch()
            older = folder / "Learning/results/R0.json"
            older.write_text(json.dumps({"id": "R0", "shot": "Final 1", "stage": "cut", "output": {"path": "Cuts/Final 1.mp4"}}), encoding="utf-8")
            os.utime(older, (time.time() - 900, time.time() - 900))
            for name, result, reaction in (("D3", "R0", "love"), ("D4", "R1", "keep")):
                (folder / f"Learning/reactions/{name}.json").write_text(json.dumps({"id": name, "result": result, "reaction": reaction}), encoding="utf-8")
            os.utime(folder / "Cuts/Final 3.mp4", (time.time() + 5, time.time() + 5))
            self.assertRegex(say(), r'compare\.py "[^"]*Final 2\.mp4" "[^"]*Final 3\.mp4"')
            (folder / "Cuts/Final 2.mp4").unlink()
            self.assertRegex(say(), r'compare\.py "[^"]*Final 1\.mp4" "[^"]*Final 3\.mp4"')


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
            _, answer = hook("start", {"cwd": temp, "source": "startup"}, script=script)
            self.assertIn("short menu", answer["hookSpecificOutput"]["additionalContext"])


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
        self.assertEqual(set(codex), {"PreToolUse", "UserPromptSubmit", "Stop", "SessionStart"})
        self.assertEqual(set(claude) - set(codex), {"PreCompact"})  # Codex ignores what a hook says at that moment.
        for app in (claude, codex):
            self.assertIn("compact", app["SessionStart"][0]["matcher"])
        self.assertEqual(claude["PreToolUse"][0]["hooks"][0]["onFailure"], "block")
        for app in (claude, codex):  # When no Python starts, only the spending check may hold up work.
            for event, items in app.items():
                for line in filter(None, (items[0]["hooks"][0]["command"], items[0]["hooks"][0].get("commandWindows"))):
                    self.assertEqual(line.endswith("exit 2"), event == "PreToolUse", event)

    @unittest.skipUnless(shutil.which("sh"), "needs a plain shell")
    def test_the_real_commands_start(self):
        import os
        claude = json.loads((ROOT / ".claude/settings.json").read_text(encoding="utf-8"))["hooks"]
        codex = json.loads((ROOT / ".codex/hooks.json").read_text(encoding="utf-8"))["hooks"]
        for app in (claude, codex):
            line = app["PreToolUse"][0]["hooks"][0]["command"]

            def run(command, path, line=line):
                return subprocess.run([shutil.which("sh"), "-c", line], input=json.dumps(shell(command)).encode(), capture_output=True, cwd=ROOT, timeout=60,
                                      env={**os.environ, "PATH": path, "CLAUDE_PROJECT_DIR": ROOT.as_posix()})
            here = os.pathsep.join([str(Path(sys.executable).parent), os.environ["PATH"]])
            done = run("python tools/spend.py approve a.txt", here)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("permissionDecision", done.stdout.decode())
            fixed = " /opt/homebrew/bin/python3 /usr/local/bin/python3"  # Where a Mac keeps Python, found even with an empty PATH.
            self.assertIn(fixed, line)
            with tempfile.TemporaryDirectory() as empty:  # No Python and no Git anywhere.
                done = run("ls", empty, line.replace(fixed, ""))
            self.assertEqual(done.returncode, 2)
            self.assertIn("Install 3.11", done.stderr.decode())


if __name__ == "__main__":
    unittest.main()
