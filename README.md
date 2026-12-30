# Anime Director

Direct an original anime short in **Codex or Claude Code**. Bring an idea, a sketch or an existing cut. You choose what the audience should feel. The studio helps you write, storyboard, animate and finish the film.

**[First setup guide](docs/first-run.md)** · [What you decide](skills/anime-director/references/director-loop.md) · [All roles and stages](docs/production-map.md) · [Studio research](docs/studio-practice.md)

## Try a scene locally

Use Git, Python 3.11+ and either host. This rehearsal needs no provider key, uploads or generation credits.

```sh
git clone https://github.com/NikJagan/anime-director.git
cd anime-director
python tools/film.py setup
python tools/studio.py check
python tools/film.py demo
```

Open the cloned folder in your host. Keep your film in a separate folder. Add FFmpeg and FFprobe for media checks. Try this first prompt.

> Help me make a 45-second short about a potter who misses the last train. Ask one question at a time. Show me two possible endings and how long each needs. Stop before generating images.

## How you direct

```mermaid
flowchart LR
  A[You set the goal] --> B[Studio shows options]
  B --> C{Your call}
  C -->|Revise| B
  C -->|Choose| D[Save the decision]
  D --> E[Review the next cut]
```

Choose the runtime, script, art style, cast, locations, 3D staging and sound. Watch a timed rough cut before buying motion. If three cuts crowd one second, the studio flags it and offers a simpler edit. You can keep a take, recut it, or request another. Approving a board leaves uploads, charges and publication undecided.

## From script to screen

```mermaid
flowchart TD
  A[Story and timed script] --> B[Design sheets and boards]
  B --> C[Animatic with temporary sound]
  C --> D{Room for the reaction?}
  D -->|No| B
  D -->|Yes| E[Review prompt and references]
  E --> F[Approved take or existing footage]
  F --> G[Edit, composite and mix]
  G --> H[Watch the whole film and verify the export]
```

<!-- chart: python tools/studio.py sync -->
**6 departments · 21 specialist roles · 5 independent reviewers included**

| Department | Lead | Responsibility |
|---|---|---|
| Development | Story editor | Premises, evidence, dialogue and complete story map |
| Direction and storyboarding | Shot director | Connected boards and the performance across cuts |
| Art and design | Layout director | Character, prop, palette, location and blocking sheets |
| Prompts and animation | Motion director | Still and motion packages with exact reference order |
| Editing and finishing | Picture editor | Timeline, composites, subtitles and master playback |
| Sound | Sound director | Voice plan, music, effects and final listening pass |
<!-- end chart -->

One [scene lead](skills/anime-director/references/scenes/README.md) guides action, dialogue, comedy or slice of life. The [space director](skills/anime-director/references/blocking.md) checks the map and camera positions. [Independent reviewers](docs/departments.md) check script, pacing, style, production and mix.

## Inside the workflow

- **Write and design.** [Anime Director](skills/anime-director/SKILL.md) routes each request. The [script pass](skills/anime-director/references/script-pass.md) uses [Humanizer](skills/humanizer/SKILL.md). [Design sheets](skills/anime-director/references/design-sheets.md) cover characters, sets and the Higgsfield and ITOKIRI studies.
- **Prompt and animate.** [Six departments](skills/anime-director/references/department-checks.md) contribute to [one ordered prompt](skills/anime-director/references/prompts/README.md). Check [pacing](skills/anime-director/references/pacing.md) and both transitions. [Direct Kling via Kie](docs/kie.md) is optional and requires approval of the exact paid run.
- **Finish and learn.** [Compare cuts](skills/anime-director/references/cut-trials.md), [audition Pixabay and YouTube Audio Library cues](skills/anime-director/references/post.md), then [check the mix and master](skills/anime-director/references/finishing.md). Keep approved [examples](skills/anime-director/references/field-notes.md) and [test lessons](skills/anime-director/references/learning.md) on future scenes.

[Resume or troubleshoot](docs/tools.md) · [Practice prompts](docs/pilot.md) · [Scene research](docs/scene-research.md) · [Change the team](docs/departments.md#change-the-team)

The toolkit has no general license yet. [Humanizer by Siqi Chen](skills/humanizer/LICENSE) and [three.js](tools/blockout/vendor/three.LICENSE) have their own MIT licenses.
