# Anime Director

A portable production team for original animated films. Start with a creative question, work through a timed scene and compare the finished cut with the intended performance. The same briefs work in Codex, Claude Code or a plain chat with file access.

## Start here

1. Open this checkout as the project. Keep film materials, review evidence, provider settings and secrets in a separate directory. Give the host read access to the specific film when required.
2. In Claude Code use `/anime-director`. In Codex use `$anime-director`. In other hosts load [AGENTS.md](AGENTS.md), the [director skill](skills/anime-director/SKILL.md) and [role instructions](team/roles.json). The host must support delegation to run reviewers separately.
3. Try this assignment with a short scene you own.

> Find the first frame where the listener knows the speaker is lying. Give me a silent staging and the shortest spoken version. Have comedy, dialogue and picture assess it separately. Preserve the current artwork. Report a specific edit and the evidence that would justify a pickup. No generation.

Use the [scene card](templates/scene.md) in your film folder. Read the [studio research](docs/studio.md) for the decisions behind the team and the [failure checks](docs/checks.md) for concrete tests.

## Who does what

The parent directs, records decisions and allocates work. Twelve roles are available on demand.

| Stage | Members | Deliverable |
|---|---|---|
| Development | Reference researcher, screenwriter, story editor | Evidence, a playable scene, continuity and payoff |
| Performance | Dialogue editor, comedy editor | Timed delivery, audience knowledge and reactions |
| Staging | Layout director, action editor, motion director | Geography, contact, camera and prompt |
| Edit | Picture editor, sound editor | Cut boundaries, breathing room, voice, effects and score |
| Independent checks | Style reviewer, production supervisor | Two decisions at input and again on the actual result |

Each role has its own [brief](team/roles.json). The central instructions define dependencies. A reviewer may ask for missing material. A review never authorizes spending.

## Local tools

Python 3.11+ with the standard library. The checked-in adapters work without a Python setup.

```sh
python tools/studio.py plan draft comedy background
python tools/studio.py plan action motion input
python tools/studio.py check
python tools/test_studio.py
python tools/studio.py stamp direction.txt settings.json reference01.png reference02.png
```

Run the last command from the appropriate location with real paths. Keep the digest and evidence in the film directory. Reordering different references changes the digest. The planner lists roles and the check validates the adapters. Neither tool invokes a model, watches files or certifies artwork.

Edit **team/roles.json** once and run `python tools/studio.py sync` and `python tools/studio.py check`. Commit the regenerated .claude, .codex and .agents files with the change. Keep reusable craft guidance in skills/anime-director. Add film-specific overrides in the film directory. Restart or reload the host project after changing agent definitions.

## Optional Windows handoff

From this directory in PowerShell, check the installed Codex executable first.

```powershell
.\tools\ask-codex.ps1 -Check
.\tools\ask-codex.ps1 -Question "Review the scene template for missing listener cues."
```

The second command runs a real ephemeral read-only Codex request using the local user's own sign-in and may consume usage. It forwards the supplied question on standard input. It does not share credentials with Claude. Supply `-CodexPath` if the installed executable is outside discovery. Claude Desktop needs authorized local file access and a shell-capable environment to run the helper. File-only hosts can still use the briefs. No account bridge or background service is required.

[Codex non-interactive mode](https://developers.openai.com/codex/noninteractive) · [Claude Code agents](https://code.claude.com/docs/en/sub-agents) · [Claude Code skills](https://code.claude.com/docs/en/skills)

Private distribution. No public license or film asset rights are granted by this checkout.
