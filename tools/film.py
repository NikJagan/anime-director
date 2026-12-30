"""Start a film, or find out where one stands and what comes next."""
import argparse
import datetime
import importlib.util
import os
from pathlib import Path
import re
import shutil
import sys

if sys.version_info < (3, 11):
    sys.exit("You need Python 3.11 or newer. This is " + sys.version.split()[0])

import blockout
import hooks
import learn
import studio

ROOT = Path(__file__).resolve().parents[1]
SAVED = ROOT / "film.local.txt"
SKIP = {".git", "Learning", "State", "Benchmarks", "Shot references", "Story board", "node_modules", "__pycache__"}


def outside(folder):
    root = Path(folder).expanduser().resolve()
    if root == ROOT or ROOT in root.parents or root in ROOT.parents:
        raise ValueError("Keep the film outside the toolkit in a separate folder, for example a sibling.")
    return root


def check_selection(folder):
    selected = os.environ.get("ANIME_FILM")
    if selected and Path(selected).expanduser().resolve() != folder:
        raise ValueError("ANIME_FILM overrides the saved choice. Unset it or change it to this film first.")


def current(folder=None):
    folder = folder or os.environ.get("ANIME_FILM") or (SAVED.read_text(encoding="utf-8").strip() if SAVED.is_file() else None)
    if not folder:
        raise ValueError('No film chosen. Start one with "film.py new", or choose one with "film.py use".')
    folder = outside(folder)
    if not folder.is_dir():
        raise ValueError("The film folder is missing: " + str(folder))
    return Path(folder).resolve()


def use(folder):
    folder = current(folder)
    check_selection(folder)
    SAVED.write_text(str(folder) + "\n", encoding="utf-8")
    return folder


def new(folder, title):
    folder = outside(folder)
    check_selection(folder)
    create(folder, title)
    return use(folder)


def create(folder, title):
    """Make an empty production without changing the user's selection."""
    folder = outside(folder)
    spec = importlib.util.spec_from_file_location("start_film", ROOT / "skills/anime-director/scripts/start_film.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.start(folder, title)
    for name in ("Scenes", "Progress", "Learning"):
        (folder / name).mkdir()
    return folder


def scene(film, name, kind):
    if re.search(r'[<>:"/\\|?*]', name) or name.strip(" .") != name or not name:
        raise ValueError("Use a plain name for the scene, without / or :")
    folder = film / "Scenes" / name
    folder.mkdir(parents=True)
    for template in ("scene.md", "shots.md"):
        shutil.copyfile(ROOT / "templates" / template, folder / template)
    for template in ("beats.csv", "cues.csv", "sources.csv", "edits.csv"):
        header = (ROOT / "templates" / template).read_text(encoding="utf-8").splitlines()[0]
        (folder / template).write_text(header + "\n", encoding="utf-8")
    import json
    import story
    order = max((s["order"] for s in story.scenes(film)), default=0)
    order = max(order + 1, len(list((film / "Scenes").glob("*/scene.md"))))
    record = dict(name=name, order=order, type=kind, status="idea only", time=None,
                  happens="", why=[], story="", threads=[], tags=[], shots=[], benchmarks=[])
    (folder / "scene-record.json").write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    page = folder / "scene.md"
    text = page.read_text(encoding="utf-8").replace("# Scene and version", "# " + name, 1).replace("Scene type:", "Scene type: " + kind, 1)
    page.write_text(text, encoding="utf-8")
    return folder


def scenes(film):
    """Read the Stage and Scene type lines of every scene.md."""
    found = []
    for folder, below, files in os.walk(film):
        below[:] = [name for name in below if name not in SKIP]
        if "scene.md" in files:
            text = (Path(folder) / "scene.md").read_text(encoding="utf-8", errors="replace")
            line = {key.lower(): value.strip().lower() for key, value in re.findall(r"^(Stage|Scene type):[ \t]*(.*)$", text, re.M)}
            if line.get("stage"):
                found.append((Path(folder), line["stage"], line.get("scene type")))
    return found


def note(film, author, title, text):
    if re.search(r'[<>:"/\\|?*]', author + title):
        raise ValueError("Use plain words for the author and title.")
    path = film / "Progress" / f"{datetime.datetime.now():%Y%m%d-%H%M%S} - {author} - {title}.md"
    path.parent.mkdir(exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        handle.write(f"# {title}\n\n{text.strip()}\n")
    return path


def intake(film):
    page = film / "DIRECTION.md"
    if not page.is_file():
        return "Existing film. Read its project index, visual guide and latest decisions. Ask only for missing choices."
    lines = page.read_text(encoding="utf-8").splitlines()
    pending = [line[6:] for line in lines if line.startswith("- [ ] ")]
    if not pending:
        return "Check the approved versions in DIRECTION.md against the current scene. No spend implied."
    return f"Next director choice ({len(pending)} open): {pending[0]}\nRead {page}. Reuse answers and ask one question at a time."


def status(film):
    lines = [film.name, str(film), intake(film), ""]
    notes = sorted((film / "Progress").glob("*.md"), key=hooks.note_order)
    lines.append("Newest note: " + (notes[-1].name if notes else "none yet"))
    active = sorted(scenes(film))
    if not active:
        lines.append("No tracked scenes. Read the project index and newest handoff before adding one.")
        if (film / "PROJECT.md").is_file():
            lines.append("Open PROJECT.md for the next decision. Choose a scene type with python tools/studio.py scene.")
    for folder, name, kind in active:
        lines += ["", f"{folder.name}: {name}" + (f", {kind}" if kind else "")]
        try:
            lines.append(studio.describe(studio.stage(name), kind if kind in studio.SCENES else None))
        except ValueError:
            lines.append("  Set Stage in scene.md to one of: " + ", ".join(item["name"] for item in studio.PIPELINE))
    import benchmarks  # Here, because it needs this file first.
    if active and benchmarks.gaps(film):
        lines += ["", "Optional benchmarks missing for: " + ", ".join(benchmarks.gaps(film))]
    results = learn.results(film)
    waiting = [item for item in results if not item["director"]]
    if waiting:
        lines += ["", f"{len(waiting)} results are waiting for the director's reaction. Newest: {waiting[-1]['shot']} ({waiting[-1]['id']})"]
    if len(results) >= 10:
        lines += ["", "Learning: " + learn.review(film).replace("\n", "\n  ")]
    return "\n".join(lines)


def setup():
    """What works on this computer, and what each missing thing would be for."""
    def have(*names):
        return any(shutil.which(name) for name in names)
    try:
        browser = bool(blockout.browser())
    except ValueError:
        browser = False
    yield "Python 3.11 or newer", sys.version_info >= (3, 11), "every tool here"
    yield "Git", have("git"), "getting updates and the checks that run by themselves"
    yield "FFmpeg", have("ffmpeg") and have("ffprobe"), "cutting and measuring video and sound"
    yield "Chrome or Edge", browser, "pictures from the 3D scene tool"
    yield "Kie key in environment", bool(os.environ.get("KIE_API_KEY", "").strip()), "optional direct Kling video. See docs/kie.md. No network check."
    yield "Claude Code", have("claude", "claude.cmd"), "optional host and agents"
    yield "Codex CLI", have("codex", "codex.cmd"), "pictures through your ChatGPT plan, and a second opinion"


def demo():
    """Use a throwaway film and the shipped examples. Never touch film.local.txt."""
    import tempfile
    import beats
    import story
    import json
    studio.verify()
    with tempfile.TemporaryDirectory(prefix="anime-pilot-") as tmp:
        folder = create(Path(tmp) / "Practice film", "The dropped cup")
        shot = scene(folder, "Kitchen", "comedy")
        sample = json.loads((ROOT / "templates/scene-record.json").read_text(encoding="utf-8"))
        sample.update(name=shot.name, order=1, status="script only")
        story.save(folder, sample)
        rows = beats.load(ROOT / "templates/beats.csv")
        issues = beats.check_sheet(rows)
        if issues:
            raise ValueError(f"Sample timing needs review: {issues}")
        print(f"Practice only. Indexed {len(story.scenes(folder))} scene. Checked {len(rows)} beats in a separate timing exercise.")
        print(studio.describe(studio.stage("script"), "comedy"))
        print("Try asking: Show me where the listener reacts. Change only that pause.")
        print("This rehearses the tools. No agent verdicts, generation or charges.")
    print("Practice complete. Your selected film is unchanged.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_subparsers(dest="command", required=True)
    command.add_parser("setup", help="Check what this computer has")
    command.add_parser("demo", help="Rehearse a scene in a temporary folder without selecting a film or calling a service")
    item = command.add_parser("new", help="Start a film in a new, empty folder")
    item.add_argument("folder")
    item.add_argument("title")
    command.add_parser("use", help="Choose a film you already have").add_argument("folder")
    command.add_parser("intake", help="Show the next open director choice").add_argument("--film")
    item = command.add_parser("status", help="Where the film stands and what comes next")
    item.add_argument("--film")
    item = command.add_parser("scene", help="Add a scene with its working pages")
    item.add_argument("name")
    item.add_argument("--type", required=True, choices=list(studio.SCENES))
    item.add_argument("--film")
    item = command.add_parser("note", help="Leave a handoff for the next session or person")
    item.add_argument("title")
    item.add_argument("text", help="What changed, decisions, open questions, next step. Or @file.md")
    item.add_argument("--by", required=True, help="Claude, Codex or a person")
    item.add_argument("--film")
    args = parser.parse_args()
    if args.command == "setup":
        for name, fine, use_for in setup():
            print(f"{'ok     ' if fine else 'missing'}  {name}: {use_for}")
        print("Story and planning can start now. Check the tools for your next stage only.")
        print("Next: python tools/film.py demo   (offline, no account or credits)")
    elif args.command == "demo":
        demo()
    elif args.command == "intake":
        print(intake(current(args.film)))
    elif args.command == "new":
        print(f"Started {new(args.folder, args.title)}\nNext: run python tools/film.py intake and let the studio guide the first conversation.")
    elif args.command == "use":
        print("Using " + str(use(args.folder)))
    elif args.command == "scene":
        print(scene(current(args.film), args.name, args.type))
        print("Fill in scene.md and scene-record.json, including order, status and why. Index with python tools/story.py save <record-path>.")
        print("Timing sheets start empty. See templates/beats.csv and templates/cues.csv for examples.")
    elif args.command == "note":
        text = Path(args.text[1:]).read_text(encoding="utf-8") if args.text.startswith("@") else args.text
        print(note(current(args.film), args.by, args.title, text))
    else:
        print(status(current(args.film)))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
