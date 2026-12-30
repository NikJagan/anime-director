"""The learning loop: log every result, test a lesson on fresh shots, keep it only if it wins.

Results, reactions and lessons live in the film folder, under Learning/. Only counts and general wording
ever reach the toolkit (team/lessons.local.json, which Git leaves alone). Nothing here can approve money, change a pass mark or edit a prompt.
"""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import random
import re
import secrets
import shutil
import subprocess
import sys

import records

ROOT = Path(__file__).resolve().parents[1]
SHARED = ROOT / "team/lessons.local.json"
# "team" is for lessons about how the agents and the order of work are set up.
STAGES = [item["name"] for item in json.loads((ROOT / "team/pipeline.json").read_text(encoding="utf-8"))["stages"]] + ["team"]
CHECKS = ("identity", "line", "acting", "staging", "timing", "sound", "story")
REACTIONS = ("love", "keep", "fix", "reject")
PER_STAGE, WORDS, WINS = 5, 30, 3
SHARED_WINS, SHARED_LOSSES, SHARED_FILMS = 6, 1, 2


LAST = datetime.datetime.min.replace(tzinfo=datetime.timezone.utc)


def now():
    return datetime.datetime.now().astimezone().isoformat()


def new_id(letter):
    """Ids sort in the order they were made, also within one tick of a slow clock. The latest reaction must win."""
    global LAST
    LAST = max(datetime.datetime.now(datetime.timezone.utc), LAST + datetime.timedelta(microseconds=1))
    return letter + LAST.strftime("%y%m%d-%H%M%S-%f-") + secrets.token_hex(2)


def home(film):
    if not Path(film).is_dir():
        raise ValueError("No film folder at " + str(film))
    return Path(film) / "Learning"


def write_new(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:  # Records are never rewritten.
        handle.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    return data


def read_all(folder):
    return [json.loads(path.read_text(encoding="utf-8")) for path in sorted(folder.glob("*.json"))]


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def place(film, path):
    """Inside the film, keep the path from the film folder, so records still work after it moves."""
    path, base = Path(path).resolve(), Path(film).resolve()
    return path.relative_to(base).as_posix() if path.is_relative_to(base) else str(path)


def toolkit_version():
    try:
        done = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True)
    except OSError:  # Git is not installed.
        return None
    return done.stdout.strip() or None


# Results and reactions

def log(film, stage, shot, brief, output=None, inputs=(), maker=None, rules=(), cost=None, checks=None,
        worked=None, failed=None, guess=None):
    if stage not in STAGES:
        raise ValueError("Stage is one of: " + ", ".join(STAGES))
    checks = checks or {}
    if any(name not in CHECKS or verdict not in ("ok", "fail") for name, verdict in checks.items()):
        raise ValueError("Checks look like identity=ok line=fail. Names: " + ", ".join(CHECKS))
    known = {item["id"] for item in lessons(film)} | {item["id"] for item in shared()}
    if set(rules) - known:
        raise ValueError("Unknown lesson: " + ", ".join(sorted(set(rules) - known)))
    item = {"id": new_id("R"), "time": now(), "stage": stage, "shot": shot, "brief": brief, "maker": maker,
            "input": [{"path": place(film, path), "sha256": digest(path)} for path in inputs],
            "output": {"path": place(film, output), "sha256": digest(output)} if output else None,
            "rules": list(rules), "toolkit": toolkit_version(), "cost": cost, "checks": checks,
            "worked": worked, "failed": failed, "guess": guess}
    return write_new(home(film) / f"results/{item['id']}.json", item)


def react(film, result_id, reaction, words):
    if reaction not in REACTIONS:
        raise ValueError("Reaction is one of: " + ", ".join(REACTIONS))
    if not words.strip():
        raise ValueError("Copy the director's own words.")
    result(film, result_id)
    item = {"id": new_id("D"), "time": now(), "result": result_id, "reaction": reaction, "words": words}
    return write_new(home(film) / f"reactions/{item['id']}.json", item)


def results(film):
    """Every result, with the director's latest reaction. No reaction means none, never approval."""
    items = read_all(home(film) / "results")
    latest = {item["result"]: item for item in read_all(home(film) / "reactions")}
    for item in items:
        item["director"] = latest.get(item["id"])
    return items


def result(film, result_id):
    for item in results(film):
        if item["id"] == result_id:
            return item
    raise ValueError("No result " + result_id)


# Lessons

def lessons(film):
    return records.read(home(film) / "lessons.json", [])


def changing(film):
    return records.change(home(film) / "lessons.json", [])


def shared():
    return records.read(SHARED, {"lessons": []})["lessons"]


def find(items, lesson_id):
    for item in items:
        if item["id"] == lesson_id:
            return item
    raise ValueError("No lesson " + lesson_id)


def candidate(film, stage, when, do, cases, model=None):
    if stage not in STAGES:
        raise ValueError("Stage is one of: " + ", ".join(STAGES))
    if len((when + " " + do).split()) > WORDS:
        raise ValueError(f"One situation and one action, {WORDS} words at most.")
    if len({result(film, case)["shot"] for case in cases}) < 2:
        raise ValueError("One case is only logged. A lesson needs the same thing in two different shots.")
    item = {"id": new_id("L"), "stage": stage, "status": "trial", "when": when, "do": do, "from": list(cases),
            "model": model, "made": now(), "approved": None, "retired": None}
    with changing(film) as items:
        items.append(item)
    return item


def pair(film, lesson_id, with_id, without_id):
    """Show two results side by side without saying which one used the lesson."""
    lesson = find(lessons(film), lesson_id)
    sides = {"with": result(film, with_id), "without": result(film, without_id)}
    if lesson["status"] == "retired":
        raise ValueError("A retired lesson needs no comparison.")
    if lesson_id not in sides["with"]["rules"] or lesson_id in sides["without"]["rules"]:
        raise ValueError("The first result must have used this lesson and the second must not.")
    new, old = sides["with"], sides["without"]
    if new["shot"] != old["shot"] or new["maker"] != old["maker"] or not new["maker"]:
        raise ValueError("Compare the same shot from the same named maker. Change only the lesson.")
    if {new["stage"], old["stage"]} != {lesson["stage"]} or set(new["rules"]) - {lesson_id} != set(old["rules"]):
        raise ValueError("Both must come from this lesson's stage and use the same other lessons.")
    used = set(lesson["from"]) | {side for item in pairs(film) for side in item["sides"].values()}
    if used & {with_id, without_id}:
        raise ValueError("Use fresh results. These were already used for this or another comparison.")
    if {item["result"] for item in read_all(home(film) / "reactions")} & {with_id, without_id}:
        raise ValueError("The director has already judged one of these, so the choice would not be blind. Make two fresh takes.")
    if not all(item["output"] for item in sides.values()):
        raise ValueError("Both results need an output file.")
    for item in sides.values():
        path = Path(film) / item["output"]["path"]
        if not path.is_file() or digest(path) != item["output"]["sha256"]:
            raise ValueError(f"{path.name} is gone or changed since it was logged. Save each take under its own name.")
    order = ["with", "without"]
    random.SystemRandom().shuffle(order)
    item = {"id": new_id("P"), "time": now(), "lesson": lesson_id, "shot": sides["with"]["shot"],
            "sides": {letter: sides[kind]["id"] for letter, kind in zip("AB", order)}}
    folder = home(film) / "compare" / item["id"]
    folder.mkdir(parents=True)
    for letter, kind in zip("AB", order):
        source = Path(film) / sides[kind]["output"]["path"]
        shutil.copyfile(source, folder / (letter + source.suffix))
    write_new(home(film) / f"pairs/{item['id']}.json", item)
    return item["id"], folder


def pick(film, pair_id, choice, words):
    if choice not in ("A", "B", "same"):
        raise ValueError("The director picks A, B or same.")
    if not words.strip():
        raise ValueError("Copy the director's own words.")
    if pair_id not in {item["id"] for item in pairs(film)}:
        raise ValueError("No comparison " + pair_id)
    write_new(home(film) / f"picks/{pair_id}.json", {"pair": pair_id, "choice": choice, "words": words, "time": now()})
    lesson_id = next(item["lesson"] for item in pairs(film) if item["id"] == pair_id)
    wins, losses, ties, _ = score(film, lesson_id)
    with changing(film) as items:
        lesson = find(items, lesson_id)
        if lesson["status"] == "trial" and (losses or ties >= 3):
            lesson["status"], lesson["retired"] = "retired", {"at": now(), "why": "lost a comparison" if losses else "three ties"}
    return lesson


def pairs(film):
    picks = {item["pair"]: item for item in read_all(home(film) / "picks")}
    items = read_all(home(film) / "pairs")
    for item in items:
        item["pick"] = picks.get(item["id"])
    return items


def score(film, lesson_id):
    wins = losses = ties = 0
    shots = set()
    for item in pairs(film):
        if item["lesson"] != lesson_id or not item["pick"]:
            continue
        choice = item["pick"]["choice"]
        if choice == "same":
            ties += 1
        elif lesson_id in result(film, item["sides"][choice])["rules"]:
            wins += 1
            shots.add(item["shot"])
        else:
            losses += 1
    return wins, losses, ties, len(shots)


def approve(film, words, lesson_id=None, stage=None, when=None, do=None):
    """Turn a tested lesson into a film rule, or save something the director says always applies."""
    if not words.strip():
        raise ValueError("Copy the director's own words. Only the director makes a rule.")
    with changing(film) as items:
        return promote(film, items, words, lesson_id, stage, when, do)


def promote(film, items, words, lesson_id, stage, when, do):
    if lesson_id:
        lesson = find(items, lesson_id)
        wins, losses, _, shots = score(film, lesson_id)
        if lesson["status"] != "trial" or wins < WINS or losses or shots < 2:
            raise ValueError(f"Not ready: {wins} wins, {losses} losses, {shots} shots. It needs {WINS} wins, no loss and two shots.")
    else:
        if stage not in STAGES or not when or not do:
            raise ValueError("A standing wish needs --stage, --when and --do.")
        if len((when + " " + do).split()) > WORDS:
            raise ValueError(f"One situation and one action, {WORDS} words at most.")
        lesson = {"id": new_id("L"), "stage": stage, "when": when, "do": do, "from": [], "model": None,
                  "made": now(), "retired": None}
        items.append(lesson)
    active = [item for item in items if item["status"] == "rule" and item["stage"] == lesson["stage"]] if lesson_id else \
             [item for item in items if item.get("status") == "rule" and item["stage"] == stage]
    if len(active) >= PER_STAGE:
        raise ValueError(f"This stage already has {PER_STAGE} rules. Retire one first: " + ", ".join(item["id"] for item in active))
    lesson["status"], lesson["approved"] = "rule", {"at": now(), "words": words}
    return lesson


def retire(film, lesson_id, why):
    with changing(film) as items:
        lesson = find(items, lesson_id)
        lesson["status"], lesson["retired"] = "retired", {"at": now(), "why": why}


def film_key(film):
    """A random name for this film that stays the same when its folder moves."""
    path = home(film) / "film-id.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    with records.locked(path):
        if not path.is_file():
            path.write_text(secrets.token_hex(6) + "\n", encoding="utf-8")
        return path.read_text(encoding="utf-8").strip()


def share(film, lesson_id, when, do):
    """Offer a film rule to the toolkit in general words. It stays on trial there until two films agree."""
    lesson = find(lessons(film), lesson_id)
    wins, losses, _, _ = score(film, lesson_id)
    if lesson["status"] != "rule" or wins < WINS:
        raise ValueError("Only a tested film rule can be shared. A personal wish stays with its film.")
    text = when + " " + do
    title = {word.lower() for word in re.findall(r"[^\W\d_]{4,}", Path(film).resolve().name)}
    names = [word for word in text.split() if len(word) > 1 and word[0].isupper()]
    if re.search(r"[\\/@]|\.\w{2,4}\b|[RLPD]\d{6}-", text) or names or title & {word.lower() for word in re.findall(r"\w+", text)}:
        raise ValueError("Use general words in small letters: no names, titles, file paths or record numbers.")
    if len(text.split()) > WORDS:
        raise ValueError(f"{WORDS} words at most.")
    key, empty = film_key(film), {"about": "Lessons that held up in more than one film. Counts only, never film material.", "lessons": []}
    with records.change(SHARED, empty) as data:
        return add_shared(data, key, lesson, when, do, wins, losses)


def add_shared(data, key, lesson, when, do, wins, losses):
    item = next((item for item in data["lessons"] if (item["stage"], item["when"], item["do"]) == (lesson["stage"], when, do)), None)
    if not item:
        item = {"id": new_id("T"), "stage": lesson["stage"], "status": "trial", "when": when, "do": do, "films": {}}
        data["lessons"].append(item)
    item["films"][key] = {"wins": wins, "losses": losses}
    total = [sum(film[kind] for film in item["films"].values()) for kind in ("wins", "losses")]
    ready = total[0] >= SHARED_WINS and total[1] <= SHARED_LOSSES and len(item["films"]) >= SHARED_FILMS
    others = [one for one in data["lessons"] if one is not item and one["status"] == "rule" and one["stage"] == item["stage"]]
    item["status"] = "rule" if ready and len(others) < PER_STAGE else "trial"
    return item


def active(film, stage):
    own = [item for item in lessons(film) if item["status"] == "rule" and item["stage"] in (stage, "team")]
    return own + [item for item in shared() if item["status"] == "rule" and item["stage"] in (stage, "team")]


def review(film):
    """What the end-of-scene review should look at. It proposes nothing by itself."""
    items, lines = results(film), []
    waiting = [item for item in items if not item["director"]]
    lines.append(f"{len(items)} results, {len(waiting)} without the director's reaction.")
    shots = {}
    for item in items:
        shots.setdefault((item["stage"], item["shot"]), []).append(item)
    kept = [takes for takes in shots.values() if any(take["director"] and take["director"]["reaction"] in ("love", "keep") for take in takes)]
    if kept:
        first = sum(bool(takes[0]["director"]) and takes[0]["director"]["reaction"] in ("love", "keep") for takes in kept)
        lines.append(f"First take kept in {first} of {len(kept)} finished shots. {sum(map(len, kept)) / len(kept):.1f} takes per kept shot.")
    faults = {}
    for item in items:
        for name, verdict in item["checks"].items():
            if verdict == "fail":
                faults.setdefault((item["stage"], name), {}).setdefault(item["shot"], []).append(item["id"])
    for (stage, name), found in sorted(faults.items()):
        if len(found) > 1:
            lines.append(f"Same fault in {len(found)} shots: {name} at {stage}. Look at " + ", ".join(ids[0] for ids in found.values()))
    for lesson in lessons(film):
        wins, losses, ties, count = score(film, lesson["id"])
        text = f"{lesson['id']} {lesson['status']}: when {lesson['when']}, {lesson['do']}"
        if lesson["status"] == "trial":
            ready = wins >= WINS and not losses and count > 1
            lines.append(f"{text} ({wins} wins, {ties} ties)" + (" Ready for the director." if ready else ""))
        elif lesson["status"] == "rule":
            used = [item for item in items if lesson["id"] in item["rules"]]
            bad = sum(bool(item["director"]) and item["director"]["reaction"] in ("fix", "reject") for item in used[-5:])
            since = len([item for item in items if item["time"] > (used[-1]["time"] if used else lesson["approved"]["at"])])
            if losses:
                lines.append(text + " Lost a comparison since it became a rule. Retire it?")
            elif bad >= 2 or since >= 30:
                lines.append(text + (" Two bad results in its last five uses. Retire it?" if bad >= 2 else " Unused for 30 results. Retire it?"))
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    command = parser.add_subparsers(dest="command", required=True)

    def add(name, text):
        item = command.add_parser(name, help=text)
        item.add_argument("film")
        return item
    item = add("rules", "Rules to read before working on a stage")
    item.add_argument("stage", choices=STAGES)
    item = add("log", "Record one result")
    item.add_argument("--stage", required=True, choices=STAGES)
    item.add_argument("--shot", required=True)
    item.add_argument("--brief", required=True, help="The one thing it had to achieve")
    item.add_argument("--output")
    item.add_argument("--input", nargs="*", default=[])
    item.add_argument("--maker", help="App, model and version")
    item.add_argument("--rules", nargs="*", default=[], help="Lesson ids that were used")
    item.add_argument("--cost")
    item.add_argument("--checks", nargs="*", default=[], help="identity=ok line=fail")
    for name in ("worked", "failed", "guess"):
        item.add_argument("--" + name)
    item = add("react", "Save what the director said about a result")
    item.add_argument("result")
    item.add_argument("reaction", choices=REACTIONS)
    item.add_argument("--words", required=True)
    item = add("candidate", "Suggest a lesson from two or more shots")
    item.add_argument("--stage", required=True, choices=STAGES)
    item.add_argument("--when", required=True)
    item.add_argument("--do", required=True)
    item.add_argument("--from", dest="cases", nargs="+", required=True)
    item = add("pair", "Prepare a comparison that hides which side is new")
    item.add_argument("lesson")
    item.add_argument("with_id")
    item.add_argument("without_id")
    item = add("pick", "Save the director's choice")
    item.add_argument("pair")
    item.add_argument("choice", choices=("A", "B", "same"))
    item.add_argument("--words", required=True)
    item = add("approve", "Make a tested lesson a rule, or save a standing wish")
    item.add_argument("lesson", nargs="?")
    item.add_argument("--stage", choices=STAGES)
    item.add_argument("--when")
    item.add_argument("--do")
    item.add_argument("--words", required=True)
    item = add("retire", "Stop using a lesson")
    item.add_argument("lesson")
    item.add_argument("--why", required=True)
    item = add("share", "Offer a tested rule to the toolkit in general words")
    item.add_argument("lesson")
    item.add_argument("--when", required=True)
    item.add_argument("--do", required=True)
    add("review", "What to look at when a scene ends or after ten results")
    args = parser.parse_args()
    film, name = args.film, args.command
    if name == "rules":
        found = active(film, args.stage)
        print("\n".join(f"{item['id']}: when {item['when']}, {item['do']}" for item in found) or "No learned rules for this stage yet.")
    elif name == "log":
        checks = dict(one.split("=", 1) for one in args.checks)
        print("Logged " + log(film, args.stage, args.shot, args.brief, args.output, args.input, args.maker, args.rules, args.cost,
                              checks, args.worked, args.failed, args.guess)["id"])
    elif name == "react":
        react(film, args.result, args.reaction, args.words)
        print("Saved.")
    elif name == "candidate":
        print("On trial: " + candidate(film, args.stage, args.when, args.do, args.cases)["id"])
    elif name == "pair":
        pair_id, folder = pair(film, args.lesson, args.with_id, args.without_id)
        print(f"{pair_id}\nShow the director A and B from {folder}. Don't say which is new.")
    elif name == "pick":
        lesson = pick(film, args.pair, args.choice, args.words)
        print(f"Saved. {lesson['id']} is {lesson['status']}: {score(film, lesson['id'])[0]} wins.")
    elif name == "approve":
        print("Rule: " + approve(film, args.words, args.lesson, args.stage, args.when, args.do)["id"])
    elif name == "retire":
        retire(film, args.lesson, args.why)
        print("Retired.")
    elif name == "share":
        item = share(film, args.lesson, args.when, args.do)
        print(f"{item['id']} is on {item['status']} in the toolkit, from {len(item['films'])} film(s).\n"
              f"This text goes into the toolkit: when {item['when']}, {item['do']}\nCheck with the director that it names nobody.")
    else:
        print(review(film))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
