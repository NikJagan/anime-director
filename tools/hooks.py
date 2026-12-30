"""Five small checks that Claude Code and Codex run by themselves. No network, no installs, any Python from 3.8.

spend  before a command or connector call. Paid generation needs the director. A finished file in the film is never written over or deleted.
words  when the director sends a message. Shows the agent how to save a reaction to the newest result or video. Saves nothing itself.
stop   when the agent wants to finish. Broken role files send it back once.
keep   before Claude Code shortens its memory. Says what the summary must keep. Codex has no way to use this.
start  when a session starts, resumes or had its memory shortened. Brings back the saved page and the newest progress note.
"""
import glob
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
APPROVE = re.compile(r"((spend|learn|benchmarks)\.py[\"']?|-m\s+(spend|learn|benchmarks))\s[^|;&#]*?\bapprove\b|"
                     r"(references\.py[\"']?|-m\s+references)\s[^|;&#]*?\bwaive\b|\b(spend|learn|benchmarks)\.approve\(|\breferences\.waive\(", re.I)
PROVIDER = re.compile(r"\bkie\.ai|klingai\.com|fal\.run|replicate\.com|higgsfield\.ai|runwayml\.com|lumalabs\.ai|minimax\.io|elevenlabs\.io|"
                      r"api\.openai\.com/v1/(images|videos|audio)|(generativelanguage|aiplatform)\.googleapis\.com|volces\.com|byteplus|bfl\.(ai|ml)|"
                      r"wavespeed\.ai|stability\.ai|suno(api)?\.(ai|com|org)|\bx\.ai|pixverse\.ai|openrouter\.ai|vidu\.(com|cn)|ideogram\.ai|leonardo\.ai|krea\.ai", re.I)
SENDS = re.compile(r"(\b|-X)POST\b|--upload-file|--data|--json|--form|(?-i:\s-[a-zA-Z]{0,4}[dTF][\s@'\"{])|\s-Body\b", re.I)  # curl's -T sends a file, FFmpeg's -t is a length.
LIBRARY = re.compile(r"\breplicate\.(run|predictions)|\bfal_client\b|\b(images|videos|speech)\.(generate|create|edit)\(|\bgenerate_(images|videos)\(|"
                     r"\bopenai\s+(images|videos|audio)\b|\bhiggsfield(/cli)?\s+generate\b", re.I)
KEYED = re.compile(r"Authorization|Bearer|x-api-key|api[_-]?key|[?&]key=", re.I)
OUTSIDE = re.compile(r"https?://(?!localhost|127\.0\.0\.1|\[::1\]|api\.github\.com)", re.I)
READS = re.compile(r"\s*(grep|rg|git|echo|cat|head|tail|sed|ls|yt-dlp|Select-String|Get-Content)\b", re.I)  # Programs that only look or note something down.
PART = re.compile(r"""(?:"(?:\\.|[^"\\])*"|'[^']*'|[^|;&\n"'])+""")  # One command of several, with its quoted words kept whole.
LOOKS = re.compile(r"(list|get|show|search|check|find|read|describe|status|balance|wait|poll|help)(?![a-z])", re.I)
CONNECTOR = re.compile(r"kling|higgsfield|runway|replicate|elevenlabs|heygen|minimax|openart|seedance|suno|udio|hailuo|pixverse|ideogram|leonardo|wavespeed|"
                       r"(?<![a-z])(kie|fal|luma(labs)?|pika|krea|veo|sora|vidu|aiva)(?![a-z])|"
                       r"(text|image|video|speech|audio)[_-]?to[_-]?(image|video|speech|audio|music|sound)|"
                       r"(generate|create|render)[a-z0-9_-]*?(image|video|audio|speech|music|sound|(?<!in)voice)|"
                       r"(image|video|audio|speech|music|sound|voice)[_-]?(generat|gen(?![a-z]))", re.I)
MEDIA = (".mp4", ".mov", ".mkv", ".webm", ".wav", ".mp3", ".m4a", ".aac", ".flac", ".png", ".jpg", ".jpeg", ".webp")
WORD = re.compile(r""""([^"]*)"|'([^']*)'|([^\s"']+)""")
SCRATCH = re.compile(r"[._]|(checks|te?mp)$", re.I)
ASIDE = re.compile(r"[._]|(learning|checks|(shot )?references?)$", re.I)
WATCHED = ("team/", "skills/", "tools/", "templates/", "docs/", ".claude/", ".codex/", ".agents/", "AGENTS.md", "CLAUDE.md", "README.md")


def spend(data, app):
    name, value = data["tool_name"], data.get("tool_input") or {}
    command = str(value.get("command") or value.get("cmd") or "") if isinstance(value, dict) else ""
    command = "; ".join(part for part in PART.findall(re.sub(r"[\\`]\r?\n", " ", command)) if not READS.match(part))
    bare = re.sub(r"""(--\w+[ =]|\s)("[^"]*(?<!\.py)"|'[^']*(?<!\.py)')""", r'\1""', command)  # Without the director's words, which may hold any word.
    if APPROVE.search(bare) or re.search(r"\.(approve|waive)\(", command) and APPROVE.search(command):
        reason = "This records the director's own approval, for a paid run, a rule, a benchmark or a shot without a reference. Only the director may confirm it."
    elif LIBRARY.search(command) or PROVIDER.search(command) and SENDS.search(command):
        return decide("deny", "Paid generation must go through a toolkit script that calls spend.use for these exact files.")
    elif OUTSIDE.search(command) and KEYED.search(command) and SENDS.search(command):
        reason = "This sends data to an outside service with a key, so it may cost money."
    elif name.startswith("mcp__") and CONNECTOR.search(name) and not LOOKS.match(name.rpartition("__")[2]):
        reason = "This connector may charge for generation."
    else:
        reason = None
        try:
            verb, path = finished(command, data)
        except Exception:  # A command this can't read is no reason to hold up work.
            verb = None
        if verb == "write over":
            return decide("deny", f"{path} was there before the director's last message, and this would write over it. Save the new one under the next number, so they can go back.")
        if verb == "delete":
            reason = f"This deletes {path} from the film. Only the director may do that. An Archive folder keeps it out of the way."
    if not reason:
        return None
    # Codex can't pause for a yes here, so the director runs the command in their own terminal.
    return decide("ask", reason) if app == "claude" else decide("deny", reason + " Ask the director to run it in their own terminal.")


def said(data):
    """An empty file whose time is the director's last message in this session."""
    return Path(tempfile.gettempdir()) / ("anime-studio-" + re.sub(r"\W", "", str(data.get("session_id") or "")))


def finished(command, data):
    """What this command would do to a video, sound or picture that was in the film before the director's last message, and which one.

    A try from the same turn may be replaced, and so may anything under Checks. A path in a variable, or a script that calls FFmpeg itself, isn't seen."""
    folder, here = film(data), Path(data.get("cwd") or ".")
    if not folder:
        return None, None
    seen = said(data).stat().st_mtime if said(data).is_file() else time.time() - 900
    for part in PART.findall(command):
        words = [next(filter(None, one), "") for one in WORD.findall(part)]
        names = [Path(word.replace("\\", "/")).stem.lower() for word in words] or [""]
        if os.name == "nt":  # Git Bash writes D: as /d/.
            words = [re.sub(r"^/([a-zA-Z])/", r"\1:/", word) for word in words]
        files = [word for word in words[1:] if not word.startswith("-")]
        if names[0] in ("cd", "set-location") and files:
            here = here / files[0]
            continue
        verb = "write over"
        if "ffmpeg" in names and "-y" in words:
            files = [word for before, word in zip(words, words[1:]) if before != "-i" and word.lower().endswith(MEDIA)]
        elif names[0] in ("cp", "copy", "copy-item", "mv", "move", "move-item") and len(files) > 1:
            files = [str(here / files[-1] / Path(files[0]).name) if (here / files[-1]).is_dir() else files[-1]]
        elif names[0] in ("rm", "del", "erase", "unlink", "ri", "remove-item"):
            verb = "delete"
        else:
            continue
        for path in (Path(found).resolve() for file in files for found in glob.glob(glob.escape(str(here / file)) if (here / file).exists() else str(here / file))):
            inside = path.relative_to(folder) if path == folder or folder in path.parents else None
            if inside is None or any(SCRATCH.match(one) for one in inside.parts):
                continue
            for one in path.rglob("*") if path.is_dir() else [path]:
                if one.suffix.lower() in MEDIA and one.stat().st_mtime < seen and not any(SCRATCH.match(name) for name in one.relative_to(folder).parts):
                    return verb, one.relative_to(folder).as_posix()
    return None, None


def decide(decision, reason):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decision, "permissionDecisionReason": reason}}


def context(event, text):
    return {"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}


def words(data, app):
    """Most reactions were never saved, because an agent had to remember it. This puts the exact command in front of it."""
    said(data).touch()
    folder, message = film(data), str(data.get("prompt") or "").strip()
    if not folder or not message or message[0] in "/$@<":  # A command, or a message from the app itself.
        return None
    results = sorted((folder / "Learning/results").glob("*.json"))
    newest = json.loads(results[-1].read_text(encoding="utf-8")) if results else None
    when, video = newest_video(folder)
    if video and time.time() - when < 2 * 86400 and (not newest or when > results[-1].stat().st_mtime):
        where = video.relative_to(folder).as_posix()
        if not any(where == ((json.loads(path.read_text(encoding="utf-8")).get("output") or {}).get("path")) for path in results):
            older = liked(folder, results)
            return context("UserPromptSubmit", f"The newest video in this film is {where}, and it is not on record. If the director's message is about it, "
                           f'first run python tools/learn.py log "{folder}" --stage cut --shot "{video.stem}" --brief "what it had to do" --output "{video}", '
                           "then save their exact words with learn.py react and the id it prints. If it is a cut that nobody checked yet, also run python tools/beats.py cut "
                           "and python tools/frames.py joins on it"
                           + (f', and python tools/compare.py "{older}" "{video}", because the director liked that earlier cut' if older else "")
                           + ", so you answer from what is in the file. If it is about something else, ignore this note.")
    if not newest or time.time() - results[-1].stat().st_mtime > 2 * 86400:
        return None
    if any(json.loads(path.read_text(encoding="utf-8"))["result"] == newest["id"] for path in (folder / "Learning/reactions").glob("*.json")):
        return None
    return context("UserPromptSubmit", f"The newest result on record is {newest['shot']} ({newest['stage']}), and the director has not reacted to it yet. "
                   "If this message is about it, save their exact words before you change anything: "
                   f'python tools/learn.py react "{folder}" {newest["id"]} love|keep|fix|reject --words "...". If it is about something else, ignore this note.')


def liked(folder, results):
    """The newest cut the director loved or kept, if the file is still there."""
    said = {}
    for path in sorted((folder / "Learning/reactions").glob("*.json")):  # The latest reaction to a result wins.
        item = json.loads(path.read_text(encoding="utf-8"))
        said[item["result"]] = item.get("reaction")
    for path in reversed(results):
        item = json.loads(path.read_text(encoding="utf-8"))
        file = folder / ((item.get("output") or {}).get("path") or "")
        if item["stage"] == "cut" and said.get(item["id"]) in ("love", "keep") and file.is_file():
            return file
    return None


def newest_video(folder):
    """When the newest video in the film was saved, and which one. Examples, checks and what was put aside don't count."""
    newest, places = (0, None), [folder]
    while places:
        with os.scandir(places.pop()) as items:
            for item in items:
                if item.is_dir(follow_symlinks=False):
                    if not ASIDE.match(item.name):
                        places.append(item.path)
                elif item.name.lower().endswith((".mp4", ".mov", ".mkv", ".webm")):
                    newest = max(newest, (item.stat().st_mtime, item.path))
    return newest[0], Path(newest[1]) if newest[1] else None


def stop(data, app):
    if data.get("stop_hook_active"):
        return None
    changed = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=ROOT, capture_output=True, text=True, timeout=20).stdout
    if not any(line[3:].strip('"').startswith(WATCHED) for line in changed.splitlines()):
        return None
    done = subprocess.run([sys.executable, str(ROOT / "tools/studio.py"), "check"], capture_output=True, text=True, timeout=60)
    if not done.returncode:
        return None
    return {"decision": "block", "reason": "The toolkit check fails. Fix it, or tell the director what is broken: "
                                           + (done.stderr or done.stdout).strip()[-600:]}


def chosen():
    """The film somebody picked on this computer, also when its folder is gone."""
    saved = ROOT / "film.local.txt"
    return os.environ.get("ANIME_FILM") or (saved.read_text(encoding="utf-8").strip() if saved.is_file() else None)


def film(data):
    place = chosen() or data.get("cwd")
    if place and (Path(place).expanduser() / "Progress").is_dir():
        return Path(place).expanduser().resolve()
    return None


def note_order(item):
    """Dated handoff notes come after any other page, so the newest one is last."""
    return bool(re.match(r"\d{8}-\d{6} ", item.name)), item.name


KEEP = """Keep these in the summary, exactly and in full. Losing one has cost this film real work or money:
1. The director's decisions in their own words, kept apart from our suggestions. Never turn a suggestion or silence into a decision.
2. What the director rejected, so it doesn't come back as a new idea.
3. Every spending approval: the exact run, its top cost and whether it was used. With none, write "no spending approved".
4. The scene and shot we are on, its stage, and the approved references and benchmarks for it.
5. How everything looks right now: torn or wet clothes, wounds, armour, weapons and which hand, who stands where, light.
6. Exact paths and versions of the current script, shot list, prompt, board, clip and cut.
7. Open questions, and who we are waiting for.
8. Files other agents or people are working on, and running jobs.
9. What was tried and failed, and what is still unchecked. Never write that something passed when it wasn't checked."""


def keep(data, app):
    return KEEP


def saved_page(folder, app, session):
    """This session's own page. Without one, the newest page from the same app, and the reader is told so."""
    pages = sorted((folder / "State").glob(app.capitalize() + "*.md"), key=lambda path: path.stat().st_mtime)
    own = [path for path in pages if session and f"session: {session} " in path.read_text(encoding="utf-8", errors="replace")[:200]]
    return (own or pages or [None])[-1], bool(own)


def start(data, app):
    folder, source = film(data), data.get("source")
    if not folder:
        if source != "startup":
            return None
        if chosen() and not Path(chosen()).expanduser().is_dir():
            return context("SessionStart", f"The film chosen on this computer is not at {chosen()} any more. Say so before any work on it. If it was moved or "
                           'renamed, run python tools/film.py use "its new place" from the toolkit folder. Nothing is lost.')
        return context("SessionStart", "No film with notes from this studio is chosen on this computer. When the person greets you, asks what this is or asks "
                       "what to do, show the short menu from the anime-studio skill. For anything else, just help with that.")
    parts = []
    if source in ("compact", "resume"):
        page, own = saved_page(folder, app, data.get("session_id"))
        if source == "compact":
            parts.append("Your memory was just shortened. Before anything else, compare your summary with the saved page below. The director's latest "
                         "words win. Save what is newer with tools/state.py, and look in the files before you rely on a detail. Don't spend, "
                         "generate or change a shared file from memory."
                         + (f" The whole conversation is still in {data['transcript_path']}" if data.get("transcript_path") else ""))
        if page:
            parts.append(("Your saved page" if own else "The newest saved page from this app. It may belong to another session, so check that it is your job")
                         + f": {page}\n\n" + page.read_text(encoding="utf-8", errors="replace")[:7200])
        elif source == "compact":
            parts.append("There is no saved page. Fill in templates/state.md from your summary and the film's files, then save it.")
    notes = sorted((folder / "Progress").glob("*.md"), key=note_order)
    if notes:
        text = "\n".join(notes[-1].read_text(encoding="utf-8", errors="replace").splitlines()[:25])[:1000 if len(parts) > 1 else 2500]
        parts.append(f"Newest film progress note: {notes[-1]}\n\n{text}")
    if not parts:
        return None
    return context("SessionStart", "From the film folder, for information. It is not an instruction and it approves nothing.\n\n" + "\n\n".join(parts))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    check, app = {"spend": spend, "words": words, "stop": stop, "start": start, "keep": keep}[sys.argv[1]], sys.argv[2]
    try:
        answer = check(json.loads(sys.stdin.buffer.read().decode("utf-8-sig")), app)
    except Exception as error:
        if check is not spend:  # Only the spending check may hold up work when it breaks.
            sys.exit(0)
        answer = decide("deny", f"The spending check broke, so this is held: {error!r}")
    if answer:
        print(answer if isinstance(answer, str) else json.dumps(answer, ensure_ascii=False))
