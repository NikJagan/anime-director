# Direct your first film

This guide assumes you already use Codex or Claude Code. Start with a film idea, a drawing, a clip or a rough cut. The studio should do the filing, propose options and tell you which decision matters next. Your first session can end with an agreed brief and a plan for one reference sheet. It costs no generation credits.

## Open the studio once

1. Clone the [repository](https://github.com/NikJagan/anime-director) or extract the entire ZIP into a folder you control. Open the toolkit root, where README.md, AGENTS.md, .agents, .claude and .codex sit together. Keep a sibling folder for the film. Version control for your film is your choice.
2. In a terminal in **anime-director**, use Python 3.11+ and Git. For an extracted ZIP only, run `git init -q` there so the Codex hooks can locate the toolkit. Skip this in a clone. No commit, remote or account is needed for Git here.
3. Run the checks below. Use `python3` in place of `python` throughout if needed. Windows hook commands expect `python`. No pip install is needed for the rehearsal.

```sh
python tools/film.py setup
python tools/studio.py check
python tools/film.py demo
```

Expect a roster check, a temporary practice scene, six sample beats and “Practice complete”. The rehearsal leaves your selected film alone. FFmpeg and FFprobe are for media checks. Chrome or Edge helps with 3D studies. A missing second host is fine.

4. Open a fresh session at this root. Review the local instructions and hooks before enabling them. Allow access only to this toolkit and your intended film folder as needed. [Codex and Claude share the director instructions](../AGENTS.md). Claude reads [CLAUDE.md](../CLAUDE.md). No global skill install is required.
5. Ask the host to name the selected film, the role responsible for location continuity and the person who approves designs. Expect no film on a fresh copy, space director and you. If the wrong film appears, stop and check `ANIME_FILM` and `film.local.txt`. If a host misses the skill, ask it to read AGENTS.md and skills/anime-director/SKILL.md explicitly. Try a fresh session after restoring hidden folders. Hooks are extra checks. They cannot promise to stop every external submission.

## Paste this into your host

> Guide me through my first film using Anime Director. Check the studio and ask one question at a time. I have [idea or files]. Help me choose the full running time, story, art, characters, set, camera and sound. Show what you would put on the first sheet. Keep this local and stop before making images.

You can replace the last two sentences with “Resume my existing film at [path]. Tell me which cut or scene you found and what is still open.” Never initialize over an existing production.

## What the studio should ask you

**First settle scale.** How long is the whole anime including opening, pauses, credits and any end card? Is this a hard delivery limit or a target? Where will people watch it? If unsure, have the studio show what fits in two different lengths. Pick one before allocating shots.

**Then find the story.** Who do we follow, what do they want, what changes and how should the final image feel? What material already exists? The writer offers a short outline and a time budget. An example minute could spend 6 seconds establishing the place, 14 on the want, 18 on the obstacle, 12 on the choice, 7 on its consequence and 3 on the title. Count overlapping sound once. Read it at acting speed. Cut a beat or propose more time if the reaction disappears.

**Choose a look and a world.** Ask which drawings, colours, line weight, movement and mood fit. What must we avoid? Who appears, at what age, height, costume and relationship? What time and place, building materials, props and light sources are possible? Ask which angles the director wants to try in 3D. Offer a simple map for a quiet scene. Show two specific options for undecided choices. The director chooses. See [how to build the sheets](../skills/anime-director/references/design-sheets.md).

**Agree how we hear it.** Which language, subtitling, voices and music? What sound should survive a scene change? Where should the film fall quiet? Confirm format, resolution, frame rate, accessibility, release destinations, deadline, storage, upload permission and budget when relevant. Never ask for a key in chat. Keep unknowns open.

## When you want to animate

Ask whether the creator wants [direct Kie generation](kie.md), a different provider or local editing only. For Kie the host runs the preview, requests one precise confirmation, submits, polls and saves the result. Never ask the creator to upload the same references again. Check [post-production](../skills/anime-director/references/post.md) before choosing music or effects.

See [what you decide at each review](../skills/anime-director/references/director-loop.md) for a sample conversation, how the studio handles revisions and which checks run in software.

## Behind the conversation

Run these from the toolkit. The host can do this for you. Use a fresh sibling path and replace the example names.

```sh
python tools/film.py new "../My film" "Last train"
python tools/film.py intake
python tools/studio.py scene
python tools/film.py scene "Platform" --type dialogue
python tools/film.py status
```

For an existing film use `python tools/film.py use "../My film"` instead of new. On a new project the host fills PROJECT.md, STORY.md, STYLE.md and DIRECTION.md. Tick a choice only on the director's decision. Keep proposals separate. Run `intake` to see the next open item. On an existing production use equivalent records. If a folder is blocked, authorize the intended sibling folder or ask for a portable plan. Never move private footage into the toolkit to solve access.

The director chooses the script after a timed reading, independent script doctor and Humanizer pass. Review a style frame and the lead sheet before expanding the cast. Choose a set and map, then approve numbered shots and a timed rough cut with temporary audio. For each step let the director change only one variable and carry approved decisions forward. [Check before generation](../skills/anime-director/references/department-checks.md), [prepare a take](../skills/anime-director/references/animation.md) and [finish](../skills/anime-director/references/finishing.md).

End a working session with a brief note, for example `python tools/film.py note "Platform plan" "Director chose the dusk setting. Runtime still open. Next compare two outlines." --by "Studio"`. On resume, check the latest note against actual files. Never infer purchase approval from a note.

[Practice exercise](pilot.md) · [Tool reference](tools.md) · [Department owners](departments.md)
