"""Shot references: which real anime or manga moment a shot starts from, what we take, and where ours departs.

Records live in the film folder, under Shot references/. One file each, so several agents can add at the same time.
Pictures from other people's work stay in that folder as private study. Take the technique, never trace a panel.
"""
import argparse
from pathlib import Path
import re
import sys

import blockout
import film as films
import learn
import records

FOLDER = "Shot references"
KINDS = ("anime", "manga", "film", "footage", "own")  # Only the first two can start a shot.
TAKES = ("framing", "timing", "pose", "acting", "light", "colour", "effect", "choreography", "cut", "background")


def key(shot):
    return re.sub(r"\s+", " ", shot).strip().casefold()


def everything(film):
    return learn.read_all(Path(film) / FOLDER / "records")


def of(film, shot=None):
    """Records in use. A dropped one stays on disk but no longer counts."""
    items = everything(film)
    gone = {item["drops"] for item in items if item["type"] == "drop"}
    return [item for item in items if item["type"] != "drop" and item["id"] not in gone and (shot is None or key(item["shot"]) == key(shot))]


def save(film, item):
    item = {"id": learn.new_id("S"), "time": learn.now(), **item}
    learn.write_new(Path(film) / FOLDER / "records" / f"{item['id']}.json", item)
    page(film)
    return item


def add(film, shot, kind, title, where, link, takes, change, by, checked=None, picture=None):
    if kind not in KINDS:
        raise ValueError("Kind is one of: " + ", ".join(KINDS))
    for name, value in (("shot", shot), ("title", title), ("where", where), ("change", change), ("by", by)):
        if not (value or "").strip():
            raise ValueError(f"Fill in {name}.")
    if not takes or set(takes) - set(TAKES) or not all(value.strip() for value in takes.values()):
        raise ValueError('Say what we take, such as framing="low, from behind the knee". Choose from ' + ", ".join(TAKES))
    if kind != "own" and not re.match(r"https?://\S+$", link or ""):
        raise ValueError("Give the link where you saw it.")
    if picture and not Path(picture).is_file():
        raise ValueError("No picture at " + str(picture))
    return save(film, {"type": "reference", "shot": shot.strip(), "kind": kind, "title": title, "where": where, "link": link, "takes": takes,
                       "change": change, "checked": (checked or "").strip() or None, "picture": learn.place(film, picture) if picture else None, "by": by})


def waive(film, shot, words):
    """The director can let a shot go ahead without one. Their own words are kept."""
    if not words.strip():
        raise ValueError("Copy the director's own words.")
    return save(film, {"type": "waived", "shot": shot.strip(), "words": words})


def drop(film, record_id, why):
    if record_id not in {item["id"] for item in of(film)}:
        raise ValueError("No reference " + record_id)
    return save(film, {"type": "drop", "drops": record_id, "why": why})


def problem(film, shot):
    """None when the shot may be drawn, else what is missing."""
    items = of(film, shot)
    if any(item["type"] == "waived" for item in items):
        return None
    outside = [item for item in items if item["kind"] in ("anime", "manga")]
    if not outside:
        return "no anime or manga reference" + (" (only other kinds)" if items else "")
    return None if any(item["checked"] for item in outside) else "nobody has checked the reference against the actual still"


def shots(path):
    """Shot names from every table of a shot list (.md), each name once, or from a 3D scene (.json)."""
    path = Path(path)
    if path.suffix == ".json":
        return [beat["name"] for beat in blockout.load(path)["beats"]]
    rows, inside = [], False
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")] if line.strip().startswith("|") else []
        if not cells:
            inside = False
        elif cells[0].strip("* ").lower() == "shot":
            inside = True
        elif inside and cells[0] and not re.fullmatch(r":?-+:?", cells[0]):
            rows.append(cells[0].strip("* "))
    rows = list(dict.fromkeys(rows))
    if not rows:
        raise ValueError(f"No shots found in {path.name}. Add a named row under the Shot column before checking references.")
    return rows


def check(film, names):
    return [(name, trouble) for name in names if (trouble := problem(film, name))]


def page(film):
    """One readable page, made again after each change."""
    lines = ["# Shot references", "", "Made by `tools/references.py`. Don't edit it by hand. Private study material: we take technique, never a traced panel.", ""]
    groups = {}
    for item in of(film):
        groups.setdefault(key(item["shot"]), []).append(item)
    for items in groups.values():
        lines += [f"## {items[0]['shot']}", ""]
        for item in items:
            if item["type"] == "waived":
                lines += [f"Goes ahead without one. The director: “{item['words']}”", ""]
                continue
            name = f"{item['title']}, {item['where']}"
            lines += [f"**{item['kind'].capitalize()}: " + (f"[{name}]({item['link']})" if item["link"] else name) + "**" + ("" if item["checked"] else " · not checked against the still yet"), ""]
            lines += [f"- {what.capitalize()}: {text}" for what, text in item["takes"].items()]
            lines += [f"- Ours differs: {item['change']}"] + ([f"- Checked: {item['checked']}"] if item["checked"] else []) + ([f"- [Picture](<../{item['picture']}>)"] if item["picture"] else []) + [f"- Added by {item['by']}, `{item['id']}`", ""]
        trouble = problem(film, items[0]["shot"])
        lines += [f"**Can't be drawn yet: {trouble}.**", ""] if trouble else []
    target = Path(film) / FOLDER / "Shot references.md"
    with records.locked(target):
        target.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8", newline="\n")
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--film", help="The film folder. Leave out for the chosen film")
    command = parser.add_subparsers(dest="command", required=True)
    item = command.add_parser("add", help="Record one reference for one shot")
    item.add_argument("shot", help="The shot's name, as in the shot list or 3D scene")
    item.add_argument("--kind", choices=KINDS, required=True)
    item.add_argument("--title", required=True)
    item.add_argument("--where", required=True, help="Episode and time, or chapter and page")
    item.add_argument("--link", help="Where you saw it")
    item.add_argument("--take", action="append", default=[], metavar="WHAT=TEXT", help="What we take: " + ", ".join(TAKES))
    item.add_argument("--change", required=True, help="Where ours departs from it")
    item.add_argument("--checked", metavar="WHAT YOU SAW", help="Only after opening the actual still, clip or page: what is in it, and whether the "
                      "episode or page number matches. Leave out if you only read about it")
    item.add_argument("--picture", help="A frame or panel saved in the film folder")
    item.add_argument("--by", required=True)
    item = command.add_parser("check", help="List shots without a usable reference")
    item.add_argument("shots", nargs="+", help="A shot list (.md), a 3D scene (.json) or shot names")
    item = command.add_parser("waive", help="The director lets a shot go ahead without one")
    item.add_argument("shot")
    item.add_argument("--words", required=True)
    item = command.add_parser("drop", help="Take a wrong reference out of use")
    item.add_argument("id")
    item.add_argument("--why", required=True)
    command.add_parser("page", help="Make the readable page again")
    args = parser.parse_args()
    film = films.current(args.film)
    if args.command == "add":
        takes = dict(part.split("=", 1) if "=" in part else (part, "") for part in args.take)
        print(add(film, args.shot, args.kind, args.title, args.where, args.link, takes, args.change, args.by, args.checked, args.picture)["id"])
    elif args.command == "check":
        names = [name for item in args.shots for name in (shots(item) if Path(item).is_file() else [item])]
        found = check(film, names)
        print("\n".join(f"{name}: {trouble}" for name, trouble in found) or f"All {len(names)} shots have a reference.")
        if found:
            sys.exit(f"{len(found)} of {len(names)} shots can't be drawn yet.")
    elif args.command == "waive":
        print(waive(film, args.shot, args.words)["id"])
    elif args.command == "drop":
        print(drop(film, args.id, args.why)["id"])
    else:
        print(page(film))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
