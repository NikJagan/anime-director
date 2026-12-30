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
OWNERSHIP = TEAM["ownership"]
ROLES, ROUTES = TEAM["roles"], TEAM["routes"]
DEPARTMENTS, KINDS = TEAM["departments"], TEAM["kinds"]
SCENES = json.loads((ROOT / "team/scenes.json").read_text(encoding="utf-8"))["scenes"]
PAGES = "skills/anime-director/references/"
LEAD = "scene-director"  # Stands for the lead of whatever kind of scene this is.
START, END = "<!-- chart: python tools/studio.py sync -->", "<!-- end chart -->"
PIPELINE = json.loads((ROOT / "team/pipeline.json").read_text(encoding="utf-8"))["stages"]
SKILLS = {
    "anime-director": ("Start or resume an original anime. Guide runtime, design sheets, scripts, boards, motion, sound and edits with the director.",
        "From the toolkit root, read AGENTS.md and skills/anime-director/SKILL.md. "
        "Read docs/departments.md, team/pipeline.json for the order of work and team/roles.json for assignments. "
        "Follow references/requests.md in that skill. For setup use docs/first-run.md and python tools/film.py intake. Read the selected film decisions. "
        "Apply the relevant stage to the requested work. Keep film files out of this checkout."),
    "humanizer": ("Rewrite AI-sounding text so it reads like a person wrote it. Use on scripts, dialogue, subtitles and prose.",
        "From the toolkit root, read skills/humanizer/SKILL.md. For scripts, dialogue and subtitles also read "
        "skills/anime-director/references/script-pass.md, which says which rules change in speech."),
}
GATES = {"script-doctor": "READY", "pacing-editor": "READY", "style-reviewer": "PASS", "production-supervisor": "PASS", "mix-checker": "PASS"}


def prompt_notes():
    """Evidence from the six departments plus the example and ordered source map."""
    return dict.fromkeys([*DEPARTMENTS, "example", "references"], "")


def check_prompt(spec):
    notes = spec.get("studio")
    if not isinstance(notes, dict):
        raise ValueError("Add studio notes before generation. See references/department-checks.md.")
    missing = [key for key in prompt_notes() if not isinstance(notes.get(key), str)
               or notes[key].strip().casefold() in {"", "-", "tbd", "todo", "n/a", "pass", "ok"}]
    if not missing and len({notes[key].strip().casefold() for key in DEPARTMENTS}) == 1:
        raise ValueError("Record each department's own evidence.")
    if missing:
        raise ValueError("Missing prompt evidence: " + ", ".join(missing) + ". See references/department-checks.md.")


def plan(tags):
    if any(tag not in ROUTES for tag in tags):
        raise ValueError("Unknown stage. Choose from " + ", ".join(ROUTES))
    if {"input", "output"} <= set(tags):
        raise ValueError("Check inputs and actual results separately.")
    order = dict.fromkeys(role for tag in tags for role in ROUTES[tag])
    return [role for role in ROLES if role in order]


def instruct(slug):
    role = ROLES[slug]
    key = role["department"]
    job = OWNERSHIP[key]
    assignment = ("Independent reviewer. Report directly to the orchestrator. Do not make the work you check."
                  if role["kind"] == "reviewer" else
                  f"{DEPARTMENTS[key]} · {job['delivery']}. Department owner is anime-{job['owner']}. "
                  "Return your contribution to the orchestrator.")
    return "\n\n".join((TEAM["common"], assignment, KINDS[role["kind"]], role["brief"]))


def adapters():
    for slug, role in ROLES.items():
        if not re.fullmatch(r"[a-z][a-z-]+", slug):
            raise ValueError(slug)
        name = "anime-" + slug
        tools = "Read, Grep, Glob"
        if slug == "reference-researcher":
            tools += ", WebSearch, WebFetch"
        description, instructions = role["description"], instruct(slug)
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
        for name, (description, body) in SKILLS.items():
            yield f"{host}/skills/{name}/SKILL.md", (
                f"---\nname: {name}\ndescription: {description}\n---\n\n{body}\n"
            )


def leftovers():
    wanted = {path for path, _ in adapters()}
    return [path for folder in (".codex/agents", ".claude/agents") for path in (ROOT / folder).glob("anime-*")
            if path.relative_to(ROOT).as_posix() not in wanted]


def stage(name):
    for item in PIPELINE:
        if item["name"] == name:
            return item
    raise ValueError("Unknown stage. Choose from " + ", ".join(item["name"] for item in PIPELINE))


def who(item, scene=None):
    """The stage's roles in order, with the scene's lead filled in."""
    lead = SCENES[scene]["lead"] if scene else LEAD
    waves = [[lead if role == LEAD else role for role in wave] for wave in item["waves"]]
    if scene and item["name"] == "plan":
        extra = [role for role in SCENES[scene]["add"] if role not in sum(waves, [])]
        waves[1:1] = [extra] if extra else []
    return waves


def describe(item, scene=None):
    lines = [f"{item['name'].upper()}: {item['goal']}"]
    lines.append("  Responsible for delivery: " + label(item["owner"]))
    if item.get("whole_film"):
        lines.append("  Whole-film review by the orchestrator: " + item["whole_film"])
    for number, wave in enumerate(who(item, scene), 1):
        for role in wave:
            lines.append(f"  {number}. " + (f"The scene's lead: " + ", ".join(one["lead"] for one in SCENES.values()) if role == LEAD
                                           else f"anime-{role}  {ROLES[role]['description']}"))
    lines.append("  Leaves behind: " + item["deliverable"])
    if item["gate"]:
        lines.append("  Do not go on without: " + ", ".join(f"{verdict} from {role}" for role, verdict in item["gate"].items()))
    lines.append("  Director: " + item["director"])
    return "\n".join(lines)


def label(slug):
    return slug.replace("-", " ").capitalize()


def department_team(key):
    return [slug for slug, role in ROLES.items()
            if role["department"] == key and role["kind"] != "reviewer"]


def organization():
    lines = ["Director decides. Orchestrator coordinates film direction and the production desk."]
    for key, name in DEPARTMENTS.items():
        job = OWNERSHIP[key]
        lines.append(f"{name} | anime-{job['owner']} | {job['delivery']}")
        lines.append("  " + ", ".join(department_team(key)))
    lines.append("Independent checks | " + ", ".join(GATES))
    return "\n".join(lines)


def organization_chart():
    lines = ["## The studio", "", "One orchestrator handles film direction and the production desk. "
             "The six owners carry decisions between shots. Reviewers report independently to the director.",
             "", "```mermaid", "flowchart TD", '  director(["Director"]) --> parent["Orchestrator"]',
             '  parent --> film["Film direction"] & desk["Production desk"]']
    for idx, (key, name) in enumerate(DEPARTMENTS.items()):
        owner = label(OWNERSHIP[key]["owner"])
        branch = "film" if key in {"development", "direction", "art"} else "desk"
        heading = name.replace(" and ", "<br/>and ")
        lines.append(f'  {branch} --> d{idx}["{heading}<br/>· {owner} ·"]')
    lines.extend(["  classDef head fill:#f6d58a,stroke:#8a5a00,color:#2b1c00",
                  "  classDef job fill:#cfe3d4,stroke:#2f6b45,color:#10281a",
                  "  class director head", "  class film,desk job", "```", "",
                  "| Department | Owner | Other contributors | Delivers |", "|---|---|---|---|"])
    for key, name in DEPARTMENTS.items():
        owner = OWNERSHIP[key]["owner"]
        other = ", ".join(label(slug) for slug in department_team(key) if slug != owner)
        lines.append(f"| {name} | {label(owner)} | {other or '—'} | {OWNERSHIP[key]['delivery']} |")
    lines.extend(["", "**Independent checks** · " + " · ".join(label(slug) for slug in GATES),
                  "", "Call the specialists needed for the decision. Each scene has one performance lead. "
                  "The shot director owns continuity across the sequence. See [handoffs](departments.md)."])
    return "\n".join(lines)


def verify_ownership():
    if set(OWNERSHIP) != set(DEPARTMENTS):
        raise ValueError("Every department needs an owner")
    if set(GATES) != {slug for slug, role in ROLES.items() if role["kind"] == "reviewer"}:
        raise ValueError("Reviewers must be independent")
    for key, job in OWNERSHIP.items():
        if job.get("owner") not in department_team(key) or not job.get("delivery", "").strip():
            raise ValueError("Bad department owner or delivery for " + key)
    owners = {entry["owner"] for entry in OWNERSHIP.values()} | {"orchestrator"}
    for item in PIPELINE:
        if item.get("owner") not in owners:
            raise ValueError("Bad stage owner for " + item["name"])
    for name, roles in {
        "script": ("script-doctor", "pacing-editor"), "shots": ("pacing-editor",),
        "animatic": ("pacing-editor",), "takes": ("style-reviewer", "production-supervisor"),
        "cut": ("pacing-editor", "mix-checker"),
    }.items():
        item = stage(name)
        if item["gate"] != {role: GATES[role] for role in roles} or not set(roles) <= set(sum(item["waves"], [])):
            raise ValueError("Missing required review in " + name)
    for name in ("pictures", "motion"):
        item = stage(name)
        required = {"style-reviewer": "PASS", "production-supervisor": "PASS"}
        if (item["owner"] != "motion-director" or item["gate"] != required
                or not item["waves"] or set(item["waves"][-1]) != set(required)
                or item["waves"][-2:-1] != [["motion-director"]]
                or not set(ROUTES["prompt"]) <= set(sum(item["waves"][:-1], []))):
            raise ValueError("Prompt drafting must precede both independent checks in " + name)


def charts():
    """Draw the detailed production map from the same team files as both hosts."""
    node = {item["name"]: "s_" + item["name"] for item in PIPELINE}
    flow = ["flowchart TD", '  you(["You, the director"]) <-->|"choices and approvals"| boss["Orchestrator"]',
            f'  boss --> {node["idea"]}["Idea"]', f'  {node["idea"]} --> pick{{"What should the<br/>viewer feel change?"}}']
    for name, scene in SCENES.items():
        lead = name.replace("-", "_")
        flow += [f'  pick -->|"{scene["changes"]}"| {lead}(["{label(scene["lead"])}"])', f'  {lead} --> {node["plan"]}']
    for last, item in zip(PIPELINE[1:], PIPELINE[2:]):
        gate = "|" + " + ".join(sorted(set(last["gate"].values()))) + "|" if last["gate"] else ""
        flow.append(f'  {node[last["name"]]}["{last["name"].capitalize()}"] -->{gate} {node[item["name"]]}["{item["name"].capitalize()}"]')
    lead = next(slug for slug, role in ROLES.items() if role["department"] == "sound" and role["kind"] == "lead")
    team = [slug for slug, role in ROLES.items() if role["department"] == "sound"]
    used = [node[item["name"]] for item in PIPELINE if set(sum(item["waves"], [])) & set(team)]
    flow += [f'  sound(["{DEPARTMENTS["sound"]} department<br/>led by the {lead.replace("-", " ")}"]) -.-> ' + " & ".join(used),
             f'  log[("Learning log:<br/>every result and<br/>what you said")] --> {node["lessons"]}', f'  {node["cut"]} -.-> log', f'  {node["takes"]} -.-> log', f'  {node["pictures"]} -.-> log',
             f'  {node["lessons"]} -->|"wins on fresh shots, and you say yes"| rules["Better prompts, agents<br/>and order of work"]', "  rules -.->|next shot| boss",
             f'  shelf[("Clips you approved,<br/>and a real example<br/>for every shot")] -.-> {node["shots"]} & {node["motion"]}', f'  {node["takes"]} -.->|"you call it a benchmark"| shelf',
             "  classDef person fill:#f6d58a,stroke:#8a5a00,color:#2b1c00", "  classDef lead fill:#cfe3d4,stroke:#2f6b45,color:#10281a",
             "  classDef learn fill:#d9dcf5,stroke:#4a51a8,color:#171a45", "  class you person",
             "  class sound," + ",".join(name.replace("-", "_") for name in SCENES) + " lead", f'  class log,{node["lessons"]},rules,shelf learn']
    table = ["| Stage | Owner | Who works, in order | Must pass | You |", "|---|---|---|---|---|"]
    for item in PIPELINE:
        work = "<br/>Then ".join(", ".join("scene's lead" if role == LEAD else role.replace("-", " ") for role in wave) for wave in item["waves"])
        gate = ", ".join(f"{role.replace('-', ' ')} ({verdict})" for role, verdict in item["gate"].items())
        table.append(f"| **{item['name'].capitalize()}** | {label(item['owner'])} | {work[0].upper() + work[1:]} | {gate or 'Your choice'} | {item['director']} |")
    return "\n".join(("# Production map", "", "Generated by `python tools/studio.py sync`. "
                      "[First session](first-run.md) · [Creator decisions](../skills/anime-director/references/director-loop.md) · "
                      "[Department handoffs](departments.md)", "", organization_chart(), "", "## How a scene moves", "",
                      "```mermaid", *flow, "```", "", *table, ""))


def readme():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    if text.count(START) != 1 or text.count(END) != 1:
        raise ValueError("README.md has lost its chart markers")
    head, rest = text.split(START)
    lines = [f"**{len(DEPARTMENTS)} departments · {len(ROLES)} specialist roles · {len(GATES)} independent reviewers included**",
             "", "| Department | Lead | Responsibility |", "|---|---|---|"]
    for key, name in DEPARTMENTS.items():
        job = OWNERSHIP[key]
        lines.append(f"| {name} | {label(job['owner'])} | {job['delivery']} |")
    return head + START + "\n" + "\n".join(lines) + "\n" + END + rest.split(END)[1]


def verify():
    verify_ownership()
    for slug, role in ROLES.items():
        if role["kind"] not in KINDS or role["department"] not in DEPARTMENTS or not role["description"] or len(role["brief"].split()) > 170:
            raise ValueError("Bad role " + slug)
    for name, scene in SCENES.items():
        if ROLES[scene["lead"]]["kind"] != "lead" or not (ROOT / PAGES / "scenes" / scene["page"]).is_file() or not set(scene["add"]) <= set(ROLES):
            raise ValueError("Bad scene type " + name)
    if set(ROUTES.get("prompt", [])) != {job["owner"] for job in OWNERSHIP.values()}:
        raise ValueError("Every department contributes to the prompt")
    for tag, roles in ROUTES.items():
        if set(plan([tag])) != set(roles) or len(roles) != len(set(roles)):
            raise ValueError("Bad route " + tag)
    if set(ROLES) != set().union(*ROUTES.values()):
        raise ValueError("Unrouted role")
    for gate in ("input", "output"):
        if not {"style-reviewer", "production-supervisor"} <= set(ROUTES[gate]):
            raise ValueError("Missing independent reviewers")
    for item in PIPELINE:
        used = [role for wave in item["waves"] for role in wave]
        if len(used) != len(set(used)) or not set(used) <= set(ROLES) | {LEAD}:
            raise ValueError("Bad stage " + item["name"])
        if any(role not in used or GATES.get(role) != verdict for role, verdict in item["gate"].items()):
            raise ValueError("Bad gate in " + item["name"])
    for path in ("AGENTS.md", "CLAUDE.md", "skills/anime-director/SKILL.md", "skills/humanizer/SKILL.md",
                 "skills/humanizer/LICENSE", PAGES + "supervisor.md", PAGES + "script-pass.md",
                 PAGES + "requests.md", PAGES + "director-loop.md", PAGES + "design-sheets.md", PAGES + "department-checks.md",
                 PAGES + "animation.md", PAGES + "finishing.md", PAGES + "field-notes.md", PAGES + "post.md", PAGES + "prompts/action.md",
                 PAGES + "pacing.md", PAGES + "shot-selection.md", PAGES + "blocking.md", PAGES + "drawing-for-story.md",
                 PAGES + "learning.md", PAGES + "whole-film.md", PAGES + "scenes/README.md", PAGES + "sound/README.md", PAGES + "sound/music.md"):
        if not (ROOT / path).is_file():
            raise ValueError("Missing " + path)
    for page in set(re.findall(r"references/([\w/-]+\.md)", json.dumps(TEAM))):
        if not (ROOT / PAGES / page).is_file():
            raise ValueError("A role points to a missing page: " + page)
    if leftovers():
        raise ValueError("Adapter drift: a removed role still has " + leftovers()[0].name)
    if readme() != (ROOT / "README.md").read_text(encoding="utf-8"):
        raise ValueError("The roster in README.md is out of date. Run python tools/studio.py sync")
    overview = ROOT / "docs/production-map.md"
    if not overview.is_file() or overview.read_text(encoding="utf-8") != charts():
        raise ValueError("Production map drift. Run python tools/studio.py sync")
    for path, body in adapters():
        if (ROOT / path).read_text(encoding="utf-8") != body:
            raise ValueError("Adapter drift in " + path)
        if path.endswith(".toml"):
            item = tomllib.loads(body)
            if item["sandbox_mode"] != "read-only" or item["name"] != Path(path).stem:
                raise ValueError("Bad reviewer " + path)
    print(f"Checked {len(DEPARTMENTS)} departments, {len(ROLES)} roles, {len(ROUTES)} routes, {len(PIPELINE)} stages, both adapter sets and skill entry points.")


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
    command.add_parser("team", help="Show department owners, deliveries and independent reviewers")
    command.add_parser("sync", help="Rebuild toolkit adapters from team/roles.json")
    command.add_parser("check", help="Verify role routes, entry points and adapter content")
    command.add_parser("plan").add_argument("tags", nargs="+", choices=list(ROUTES))
    item = command.add_parser("stage", help="Show who works on a stage, in order, and what must pass")
    item.add_argument("name", nargs="?", choices=[item["name"] for item in PIPELINE])
    item.add_argument("--scene", choices=list(SCENES), help="Fill in the lead for this kind of scene")
    command.add_parser("scene", help="Show who leads a kind of scene").add_argument("type", nargs="?", choices=list(SCENES))
    command.add_parser("stamp").add_argument("files", nargs="+")
    args = parser.parse_args()
    if args.command == "sync":
        for path, body in adapters():
            target = ROOT / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(body, encoding="utf-8", newline="\n")
        for path in leftovers():
            path.unlink()
        (ROOT / "README.md").write_text(readme(), encoding="utf-8", newline="\n")
        (ROOT / "docs/production-map.md").write_text(charts(), encoding="utf-8", newline="\n")
    elif args.command == "check":
        verify()
    elif args.command == "team":
        print(organization())
    elif args.command == "stage":
        print("\n\n".join(describe(item, args.scene) for item in ([stage(args.name)] if args.name else PIPELINE)))
    elif args.command == "scene":
        for name in [args.type] if args.type else SCENES:
            scene = SCENES[name]
            print(f"{name}: {scene['changes']}\n  Lead: anime-{scene['lead']}, {PAGES}scenes/{scene['page']}")
            if scene["add"]:
                print("  Bring in early: " + ", ".join("anime-" + role for role in scene["add"]))
    elif args.command == "stamp":
        print(stamp(args.files))
    else:
        for role in plan(args.tags):
            print(f"anime-{role}  {ROLES[role]['description']}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
