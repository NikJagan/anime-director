# Anime Director

An anime production house you direct from Claude Code or Codex. Specialists handle story, scenes, shots, pictures and sound, separate reviewers check their work, and every result teaches the next one.

You make the creative choices. Nothing is bought, and no rule is added, without your yes.

**Direct video generation** is available from either host. [Connect Kie and preview a Kling take](docs/kie.md). No provider is needed for setup. For pacing, cuts, music and the sound library, see [the post-production procedure](skills/anime-director/references/post.md).

## First session

Open the extracted toolkit folder in **one** host. Follow the [first-run guide](docs/first-run.md) for setup, a rehearsal without credits and the director interview. Start with this prompt.

> Set up my first anime with me. Check the studio locally. Ask about the full runtime and the story first, then guide my choices for art, cast, location, 3D and sound. Show me the first reference sheet plan before creating images. No uploads or paid runs.

[Who does what](docs/departments.md) | [Director choices and sheets](skills/anime-director/references/design-sheets.md) | [Before generating](skills/anime-director/references/department-checks.md) | [Animation](skills/anime-director/references/animation.md) | [Finishing](skills/anime-director/references/finishing.md) | [Pilot exercise](docs/pilot.md)

<!-- chart: python tools/studio.py sync -->
## The studio

One orchestrator handles film direction and the production desk. The six owners carry decisions between shots. Reviewers report independently to the director.

```mermaid
flowchart TD
  director(["Director"]) --> parent["Orchestrator"]
  parent --> film["Film direction"] & desk["Production desk"]
  film --> d0["Development<br/>· Story editor ·"]
  film --> d1["Direction<br/>and storyboarding<br/>· Shot director ·"]
  film --> d2["Art<br/>and design<br/>· Layout director ·"]
  desk --> d3["Prompts<br/>and animation<br/>· Motion director ·"]
  desk --> d4["Editing<br/>and finishing<br/>· Picture editor ·"]
  desk --> d5["Sound<br/>· Sound director ·"]
  classDef head fill:#f6d58a,stroke:#8a5a00,color:#2b1c00
  classDef job fill:#cfe3d4,stroke:#2f6b45,color:#10281a
  class director head
  class film,desk job
```

| Department | Owner | Other contributors | Delivers |
|---|---|---|---|
| Development | Story editor | Reference researcher, Screenwriter, Dialogue editor | Premises, evidence, dialogue and complete story map |
| Direction and storyboarding | Shot director | Action director, Comedy director, Slice of life director, Dialogue director | Connected boards and the performance across cuts |
| Art and design | Layout director | Space director | Character, prop, palette, location and blocking sheets |
| Prompts and animation | Motion director | — | Still and motion packages with exact reference order |
| Editing and finishing | Picture editor | — | Timeline, composites, subtitles and master playback |
| Sound | Sound director | Music director, Sound designer | Voice plan, music, effects and final listening pass |

**Independent checks** · Script doctor · Pacing editor · Style reviewer · Production supervisor · Mix checker

Call the specialists needed for the decision. Each scene has one performance lead. The shot director owns continuity across the sequence. See [handoffs](docs/departments.md).

## How a scene moves

```mermaid
flowchart TD
  you(["You, the director"]) <-->|"choices and approvals"| boss["Orchestrator"]
  boss --> s_idea["Idea"]
  s_idea --> pick{"What should the<br/>viewer feel change?"}
  pick -->|"Who has the upper hand"| action(["Action director"])
  action --> s_plan
  pick -->|"How we see someone, through a laugh"| comedy(["Comedy director"])
  comedy --> s_plan
  pick -->|"How close we feel to a person or place"| slice_of_life(["Slice of life director"])
  slice_of_life --> s_plan
  pick -->|"What two people know or want from each other"| dialogue(["Dialogue director"])
  dialogue --> s_plan
  s_plan["Plan"] --> s_script["Script"]
  s_script["Script"] -->|READY| s_shots["Shots"]
  s_shots["Shots"] -->|READY| s_pictures["Pictures"]
  s_pictures["Pictures"] -->|PASS| s_animatic["Animatic"]
  s_animatic["Animatic"] -->|READY| s_motion["Motion"]
  s_motion["Motion"] -->|PASS| s_takes["Takes"]
  s_takes["Takes"] -->|PASS| s_cut["Cut"]
  s_cut["Cut"] -->|PASS + READY| s_lessons["Lessons"]
  sound(["Sound department<br/>led by the sound director"]) -.-> s_plan & s_shots & s_pictures & s_animatic & s_motion & s_cut
  log[("Learning log:<br/>every result and<br/>what you said")] --> s_lessons
  s_cut -.-> log
  s_takes -.-> log
  s_pictures -.-> log
  s_lessons -->|"wins on fresh shots, and you say yes"| rules["Better prompts, agents<br/>and order of work"]
  rules -.->|next shot| boss
  shelf[("Clips you approved,<br/>and a real example<br/>for every shot")] -.-> s_shots & s_motion
  s_takes -.->|"you call it a benchmark"| shelf
  classDef person fill:#f6d58a,stroke:#8a5a00,color:#2b1c00
  classDef lead fill:#cfe3d4,stroke:#2f6b45,color:#10281a
  classDef learn fill:#d9dcf5,stroke:#4a51a8,color:#171a45
  class you person
  class sound,action,comedy,slice_of_life,dialogue lead
  class log,s_lessons,rules,shelf learn
```

| Stage | Owner | Who works, in order | Must pass | You |
|---|---|---|---|---|
| **Idea** | Story editor | Reference researcher, then screenwriter, then story editor | Your choice | Choose the idea. |
| **Plan** | Shot director | Scene's lead, then music director and sound designer, then sound director | Your choice | Choose the moment, the angles to try and the feeling of the music. |
| **Script** | Story editor | Screenwriter, then script doctor, then story editor and dialogue editor and scene's lead, then pacing editor | script doctor (READY), pacing editor (READY) | Approve the script. |
| **Shots** | Shot director | Reference researcher, then space director, then shot director and music director, then layout director and scene's lead and pacing editor | pacing editor (READY) | Pick references and camera angles, and approve the shot list. |
| **Pictures** | Motion director | Story editor and scene's lead and shot director and space director and layout director and picture editor and sound director, then motion director, then style reviewer and production supervisor | style reviewer (PASS), production supervisor (PASS) | Choose the pictures. Approve any paid API use. |
| **Animatic** | Picture editor | Picture editor and sound director and music director and sound designer, then scene's lead and pacing editor | pacing editor (READY) | Approve the timing and the music idea. |
| **Motion** | Motion director | Story editor and scene's lead and shot director and space director and layout director and picture editor and sound director, then motion director, then style reviewer and production supervisor | style reviewer (PASS), production supervisor (PASS) | Approve the exact paid run. |
| **Takes** | Picture editor | Style reviewer and production supervisor, then picture editor | style reviewer (PASS), production supervisor (PASS) | Keep, recut or redo. Say when one is a benchmark. |
| **Cut** | Picture editor | Picture editor and dialogue editor, then music director and sound designer, then sound director, then scene's lead and pacing editor and mix checker | pacing editor (READY), mix checker (PASS) | Approve the scene, with your own ears. |
| **Lessons** | Orchestrator | Production supervisor | Your choice | Pick between blind pairs. Only you make a rule. |
<!-- end chart -->

## Coming back to a film

```sh
python tools/film.py use "../My film"
python tools/film.py status
```

`use` is only needed once. `status` shows the newest handoff note, each scene's stage, who works next, what must pass, what you have to decide and which results still need your reaction.

Then open the toolkit as before and say what you want:

| You want to | Say or run |
|---|---|
| Carry on | "Continue from the last note" |
| Start a scene | `python tools/film.py scene "Kitchen" --type comedy` |
| Fix one thing | Name the scene, the second and what feels wrong. Work goes back only as far as it must |
| Try camera angles | "Block this scene in 3D" |
| React to a result | "I like this one, but the hand is wrong." Your words are saved as they are |
| Set a standing rule | "Always" or "never". It applies from the next prompt |
| Stop for today | "Leave a handoff note" |

**Already have a film made another way?** Point `use` at its folder. Your files stay as they are. Add a `scene.md` from [templates](templates/scene.md) to a scene when you want `status` to follow it.

## Who leads a scene

What the viewer should feel change picks the director.

| If this changes | Lead |
|---|---|
| Who has the upper hand | Action director |
| How we see someone, through a laugh | Comedy director |
| How close we feel to a person or place | Slice of life director |
| What two people know or want from each other | Dialogue director |

The sound department joins at the plan, so music has room to land. See [scene directors](skills/anime-director/references/scenes/README.md) and [sound](skills/anime-director/references/sound/README.md).

```sh
python tools/studio.py scene comedy
python tools/studio.py stage script --scene comedy
python tools/studio.py plan music
```

## How it learns

Every result is logged with its prompt, its checks and what you said. When the same thing shows up in two shots, an agent can suggest a lesson. It is tried on fresh shots, and you pick between A and B without knowing which is new. Three wins and your yes make it a rule. Lessons that stop helping are removed, and each stage keeps five at most.

Your film's records stay in your film folder. See [the learning loop](skills/anime-director/references/learning.md).

## What each part needs

| For | You need |
|---|---|
| Story, scenes, shots and reviews | Claude Code or Codex |
| Pictures | Codex CLI signed in to ChatGPT, or ChatGPT in a browser, or an OpenAI API key |
| 3D scenes | Chrome or Edge |
| Animation | [Direct Kie and Kling](docs/kie.md) or manual provider handoff. You approve each run |
| Cutting, sound and measuring | [FFmpeg](https://ffmpeg.org/) |

[Using the tools](docs/tools.md) covers pictures, 3D, timing, paid runs and the checks that run by themselves.

## Change the team

Edit [roles](team/roles.json), [order of work](team/pipeline.json) or [scene types](team/scenes.json), then:

```sh
python tools/studio.py sync
python -m unittest discover -s tools
```

`sync` rebuilds the agent files and the flow charts above. Restart the session afterwards. Rules for one film belong in that film's folder.

## If something fails

| Problem | Try |
|---|---|
| `/anime-director` is missing | Open the toolkit folder itself, then restart the session |
| "Adapter drift" or an old flow chart | `python tools/studio.py sync` |
| "This exact package still needs a PASS" | Something changed since the review. Have it reviewed again |
| "No unused approval" | Look at the files and cost, then approve again. Each yes works once |
| "No film chosen" | `python tools/film.py use "path/to/film"` |
| Codex says it reached a limit | Wait for your plan to reset, or use another `--with` |

## Read more

[Orchestrator rules](AGENTS.md) · [Director skill](skills/anime-director/SKILL.md) · [Research behind the team](docs/studio.md) · [Research behind the scenes](docs/scene-research.md) · [Failures and who fixes them](docs/checks.md)

The humanizer is by Siqi Chen, under the [MIT License](skills/humanizer/LICENSE). three.js is under the [MIT License](tools/blockout/vendor/three.LICENSE). The rest of this repo has no public license yet. It contains no film art, and none should be added.
