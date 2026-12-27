"""Local routing, adapter generation and version identification. No network."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
TEAM = json.loads((ROOT / "team/roles.json").read_text(encoding="utf-8"))
ROLES, ROUTES = TEAM["roles"], TEAM["routes"]


def plan(tags):
    if any(tag not in ROUTES for tag in tags):
        raise ValueError("Unknown stage. Choose from " + ", ".join(ROUTES))
    if {"input", "output"} <= set(tags):
        raise ValueError("Check inputs and actual results separately.")
    order = dict.fromkeys(role for tag in tags for role in ROUTES[tag])
    return [role for role in ROLES if role in order]


def adapters():
    for slug, (description, brief) in ROLES.items():
        if not re.fullmatch(r"[a-z][a-z-]+", slug):
            raise ValueError(slug)
        name = "anime-" + slug
        tools = "Read, Grep, Glob"
        if slug == "reference-researcher":
            tools += ", WebSearch, WebFetch"
        instructions = TEAM["common"] + "\n\n" + brief
        quote = lambda s: json.dumps(s, ensure_ascii=False)
        yield f".codex/agents/{name}.toml", (
            f'name = "{name}"\ndescription = {quote(description)}\n'
            f'sandbox_mode = "read-only"\ndeveloper_instructions = {quote(instructions)}\n'
        )
        yield f".claude/agents/{name}.md", (
            f"---\nname: {name}\ndescription: {quote(description)}\ntools: {tools}\n---\n\n"
            f"{instructions}\n"
        )
    for host in (".agents", ".claude"):
        yield f"{host}/skills/anime-director/SKILL.md", (
            "---\nname: anime-director\ndescription: Direct an original anime production, "
            "route specialists and check scripts, boards, shots or edits.\n---\n\n"
            "From the toolkit root, read AGENTS.md and skills/anime-director/SKILL.md. "
            "Read team/roles.json for assignments and the active film's own direction. "
            "Apply the relevant stage to the requested work. Keep film files out of this checkout.\n"
        )


def verify():
    for tag, roles in ROUTES.items():
        if set(plan([tag])) != set(roles) or len(roles) != len(set(roles)):
            raise ValueError("Bad route " + tag)
    if set(ROLES) != set().union(*ROUTES.values()):
        raise ValueError("Unrouted role")
    for gate in ("input", "output"):
        if not {"style-reviewer", "production-supervisor"} <= set(ROUTES[gate]):
            raise ValueError("Missing independent reviewers")
    for path in ("AGENTS.md", "CLAUDE.md", "skills/anime-director/SKILL.md",
                 "skills/anime-director/references/supervisor.md"):
        if not (ROOT / path).is_file():
            raise ValueError("Missing " + path)
    for path, body in adapters():
        if (ROOT / path).read_text(encoding="utf-8") != body:
            raise ValueError("Adapter drift in " + path)
        if path.endswith(".toml"):
            item = tomllib.loads(body)
            if item["sandbox_mode"] != "read-only" or item["name"] != Path(path).stem:
                raise ValueError("Bad reviewer " + path)
    print(f"Checked {len(ROLES)} roles, {len(ROUTES)} routes, both adapter sets and skill entry points.")


def stamp(paths):
    """Hash an ordered sequence of file contents, independent of computer or filename."""
    result = hashlib.sha256(b"anime-director-v1\0")
    for path in paths:
        with Path(path).open("rb") as f:
            result.update(hashlib.file_digest(f, "sha256").digest())
    return result.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_subparsers(dest="command", required=True)
    command.add_parser("sync", help="Rebuild toolkit adapters from team/roles.json")
    command.add_parser("check", help="Verify role routes, entry points and adapter content")
    command.add_parser("plan").add_argument("tags", nargs="+", choices=list(ROUTES))
    command.add_parser("stamp").add_argument("files", nargs="+")
    args = parser.parse_args()
    if args.command == "sync":
        for path, body in adapters():
            target = ROOT / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(body, encoding="utf-8", newline="\n")
    elif args.command == "check":
        verify()
    elif args.command == "stamp":
        print(stamp(args.files))
    else:
        for role in plan(args.tags):
            print(f"anime-{role}  {ROLES[role][0]}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
