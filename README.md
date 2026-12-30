# Anime Director

**A virtual anime studio inside [Claude Code](https://code.claude.com/docs/en/overview) and [Codex](https://learn.chatgpt.com/docs/codex/cli).** You direct in plain words. It helps you write, design, storyboard, animate, edit and mix your own short film. No drawing or code needed.

<p align="center">
  <a href="https://www.youtube.com/watch?v=4qSFgOh6NvU"><img src="https://i.ytimg.com/vi/4qSFgOh6NvU/maxresdefault.jpg" width="720" alt="TRISHUL, an Indian fantasy anime"></a>
  <br><br>
  <a href="https://www.youtube.com/watch?v=4qSFgOh6NvU"><img src="docs/assets/watch-trishul.svg" width="296" alt="Watch TRISHUL on YouTube"></a>
  <br>
  3½ minutes, made while building this studio
</p>

## Start

1. Open Claude Code or Codex and paste this:

   ```text
   Clone https://github.com/NikJagan/anime-director
   Run its setup check.
   Make an empty folder beside it for my film.
   Then tell me how to open both in a new session.
   ```

2. Open both folders in a new session.
3. Type `/anime-director`. In Codex commands start with `$`, in the ChatGPT app with `@`.
4. Pick from the menu: a whole film, one check or one specialist.

The first session takes about half an hour and costs nothing extra. [Set it up by hand](docs/first-run.md)

## Make a film, or call one part

<!-- workflows: python tools/studio.py sync -->

| Type | What it does |
|---|---|
| `/anime-director` | Makes a film with you, from the idea to the finished cut |
| `/anime-sound-check` | Finds lost words, jumping music and late effects |
| `/anime-pacing-check` | Finds reactions with no time and lines that race |
| `/anime-transitions-check` | Finds cuts that jump in place, pose, light or sound |
| `/anime-visuals-check` | Finds faces, hands, clothes and places that drift |
| `/anime-script-check` | Finds lines that explain too much or sound machine-made |
| `/anime-board` | Puts your pictures on one numbered board and lists each one |
| `/anime-prompt` | Writes one picture or video prompt and stops before sending |
| `/anime-ask` | Brings in one specialist for an idea, a look, a shot or a song |

<!-- end workflows -->

The other eight work on their own. Put a clip in your film folder and type `/anime-sound-check kitchen.mp4`. It answers: the background noise jumps at 0:12.

## How a film gets made

<p align="center">
  <picture>
    <source media="(min-width: 1200px)" srcset="docs/assets/path-wide.svg">
    <img src="docs/assets/path-tall.svg" alt="Seven steps: idea, script, look, storyboard, rough cut, animate, edit and sound. You approve each step before the next one starts.">
  </picture>
</p>

A script, a drawing or a finished cut is a fine start. [What you decide at each step](docs/first-run.md#5-go-through-the-seven-steps)

<details>
<summary><b>Who does the work</b></summary>

<!-- team: python tools/studio.py sync -->

6 departments, 21 roles, and 5 of them only check.

| Department | Led by | Delivers |
|---|---|---|
| Development | Story editor | Story ideas, real examples, dialogue, subtitles and a map of the whole story |
| Direction and storyboarding | Shot director | Shots and boards that connect, and the acting across cuts |
| Art and design | Layout director | Character, prop, colour and place sheets, poster and logo |
| Prompts and animation | Motion director | Prompts for pictures and clips, with the right pictures attached |
| Editing and finishing | Picture editor | Rough reel, timeline, titles and the finished film |
| Sound | Sound director | Voices, music, effects and the last listen |

<!-- end team -->

[Every role and stage](docs/production-map.md)

</details>

## What you need

| You need | Good to know |
|---|---|
| Claude Code or Codex | Claude Code needs a paid Claude plan. Codex comes with ChatGPT |
| Python 3.11 or newer, and Git | Enough for story, script and planning |
| FFmpeg | For the rough reel, and checking video and sound |
| Pictures | Your ChatGPT plan, or any tool you like |
| Moving clips | A paid video service. [Kling through Kie](docs/kie.md) is built in, about $2 for 10 seconds (December 2026) |

The studio shows the price and asks before every paid run and upload. Set a limit at the service too.

## More

[Glossary](docs/words.md) · [Prompts and boards](skills/anime-director/references/prompts/README.md) · [Update](docs/first-run.md#get-a-newer-studio) · [Fix a problem](docs/first-run.md#when-something-is-off) · [Why it works this way](docs/studio.md) · [Ask a question](https://github.com/NikJagan/anime-director/issues)

Made by [Nik Jagan](https://www.youtube.com/@nikjagan). No general license yet. [Humanizer by Siqi Chen](skills/humanizer/LICENSE) and [three.js](tools/blockout/vendor/three.LICENSE) keep their MIT licenses.
