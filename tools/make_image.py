"""Make one reviewed picture through Codex, ChatGPT or the OpenAI API.

A package is a folder with prompt.txt and a refs folder. References are sent in filename order.
Nothing is sent until a style reviewer and a production supervisor have passed that exact package.
"""
import hashlib
import argparse
import base64
import datetime
import json
import mimetypes
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import urllib.error
import urllib.request
import uuid

import codex_cli
import film
import learn
import records
import references
import spend
import studio

REVIEWERS = ("style-reviewer", "production-supervisor")
PICTURES = {".png", ".jpg", ".jpeg", ".webp"}
NO_KEY = "Set OPENAI_API_KEY in your environment. Never save it in the film or this toolkit."


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def read(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def package(folder):
    folder = Path(folder).resolve()
    if folder == studio.ROOT or studio.ROOT in folder.parents:
        raise ValueError("Keep film material outside this toolkit. Give the full path to a folder inside your film.")
    prompt = folder / "prompt.txt"
    if not prompt.is_file() or not prompt.read_text(encoding="utf-8").strip():
        raise ValueError(f"Write the prompt in {prompt}")
    refs = folder / "refs"
    images = sorted((item for item in refs.iterdir() if item.suffix.lower() in PICTURES),
                    key=lambda item: item.name.lower()) if refs.is_dir() else []
    if len(images) > 16:
        raise ValueError("Use at most 16 references.")
    settings = folder / "settings.json"
    if not settings.is_file():
        write(settings, {"size": "1536x864", "quality": "high", "for": "shot", "shot": folder.name, "brief": "", "rules": [], "studio": studio.prompt_notes()})
    return folder, prompt, images, studio.stamp([prompt, settings, *images])


def cleared(folder, digest, stage, maker=None):
    """What is still missing. The maker's own app can't be the only judge of a finished picture."""
    reviews = read(folder / "reviews.json", [])
    latest = {item["role"]: item for item in reviews if item["digest"] == digest and item["stage"] == stage}
    missing = [role for role in REVIEWERS if role not in latest or latest[role]["verdict"] != "PASS"]
    if not missing and maker == "codex" and all("codex" in item["by"].lower() for item in latest.values()):
        missing = ["one reviewer outside Codex (without Codex in --by)"]
    if not missing and studio.judges(latest.values()) != 2:
        missing = ["two different reviewer identities"]
    return missing


def maker_of(take):
    return read(take.with_suffix(".json"), {}).get("backend")


def new_take(folder, record):
    """Claim the next free name, also when two runs start together."""
    number = 1
    while True:
        target = folder / f"take-{number:02}.png"
        number += 1
        if any(target.with_suffix(end).exists() for end in PICTURES):
            continue
        try:
            with target.with_suffix(".json").open("x", encoding="utf-8") as handle:
                handle.write(json.dumps(record, ensure_ascii=False, indent=2) + "\n")
            return target
        except FileExistsError:
            continue


def check_settings(folder):
    """Find mistakes before an approval or a picture is used up."""
    settings = read(folder / "settings.json", {})
    for name in ("size", "quality"):
        if not settings.get(name):
            raise ValueError(f"Add {name} to {folder / 'settings.json'}")
    known, home = {item["id"] for item in learn.shared()}, film_of(folder)
    if not home:
        raise ValueError("Put the picture package inside a film first. See tools/film.py use.")
    known |= {item["id"] for item in learn.lessons(home)}
    if set(settings.get("rules") or []) - known:
        raise ValueError("Unknown lesson in settings.json: " + ", ".join(sorted(set(settings["rules"]) - known)))
    if settings.get("for", "shot") not in ("shot", "design"):
        raise ValueError('"for" in settings.json is shot, or design for a character sheet, prop or place')
    if settings.get("for", "shot") == "shot":
        shot = settings.get("shot", folder.name)
        if not shot or not isinstance(shot, (list, str)) or not all(isinstance(x, str) and x.strip() for x in (shot if isinstance(shot, list) else [shot])):
            raise ValueError("Specify the shot names in settings.json.")
        for name in shot if isinstance(shot, list) else [shot]:
            trouble = references.problem(home, name)
            if trouble:
                raise ValueError(f"{name} can't be drawn yet: {trouble}. Find a real anime or manga moment first and record it with tools/references.py add")
    return settings


def original(answer):
    """The picture Codex says it made, only if it lies in Codex's own picture folder."""
    home = (Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "generated_images").resolve()
    for line in reversed(answer.splitlines()):
        found = re.search(r"((?:[A-Za-z]:[\\/]|/|~).*?\.(?:png|jpe?g|webp))", line, re.I)
        if found and (path := Path(found.group(1)).expanduser().resolve()).is_relative_to(home):
            return path
    return None


def by_codex(prompt, images, settings, target):
    order = "\n".join(f"{index}. {item.name}" for index, item in enumerate(images, 1)) or "none"
    # An empty folder, so the picture run can't touch the prompt, references, reviews or approvals.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as empty:
        answer = codex_cli.run(
            "Use your built-in image generation tool exactly once. Do not draw with code, use an API key, use another "
            "provider or make a second attempt. Pass the attached pictures as references in this order:\n"
            f"{order}\n\nAim for this shape: {settings['size']}. Send the prompt between the markers word for word. Then copy "
            f"the generated file into the current folder as {target.name}. End your answer with the full path where the image tool "
            "saved the original, on its own line. If the image tool is unavailable, say so and stop.\n\n"
            f"--- PROMPT START\n{prompt}\n--- PROMPT END", empty, images, write=True, effort="low")
        # On Windows the copy can belong to Codex's own sandbox user and refuse to open. The original is still ours.
        for made in (Path(empty) / target.name, original(answer)):
            try:
                if made and made.is_file():
                    shutil.copyfile(made, target)
                    break
            except PermissionError:
                target.unlink(missing_ok=True)
    if not target.is_file():
        raise ValueError("Codex returned no picture. It said: " + answer)
    return {"answer": answer}


def by_api(prompt, images, settings, target):
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise ValueError(NO_KEY)
    fields = {"model": settings["model"], "prompt": prompt, "size": settings["size"],
              "quality": settings["quality"], "n": "1"}
    if images:
        edge, parts = uuid.uuid4().hex, []
        for name, value in fields.items():
            parts.append(f'--{edge}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
        for number, item in enumerate(images, 1):
            kind = mimetypes.guess_type(item.name)[0] or "image/png"
            parts.append(f'--{edge}\r\nContent-Disposition: form-data; name="image[]"; '
                         f'filename="{number:02}{item.suffix.lower()}"\r\nContent-Type: {kind}\r\n\r\n'.encode()
                         + item.read_bytes() + b"\r\n")
        body, kind, path = b"".join(parts) + f"--{edge}--\r\n".encode(), f"multipart/form-data; boundary={edge}", "edits"
    else:
        body, kind, path = json.dumps({**fields, "n": 1}).encode(), "application/json", "generations"
    request = urllib.request.Request(f"https://api.openai.com/v1/images/{path}", data=body, method="POST",
                                     headers={"Authorization": f"Bearer {key}", "Content-Type": kind})
    try:
        with urllib.request.urlopen(request, timeout=600) as response:
            result = json.load(response)
    except urllib.error.HTTPError as error:
        raise ValueError(f"OpenAI refused the request ({error.code}): "
                         + error.read().decode("utf-8", "replace")[:600]) from None
    except urllib.error.URLError as error:
        raise ValueError(records.no_way_out(error) or f"No answer from OpenAI: {error.reason}") from None
    target.write_bytes(base64.b64decode(result["data"][0]["b64_json"]))
    return {"model": fields["model"], "usage": result.get("usage")}


def make(folder, backend, cost=None):
    approval = None
    folder, prompt, images, digest = package(folder)
    missing = cleared(folder, digest, "input")
    if missing:
        raise ValueError("This exact package still needs a PASS from: " + ", ".join(missing))
    settings = check_settings(folder)
    studio.check_prompt(settings)
    if backend == "api":
        if not isinstance(settings.get("model"), str) or not settings["model"].strip():
            raise ValueError("Set the quoted API model in settings.json before review.")
        if cost is None:
            raise ValueError("Look up today's price and add --expected-cost in USD.")
        if not os.environ.get("OPENAI_API_KEY"):
            raise ValueError(NO_KEY)
        approval = spend.use([prompt, folder / "settings.json", *images], "openai", cost, "USD")
    text = prompt.read_text(encoding="utf-8").strip()
    record = {"digest": digest, "backend": backend, "started": now(), "references": [item.name for item in images],
              "approval": approval, "status": "started"}
    if backend == "chatgpt":
        lines = ["1. Open a new ChatGPT chat and attach these pictures in this order:"]
        lines += [f"   {index}. {item}" for index, item in enumerate(images, 1)] or ["   none"]
        lines += [f"2. Paste the prompt below. Ask for a {settings['size']} shape.",
                  "3. Save the picture and run:",
                  f'   python tools/make_image.py accept "{folder}" path/to/picture.png', "", text, ""]
        (folder / "for-chatgpt.txt").write_text("\n".join(lines), encoding="utf-8")
        return folder / "for-chatgpt.txt"
    target = new_take(folder, record)
    try:
        record.update(by_codex(text, images, settings, target) if backend == "codex"
                      else by_api(text, images, settings, target))
    except Exception as error:
        write(target.with_suffix(".json"), {**record, "status": "failed", "error": str(error), "ended": now()})
        raise
    write(target.with_suffix(".json"), {**record, "status": "made", "output": studio.stamp([target]), "ended": now()})
    remember(folder, target, [prompt, folder / "settings.json", *images], backend, cost and f"{cost} USD")
    return target


def film_of(folder):
    """Use the nearest selected project or learning root, even for nested projects."""
    try:
        chosen = film.current()
    except ValueError:
        chosen = None
    for item in folder.resolve().parents:
        if item == chosen or (item / "Learning").is_dir():
            return item
    return None


def remember(folder, target, inputs, maker, cost=None):
    """Log the picture for the learning loop. The picture is safe already, so trouble here is only reported."""
    try:
        home, settings = film_of(folder), read(folder / "settings.json", {})
        if not home:
            raise ValueError("this folder is not inside the chosen film. Choose it with tools/film.py use")
        learn.log(home, "pictures", shot if isinstance(shot := settings.get("shot") or folder.name, str) else ", ".join(shot), settings.get("brief") or "Not written down", target, inputs,
                  maker, settings.get("rules") or [], cost)
    except (OSError, ValueError, KeyError) as error:
        print(f"Picture saved, but not logged: {error}", file=sys.stderr)


def accept(folder, picture, maker="chatgpt"):
    folder, _, images, digest = package(folder)
    missing = cleared(folder, digest, "input")
    if missing:
        raise ValueError("This exact package still needs a PASS from: " + ", ".join(missing))
    studio.check_prompt(check_settings(folder))
    picture = Path(picture)
    if picture.suffix.lower() not in PICTURES:
        raise ValueError("Save the picture as PNG, JPG or WebP.")
    record = {"digest": digest, "backend": maker, "status": "started", "references": [item.name for item in images]}
    target = new_take(folder, record).with_suffix(picture.suffix.lower())
    shutil.copyfile(picture, target)
    write(target.with_suffix(".json"), {**record, "status": "made", "ended": now(), "output": studio.stamp([target])})
    remember(folder, target, [folder / "prompt.txt", folder / "settings.json", *images], maker)
    return target


def output_key(path, inputs):
    record = read(path.with_suffix(".json"), {})
    if record.get("digest") and record["digest"] != inputs:
        raise ValueError("Previous package. Keep the original inputs and review this version separately.")
    if record.get("output") and studio.stamp([path]) != record["output"]:
        raise ValueError("Picture bytes changed. Check the original take.")
    return hashlib.sha256(
        (inputs + "/" + studio.stamp([path])).encode()).hexdigest()


def review(folder, role, verdict, by, note, take=None, seen=None):
    """File a verdict. `seen` is the start of the version the reviewer looked at, as `status` prints it."""
    folder, _, _, digest = package(folder)
    if not by.strip() or not note.strip():
        raise ValueError("Record the reviewer and their evidence.")
    stage = "input"
    if take:
        stage, digest = "output", output_key(folder / take, digest)
    if seen and not (len(seen) >= 8 and digest.startswith(seen)):
        raise ValueError(f"The files changed. The reviewer saw {seen[:12]} and this is {digest[:12]}. Nothing was recorded.")
    with records.change(folder / "reviews.json", []) as reviews:
        reviews.append({"stage": stage, "role": role, "verdict": verdict, "by": by, "note": note, "digest": digest, "at": now()})
    return stage, digest


def ask(folder, role, question, take=None):
    """Have a separate read-only Codex run review this version, and file its own words."""
    folder, _, images, before = package(folder)
    seen = output_key(folder / take, before) if take else before
    shown = ([folder / take] if take else []) + images
    order = "\n".join(f"{number}. {item.name}" for number, item in enumerate(shown, 1)) or "none"
    answer = codex_cli.run(codex_cli.brief(role, f"{question}\n\nReview the {'finished picture ' + take if take else 'package before it is sent'}. "
        f"Read prompt.txt and settings.json here. The attached pictures, in order:\n{order}\n\n"
        "Start your answer with one line that says only PASS or HOLD. Missing evidence is HOLD."), folder, shown)
    verdict = answer.split("\n", 1)[0].strip(" *#.")
    if verdict not in ("PASS", "HOLD"):
        raise ValueError("No clear verdict, so nothing was recorded. It said: " + answer[:600])
    if package(folder)[3] != before:
        raise ValueError("The files changed during the review, so nothing was recorded. Ask again.")
    review(folder, role, verdict, "separate read-only Codex run " + role, answer, take, seen)
    return answer


def status(folder):
    folder, _, images, digest = package(folder)
    try:
        studio.check_prompt(read(folder / "settings.json", {}))
    except ValueError as error:
        print("Before generation:", error)
    print(f"Package {digest[:12]} with {len(images)} references")
    missing = cleared(folder, digest, "input")
    print("Input: " + ("needs " + ", ".join(missing) if missing else "reviews recorded, verify settings and permission"))
    inputs = digest
    for item in sorted(folder.glob("take-*")):
        if item.suffix.lower() in PICTURES:
            try:
                digest = output_key(item, inputs)
            except ValueError as error:
                print(item.name, error)
                continue
            missing = cleared(folder, digest, "output", maker_of(item))
            print(f"{item.name} {digest[:12]}: " + ("needs " + ", ".join(missing) if missing else "ready to show"))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    command = parser.add_subparsers(dest="command", required=True)
    command.add_parser("status", help="Show what a package still needs").add_argument("folder")
    item = command.add_parser("review", help="Record a reviewer's verdict on this exact version")
    item.add_argument("folder")
    item.add_argument("role", choices=REVIEWERS)
    item.add_argument("verdict", choices=["PASS", "HOLD"])
    item.add_argument("--by", required=True, help="Who reviewed it. Write Codex if the reviewer ran in Codex, and leave that word out if not")
    item.add_argument("--version", required=True, help="The code that status printed when the review began")
    item.add_argument("--note", required=True, help="What they saw")
    item.add_argument("--take", help="Review a finished picture, for example take-01.png")
    item = command.add_parser("ask", help="Get a verdict from a separate read-only Codex run and record it")
    item.add_argument("folder")
    item.add_argument("role", choices=REVIEWERS)
    item.add_argument("question", help="What the film needs from this picture, or @file.txt")
    item.add_argument("--take", help="Review a finished picture, for example take-01.png")
    item = command.add_parser("make", help="Make one picture, once")
    item.add_argument("folder")
    item.add_argument("--with", dest="backend", choices=["codex", "chatgpt", "api"], required=True)
    item.add_argument("--expected-cost", type=float, help="For the API: today's price in USD. Needs an approval from tools/spend.py")
    item = command.add_parser("accept", help="File a picture you made in ChatGPT")
    item.add_argument("folder")
    item.add_argument("picture")
    item.add_argument("--made-by", default="chatgpt", choices=["chatgpt", "codex"], help="codex when you save a picture Codex made but could not hand over")
    args = parser.parse_args()
    if args.command == "status":
        status(args.folder)
    elif args.command == "review":
        stage, digest = review(args.folder, args.role, args.verdict, args.by, args.note, args.take, args.version)
        print(f"Recorded {args.verdict} for {stage} {digest[:12]}")
    elif args.command == "ask":
        question = Path(args.question[1:]).read_text(encoding="utf-8") if args.question.startswith("@") else args.question
        print(ask(args.folder, args.role, question, args.take))
    elif args.command == "make":
        print(make(args.folder, args.backend, args.expected_cost))
    else:
        print(accept(args.folder, args.picture, args.made_by))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        sys.exit(str(error))
