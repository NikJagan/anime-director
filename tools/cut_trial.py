"""Private one-change comparisons for logged cuts before a formal lesson exists.

Use 'prepare FILM BASELINE_ID VARIANT_ID --change ... --question ...'.
Show only the two media files and the question. After separate votes use
'record FILM TRIAL reviewer|director A|B|same --why ...' and 'report FILM TRIAL'.
'score FILM' shows how often reviewers matched the director, and where they missed.
No accounts, paid calls, promotions or writes to the learning rules.
"""
import argparse
from pathlib import Path
import re
import secrets
import shutil

import learn
import records


def directory(film, trial):
    if not re.fullmatch(r"T[0-9a-f-]+", trial):
        raise ValueError("Unknown trial id")
    folder = learn.home(film) / "trials" / trial
    if not folder.resolve().is_relative_to(Path(film).resolve()):
        raise ValueError("Keep trials inside the film folder")
    return folder


def media(film, item):
    output = item["output"]
    if not output:
        raise ValueError("Each result needs an output")
    path = (Path(film) / output["path"]).resolve()
    if not path.is_relative_to(Path(film).resolve()) or not path.is_file():
        raise ValueError("Use local film files")
    if path.suffix.lower() not in (".mp4", ".mov", ".webm", ".m4v"):
        raise ValueError("Use matching video exports")
    if not path.stat().st_size or learn.digest(path) != output["sha256"]:
        raise ValueError("Output empty or changed since logging")
    return path


def prepare(film, baseline, variant, change, question):
    if not question.strip() or not change.strip():
        raise ValueError("Describe one change and ask a neutral question")
    a, b = [learn.result(film, i) for i in (baseline, variant)]
    if a["stage"] != "cut" or b["stage"] != "cut" or not a["maker"]:
        raise ValueError("Use two logged cuts with a named maker")
    if any(a[k] != b[k] for k in ("shot", "maker", "brief", "rules")):
        raise ValueError("Use the same shot, maker, brief and rules")
    if a["director"] or b["director"]:
        raise ValueError("Use unjudged results")
    paths = [media(film, item) for item in (a, b)]
    if paths[0].suffix.lower() != paths[1].suffix.lower():
        raise ValueError("Use matching video exports")
    if a["output"]["sha256"] == b["output"]["sha256"]:
        raise ValueError("Identical outputs")
    trial = learn.new_id("T")
    folder = directory(film, trial)
    view = folder / "Watch"
    view.mkdir(parents=True, exist_ok=False)
    order = [0, 1]
    secrets.SystemRandom().shuffle(order)
    mapping = {}
    for letter, index in zip("AB", order):
        src = paths[index]
        dst = view / (letter + src.suffix.lower())
        shutil.copyfile(src, dst)
        item = (a, b)[index]
        if learn.digest(dst) != item["output"]["sha256"]:
            raise ValueError("Copy mismatch")
        mapping[letter] = {"id": item["id"], "file": dst.name, "sha256": item["output"]["sha256"]}
    (view / "Question.txt").write_text(question.strip() + "\n", encoding="utf-8")
    learn.write_new(folder / "key.json", {"trial": trial, "created": learn.now(), "change": change,
                    "baseline": baseline, "sides": mapping, "question": question})
    return view


def verified(folder):
    key = records.read(folder / "key.json")
    if not key:
        raise ValueError("Trial missing or incomplete")
    for side in key["sides"].values():
        path = folder / "Watch" / side["file"]
        if path.resolve().parent != (folder / "Watch").resolve() or learn.digest(path) != side["sha256"]:
            raise ValueError("Review copy changed")
    return key


def record(film, trial, role, choice, why):
    if role not in ("director", "reviewer") or choice not in ("A", "B", "same") or not why.strip():
        raise ValueError("A separate choice and reason are required")
    folder = directory(film, trial)
    verified(folder)
    learn.write_new(folder / (role + ".json"), {"choice": choice, "why": why, "time": learn.now()})
    return "Recorded " + role


def report(film, trial):
    folder = directory(film, trial)
    key = verified(folder)
    votes = [records.read(folder / (role + ".json")) for role in ("director", "reviewer")]
    if not all(votes):
        return "Waiting for separate director and reviewer decisions."
    winner = votes[0]["choice"]
    outcome = "same" if winner == "same" else ("baseline" if key["sides"][winner]["id"] == key["baseline"] else "variant")
    return (f"Change: {key['change']}\nDirector: {winner} ({outcome}) — {votes[0]['why']}\n"
            f"Reviewer: {votes[1]['choice']} — {votes[1]['why']}\n"
            f"Agreement: {winner == votes[1]['choice']}. Advisory only.")


def score(film):
    """How far to trust the reviewer, from finished trials only. Give it to a reviewer before a new trial."""
    rows, waiting, broken = [], 0, []
    for folder in sorted((learn.home(film) / "trials").glob("T*")):
        try:
            key = verified(folder)
        except (ValueError, OSError):
            broken.append(folder.name)
            continue
        votes = [records.read(folder / (role + ".json")) for role in ("director", "reviewer")]
        if not all(votes):
            waiting += 1
            continue
        rows.append((key, *votes))
    matched = sum(mine["choice"] == theirs["choice"] for _, mine, theirs in rows)
    lines = [f"Reviewer matched the director in {matched} of {len(rows)} finished trials. {waiting} still waiting."]
    if len(rows) < 10:
        lines.append("Too few to trust yet. The director judges every cut.")
    if broken:
        lines.append("Not counted, files missing or changed: " + ", ".join(broken))
    for key, mine, theirs in rows:
        same = mine["choice"] == theirs["choice"]
        lines += ["", f"{'Matched' if same else 'MISSED'}: {key['question']}", f"  Director {mine['choice']}: {mine['why']}"]
        if not same:
            lines.append(f"  Reviewer {theirs['choice']}: {theirs['why']}")
    return "\n".join(lines)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    actions = cli.add_subparsers(dest="action", required=True)
    for name, fn in [("prepare", prepare), ("record", record), ("report", report), ("score", score)]:
        p = actions.add_parser(name)
        p.set_defaults(fn=fn)
        p.add_argument("film", type=Path)
        if name == "prepare":
            p.add_argument("baseline")
            p.add_argument("variant")
            p.add_argument("--change", required=True)
            p.add_argument("--question", required=True)
        elif name != "score":
            p.add_argument("trial")
            if name == "record":
                p.add_argument("role", choices=["director", "reviewer"])
                p.add_argument("choice", choices=["A", "B", "same"])
                p.add_argument("--why", required=True)
    params = vars(cli.parse_args())
    params.pop("action")
    fn = params.pop("fn")
    try:
        print(fn(**params))
    except (ValueError, OSError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
