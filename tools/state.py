"""Save what must survive when an agent's memory is shortened. One page per agent, in the film's State folder.

The page is shown again by itself after the memory was shortened, and when a session is resumed. See references/memory.md in the skill.
"""
import argparse
import datetime
import os
from pathlib import Path
import re
import sys

import film as films
import records

TEMPLATE = Path(__file__).resolve().parents[1] / "templates/state.md"
LIMIT = 7000  # The apps cut longer text, and a long page hides what matters.


def parts(text):
    """Heading and text pairs."""
    found = re.split(r"^# +(.+?)\s*$", text, flags=re.M)
    return {name: body.strip() for name, body in zip(found[1::2], found[2::2])}


def check(text):
    wanted, given = parts(TEMPLATE.read_text(encoding="utf-8")), parts(text)
    empty = [name for name in wanted if not given.get(name) or given[name] == wanted[name]]
    if empty:
        raise ValueError('Fill in every part, with "none" where there is nothing: ' + ", ".join(empty))
    if len(text) > LIMIT:
        raise ValueError(f"Keep it under {LIMIT} characters. This is {len(text)}. Point to files instead of repeating them.")


def save(film, by, text, session=None):
    if not re.match(r"(Claude|Codex)\b", by) or re.search(r'[<>:"/\\|?*]', by):
        raise ValueError('Name it after the app and the job, such as "Claude - fight".')
    text = re.sub(r"\A(<!--.*?-->\s*)+", "", text.strip(), flags=re.S)
    check(text)
    folder = Path(film) / "State"
    target = folder / f"{by}.md"
    with records.locked(target):
        if target.is_file():  # Nothing is lost when a page is replaced.
            (folder / "Earlier").mkdir(exist_ok=True)
            os.replace(target, folder / "Earlier" / f"{datetime.datetime.now():%Y%m%d-%H%M%S-%f} - {by}.md")
        target.write_text(f"<!-- session: {session or 'unknown'} -->\n<!-- saved: {datetime.datetime.now().astimezone().isoformat(timespec='seconds')} -->\n\n{text}\n",
                          encoding="utf-8", newline="\n")
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--film", help="The film folder. Leave out for the chosen film")
    command = parser.add_subparsers(dest="command", required=True)
    item = command.add_parser("save", help="Save your page. Copy templates/state.md, fill in every part")
    item.add_argument("page", help="A filled-in file")
    item.add_argument("--by", required=True, help='The app and the job, such as "Claude - fight"')
    command.add_parser("show", help="List the saved pages")
    args = parser.parse_args()
    film = films.current(args.film)
    if args.command == "save":
        session = os.environ.get("CLAUDE_CODE_SESSION_ID") if args.by.startswith("Claude") else os.environ.get("CODEX_THREAD_ID")
        print(save(film, args.by, Path(args.page).read_text(encoding="utf-8"), session))
    else:
        print("\n".join(str(path) for path in sorted((film / "State").glob("*.md"))) or "No saved pages yet.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
