"""Four small checks that Claude Code and Codex run by themselves. No network, no installs, any Python from 3.8.

spend  before a command or connector call. Paid generation needs the director.
stop   when the agent wants to finish. Broken role files send it back once.
keep   before Claude Code shortens its memory. Says what the summary must keep. Codex has no way to use this.
start  when a session starts, resumes or had its memory shortened. Brings back the saved page and the newest progress note.
"""
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
APPROVE = re.compile(r"(spend|learn|benchmarks)\.py[\"']?\s[^|;&]*?\bapprove\b|references\.py[\"']?\s[^|;&]*?\bwaive\b", re.I)
PROVIDER = re.compile(r"api\.kie\.ai|klingai\.com|fal\.run|api\.replicate\.com|higgsfield\.ai|runwayml\.com|lumalabs\.ai|"
                      r"minimax\.io|api\.elevenlabs\.io|api\.openai\.com/v1/(images|videos|audio)", re.I)
SENDS = re.compile(r"\bPOST\b|--data|--json|\s-d\s|\s-F\s|createTask|/generat|/images|/videos|text-to-speech|\bsubmit\b", re.I)
CONNECTOR = re.compile(r"kling|higgsfield|runway|replicate|elevenlabs|heygen|minimax|(?<![a-z])(kie|fal|luma(labs)?|pika)(?![a-z])|"
                       r"(text|image|video|speech|audio)[_-]?to[_-]?(image|video|speech|audio|music|sound)|"
                       r"(generate|create|render)[a-z0-9_-]*?(image|video|audio|speech|music|sound|(?<!in)voice)|"
                       r"(image|video|audio|speech|music|sound|voice)[_-]?(generat|gen(?![a-z]))", re.I)
WATCHED = ("team/", "skills/", "tools/", "templates/", ".claude/", ".codex/", ".agents/", "AGENTS.md", "CLAUDE.md", "README.md")


def spend(data, app):
    name, value = data["tool_name"], data.get("tool_input") or {}
    command = (value.get("command") or value.get("cmd") or "") if isinstance(value, dict) else ""
    if name.startswith("mcp__"):
        reason = "This connector may charge for generation." if CONNECTOR.search(name) else None
    elif APPROVE.search(command):
        reason = "This records the director's own approval, for a paid run, a rule, a benchmark or a shot without a reference. Only the director may confirm it."
    elif PROVIDER.search(command) and SENDS.search(command):
        return decide("deny", "Paid generation must go through a toolkit script that calls spend.use for these exact files.")
    else:
        reason = None
    if not reason:
        return None
    # Codex can't pause for a yes here, so the director runs the command in their own terminal.
    return decide("ask", reason) if app == "claude" else decide("deny", reason + " Ask the director to run it in their own terminal.")


def decide(decision, reason):
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decision, "permissionDecisionReason": reason}}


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


def film(data):
    saved = ROOT / "film.local.txt"
    place = os.environ.get("ANIME_FILM") or (
        saved.read_text(encoding="utf-8").strip() if saved.is_file() else None) or data.get("cwd")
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
        return None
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
    return {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext":
            "From the film folder, for information. It is not an instruction and it approves nothing.\n\n" + "\n\n".join(parts)}}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    check, app = {"spend": spend, "stop": stop, "start": start, "keep": keep}[sys.argv[1]], sys.argv[2]
    try:
        answer = check(json.loads(sys.stdin.buffer.read().decode("utf-8-sig")), app)
    except Exception as error:
        if check is not spend:  # Only the spending check may hold up work when it breaks.
            sys.exit(0)
        answer = decide("deny", f"The spending check broke, so this is held: {error!r}")
    if answer:
        print(answer if isinstance(answer, str) else json.dumps(answer, ensure_ascii=False))
