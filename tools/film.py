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


def current(folder=None):
    folder = folder or os.environ.get("ANIME_FILM") or (SAVED.read_text(encoding="utf-8").strip() if SAVED.is_file() else None)
    if not folder:
        raise ValueError('No film chosen. Start one with "film.py new", or choose one with "film.py use".')
    if not Path(folder).is_dir():
        raise ValueError("The film folder is missing: " + str(folder))
    return Path(folder).resolve()


def use(folder):
    folder = current(folder)
    if folder == ROOT or ROOT in folder.parents:
        raise ValueError("Keep films outside this toolkit.")
    SAVED.write_text(str(folder) + "\n", encoding="utf-8")
    return folder


def new(folder, title):
    folder = Path(folder).expanduser().resolve()
    if folder == ROOT or ROOT in folder.parents:
        raise ValueError("Keep films outside this toolkit.")
    spec = importlib.util.spec_from_file_location("start_film", ROOT / "skills/anime-director/scripts/start_film.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.start(folder, title)
    for name in ("Scenes", "Progress", "Learning"):
        (folder / name).mkdir()
    return use(folder)


def scene(film, name, kind):
    if re.search(r'[<>:"/\\|?*]', name) or name.strip(" .") != name or not name:
        raise ValueError("Use a plain name for the scene, without / or :")
    folder = film / "Scenes" / name
    folder.mkdir(parents=True)
    for template in ("scene.md", "shots.md", "beats.csv", "cues.csv"):
        shutil.copyfile(ROOT / "templates" / template, folder / template)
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


def status(film):
    lines = [film.name, str(film), ""]
    notes = sorted((film / "Progress").glob("*.md"), key=hooks.note_order)
    lines.append("Newest note: " + (notes[-1].name if notes else "none yet"))
    for folder, name, kind in scenes(film):
        lines += ["", f"{folder.name}: {name}" + (f", {kind}" if kind else "")]
        try:
            lines.append(studio.describe(studio.stage(name), kind if kind in studio.SCENES else None))
        except ValueError:
            lines.append("  Set Stage in scene.md to one of: " + ", ".join(item["name"] for item in studio.PIPELINE))
    import benchmarks  # Here, because it needs this file first.
    if benchmarks.gaps(film):
        lines += ["", "No approved benchmark yet for: " + ", ".join(benchmarks.gaps(film))]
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
    yield "Codex CLI", have("codex", "codex.cmd"), "pictures through your ChatGPT plan, and a second opinion"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_subparsers(dest="command", required=True)
    command.add_parser("setup", help="Check what this computer has")
    item = command.add_parser("new", help="Start a film in a new, empty folder")
    item.add_argument("folder")
    item.add_argument("title")
    command.add_parser("use", help="Choose a film you already have").add_argument("folder")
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
    elif args.command == "new":
        print(f"Started {new(args.folder, args.title)}\nNext: open this toolkit in Claude Code or Codex and say what the film is about.")
    elif args.command == "use":
        print("Using " + str(use(args.folder)))
    elif args.command == "scene":
        print(scene(current(args.film), args.name, args.type))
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
