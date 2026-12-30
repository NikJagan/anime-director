"""Start a film, or find out where one stands and what comes next."""
import argparse
import datetime
import importlib.util
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

if sys.version_info < (3, 11):
    sys.exit("You need Python 3.11 or newer. This is " + sys.version.split()[0] + (
        ", the old one that comes with a Mac. Get a new one from python.org/downloads and double-click Install Certificates in its folder when it is done. "
        "You already did? Then use its full name, for example /usr/local/bin/python3 or /opt/homebrew/bin/python3" if sys.platform == "darwin"
        else ". Get it from python.org/downloads, then open a new terminal"))

import beats
import blockout
import hooks
import learn
import records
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
        raise ValueError('No film chosen. Start one with: python tools/film.py new "../My film" "My film"\n'
                         'Or choose one you have: python tools/film.py use "../My film"')
    folder = outside(folder)
    if not folder.is_dir():
        raise ValueError(f'The film folder is not here any more: {folder}\nIf you moved or renamed it, run: python tools/film.py use "../its new name"')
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


def starter():
    spec = importlib.util.spec_from_file_location("start_film", ROOT / "skills/anime-director/scripts/start_film.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def create(folder, title):
    """Make an empty production without changing the user's selection."""
    folder = outside(folder)
    starter().start(folder, title)
    for name in ("Scenes", "Progress", "Learning"):
        (folder / name).mkdir()
    return folder


def scene(film, name, kind):
    if re.search(r'[<>:"/\\|?*]', name) or name.strip(" .") != name or not name:
        raise ValueError("Use a plain name for the scene, without / or :")
    folder = film / "Scenes" / name
    if folder.exists():
        raise ValueError(f"There is already a scene called {name}. Choose another name, or work in {folder}")
    (folder / "Boards").mkdir(parents=True)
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


def choices(page):
    """Every box on the page as line number, heading, ticked or not, and its text."""
    found, heading = [], ""
    for number, line in enumerate(page.read_text(encoding="utf-8").splitlines()):
        if line.startswith("#"):
            heading = line.lstrip("# ").strip()
        box = re.fullmatch(r"\s*[-*+]\s*\[([^\]]{0,3})\]\s*(?!\()(.+)", line)
        if box:
            mark = box[1].strip().casefold()
            if mark not in ("", "x"):
                raise ValueError(f"Line {number + 1} of {page} has a box nobody can read. Write [ ] for open or [x] for decided.")
            found.append((number, heading, mark == "x", box[2].strip()))
    return found


def intake(film):
    page = film / "DIRECTION.md"
    if not page.is_file():
        return "Existing film. Read its project index, visual guide and latest decisions. Ask only for missing choices."
    found = choices(page)
    module = starter()
    asked = (module.QUESTIONS + "\n" + module.REVIEWS).splitlines()
    empty = [text for _, _, done, text in found if done and f"- [ ] {text}" in asked]
    pending = [item for item in found if not item[2]]
    lines = [f"Ticked without an answer: {text.partition('|')[0].strip()}. Ask again or write down what was decided." for text in empty]
    if not pending:
        return "\n".join(lines + ["Check the approved versions in DIRECTION.md against the current scene. No spend implied."])
    here = [item for item in pending if item[1] == pending[0][1]]  # Questions kept open come back after the untouched ones.
    _, heading, _, text = next((item for item in here if f"- [ ] {item[3]}" in asked), here[0])
    group = [item[3] for item in found if item[1] == heading]
    name = text.partition("|")[0].strip()
    if heading != found[0][1] and not any(done for _, where, done, _ in found if where == heading):
        lines.append(f"{found[0][1]} is complete. Say back what is settled, one line for each answer. They can change any of it. "
                     "Then offer one thing: two or three stories to choose from, now or another day.")
    lines += [f"{heading}, {group.index(text) + 1} of {len(group)}. {text}",
              f'Ask only this one, and reuse what the director already said. Save it: python tools/film.py answer "{name}" "their words"',
              "No answer yet? Offer two options, save what they said with --open and go on. It comes back after the others."]
    if sys.platform == "win32":
        lines.append('Words with quotation marks go into a text file first: "@words.txt" in place of the words, itself in quotation marks.')
    return "\n".join(lines)


def answer(film, name, words, later=False):
    """Write the director's answer behind its question and tick the box. An earlier answer stays on the line."""
    page = film / "DIRECTION.md"
    if not page.is_file():
        raise ValueError("This film has no DIRECTION.md. Write the answer in its own project page.")
    words = " ".join(words.split())
    if not words:
        raise ValueError("Give the answer in the director's own words.")
    with records.locked(page):  # Two answers saved at the same moment would lose one.
        found = choices(page)
        hits = [item for item in found if item[3].partition("|")[0].strip().casefold() == name.strip().casefold()]
        if len(hits) != 1:
            raise ValueError("Choose one of: " + ", ".join(item[3].partition("|")[0].strip() for item in found))
        lines = page.read_text(encoding="utf-8").splitlines()
        lines[hits[0][0]] = f"- [{' ' if later else 'x'}] {hits[0][3]} **{datetime.date.today()}:** {words}"
        page.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return intake(film)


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
    drawn = [item["name"] for item in studio.PIPELINE][4:]  # After idea, plan, script and look.
    style = film / "STYLE.md"
    if any(name in drawn for _, name, _ in active) and style.is_file() and starter().NO_STYLE in style.read_text(encoding="utf-8", errors="replace"):
        lines += ["", "STYLE.md is still empty, so every new picture guesses the look. Choose one picture with the director first and write it down there, with its file."]
    import benchmarks  # Here, because it needs this file first.
    results = learn.results(film)
    if results and benchmarks.gaps(film):
        lines += ["", "No approved example clip yet for: " + ", ".join(benchmarks.gaps(film))]
    waiting = [item for item in results if not item["director"]]
    if waiting:
        lines += ["", f"{len(waiting)} results are waiting for the director's reaction. Newest: {waiting[-1]['shot']} ({waiting[-1]['id']})"]
    if len(results) >= 10:
        lines += ["", "Learning: " + learn.review(film).replace("\n", "\n  ")]
    return "\n".join(lines)


def writes_words():
    """Homebrew's normal FFmpeg leaves out the two parts that write titles and subtitles onto a picture."""
    done = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return all(f" {name} " in done.stdout for name in ("drawtext", "subtitles"))


def setup():
    """What works on this computer, and what each missing thing would be for."""
    def have(*names):
        return any(shutil.which(name) for name in names)
    try:
        browser = bool(blockout.browser())
    except ValueError:
        browser = False
    yield "Python 3.11 or newer", sys.version_info >= (3, 11), "every tool here"
    yield "Commands and checks of both apps", all((ROOT / path).exists() for path in studio.HIDDEN), "typing /anime-director, and a question before a paid call. Missing after a ZIP? Unpack it again with its hidden folders"
    yield "Git", have("git"), "getting updates" + (". Claude Code on Windows can't run any command here without it. To get it: winget install Git.Git" if sys.platform == "win32" else "")
    yield "FFmpeg", have("ffmpeg") and have("ffprobe"), f"the rough reel, and measuring video and sound. To get it: {beats.GET_FFMPEG}"
    if have("ffmpeg"):
        yield "Titles and subtitles", writes_words(), "writing words onto a picture. The FFmpeg you have can't do that. " + (
            "Run these one after the other: brew unlink ffmpeg, brew install ffmpeg-full, brew link --force ffmpeg-full" if sys.platform == "darwin"
            else f"To get one that can: {beats.GET_FFMPEG}")
    yield "Chrome or Edge", browser, "pictures from the 3D scene tool"
    yield "Kie key in environment", bool(os.environ.get("KIE_API_KEY", "").strip()), "optional, for direct Kling video. See docs/kie.md"
    yield "yt-dlp", have("yt-dlp"), "optional, for studying a public video"
    yield "Claude Code in the terminal", have("claude", "claude.cmd"), "optional. The desktop app works without it"
    yield "Codex in the terminal", have("codex", "codex.cmd"), "optional, for pictures through your ChatGPT plan and a second opinion"


def demo():
    """Use a throwaway film and the shipped examples. Never touch film.local.txt."""
    import tempfile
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
        print(f"Made a practice film with {len(story.scenes(folder))} scene and checked the timing of {len(rows)} moments in it.")
    print("Everything works. The practice film is gone again, your own film is unchanged, and nothing was sent or paid for.")
    print("Next: open this folder in a new session and type /anime-director. In Codex type $anime-director.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_subparsers(dest="command", required=True)
    command.add_parser("setup", help="Check what this computer has")
    command.add_parser("demo", help="Rehearse a scene in a temporary folder without selecting a film or calling a service")
    item = command.add_parser("new", help="Start a film in a new, empty folder")
    item.add_argument("folder")
    item.add_argument("title")
    command.add_parser("use", help="Choose a film you already have").add_argument("folder")
    command.add_parser("intake", help="Show the next question for the director").add_argument("--film")
    item = command.add_parser("answer", help="Save the director's answer and show the next question")
    item.add_argument("name", help="The words before the bar in DIRECTION.md, such as Runtime")
    item.add_argument("words", help="The answer in the director's own words, or @file.txt")
    item.add_argument("--open", action="store_true", help="No decision yet. Keep the question open and come back to it after the others")
    item.add_argument("--film")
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
        parts = list(setup())
        first = [part for part in parts[:3] if not part[1]]
        if first:
            print("Get this first, then open a new terminal and run this again:")
        else:
            print("You can start now. Open this folder itself in a new session, not the one above it. Add your film folder and type /anime-director. In Codex type $anime-director.")
        for name, _, use_for in first:
            print(f"  {name}: {use_for}")
        print("\nHere already: " + ", ".join(name for name, fine, _ in parts if fine))
        later = [part for part in parts[3:] if not part[1]]
        if later:
            print("\nLater, when a step asks for it:")
        for name, _, use_for in later:
            print(f"  {name}: {use_for}")
        print("\nWant to see the tools work first? python tools/film.py demo   (offline and free)")
    elif args.command == "demo":
        demo()
    elif args.command == "intake":
        print(intake(current(args.film)))
    elif args.command == "answer":
        words = Path(args.words[1:]).read_text(encoding="utf-8-sig") if args.words.startswith("@") else args.words
        print(answer(current(args.film), args.name, words, args.open))
    elif args.command == "new":
        folder = new(args.folder, args.title)
        found = [item.name for item in starter().brought(folder)]
        print(f"Started {folder}" + (f"\nThe director brought: {', '.join(found)}. Look at it before you ask." if found else ""))
        print("Say first: seven short questions, one at a time, about half an hour. They can stop after any answer and go on another day. "
              "Every answer is saved. Nothing is sent and nothing costs extra.")
        print(intake(folder))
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
