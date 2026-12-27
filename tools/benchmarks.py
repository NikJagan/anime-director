"""Benchmarks: the film's own clips that the director called good, kept with everything needed to make their equal.

A card holds the prompt, references, settings and the time each beat was asked for and really got. Cards live in the film
folder, under Benchmarks/. A card is only a suggestion until the director says yes in their own words.
"""
import argparse
import json
from pathlib import Path
import sys

import film as films
import learn
import records
import studio

FOLDER = "Benchmarks"
NEEDED = ("scene", "beat", "clip", "from", "to", "prompt", "references", "settings", "timing", "works", "avoid")


def span(value, where):
    if value is None:
        return
    if not (isinstance(value, list) and len(value) == 2 and all(isinstance(one, (int, float)) for one in value) and 0 <= value[0] <= value[1]):
        raise ValueError(f"{where} needs a start and an end in seconds, or null when nobody asked for a time")


def check(film, card):
    missing = [name for name in NEEDED if name not in card]
    if missing:
        raise ValueError("The card still needs: " + ", ".join(missing))
    if card["scene"] not in studio.SCENES:
        raise ValueError("Scene is one of: " + ", ".join(studio.SCENES))
    if not str(card["beat"]).strip() or not card["works"] or not card["timing"]:
        raise ValueError("Name the beat, at least one timed part and at least one reason it works.")
    span([card["from"], card["to"]], "from and to")
    for part in card["timing"]:
        if not part.get("part") or part.get("got") is None:
            raise ValueError("Each timed part needs a name and the time it really got.")
        span(part.get("asked"), f"{part['part']}, asked")
        span(part["got"], f"{part['part']}, got")
    for name in [card["clip"], card["prompt"], *card["references"]]:
        if not (Path(film) / name).is_file():
            raise ValueError("No file in the film folder at " + str(name))


def add(film, card, by):
    check(film, card)
    files = {name: learn.digest(Path(film) / name) for name in [card["clip"], card["prompt"], *card["references"]]}
    item = {"id": learn.new_id("B"), "time": learn.now(), "by": by, **{name: card[name] for name in NEEDED}, "files": files}
    learn.write_new(Path(film) / FOLDER / "cards" / f"{item['id']}.json", item)
    page(film)
    return item


def decide(film, card_id, answer, words):
    if card_id not in {item["id"] for item in learn.read_all(Path(film) / FOLDER / "cards")}:
        raise ValueError("No card " + card_id)
    if not words.strip():
        raise ValueError("Copy the director's own words.")
    item = {"id": learn.new_id("D"), "time": learn.now(), "card": card_id, "answer": answer, "words": words}
    learn.write_new(Path(film) / FOLDER / "decisions" / f"{item['id']}.json", item)
    page(film)
    return item


def cards(film, scene=None, beat=None):
    """Approved cards first. `status` is approved, suggested or retired, by the director's latest answer."""
    said = {item["card"]: item for item in learn.read_all(Path(film) / FOLDER / "decisions")}
    items = []
    for item in learn.read_all(Path(film) / FOLDER / "cards"):
        answer = said.get(item["id"])
        item.update(status={"approve": "approved", "retire": "retired"}[answer["answer"]] if answer else "suggested", words=answer and answer["words"])
        if (not scene or item["scene"] == scene) and (not beat or beat.casefold() in item["beat"].casefold()):
            items.append(item)
    return sorted(items, key=lambda item: ("approved", "suggested", "retired").index(item["status"]))


def gaps(film):
    done = {item["scene"] for item in cards(film) if item["status"] == "approved"}
    return [scene for scene in studio.SCENES if scene not in done]


def changed(film, item):
    return [name for name, digest in item["files"].items() if not (Path(film) / name).is_file() or learn.digest(Path(film) / name) != digest]


def show(film, item):
    length = lambda pair: "no time given" if not pair else f"at {pair[0]:g}" if pair[0] == pair[1] else f"{pair[1] - pair[0]:.2f}"  # A contact is one moment.
    link = lambda name: f"[{Path(name).name}](<../{name}>)"
    lines = [f"### {item['beat']}", ""]
    if item["status"] == "approved":
        lines.append(f"**Approved.** The director: “{item['words']}”")
    else:
        lines.append(f"**{item['status'].capitalize()}, not a benchmark.** " + ("Waiting for the director's yes." if item["status"] == "suggested" else f"“{item['words']}”"))
    lines += ["", f"{link(item['clip'])}, {item['from']:g} to {item['to']:g} s · prompt {link(item['prompt'])}"
              + (" · references " + ", ".join(link(name) for name in item["references"]) if item["references"] else ""),
              "", "Settings: " + ", ".join(f"{name} {value}" for name, value in item["settings"].items()), "",
              "| Part | Asked, s | Got, s | Got at |", "|---|---|---|---|"]
    lines += [f"| {part['part']} | {length(part.get('asked'))} | {length(part['got'])} | {part['got'][0]:.2f} to {part['got'][1]:.2f} |" for part in item["timing"]]
    lines += ["", "Why it works:", *[f"- {text}" for text in item["works"]]]
    lines += ["", "Don't copy:", *[f"- {text}" for text in item["avoid"]]] if item["avoid"] else []
    moved = changed(film, item)
    lines += ["", "**Files changed since this card was made:** " + ", ".join(moved)] if moved else []
    return "\n".join(lines + ["", f"`{item['id']}`", ""])


def page(film):
    lines = ["# Benchmarks", "", "Made by `tools/benchmarks.py`. Don't edit it by hand. Only cards marked Approved are the target for new work.", ""]
    empty, items = gaps(film), cards(film)
    lines += ["**No approved example yet for:** " + ", ".join(name.replace("-", " ") for name in empty), ""] if empty else []
    for scene in studio.SCENES:
        found = [item for item in items if item["scene"] == scene and item["status"] != "retired"]
        lines += [f"## {scene.replace('-', ' ').capitalize()}", "", *[show(film, item) for item in found]] if found else []
    target = Path(film) / FOLDER / "Benchmarks.md"
    with records.locked(target):
        target.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8", newline="\n")
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--film", help="The film folder. Leave out for the chosen film")
    command = parser.add_subparsers(dest="command", required=True)
    item = command.add_parser("find", help="Read this before a script, shot list or prompt")
    item.add_argument("--scene", choices=list(studio.SCENES))
    item.add_argument("--beat", help="A word from the beat, such as dodge")
    item = command.add_parser("add", help="Suggest a clip. Start from templates/benchmark.json")
    item.add_argument("card")
    item.add_argument("--by", required=True)
    for name, text in (("approve", "The director calls it a benchmark"), ("retire", "The director takes it off the list")):
        item = command.add_parser(name, help=text)
        item.add_argument("id")
        item.add_argument("--words", required=True, help="Their exact words")
    args = parser.parse_args()
    film = films.current(args.film)
    if args.command == "find":
        found = [item for item in cards(film, args.scene, args.beat) if item["status"] != "retired"]
        print("\n".join(show(film, item) for item in found) or "No card for that yet. Say so in your work, and don't call anything else a benchmark.")
        if gaps(film):
            print("No approved example yet for: " + ", ".join(gaps(film)))
    elif args.command == "add":
        print(add(film, json.loads(Path(args.card).read_text(encoding="utf-8")), args.by)["id"])
    else:
        print(decide(film, args.id, args.command, args.words)["id"])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
