# Your first session

The quickest start is to paste [the prompt from the front page](../README.md#start). If that showed you the menu, go on with [step 4](#4-answer-seven-questions).

You need Claude Code or Codex, and an idea, a drawing or a clip. Claude Code needs a [paid Claude plan](https://code.claude.com/docs/en/setup), Codex comes with ChatGPT. The first session needs no other account and no extra money. It takes about half an hour, and you leave with your main choices and a plan for the first pictures.

```mermaid
flowchart TD
  a{Pasted the prompt?}
  a -->|no| c[1. Get the studio]
  c --> d[2. Open it with your film folder]
  d --> e[3. Say hello]
  a -->|yes, I see the menu| f[4. Answer seven questions]
  a -->|yes, but it got stuck| g[See: When something is off]
  e --> f
  f --> h[5. Go through the seven steps]
```

## 1. Get the studio

In a terminal, in a folder you can find again:

```sh
git clone https://github.com/NikJagan/anime-studio
cd anime-studio
python tools/film.py setup
```

It lists what your computer has and how to get the rest. On a Mac or Linux type `python3`, on Windows maybe `py`. You need Python 3.11 or newer now. FFmpeg can wait.

**On a Mac** the Python that is already there is too old. Get one from [python.org](https://www.python.org/downloads/) and double-click **Install Certificates** in its folder. With Homebrew: `brew install python python-tk ffmpeg-full` and `brew link --force ffmpeg-full`. The normal `ffmpeg` can't write titles.

No Git? Use **Code > Download ZIP** and unpack the whole folder. It is called `anime-studio-main`. On Windows with Claude Code install [Git for Windows](https://git-scm.com/downloads/win) anyway. Without it Claude Code blocks every command in this folder.

## 2. Open that folder in your app

Give it a second folder for your film, next to the studio. Films never go inside it.

```sh
mkdir "../My film"
```

Start your app with both. In a desktop app, open **anime-studio** and add the film folder.

| Claude Code | Codex |
|---|---|
| `claude --add-dir "../My film"` | `codex --add-dir "../My film"` |

The app asks if you trust the folder. The studio brings [a few small checks](tools.md#checks-that-run-by-themselves) that run by themselves. One of them stops a paid call until you say yes. In Codex approve them under `/hooks`, and again after an update changes them. Until then they don't run.

## 3. Say hello

Type `/anime-studio` in Claude Code, `$anime-studio` in Codex, or `@anime-studio` in the ChatGPT app. You get a short menu. To begin a film, paste this:

> Guide me through my first film. Ask one question at a time. I have [an idea, a drawing, a clip]. Upload nothing, and stop before making pictures.

To go on with a film you already have:

> Carry on with my film in [folder]. Tell me which cut you found and what is still open.

Nothing in an existing film is overwritten. Let only one chat at a time change the film.

## 4. Answer seven questions

| | The studio asks | Why it comes early |
|---|---|---|
| **Runtime** | How long is the whole film, titles and credits too? Where will people watch it, and is it wide or upright? | Everything else has to fit in it, and every picture is drawn in that shape |
| **Story** | What is your story in two sentences? What do we see first, and what does the last picture leave us feeling? | The opening has to set up the ending |
| **Look** | How should it be drawn, and what should it never look like? | Every picture gets drawn this way. Bring two or three you like |
| **Cast** | Who matters, and what does each one want? | The lines are written from what each person wants |
| **World** | Which places come back? | The studio draws a map, so doors and windows stay where they are |
| **Sound** | Which language? Where should music lead, and where silence? | Music that comes in at the end often covers the voices |
| **Tools and limits** | What is the most you will spend, and may anything leave this computer? | The studio plans within it, and still asks before each payment |

"I don't know yet" is a good answer. The studio then shows you two options, goes on and comes back to it. Put your drawings, clips and script into the new film folder.

## 5. Go through the seven steps

| Step | What you see | What you decide | Only this step |
|---|---|---|---|
| **Idea** | Your own story in two sentences, or two or three to pick from | Which one, and the moment each scene is for | `/anime-ask` three ideas about a lighthouse |
| **Script** | The lines, read aloud with a clock | Which lines stay | `/anime-script-check` |
| **Look** | One finished picture, then people, places and colours | The style, each person, each place | `/anime-ask` a sheet for my hero |
| **Storyboard** | A rough reel with grey cards and your voice, then the boards | The timing first, the pictures second | `/anime-ask` a rough reel, then `/anime-board` |
| **Rough cut** | The boards with voices, music and silence | Whether you feel what you should feel | `/anime-pacing-check` |
| **Animate** | The prompt, the pictures and the exact price | Each paid run, one at a time | `/anime-prompt` |
| **Edit and sound** | The film beside the version you liked last | The cut, the mix and when it is done | `/anime-transitions-check`, `/anime-visuals-check`, `/anime-sound-check` |

You can stop after any step and come back. [How such a talk goes](../skills/anime-studio/references/director-loop.md)

The last column works without a film folder and without the other steps. For anything it doesn't name, type `/anime-ask` and say what you need: a camera angle, a song, a poster, a real anime example. In Codex these names start with `$`.

**Make the rough reel before any pictures.** It is a video of plain grey cards. Each card stays as long as that shot will last, and you hear your own voice. The most common fault is a scene that leaves no time to react, and here you notice it before you have paid for anything. You need FFmpeg from now on.

1. Go through the scene with the studio. It writes the seconds of every moment into a small table, the beat sheet.
2. Play the scene yourself and record it on your phone, with the lines, the noises and the quiet. Put the file in the film folder.
3. Say "make the rough reel with my voice", or run this with your scene's name for Platform. Leave out `--voice` if you have no recording, and `--ratio` if your film is wide.

```sh
python tools/frames.py reel "../My film/Scenes/Platform/beats.csv" "../My film/Scenes/Platform/Boards" "../My film/Scenes/Platform/reel 1.mp4" --ratio 9:16 --voice "../My film/my voice.m4a"
```

If your voice is cut off at the end, the plan is too short. Give those shots more seconds and make `reel 2`. Then turn the subtitles on and play it once to somebody who doesn't know the story. Ask only: what happened? What they missed needs more time or a clearer picture.

## What does it cost?

Story, script, rough reels and all checks use the plan you have with Claude or ChatGPT. Finished pictures come from ChatGPT or a picture service. Moving clips cost extra, about $25 to $55 for one finished minute with [Kling](kling.md#what-it-costs) (30 December 2026). You see the exact price first and say yes to that one clip.

## What leaves my computer?

The tools run on your computer. What you type, and the pictures and frames your app looks at go to its maker, Anthropic or OpenAI. The studio asks before anything goes to another service, and once before your film goes from Claude Code to Codex.

**Only Claude?** Everything works except making pictures through Codex. The studio writes a sheet you can paste into any picture tool, and files what you bring back. **Only Codex?** Codex shouldn't approve its own pictures alone, so the studio asks you to check each one too.

## Get a newer studio

Your film lives in its own folder, so an update can't touch it. Paste this:

> Is there a newer studio? Tell me in three lines what changes for me, and wait for my yes.

Or do it by hand, in the **anime-studio** folder:

```sh
git pull --ff-only --autostash
python tools/studio.py check
```

Then start a new session, because the old one still follows the old pages. Your chosen film stays chosen. Did you change a role or add a workflow of your own? [Keep your changes](departments.md#update-after-your-own-changes).

No Git? Unpack the new ZIP beside the old folder and run `python tools/film.py use "../My film"` in the new one. Take `team/lessons.local.json` with you if it is there, and keep the old folder until the new one works.

## When something is off

| What happens | Try this |
|---|---|
| It can't download, open folders or run commands | You may be in the chat part of the Claude app. Open its **Code** tab and paste it there |
| The app doesn't know `/anime-studio` | Open the **anime-studio** folder itself, not the folder above it, and start a new session. After unpacking a ZIP check that `.claude`, `.agents` and `.codex` came along. They can be hidden |
| It answers like an ordinary assistant | "Read AGENTS.md and skills/anime-studio/SKILL.md, then start again" |
| It opens an old `anime-studio` | A skill with the same name in your personal skills folder wins in Claude Code. Rename or move that one |
| The wrong film comes up, you moved the film folder, or you want to work on another one | `python tools/film.py use "../My film"` |
| It can't open your film folder | Add the folder with `--add-dir`, or allow it when the app asks. Never move a film into the studio |
| Commands are on hold with a message about Python | Install Python 3.11 or newer and open a new terminal |
| Every command is blocked, and the message names Git Bash | Install [Git for Windows](https://git-scm.com/downloads/win), then start a new session |
| "can't open file ... film.py" | The terminal is in another folder. Go to **anime-studio** first |
| You installed Python or FFmpeg and it is still not found | Open a new terminal, and a new session in your app. If only Codex on Windows can't run them, say yes when it asks to go outside its sandbox |
| Anything else | `python tools/film.py setup` and `python tools/studio.py check`, then [more fixes](tools.md#resume-or-troubleshoot) or [ask](https://github.com/NikJagan/anime-studio/issues) |

[Who does what](who-does-what.md) · [Fix a scene](fix-a-scene.md) · [Boards and prompts](prompts.md) · [Kling clips](kling.md) · [Words](words.md) · [All the tools](tools.md) · [Help test it](pilot.md)
