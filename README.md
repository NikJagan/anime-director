# Anime Studio

<p align="center">
  <a href="https://youtu.be/4qSFgOh6NvU"><img src="https://i.ytimg.com/vi/4qSFgOh6NvU/maxresdefault.jpg" width="720" alt="TRISHUL, an Indian fantasy anime"></a>
  <br><br>
  <a href="https://youtu.be/4qSFgOh6NvU"><img src="docs/assets/watch-trishul.svg" width="296" alt="Watch TRISHUL on YouTube"></a>
</p>

I made Trishul, an Indian fantasy anime, with this studio of AI agents.

## Start

Paste this into Claude Code, Codex or any AI tool that can run commands on your computer:

```text
Set up Anime Studio for me.

1. Clone https://github.com/NikJagan/anime-studio into this folder.
   If Git or Python 3.11 or newer is missing, tell me how to get it and wait.
   Don't install anything yourself.
2. In the anime-studio folder, run: python tools/film.py setup
   On a Mac or Linux, use python3.
3. Make an empty folder called "My film" next to anime-studio.
4. Read AGENTS.md in anime-studio and follow it from now on.
   If you can't call a skill it names, open skills/NAME/SKILL.md instead.
5. Tell me in one line if something is missing.
   Then show me the studio's menu and wait for my answer.
```

## How a film gets made

<p align="center">
  <picture>
    <source media="(min-width: 1200px)" srcset="docs/assets/path-wide.svg">
    <img src="docs/assets/path-tall.svg" alt="Seven steps: idea, script, look, storyboard, rough cut, animate, edit and sound. You approve each step before the next one starts.">
  </picture>
</p>

<!-- studio: python tools/studio.py sync -->

<p align="center">
  <picture>
    <source media="(min-width: 1200px)" srcset="docs/assets/studio-wide.svg">
    <img src="docs/assets/studio-tall.svg" alt="You say what you want. The studio picks who it needs. Development: Story editor, reference researcher, screenwriter and dialogue editor. Direction and storyboarding: Shot, action, comedy, slice of life and dialogue directors. Art and design: Layout and space directors. Prompts and animation: Motion director. Editing and finishing: Picture editor. Sound: Sound director, music director and sound designer. Another agent checks the work: Script doctor, pacing editor, style reviewer, production supervisor and mix checker. You keep it or change it.">
  </picture>
</p>

<!-- end studio -->

The studio asks before it spends money, and it keeps your old versions.

## Use one skill on its own

<!-- workflows: python tools/studio.py sync -->

| Command | What it is for |
|---|---|
| `/anime-studio` | The menu, or a whole film step by step |
| `/anime-sound-check` | Sound that jumps, or a line you hear twice |
| `/anime-pacing-check` | Lines that feel rushed, and people with no time to react |
| `/anime-transitions-check` | Why a cut feels wrong, and what would fix it |
| `/anime-visuals-check` | Does she still look like herself, and is it still the same room? |
| `/anime-script-check` | Lines that explain too much, or that nobody would say |
| `/anime-board` | Puts pictures you have on one numbered storyboard sheet |
| `/anime-prompt` | Writes a prompt for a picture or a clip, for you to paste |
| `/anime-ask` | Asks one specialist, for example about a song or a poster |

<!-- end workflows -->

Open the **anime-studio** folder in your tool first. In Codex type `$` instead of `/`. In other tools, ask for the skill by name. The checks work on any video, for example `/anime-sound-check kitchen.mp4`.

## Guides

| Guide | What's in it |
|---|---|
| [Your first session](docs/first-run.md) | Setting up by hand, your first scene, what a film costs, updates and fixes |
| [Who does what](docs/who-does-what.md) | All 21 agents, and what to ask each one for |
| [Fix a scene](docs/fix-a-scene.md) | How to give notes on a video, and which check finds what |
| [Boards and prompts](docs/prompts.md) | From one sentence to a finished prompt, with an example to copy |
| [Kling clips](docs/kling.md) | Making a clip by hand or from the studio, and what it costs |
| [Words](docs/words.md) | What storyboard, rough cut and the rest mean |

Stuck? [Ask me](https://github.com/NikJagan/anime-studio/issues).

## License

[MIT](LICENSE), by [Nik Jagan](https://www.youtube.com/@nikjagan). [Humanizer by Siqi Chen](skills/humanizer/LICENSE) and [three.js](tools/blockout/vendor/three.LICENSE) are MIT too.
