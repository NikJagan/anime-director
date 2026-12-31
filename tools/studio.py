"""Local routing, adapter generation and version identification. No network."""
import argparse
import hashlib
from html import escape
import json
from pathlib import Path
import posixpath
import re
import sys

if sys.version_info < (3, 11):
    sys.exit("You need Python 3.11 or newer. This is " + sys.version.split()[0] + (
        ", the old one that comes with a Mac. Get a new one from python.org/downloads and double-click Install Certificates in its folder when it is done. "
        "You already did? Then use its full name, for example /usr/local/bin/python3 or /opt/homebrew/bin/python3" if sys.platform == "darwin"
        else ". Get it from python.org/downloads, then open a new terminal"))

import tomllib

import studio_map

ROOT = Path(__file__).resolve().parents[1]
TEAM = json.loads((ROOT / "team/roles.json").read_text(encoding="utf-8"))
OWNERSHIP = TEAM["ownership"]
ROLES, ROUTES = TEAM["roles"], TEAM["routes"]
DEPARTMENTS, KINDS = TEAM["departments"], TEAM["kinds"]
SCENES = json.loads((ROOT / "team/scenes.json").read_text(encoding="utf-8"))["scenes"]
PAGES = "skills/anime-studio/references/"
LEAD = "scene-director"  # Stands for the lead of whatever kind of scene this is.
PIPELINE = json.loads((ROOT / "team/pipeline.json").read_text(encoding="utf-8"))["stages"]
STEPS = list(dict.fromkeys(item["step"] for item in PIPELINE if item["step"]))
MENU = """Look at what the director typed with this command.

**Nothing, "help" or "menu".** Show this list and wait. Open nothing else first.

> What shall we do?
>
> 1. Start a film
> 2. Carry on with our film
> 3. Check something you already have: sound, pacing, joins or pictures
> 4. Get one thing right: a script, a board or a prompt
> 5. Ask one specialist: for an idea, a character, a camera angle, music, a poster
> 6. Set up this computer
> 7. Show me how something works
>
> I ask before anything goes to another service or costs money.

**One part of the studio**, such as "sound cut.mp4" or "a poster". Follow only that page, and leave the rest closed:

{jobs}

**Setup.** Follow docs/first-run.md from the toolkit root.

**"How do I", "who does" or "what is".** Read the guide that fits in the toolkit's docs folder, then answer in short from it and link it: first-run.md, who-does-what.md, fix-a-scene.md, prompts.md, kling.md or words.md.

**A film.** From the toolkit root read AGENTS.md and skills/anime-studio/SKILL.md, then begin. Keep film files out of this toolkit."""
SKILLS = {
    "anime-studio": ("Make or resume an original anime short with the director, one decision at a time, from the idea to the finished cut. "
                       "Called alone it shows a short menu. For one check, one board or one prompt use the smaller anime skills.", MENU),
    "humanizer": ("Rewrite AI-sounding text so it reads like a person wrote it. Use on scripts, dialogue, subtitles and prose. "
                  "To find weak lines without changing them use anime-script-check.",
        "From the toolkit root, read skills/humanizer/SKILL.md. For scripts, dialogue and subtitles also read "
        "skills/anime-studio/references/script-pass.md, which says which rules change in speech."),
}
HIDDEN = (".claude/settings.json", ".codex/hooks.json", ".agents/skills/anime-studio/SKILL.md")  # A ZIP tool can lose these folders.
FROM_ROLES = "is made from team/roles.json by python tools/studio.py sync. Edit that file."
MEASURING = {"beats", "compare", "frames", "sound"}  # The only tools a separate workflow may run. They never send, pay or overwrite.
ANY = "any"  # Stands for every role, on the page that can bring in each of them.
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


def judges(reviews):
    """How many different people stand behind these reviews. The director may overrule both, which counts as two."""
    names = [(item["by"].strip().casefold(), item["role"]) for item in reviews]
    return len({name if name != "the director" else (name, role) for name, role in names})


def plan(tags):
    if any(tag not in ROUTES for tag in tags):
        raise ValueError("Unknown stage. Choose from " + ", ".join(ROUTES))
    if {"input", "output"} <= set(tags):
        raise ValueError("Check inputs and actual results separately.")
    order = dict.fromkeys(role for tag in tags for role in ROUTES[tag])
    return [role for role in ROLES if role in order]


def workflows():
    """Jobs that work without the studio. Each is one page, skills/anime-<job>/SKILL.md. Adding a folder adds a workflow."""
    found = {}
    for page in (ROOT / "skills").glob("anime-*/SKILL.md"):
        name, text = page.parent.name, page.read_text(encoding="utf-8")
        if name not in SKILLS:
            head = re.match(r"---\n(.*?)\n---\n\s*", text, re.S)
            fields = dict(re.findall(r"^ *([a-z]+): +(.+)$", head.group(1), re.M)) if head else {}
            found[name] = check_workflow(name, {**fields, "body": text[head.end():] if head else ""})
    writes = {}
    for name, job in found.items():  # The measuring tools never write over a file, so two pages with one name would stop each other.
        for path in set(re.findall(r'"\.\./My film/((?:Checks|Boards)/[^"]+)"', job["body"])):
            if writes.setdefault(path, name) != name:
                raise ValueError(f"{name} and {writes[path]} both write to {path}. Give each page a name of its own there")
    return dict(sorted(found.items(), key=lambda item: int(item[1]["order"])))


def check_workflow(name, job):
    """Both apps ignore a broken skill page without a word, so catch it here."""
    about, body = job.get("description", ""), job["body"]
    if job.get("name") != name or not re.fullmatch(r"[a-z]+(-[a-z]+)*", name) or len(name) > 64:
        raise ValueError(f"{name}: the name in SKILL.md must be the name of its folder")
    if not about or len(about) > 1024 or re.search(r": | #|[<>]", about):
        raise ValueError(f"{name}: write a description under 1,024 characters, without a colon, # or angle brackets")
    if any(not job.get(key, "").strip() for key in ("short", "give", "first", "second")) or not job.get("order", "").isdigit():
        raise ValueError(f"{name}: metadata needs order, short, give, first and second")
    if not 25 <= len(job["short"]) <= 64:
        raise ValueError(f"{name}: Codex shows short only when it has 25 to 64 characters. This one has {len(job['short'])}")
    named = set(re.findall(r"`anime-([a-z-]+)`", body))
    if job["first"] == job["second"] == ANY:
        if named != set(ROLES):
            raise ValueError(f"{name}: this page has to name every role. Look at " + ", ".join(sorted(named ^ set(ROLES))))
    elif job["first"] not in ROLES or job["second"] not in GATES or job["first"] == job["second"]:
        raise ValueError(f"{name}: name the role that looks first, and a different independent reviewer who looks second")
    elif not {job["first"], job["second"]} <= named or not named <= set(ROLES):
        raise ValueError(f"{name}: the page and its metadata name different roles")
    if "references/one-workflow.md" not in body or not set(re.findall(r"tools/(\w+)\.py", body)) <= MEASURING:
        raise ValueError(f"{name}: link the shared rules, and run only tools that measure")
    return job


def workflow_pages():
    for name, job in workflows().items():
        # The copies sit one folder deeper than the page, so their links start again from the toolkit root.
        body = re.sub(r"\]\((?![a-z]+:|#)([^)\s]+)\)",
                      lambda link: "](../../../" + posixpath.normpath(f"skills/{name}/{link.group(1)}") + ")", job["body"])
        body += f"\n<!-- Copied from skills/{name}/SKILL.md by python tools/studio.py sync. Edit that page. -->\n"
        top = f"---\nname: {name}\ndescription: {job['description']}\n"
        extra = f'argument-hint: "[{job["give"]}]"\n'
        runs = sorted(set(re.findall(r"^python tools/(\w+)\.py", body, re.M)))
        if runs:
            extra += "allowed-tools: " + " ".join(f"{shell}({python} tools/{tool}.py *)" for tool in runs for shell, python in (
                ("Bash", "python"), ("Bash", "python3"), ("PowerShell", "python"))) + "\n"
        if name.endswith("-check"):  # Claude Code then refuses file edits for that turn. Codex has only the words.
            extra += "disallowed-tools: Edit Write NotebookEdit\n"
        yield f".claude/skills/{name}/SKILL.md", top + extra + "---\n\n" + body
        yield f".agents/skills/{name}/SKILL.md", top + "---\n\n" + body
        yield f".agents/skills/{name}/agents/openai.yaml", display(name, job["short"], f"Use ${name} and ask me for what you need.")


def display(name, short, prompt):
    """What the Codex apps show in their list of skills."""
    lines = {"display_name": label(name), "short_description": short, "default_prompt": prompt}
    return "interface:\n" + "".join(f"  {key}: {json.dumps(value, ensure_ascii=False)}\n" for key, value in lines.items())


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
            f'# {name} {FROM_ROLES}\nname = "{name}"\ndescription = {quote(description)}\n'
            f'developer_instructions = {quote(instructions)}\n'
        )
        yield f".claude/agents/{name}.md", (
            f"---\nname: {name}\ndescription: {quote(description)}\ntools: {tools}\nomitClaudeMd: true\n---\n\n"
            f"{instructions}\n\n<!-- {name} {FROM_ROLES} -->\n"
        )
    jobs = "\n".join(f"- [{label(name)}](../{name}/SKILL.md). {job['short']}{'' if job['short'].endswith('?') else '.'}" for name, job in workflows().items())
    for host in (".agents", ".claude"):
        for name, (description, body) in SKILLS.items():
            hint = 'argument-hint: "[nothing for the menu, or what you want]"\n' if body is MENU and host == ".claude" else ""
            yield f"{host}/skills/{name}/SKILL.md", (
                f"---\nname: {name}\ndescription: {description}\n{hint}---\n\n{body.replace('{jobs}', jobs)}\n"
            )
    yield ".agents/skills/anime-studio/agents/openai.yaml", (ROOT / "skills/anime-studio/agents/openai.yaml").read_text(encoding="utf-8")
    yield from workflow_pages()
    for name, tall in {"wide": False, "tall": True}.items():
        yield f"docs/assets/studio-{name}.svg", studio_map.draw(*studio_facts(), tall)


def leftovers():
    """Files of a role or workflow that is gone. Only what this toolkit made itself, so a skill or agent of your own stays."""
    wanted, found = {path for path, _ in adapters()}, []
    for path in [path for folder in (".codex/agents", ".claude/agents") for path in (ROOT / folder).glob("anime-*.*")]:
        if f"{path.stem} {FROM_ROLES}" in path.read_text(encoding="utf-8", errors="replace"):
            found.append(path)
    for page in [page for folder in (".agents/skills", ".claude/skills") for page in (ROOT / folder).glob("anime-*/SKILL.md")]:
        if f"Copied from skills/{page.parent.name}/SKILL.md by " in page.read_text(encoding="utf-8", errors="replace"):
            found += [path for path in (page, page.parent / "agents/openai.yaml") if path.is_file()]
    return [path for path in found if path.relative_to(ROOT).as_posix() not in wanted]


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


def step(item):
    return f"Step {STEPS.index(item['step']) + 1} of {len(STEPS)}, {item['step']}" if item["step"] else "After the film"


def describe(item, scene=None):
    lines = [f"{item['title'].upper()} ({item['name']}). {step(item)}. {item['goal']}"]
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


def jobs_table():
    rows = [("anime-studio", "The menu, or a whole film step by step"), *((name, job["short"]) for name, job in workflows().items())]
    return "\n".join(["| Command | What it is for |", "|---|---|", *(f"| `/{name}` | {short} |" for name, short in rows)])


def organization():
    lines = ["Director decides. Orchestrator coordinates film direction and the production desk."]
    for key, name in DEPARTMENTS.items():
        job = OWNERSHIP[key]
        lines.append(f"{name} | anime-{job['owner']} | {job['delivery']}")
        lines.append("  " + ", ".join(department_team(key)))
    lines.append("Independent checks | " + ", ".join(GATES))
    return "\n".join(lines)


def organization_chart():
    lines = ["## Who does what", "", "You direct. One orchestrator, the agent you talk to, hands out the work and keeps the records. "
             "Six departments make the film. Five reviewers check it and never make what they check.",
             "", "| Department | Owner | Other contributors | Delivers |", "|---|---|---|---|"]
    for key, name in DEPARTMENTS.items():
        owner = OWNERSHIP[key]["owner"]
        other = ", ".join(label(slug) for slug in department_team(key) if slug != owner)
        lines.append(f"| {name} | {label(owner)} | {other or '—'} | {OWNERSHIP[key]['delivery']} |")
    lines.extend(["", "**Independent checks** · " + " · ".join(label(slug) for slug in GATES),
                  "", "Only the specialists a decision needs are called. Each scene has one performance lead: "
                  + ", ".join(label(scene["lead"]).lower() for scene in SCENES.values()) + ". "
                  "The shot director keeps the sequence together. See [handoffs](departments.md)."])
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
        "look": ("style-reviewer", "production-supervisor"), "animatic": ("pacing-editor",),
        "takes": ("pacing-editor", "style-reviewer", "production-supervisor"), "cut": ("pacing-editor", "production-supervisor", "mix-checker"),
    }.items():
        item = stage(name)
        if item["gate"] != {role: GATES[role] for role in roles} or not set(roles) <= set(sum(item["waves"], [])):
            raise ValueError("Missing required review in " + name)
    for name in ("takes", "cut"):
        waves = stage(name)["waves"]
        settled = next(number for number, wave in enumerate(waves) if "pacing-editor" in wave)
        if any(set(wave) & set(GATES) for wave in waves[:settled]) or set(waves[settled]) & (set(GATES) - {"pacing-editor"}):
            raise ValueError("Settle the time before the other checks in " + name)
    for name in ("pictures", "motion"):
        item = stage(name)
        required = {"style-reviewer": "PASS", "production-supervisor": "PASS"}
        if (item["owner"] != "motion-director" or item["gate"] != required
                or not item["waves"] or set(item["waves"][-1]) != set(required)
                or item["waves"][-2:-1] != [["motion-director"]]
                or not set(ROUTES["prompt"]) <= set(sum(item["waves"][:-1], []))):
            raise ValueError("Prompt drafting must precede both independent checks in " + name)


def charts():
    """docs/production-map.md, written from the same team files as both hosts."""
    flow = ["```mermaid", '%%{init: {"flowchart": {"diagramPadding": 8}}}%%', "flowchart TD",
            *(f"  s{number}[{one}] --> s{number + 1}[{two}]" for number, (one, two) in enumerate(zip(STEPS, STEPS[1:]), 1)), "```"]
    table = ["| Step | Stage | Owner | Who works, in order | Must pass | You |", "|---|---|---|---|---|---|"]
    last = None
    for item in PIPELINE:
        work = "<br/>Then ".join(", ".join("scene's lead" if role == LEAD else role.replace("-", " ") for role in wave) for wave in item["waves"])
        gate = ", ".join(f"{role.replace('-', ' ')} ({verdict})" for role, verdict in item["gate"].items())
        shown = "" if item["step"] == last else f"{STEPS.index(item['step']) + 1}. {item['step']}" if item["step"] else "After"
        table.append(f"| {shown} | **{item['title']}**<br/>`{item['name']}` | {label(item['owner'])} | {work[0].upper() + work[1:]} | {gate or 'Your choice'} | {item['director']} |")
        last = item["step"]
    jobs = ["| Workflow | Looks first | Checks alone | What you get |", "|---|---|---|---|",
            *(f"| [{label(name)}](../skills/{name}/SKILL.md) | " + ("The one you need | A reviewer who fits" if job["first"] == ANY else
              f"{label(job['first'])} | {label(job['second'])}") + f" | {job['short']} |" for name, job in workflows().items())]
    return "\n".join(("# Production map", "", "Generated by `python tools/studio.py sync`. "
                      "[First session](first-run.md) · [What you decide](../skills/anime-studio/references/director-loop.md) · "
                      "[Department handoffs](departments.md)", "", "## How a film gets made", "", *flow, "",
                      "You approve each step before the next one starts. A change goes back only as far as the step it touches.", "",
                      *table, "", organization_chart(), "", "## One job on its own", "",
                      "These skip the studio and take one file. They give findings, never a PASS.", "", *jobs, "",
                      "## How the studio learns", "",
                      "Every result, and what you said about it, goes into the film's learning log. A lesson becomes a rule only after it wins a blind "
                      "comparison on new shots and you say yes. See [learning](../skills/anime-studio/references/learning.md).", ""))


def studio_facts():
    """What the map in README.md shows: each department, its lead first, the commands that call it, then who only checks."""
    calls = {key: [] for key in DEPARTMENTS}
    for name, job in workflows().items():
        if job["first"] != ANY:
            calls[ROLES[job["first"]]["department"]].append("/" + name)
    rooms = []
    for key, name in DEPARTMENTS.items():
        people = sorted(department_team(key), key=lambda slug: slug != OWNERSHIP[key]["owner"])
        rooms.append((name, [label(slug) for slug in people], calls[key]))
    return rooms, [label(slug) for slug in GATES]


def studio_block():
    return "\n".join(('<p align="center">', "  <picture>", '    <source media="(min-width: 1200px)" srcset="docs/assets/studio-wide.svg">',
                      f'    <img src="docs/assets/studio-tall.svg" alt="{escape(studio_map.words(*studio_facts()))}">', "  </picture>", "</p>"))


def readme():
    """README.md with its map and its table of commands written again from the team files and the workflow folders."""
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    for name, body in {"workflows": jobs_table(), "studio": studio_block()}.items():
        start, end = f"<!-- {name}: python tools/studio.py sync -->", f"<!-- end {name} -->"
        if text.count(start) != 1 or text.count(end) != 1:
            raise ValueError(f"README.md has lost its {name} markers")
        head, rest = text.split(start)
        text = head + start + "\n\n" + body + "\n\n" + end + rest.split(end)[1]
    return text


def verify():
    lost = [path for path in HIDDEN if not (ROOT / path).is_file()]
    if lost:
        raise ValueError(f"Missing: {', '.join(lost)}. Without them the commands don't work and nothing stops an unapproved payment by itself. "
                         "After a ZIP unpack it again with its hidden folders. With Git run: git checkout -- .claude .codex .agents")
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
    for path in ("AGENTS.md", "CLAUDE.md", "skills/anime-studio/SKILL.md", "skills/humanizer/SKILL.md",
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
        raise ValueError("Adapter drift: a removed role or workflow still has " + leftovers()[0].relative_to(ROOT).as_posix())
    if readme() != (ROOT / "README.md").read_text(encoding="utf-8"):
        raise ValueError("The map or the commands in README.md are out of date. Run python tools/studio.py sync")
    overview = ROOT / "docs/production-map.md"
    if not overview.is_file() or overview.read_text(encoding="utf-8") != charts():
        raise ValueError("Production map drift. Run python tools/studio.py sync")
    for path, body in adapters():
        if not (ROOT / path).is_file() or (ROOT / path).read_text(encoding="utf-8") != body:
            raise ValueError(f"Adapter drift in {path}. Run python tools/studio.py sync")
        if path.endswith(".toml"):
            if tomllib.loads(body)["name"] != Path(path).stem:
                raise ValueError("Bad role file " + path)
    return (f"Checked {len(DEPARTMENTS)} departments, {len(ROLES)} roles, {len(ROUTES)} routes, {len(PIPELINE)} stages, "
            f"{len(workflows())} separate workflows and the files for both apps.")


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
    command.add_parser("workflow", help="Show the jobs that work without the studio").add_argument("name", nargs="?", choices=list(workflows()))
    command.add_parser("stamp").add_argument("files", nargs="+")
    args = parser.parse_args()
    if args.command == "sync":
        for path, body in adapters():
            target = ROOT / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(body, encoding="utf-8", newline="\n")
        for path in leftovers():
            path.unlink()
            print(f"Removed {path.relative_to(ROOT).as_posix()}. Its role or workflow is gone.")
        (ROOT / "README.md").write_text(readme(), encoding="utf-8", newline="\n")
        (ROOT / "docs/production-map.md").write_text(charts(), encoding="utf-8", newline="\n")
    elif args.command == "check":
        print(verify())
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
    elif args.command == "workflow":
        for name, job in workflows().items():
            if args.name in (None, name):
                roles = ("Any of the " + str(len(ROLES)) + " roles answers, and a reviewer who fits checks alone." if job["first"] == ANY else
                         f"anime-{job['first']} looks first, anime-{job['second']} checks alone.")
                print(f"{name}\n  {job['short']}\n  Give it {job['give']}. {roles}")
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
