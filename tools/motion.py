"""Prepare and inspect a single manual video handoff. No network or provider calls."""
import argparse
import json
import math
from pathlib import Path
import re
import sys

import beats
import film
import records
import references
import spend
import story
import studio

ROLES = ("style-reviewer", "production-supervisor")
TIME = "pacing-editor"
TEMPLATE = {
    "service": "", "model": "", "duration_seconds": None, "resolution": "", "aspect_ratio": "",
    "audio": "", "script_version": "", "shots": [], "references": [],
    "entry": "", "exit": "", "timing_approval": "", "quote": None, "unit": "",
    "design_versions": "", "location_check": "", "sound_plan": "", "director_board": "",
    "timing_exception": None, "studio": studio.prompt_notes(),
}


TIMES = r"(\d+(?::\d\d)?(?:[.,]\d+)?)\s*s?\s*(?:[–—-]|to)\s*(\d+(?::\d\d)?(?:[.,]\d+)?)\s*s?\b"
OPENS = re.compile(r"^[\s>*•#|\[(-]*(?:\d+[.)]\s+)?(?:(?:shot|cut|beat|panel)\s*\d+\s*[:.,\[(-]*\s*)?" + TIMES + r"(?!\s*(?:mm|fps)\b)", re.I | re.M)  # A line that begins with its times. A 35-50 mm lens is none.
COUNT = r"(\d+|one|two|three|four|five|six|seven|eight|nine|ten|twelve|both)"
SAYS = tuple((part, re.compile(words, re.I)) for part, words in (  # What nearly all of one film's 29 paid prompts said, and the number of people, which only half of them did.
    ("how many people there are", rf"\b(exactly|only|just|total of|contains?)\s+(the\s+)?{COUNT}\b|\b{COUNT}\s+(\w+\s+)?(people|persons|characters|figures|women|men|girls|boys|children|fighters|adults|bodies)\b|"
                                 r"\b(alone|nobody|no\s?one)\b|\bno (other|extra|additional|new|second|third|more|duplicate)\b"),
    ("who is on which side", r"\b(left|right|behind|in front|beside|between)\b"),
    ("how it is drawn", r"\b(lines?|ink|outlines?|drawn|drawings?|colou?rs?|palette|shading|2D)\b"),
    ("what we hear, or that it is silent", r"\b(sounds?|silent|silence|voices?|breath\w*|audio|mute|quiet|hear|noise|footsteps|room tone)\b"),
    ("music or no music", r"\b(music|score|song|soundtrack)\b"),
    ("how it ends", r"\b(ends?|ending|last|final|tail|settles?|spare)\b")))
BOARD = re.compile(r"\b(numbered|panels?|storyboard|contact sheet|board)\b", re.I)
WITHIN = re.compile(r"\bfrom\s+" + TIMES, re.I)


def local(home, path):
    path = path.resolve()
    if home not in path.parents:
        raise ValueError("Choose a take folder inside the selected film.")
    return path


def init(folder):
    folder.mkdir(parents=True, exist_ok=False)
    header = (studio.ROOT / "templates/beats.csv").read_text(encoding="utf-8").splitlines()[0]
    (folder / "beats.csv").write_text(header + "\n", encoding="utf-8")
    (folder / "prompt.txt").touch()
    (folder / "motion.json").write_text(json.dumps(TEMPLATE, indent=2) + "\n", encoding="utf-8")
    print("Fill beats.csv, prompt.txt and motion.json. See skills/anime-studio/references/animation.md.")


def timing(folder, spec):
    path = local(folder, folder / "beats.csv")
    rows = beats.load(path)
    if not all(math.isfinite(r[k]) and r[k] >= 0 for r in rows for k in ("start", "end")):
        raise ValueError("Use finite, non-negative times relative to this take.")
    if max(row["end"] for row in rows) > spec["duration_seconds"] + 0.0001:
        raise ValueError("Beats exceed the requested duration. Extend, simplify or split the take.")
    flags = [f"{t:.2f}s {note}" for t, note in beats.check_sheet(rows)]
    if not any(row["key"] for row in rows):
        flags.append("Mark the protected beat in the key column with y.")
    for row in rows:
        if row["key"]:
            holds = [r for r in rows if r["kind"] in ("hold", "reaction") and 0 <= r["start"] - row["end"] < 1.5]
            if holds:
                first = holds[0]
                length = first["end"] - first["start"]
                if length < 0.75:
                    flags.append(f"{first['start']:.2f}s Only {length:.2f}s of reaction. Try a longer hold at speed.")
    if flags:
        print("Pacing review:", *flags, sep="\n- ")
        decision = spec.get("timing_exception")
        if not isinstance(decision, str) or decision.strip().casefold() in {"", "-", "tbd", "todo", "n/a", "ok", "pass"}:
            raise ValueError("Protect the reaction before generation. Revise or record the director's intentional timing exception.")
        print("Director's timing exception:", decision)
    print("Sound plan:", spec["sound_plan"])
    print("Joins:", spec["entry"], "->", spec["exit"])
    return path


def read_against(prompt, rows, seconds):
    """What the beat sheet asks for and the prompt doesn't say. In our clips a pause without its own seconds came back as about half a second."""
    ranges = [tuple(map(beats.clock, found)) for found in OPENS.findall(prompt)]
    ranges = [(start, end) for start, end in ranges if start < end]
    if not ranges and not WITHIN.search(prompt):
        return [(0, "I can't read any times in the prompt. Start a new line for every beat with its times, such as 0.00-2.00")]
    found, reached = [], 0
    for start, end in ranges:
        if start > reached + (.06 if reached else .5):  # A board may fill the first quarter of a second.
            found.append((reached, f"The prompt says nothing from here to {start:.2f}"))
        elif start < reached - .06 and end > reached + .06:
            found.append((start, "Two time ranges in the prompt overlap here"))
        reached = max(reached, end)
    if ranges and abs(reached - seconds) > .06:
        found.append((reached, f"The times in the prompt stop here. The order is for {seconds:g} seconds"))
    ranges += [tuple(map(beats.clock, pair)) for pair in WITHIN.findall(prompt)]
    for row in rows:
        if row["kind"] in ("hold", "reaction") and not any(
                abs(start - row["start"]) <= .3 and end >= row["start"] + .7 * (row["end"] - row["start"]) for start, end in ranges):
            found.append((row["start"], f"The {row['kind']} to {row['end']:.2f} has no time range of its own in the prompt, so it may come back as half a second"))

    def plain(text):
        return " ".join(re.findall(r"[^\W_]+", text.casefold()))
    said, lines = f" {plain(prompt)} ", [row for row in rows if row["kind"] == "line" and plain(row["text"])]
    missing = [row for row in lines if f" {plain(row['text'])} " not in said]
    if missing and len(missing) == len(lines):
        found.append((lines[0]["start"], "None of the lines are in the prompt. Right if the voices come later or speak another language. Otherwise the model makes up its own words"))
    else:
        found.extend((row["start"], f"This line is not in the prompt word for word: {row['text']}") for row in missing)
    return sorted(found)


def unsaid(prompt):
    """Parts of a good prompt this one never mentions. A question, not a fault: a two-second insert needs fewer words than a fight."""
    found = [part for part, words in SAYS if not words.search(prompt)]
    if BOARD.search(prompt):
        found += [part for part, words in (("HARD CUT from the sheet to the first shot", r"hard[\s-]cut"),
                                           ("no numbers, borders or text after it", r"\b(no|never|without)\b[^.\n]{0,90}\b(numbers?|digits?|borders?|gutters?|captions?|text|labels?|subtitles?)\b"))
                  if not re.search(words, prompt, re.I)]
    return found


def lost_shots(rows, shown):
    asked = len(beats.shots_of(rows))  # A shot we return to counts again.
    if shown < asked:
        return f"You asked for {asked} shots and this file shows {shown}. One may be missing, or two became one."


def package(home, folder):
    prompt, settings = local(folder, folder / "prompt.txt"), local(folder, folder / "motion.json")
    spec = records.read(settings)
    if not isinstance(spec, dict) or not prompt.read_text(encoding="utf-8").strip():
        raise ValueError("Complete motion.json and prompt.txt in this take folder.")
    for name, default in TEMPLATE.items():
        value = spec.get(name)
        if isinstance(default, str) and (not isinstance(value, str) or value.strip().casefold() in {"", "-", "tbd", "todo", "n/a", "ok", "pass"}):
            raise ValueError("Missing " + name)
        if isinstance(default, list) and not isinstance(value, list):
            raise ValueError("Expected a list for " + name)
        if name in ("quote", "duration_seconds") and (type(value) not in (int, float) or not math.isfinite(value) or value < 0):
            raise ValueError("Check " + name)
    if not spec["duration_seconds"] or not spec["shots"]:
        raise ValueError("Supply positive duration and one or more shot names.")
    studio.check_prompt(spec)
    schedule = timing(folder, spec)
    sheet, issues = story.review(home, "script", spec["script_version"])
    if issues:
        raise ValueError("Whole-film script review: " + " / ".join(issues))
    names = {shot["name"] for scene in story.scenes(home)
             if scene["status"] in ("script only", "boards only", "in the cut") for shot in scene["shots"]}
    for shot in spec["shots"]:
        if not isinstance(shot, str) or shot not in names:
            raise ValueError(f"Index the active shot in the story record first: {shot}")
        issue = references.problem(home, shot)
        if issue:
            raise ValueError(f"{shot}: {issue}")
    files = [prompt, settings]
    for ref in spec["references"]:
        if not isinstance(ref, str) or not ref.strip() or Path(ref).is_absolute():
            raise ValueError("List film-local reference filenames in submission order.")
        path = local(home, folder / ref)
        if not path.is_file() or not path.stat().st_size or path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov", ".wav", ".mp3"}:
            raise ValueError(f"Check reference file: {ref}")
        files.append(path)
    # The review sheet is evidence. Only the prompt, provider settings and ordered media go to the service.
    files.extend([schedule, sheet])  # Local evidence binds the approval too.
    return spec, files, studio.stamp(files)


def review_key(folder, version, take):
    if not take:
        return "input", version
    if Path(take).name != take or Path(take).suffix.lower() not in {".mov", ".mp4", ".webm", ".mkv"}:
        raise ValueError("Use the returned video filename in this take folder.")
    video = local(folder, folder / take)
    if not video.is_file() or not video.stat().st_size:
        raise ValueError("Supply the actual returned video.")
    return "output", version + "/" + studio.stamp([video])


def gate(key):
    """What this version needs. A returned take, whose key has a slash, is looked at for time before anything else."""
    both = dict.fromkeys(ROLES, "PASS")
    return {TIME: "READY", **both} if "/" in key else both


def missing(folder, key):
    rows, wanted = records.read(folder / "motion-reviews.json", []), gate(key)
    latest = {row["role"]: row for row in rows if row["key"] == key}
    todo = [role for role, verdict in wanted.items() if role not in latest or latest[role]["verdict"] != verdict]
    if not todo and studio.judges(latest[role] for role in wanted) != len(wanted):
        return ["a different reviewer for each check"]
    return todo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--film")
    commands = parser.add_subparsers(dest="command", required=True)
    for action in ("init", "status", "review", "handoff"):
        cmd = commands.add_parser(action)
        cmd.add_argument("folder", type=Path)
        if action in ("status", "review"):
            cmd.add_argument("--take", help="Check an actual result instead of inputs")
        if action in ("review", "handoff"):
            cmd.add_argument("--version", required=True, help="Complete ID shown by status")
        if action == "review":
            cmd.add_argument("role", choices=(TIME, *ROLES))
            cmd.add_argument("verdict", choices=("PASS", "HOLD", "READY", "REWORK"), help="READY or REWORK from the pacing editor, PASS or HOLD from the others")
            cmd.add_argument("--by", required=True)
            cmd.add_argument("--note", required=True)
    args = parser.parse_args()
    home = film.current(args.film)
    folder = local(home, args.folder)
    if args.command == "init":
        return init(folder)
    spec, files, version = package(home, folder)
    if getattr(args, "take", None):
        receipt = records.read(folder / "handoff.json", {})
        if receipt.get("service") == "kie" and (
                receipt.get("version") != version or receipt.get("status") != "downloaded"
                or args.take != "result.mp4" or studio.stamp([folder / "result.mp4"]) != receipt.get("output")):
            raise ValueError("Kie result does not match its submission. Preserve the original take and version.")
    stage, key = review_key(folder, version, getattr(args, "take", None))
    if args.command == "status":
        rows = beats.load(folder / "beats.csv")
        if not args.take:
            prompt = (folder / "prompt.txt").read_text(encoding="utf-8")
            found = read_against(prompt, rows, spec["duration_seconds"])
            print("Prompt against the beat sheet:" if found else "The prompt gives every pause and line of the beat sheet its place.")
            print("".join(f"- {when:.2f}s {text}\n" for when, text in found), end="")
            if unsaid(prompt):
                print("The prompt never says: " + "; ".join(unsaid(prompt)) + ". Add it, or leave it out on purpose.")
        else:
            try:
                cuts, length = beats.find_cuts(folder / args.take)
                print(f"Returned duration {length:.2f}s. Check the actual reaction and both joins.")
                if lost_shots(rows, len(cuts) + 1):
                    print(lost_shots(rows, len(cuts) + 1))
                beats.warn_cuts(cuts, length)
                beats.report(sorted(beats.check_cut(cuts, length)[1] + beats.check_stills(beats.scan(folder / args.take))))
            except (OSError, ValueError) as error:
                print("Automatic pacing scan unavailable. Check at speed and record timing manually.", error)
        print(stage, key)
        for path in files:
            print(path)
        print("Final two files bind local evidence only. Never upload those files.")
        print("Quote", spec["service"], spec["quote"], spec["unit"])
        print("Reviews needed:", ", ".join(missing(folder, key)) or "none (review only)")
        print("No submission or spending permission implied.")
        return
    if key != args.version:
        raise ValueError("Version changed. Check the current files and review again.")
    if args.command == "review":
        if not args.by.strip() or not args.note.strip():
            raise ValueError("Record the reviewer and their own evidence.")
        if args.verdict not in (("READY", "REWORK") if args.role == TIME else ("PASS", "HOLD")):
            raise ValueError("The pacing editor says READY or REWORK. The other two say PASS or HOLD.")
        if args.role == TIME and stage == "input":
            raise ValueError("The pacing editor looks at the returned take. Add --take with its filename. Before that, the beat sheet holds the time.")
        if args.role != TIME and TIME in missing(folder, key) and stage == "output":
            raise ValueError("Time first. A take that rushes the reaction isn't worth a drawing check. Ask the pacing editor.")
        with records.change(folder / "motion-reviews.json", []) as rows:
            rows.append(dict(key=key, role=args.role, verdict=args.verdict, by=args.by, note=args.note, at=spend.now()))
        print("Recorded", stage, args.verdict)
        return
    need = missing(folder, key)
    if need:
        raise ValueError("Still needs " + ", ".join(need))
    with records.locked(folder / "handoff.json"):
        receipt = folder / "handoff.json"
        if receipt.exists():
            raise ValueError("Already handed off. Check the existing job before considering a new take.")
        if spec["quote"]:
            spend.use(files, spec["service"], spec["quote"], spec["unit"], expected=version)
        with receipt.open("x", encoding="utf-8") as out:
            json.dump(dict(version=version, at=spend.now(), status="manual handoff", sent=False), out, indent=2)
    print("Local handoff recorded. Nothing uploaded. Submit once manually with the reviewed settings.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(str(error))
