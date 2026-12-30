"""The story board page: why each scene exists, what it plants or pays off, its shots, and the real examples behind them.

One small record per scene in the film folder, under Story board/. The page is made from those records, the shot references
and the approved benchmarks, so nothing has to be written twice.
"""
import argparse
import base64
import hashlib
import html
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

import benchmarks
import film as films
import learn
import records
import references
import studio

FOLDER = "Story board"
STATUS = ("in the cut", "boards only", "script only", "idea only", "replaced")
ROLES = ("plants", "reminds", "turns", "pays off")
CERTAIN = ("written in a note", "visible in the film", "our reading")
NEEDED = ("name", "order", "type", "status", "time", "happens", "why", "story", "threads", "tags", "shots", "benchmarks")


def check(scene):
    missing = [name for name in NEEDED if name not in scene]
    if missing:
        raise ValueError("The scene record still needs: " + ", ".join(missing))
    for name, allowed in (("type", tuple(studio.SCENES)), ("status", STATUS)):
        if scene[name] not in allowed:
            raise ValueError(f"{name} is one of: " + ", ".join(allowed))
    if not isinstance(scene["order"], int) or isinstance(scene["order"], bool):
        raise ValueError("Give the scene a whole number for its story order.")
    if not scene["name"].strip() or re.search(r'[<>:"/\\|?*]', scene["name"]):
        raise ValueError("Use a plain scene name, without / or :")
    if not scene["why"] or not all(item.get("text") and item.get("who") and item.get("source") for item in scene["why"]):
        raise ValueError('Say why the scene exists, who wanted it and where that is written. "Not written down" is a fair answer.')
    for item in scene["threads"]:
        if item.get("role") not in ROLES or item.get("certain") not in CERTAIN or not item.get("thread"):
            raise ValueError("Each thread needs a name, a role (" + ", ".join(ROLES) + ") and how certain it is (" + ", ".join(CERTAIN) + ")")
    names = [references.key(shot["name"]) for shot in scene["shots"]]
    if len(set(names)) != len(names):
        raise ValueError("Give every shot its own name.")


def save(film, scene):
    check(scene)
    path = Path(film) / FOLDER / "scenes" / f"{scene['name']}.json"
    with records.change(path, {}) as data:
        if data:  # The page before this one is kept.
            learn.write_new(Path(film) / FOLDER / "earlier" / f"{learn.new_id('C')}.json", dict(data))
        data.clear()
        data.update({name: scene[name] for name in NEEDED})
    return path


def scenes(film):
    return sorted(learn.read_all(Path(film) / FOLDER / "scenes"), key=lambda scene: scene["order"])


def open_threads(items):
    """Threads that start and never pay off, or pay off without a start, in the version we are making."""
    seen = {}
    for scene in items:
        if scene["status"] != "replaced":
            for item in scene["threads"]:
                seen.setdefault(item["thread"], []).append(item["role"])
    troubles = []
    for name, roles in seen.items():
        if "pays off" in roles and "plants" not in roles[:roles.index("pays off") + 1]:
            troubles.append((name, "pays off, but nothing prepares it"))
        elif "plants" in roles and "pays off" not in roles:
            troubles.append((name, "is planted, but never pays off yet"))
    return troubles


def holes(film):
    items = scenes(film)
    found = [f"{name} {trouble}" for name, trouble in open_threads(items)]
    if not any(scene["status"] in ("script only", "boards only", "in the cut") for scene in items):
        found.append("No active scenes indexed. Fill in scene-record.json, select its real status and run tools/story.py save.")
    for scene in items:
        if scene["status"] == "replaced":
            continue
        if all("not written" in item["who"].lower() for item in scene["why"]):
            found.append(f"{scene['name']}: nobody wrote down why it exists")
        bare = [shot["name"] for shot in scene["shots"] if references.problem(film, shot["name"])]
        if bare:
            found.append(f"{scene['name']}: {len(bare)} of {len(scene['shots'])} shots have no checked anime or manga example")
    return found


def frame(video, second):
    if not video or second is None or not shutil.which("ffmpeg"):
        return None
    done = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(second), "-i", str(video), "-frames:v", "1", "-vf", "scale=480:-2", "-q:v", "5",
                           "-f", "image2pipe", "-c:v", "mjpeg", "-"], capture_output=True)
    return "data:image/jpeg;base64," + base64.b64encode(done.stdout).decode() if done.stdout else None


def clock(second):
    return f"{int(second) // 60}:{int(second) % 60:02}"


def page(film, video=None):
    esc, items = lambda text: html.escape(str(text)), scenes(film)
    if not items:
        raise ValueError("No scene records yet. Start from templates/scene-record.json")
    live = [scene for scene in items if scene["status"] != "replaced"]
    threads = list(dict.fromkeys(item["thread"] for scene in live for item in scene["threads"]))
    short = lambda scene: esc(scene["name"].split("·")[0].strip())
    grid = "".join(f"<th scope=col><a href='#s{scene['order']}'>{short(scene)}</a></th>" for scene in live)
    rows = ""
    for name in threads:
        cells = ""
        for scene in live:
            marks = "".join(f"<span class='r {item['role'].replace(' ', '-')}' title='{esc(item['how'])}'>{item['role']}</span>" for item in scene["threads"] if item["thread"] == name)
            cells += f"<td>{marks}</td>"
        rows += f"<tr><th scope=row>{esc(name)}</th>{cells}</tr>"
    good = {item["beat"] for item in benchmarks.cards(film) if item["status"] == "approved"}
    body = ""
    for scene in items:
        shots = ""
        for shot in scene["shots"]:
            picture, found = frame(video, shot.get("at")), references.of(film, shot["name"])
            trouble = references.problem(film, shot["name"])
            examples = ""
            for item in found:
                if item["type"] == "reference":
                    name = f"{esc(item['title'])}, {esc(item['where'])}"
                    name = f'<a href="{esc(item["link"])}">{name}</a>' if item.get("link") else name
                    takes = esc("; ".join(f"{what}: {text}" for what, text in item["takes"].items()))
                    examples += f"<li>{name}<br>{takes}. <i>Ours differs: {esc(item['change'])}</i>" + ("" if item["checked"] else " <b>Not checked against the still.</b>") + "</li>"
            image = f'<img loading="lazy" alt="{esc(shot["name"])}" src="{picture}">' if picture else "<div class=none>No picture yet</div>"
            shots += (f"<figure>{image}"
                      f"<figcaption><b>{esc(shot['name'])}</b>{' · ' + clock(shot['at']) if shot.get('at') is not None else ''}<br>{esc(shot['angle'])}<br>{esc(shot['job'])}"
                      + (f"<ul>{examples}</ul>" if examples else "") + (f"<p class=warn>{esc(trouble[0].upper() + trouble[1:])}</p>" if trouble else "") + "</figcaption></figure>")
        why = "".join(f"<li>{esc(item['text'])} <small>{esc(item['who'])} · {esc(item['source'])}</small></li>" for item in scene["why"])
        line = "".join(f"<li><span class='r {item['role'].replace(' ', '-')}'>{item['role']}</span> <b>{esc(item['thread'])}</b>: {esc(item['how'])} <small>{esc(item['certain'])}</small></li>" for item in scene["threads"])
        tags = [scene["type"].replace("-", " "), scene["status"], *scene["tags"]]
        body += (f"<section id=s{scene['order']} data-tags=\"{esc('|'.join(tags))}\"><h2>{esc(scene['name'])}</h2><p class=meta>"
                 + (f"{clock(scene['time'][0])} to {clock(scene['time'][1])} · " if scene["time"] else "") + f"{esc(scene['status'])}"
                 + (" · benchmark" if good & set(scene["benchmarks"]) else "") + f"</p><p class=tags>{''.join(f'<button type=button>{esc(tag)}</button>' for tag in tags)}</p>"
                 f"<p>{esc(scene['happens'])}</p><h3>Why it exists</h3><ul>{why}</ul><h3>In the whole story</h3><p>{esc(scene['story'])}</p>"
                 + (f"<h3>Threads</h3><ul class=plain>{line}</ul>" if line else "") + f"<h3>Shots</h3><div class=shots>{shots}</div></section>")
    troubles = "".join(f"<li>{esc(text)}</li>" for text in holes(film))
    text = (Path(__file__).with_name("story.html").read_text(encoding="utf-8").replace("{{TITLE}}", esc(Path(film).name)).replace("{{GRID}}", grid)
            .replace("{{ROWS}}", rows).replace("{{HOLES}}", troubles or "<li>Nothing open.</li>").replace("{{BODY}}", body))
    target = Path(film) / FOLDER / "Open the story board.html"
    with records.locked(target):
        target.write_text(text, encoding="utf-8", newline="\n")
    return target


# The orchestrator supplies the judgments. The tool checks coverage and revision only.
REVIEW_FIELDS = ("feeling_in", "feeling_out", "turn", "choice_and_voice", "cause_and_consequence",
                 "setup_and_payoff", "music_and_time", "evidence", "protect_or_fix", "decision")
REVIEW_GLOBAL = ("coverage_and_limits", "emotional_arc", "thread_trace", "ending", "open_questions")


def review_sheet(film, stage, version):
    """Map each active scene to its neighbours and all related setups."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", version):
        raise ValueError("Choose a simple version name such as edit03")
    active = [s for s in scenes(film) if s["status"] in ("in the cut", "boards only", "script only")]
    if not active:
        raise ValueError("No active scene records. Index the working script or cut first, including boards.")
    if len({s["order"] for s in active}) != len(active):
        raise ValueError("Resolve duplicate scene order before reviewing the story")
    names = [references.key(shot["name"]) for scene in active for shot in scene["shots"]]
    if len(names) != len(set(names)):
        raise ValueError("Use unique active shot IDs across scenes, for example Platform-01 and Kitchen-01.")
    rows = {}
    for scene in active:
        rows[scene["name"]] = dict.fromkeys(REVIEW_FIELDS, "")
    # Check all scene records together. A changed setup can invalidate a distant ending.
    source = json.dumps(active, sort_keys=True, ensure_ascii=False).encode()
    return {"stage": stage, "version": version, "source": hashlib.sha256(source).hexdigest(),
            "whole_film": dict.fromkeys(REVIEW_GLOBAL, ""), "scenes": rows}


def review(film, stage, version, init=False):
    sheet = review_sheet(film, stage, version)
    path = Path(film) / FOLDER / "Reviews" / f"{stage}-{version}.json"
    if init:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8") as out:
            json.dump(sheet, out, ensure_ascii=False, indent=2)
        return path, []
    data = records.read(path)
    if not isinstance(data, dict):
        return path, ["Missing review. Run with --init and complete the sheet."]
    issues = []
    if any(data.get(field) != sheet[field] for field in ("stage", "version", "source")):
        issues.append("Scene records or version changed. Recheck the affected threads in a new review.")
    groups = data.get("scenes")
    if not isinstance(groups, dict):
        return path, issues + ["Missing scene reviews"]
    if groups.keys() != sheet["scenes"].keys():
        issues.append("Review must cover every active scene exactly once.")
    for label, info, fields in [("Whole film", data.get("whole_film"), REVIEW_GLOBAL)] + [
            (name, groups.get(name), REVIEW_FIELDS) for name in sheet["scenes"]]:
        missing = [k for k in fields if not isinstance(info, dict) or
                   not isinstance(info.get(k), str) or info[k].strip().lower() in ("", "-", "todo", "tbd", "n/a")]
        if missing:
            issues.append(f"{label} needs " + ", ".join(missing))
        if fields == REVIEW_FIELDS and isinstance(info, dict) and info.get("decision") != "KEEP":
            issues.append(f"{label} requires a decision or follow-up on REWORK.")
    return path, issues


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--film", help="The film folder. Leave out for the chosen film")
    command = parser.add_subparsers(dest="command", required=True)
    command.add_parser("save", help="Save a scene record. Start from templates/scene-record.json").add_argument("record")
    command.add_parser("check", help="List open threads, missing reasons and shots without an example")
    command.add_parser("page", help="Make the page you can open").add_argument("--cut", help="The current cut, for one picture per shot")
    audit = command.add_parser("review", help="Check the orchestrator's whole-film review for every active scene")
    audit.add_argument("--stage", choices=("script", "cut"), required=True)
    audit.add_argument("--version", required=True)
    audit.add_argument("--init", action="store_true", help="Start a new local review without overwriting an existing one")
    args = parser.parse_args()
    film = films.current(args.film)
    if args.command == "save":
        print(save(film, json.loads(Path(args.record).read_text(encoding="utf-8"))))
    elif args.command == "review":
        path, issues = review(film, args.stage, args.version, args.init)
        print(path)
        if issues:
            print("\n".join(issues))
            sys.exit(1)
        print("Fill every scene before review." if args.init else "Review recorded for all active scenes. Creative judgment stays with the director.")
    elif args.command == "check":
        print("\n".join(holes(film)) or "Nothing open.")
    else:
        print(page(film, args.cut))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
