# Anime Director

I made this studio while making Trishul, my 3½ minute anime, and it can help you make your own. You say what you want in plain words, and it calls in AI agents with one film job each, like a picture editor or a sound director.

It runs inside [Claude Code](https://code.claude.com/docs/en/overview) and [Codex](https://learn.chatgpt.com/docs/codex/cli). You don't need to draw or write code.

<p align="center">
  <a href="https://youtu.be/4qSFgOh6NvU"><img src="https://i.ytimg.com/vi/4qSFgOh6NvU/maxresdefault.jpg" width="720" alt="TRISHUL, an Indian fantasy anime"></a>
  <br><br>
  <a href="https://youtu.be/4qSFgOh6NvU"><img src="docs/assets/watch-trishul.svg" width="296" alt="Watch TRISHUL on YouTube"></a>
</p>

The hard part for me was timing. AI clips rush, so people react too early and lines start mid sword slash. One cut in my fight scene took about 35 tries. What fixed it was one shot where the fighter gets up, takes a breath and turns his head. That's why the studio tells you how many seconds a reaction gets before you pay for a clip.

## Start

You need a paid Claude plan or ChatGPT, Python 3.11 or newer, and Git. The setup check finds the rest.

1. Open Claude Code or Codex and paste this:

   ```text
   Clone https://github.com/NikJagan/anime-director
   Run its setup check.
   Make an empty folder beside it for my film.
   Then tell me how to open both.
   ```

2. Open the **anime-director** folder in a new session and add your film folder.
3. Say what you want to make, or type `/anime-director` for the menu. In Codex type `$` instead of `/`, in the ChatGPT app `@`.

The first session costs nothing on top of your plan. You can also [set it up by hand](docs/first-run.md).

## Just say it

| You write | What happens |
|---|---|
| Why did we cut away from her so fast? | An answer with times. Nothing changes |
| The cut at 2:57 is jarring | The picture editor plans a fix, the production supervisor checks it |
| I need a new board, same structure as the last ones | The motion director drafts it, two others check it |
| I think I can hear her line twice | The sound director finds where, the mix checker looks on its own |
| The board works, generate it | The seconds and the price, then it waits for your yes |
| I want a 45 second anime about my grandmother's mango tree | The whole studio, starting with one question |

<!-- studio: python tools/studio.py sync -->

<p align="center">
  <picture>
    <source media="(min-width: 1200px)" srcset="docs/assets/studio-wide.svg">
    <img src="docs/assets/studio-tall.svg" alt="You say it in plain words. The studio picks who it needs. Development: Story editor, reference researcher, screenwriter and dialogue editor. Direction and storyboarding: Shot, action, comedy, slice of life and dialogue directors. Art and design: Layout and space directors. Prompts and animation: Motion director. Editing and finishing: Picture editor. Sound: Sound director, music director and sound designer. Another agent checks the work: Script doctor, pacing editor, style reviewer, production supervisor and mix checker. You keep it or change it.">
  </picture>
</p>

<!-- end studio -->

Your old version stays next to the new one. The studio asks before it spends money or sends your film to another company.

## If you only want one part

<!-- workflows: python tools/studio.py sync -->

| Command | What it is for |
|---|---|
| `/anime-director` | The menu, or a whole film step by step |
| `/anime-sound-check` | Sound that jumps, or a line you hear twice |
| `/anime-pacing-check` | Lines that feel rushed, and people with no time to react |
| `/anime-transitions-check` | Why a cut feels wrong, and what would fix it |
| `/anime-visuals-check` | Does she still look like herself, and is it still the same room? |
| `/anime-script-check` | Lines that explain too much, or that nobody would say |
| `/anime-board` | Puts pictures you have on one numbered storyboard sheet |
| `/anime-prompt` | Writes a prompt for a picture or a clip, for you to paste |
| `/anime-ask` | Any one person from the studio, for a shot, a song, a poster |

<!-- end workflows -->

The checks work on any video, anime or not. Put a clip in your film folder and type `/anime-sound-check kitchen.mp4`. It says something like "the background noise jumps at the cut at 0:12". It only measures, it can't hear, so listen there yourself. A check changes nothing until you ask for the fix.

## How a film gets made

<p align="center">
  <picture>
    <source media="(min-width: 1200px)" srcset="docs/assets/path-wide.svg">
    <img src="docs/assets/path-tall.svg" alt="Seven steps: idea, script, look, storyboard, rough cut, animate, edit and sound. You approve each step before the next one starts.">
  </picture>
</p>

The rough cut uses still pictures, so you can fix the timing for free. Have a drawing, a script or a finished cut? Start from there. [What you decide at each step](docs/first-run.md#5-go-through-the-seven-steps)

## What else you need

- FFmpeg (free) for boards, video and sound
- A ChatGPT plan or another picture tool for new pictures
- Money for moving clips. [Kling through a site called Kie](docs/kie.md) costs about $2 for 10 seconds (December 2026)

## More

[Words](docs/words.md) · [Every role](docs/production-map.md) · [Prompts and boards](skills/anime-director/references/prompts/README.md) · [Update](docs/first-run.md#get-a-newer-studio) · [Fix a problem](docs/first-run.md#when-something-is-off) · [Ask me something](https://github.com/NikJagan/anime-director/issues)

Made by [Nik Jagan](https://www.youtube.com/@nikjagan). I haven't picked a license yet. [Humanizer by Siqi Chen](skills/humanizer/LICENSE) and [three.js](tools/blockout/vendor/three.LICENSE) keep their MIT licenses.
