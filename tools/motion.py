"""Prepare and inspect a single manual video handoff. No network or provider calls."""
import argparse
import json
import math
from pathlib import Path
import sys

import beats
import film
import records
import references
import spend
import story
import studio

ROLES = ("style-reviewer", "production-supervisor")
TEMPLATE = {
    "service": "", "model": "", "duration_seconds": None, "resolution": "", "aspect_ratio": "",
    "audio": "", "script_version": "", "shots": [], "references": [],
    "entry": "", "exit": "", "timing_approval": "", "quote": None, "unit": "",
    "design_versions": "", "location_check": "", "sound_plan": "", "director_board": "",
    "timing_exception": None, "studio": studio.prompt_notes(),
}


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
    print("Fill beats.csv, prompt.txt and motion.json. See skills/anime-director/references/animation.md.")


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


def missing(folder, key):
    rows = records.read(folder / "motion-reviews.json", [])
    latest = {row["role"]: row for row in rows if row["key"] == key}
    todo = [role for role in ROLES if role not in latest or latest[role]["verdict"] != "PASS"]
    if not todo and len({row["by"].strip().casefold() for row in latest.values()}) != 2:
        return ["two different reviewer identities"]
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
            cmd.add_argument("role", choices=ROLES)
            cmd.add_argument("verdict", choices=("PASS", "HOLD"))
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
        if args.take:
            try:
                cuts, length = beats.find_cuts(folder / args.take)
                print(f"Returned duration {length:.2f}s. Check the actual reaction and both joins.")
                beats.report(beats.check_cut(cuts, length)[1])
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
