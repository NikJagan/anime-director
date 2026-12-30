# Your first session

You need Claude Code or Codex, and an idea, a drawing or a clip. Claude Code needs a [paid Claude plan](https://code.claude.com/docs/en/setup), Codex comes with ChatGPT. The first session needs no other account, no key and no extra money. Plan about half an hour. You end with your main choices and a plan for the first pictures.

## 1. Get the studio

In a terminal, in a folder you can find again:

```sh
git clone https://github.com/NikJagan/anime-director
cd anime-director
python tools/film.py setup
```

It lists what your computer has and how to get the rest. On a Mac or Linux type `python3`, on Windows maybe `py`. You need Python 3.11 or newer now. FFmpeg can wait.

**On a Mac** the Python that is already there is too old. Get one from [python.org](https://www.python.org/downloads/) and double-click **Install Certificates** in its folder. With Homebrew: `brew install python python-tk ffmpeg-full` and `brew link --force ffmpeg-full`. The normal `ffmpeg` can't write titles.

No Git? Use **Code > Download ZIP** and unpack the whole folder. It is called `anime-director-main`. On Windows with Claude Code install [Git for Windows](https://git-scm.com/downloads/win) anyway. Without it Claude Code blocks every command in this folder.

## 2. Open that folder in your app

Give it a second folder for your film, next to the studio. Films never go inside it.

```sh
mkdir "../My film"
```

Then start your app with both folders. In a desktop app, open **anime-director** and add the film folder.

| Claude Code | Codex |
|---|---|
| `claude --add-dir "../My film"` | `codex --add-dir "../My film"` |

The app asks whether you trust the folder. The studio brings [a few small checks](tools.md#checks-that-run-by-themselves) that run by themselves, and one of them asks you before a paid call. Codex asks you to approve each one under `/hooks`.

## 3. Say hello

Type `/anime-director` in Claude Code, `$anime-director` in Codex, or `@anime-director` in the ChatGPT app. You get a short menu. To begin a film straight away, paste this:

> Guide me through my first film. Ask one question at a time. I have [an idea, a drawing, a clip]. Upload nothing, and stop before making pictures.

To go on with a film you already have:

> Carry on with my film in [folder]. Tell me which cut you found and what is still open.

Nothing in an existing film is overwritten. A second chat can do a small check meanwhile, but let only one of them change the film. The work stops when your computer sleeps.

## 4. Answer seven questions

| | The studio asks | Why it comes early |
|---|---|---|
| **Runtime** | How long is the whole film, titles and credits too? Where will people watch it, and is it wide or upright? | Everything else has to fit in it, and every picture is drawn in that shape |
| **Story** | Who do we follow, what changes, what do we see first, and what does the last picture leave us feeling? | The ending decides what the first minute is for |
| **Look** | How should it be drawn, and what should it never look like? | Two or three pictures you like say more than words |
| **Cast** | Who matters, and what does each one want? | A want gives every line a reason |
| **World** | Which places come back? | A place you return to needs a map |
| **Sound** | Which language? Where should music lead, and where silence? | Music added at the end fights the voices |
| **Tools and limits** | What is the most you will spend, and may anything leave this computer? | A limit is not a yes to spend it |

"I don't know yet" is a good answer. The studio then shows you two options, goes on and comes back to it. Start with a character or a picture if that is what you have, and put your drawings, clips and script into the new film folder.

## 5. Go through the seven steps

| Step | What you see | What you decide | Only this step |
|---|---|---|---|
| **Idea** | Two or three stories that cost the hero something different | Which one, and the moment each scene is for | `/anime-ask` three ideas about a lighthouse |
| **Script** | The lines, read aloud with a clock | Which lines stay | `/anime-script-check` |
| **Look** | One finished picture, then people, places and colours | The style, each person, each place | `/anime-ask` a sheet for my hero |
| **Storyboard** | A rough reel with grey cards and your voice, then the boards | The timing first, the pictures second | `/anime-board` |
| **Rough cut** | The boards with voices, music and silence | Whether you feel what you should feel | `/anime-pacing-check` |
| **Animate** | The prompt, the pictures and the exact price | Each paid run, one at a time | `/anime-prompt` |
| **Edit and sound** | The film beside the version you liked last | The cut, the mix and when it is done | `/anime-transitions-check`, `/anime-visuals-check`, `/anime-sound-check` |

You can stop after any step and come back. [How such a talk goes](../skills/anime-director/references/director-loop.md)

The last column works without a film folder and without the other steps. For anything it doesn't name, type `/anime-ask` and say what you need: a camera angle, a song, a poster, a real anime example. In Codex these names start with `$`.

**The rough reel is worth the most.** The fault that comes back most often is a scene that leaves no time to react, and you can hear it on grey cards before you have paid for anything. First the studio writes the lengths into the beat sheet with you. Then record yourself playing the scene, with the lines, the noises and the quiet. Put the file in the film folder and run this. Leave out `--voice` if you have no recording, and `--ratio` if your film is wide.

```sh
python tools/frames.py reel "../My film/Scenes/Platform/beats.csv" "../My film/Scenes/Platform/Boards" "../My film/Scenes/Platform/reel 1.mp4" --ratio 9:16 --voice "../My film/my voice.m4a"
```

Turn the subtitles on and play it once to somebody who doesn't know the story. Ask only: what happened? What they missed needs more time or a clearer picture.

## What does it cost?

Story, script, plans, rough reels and all checks use the plan you have with Claude or ChatGPT. Finished pictures come from ChatGPT or from a picture service. Moving clips cost money. [Kling through Kie](kie.md) is built in, about $2 for ten seconds in full HD (30 December 2026). You will throw some clips away. Plan to buy two to four times the seconds you show, so about $25 to $55 for one finished minute. People who make films alone report 7 to 25 hours of work for that minute. You see the exact price first and say yes to that one clip.

## What leaves my computer?

The tools run on your computer. What you type, and the pictures and frames your app looks at, go to the maker of that app, Anthropic or OpenAI, as in any talk with it. The studio asks before anything goes to another service, and once before your film goes from Claude Code to Codex.

**Only Claude?** Everything works except making pictures through Codex. The studio writes a sheet you can paste into any picture tool, and files what you bring back. **Only Codex?** For pictures made by Codex you are one of the two people who check them.

## What the studio does behind the talk

You can run these yourself, but you don't have to.

```sh
python tools/film.py demo                                  # practise, then throw it away
python tools/film.py new "../My film" "Last train"         # an empty folder, or one with your drawings in it
python tools/film.py intake                                # the next open question
python tools/film.py answer Runtime "45 seconds, on phones"   # add --open when it isn't decided yet
python tools/film.py scene "Platform" --type dialogue      # working pages for one scene
python tools/film.py status                                # where we are and what comes next
python tools/film.py note "Platform" "Dusk is chosen. Runtime open." --by "Studio"
```

## Get a newer studio

Your film lives in its own folder, so an update can't touch it. Paste this:

> Is there a newer studio? Tell me in three lines what changes for me, and wait for my yes.

Or do it by hand, in the **anime-director** folder:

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
| The app doesn't know `/anime-director` | Open the **anime-director** folder itself, not the folder above it, and start a new session. After unpacking a ZIP check that `.claude`, `.agents` and `.codex` came along. They can be hidden |
| It answers like an ordinary assistant | "Read AGENTS.md and skills/anime-director/SKILL.md, then start again" |
| It opens an old `anime-director` | A skill with the same name in your personal skills folder wins in Claude Code. Rename or move that one |
| The wrong film comes up, you moved the film folder, or you want to work on another one | `python tools/film.py use "../My film"` |
| It can't open your film folder | Add the folder with `--add-dir`, or allow it when the app asks. Never move a film into the studio |
| Commands are on hold with a message about Python | Install Python 3.11 or newer and open a new terminal |
| Every command is blocked, and the message names Git Bash | Install [Git for Windows](https://git-scm.com/downloads/win), then start a new session |
| "can't open file ... film.py" | The terminal is in another folder. Go to **anime-director** first |
| You installed Python or FFmpeg and it is still not found | Open a new terminal, and a new session in your app. If only Codex on Windows can't run them, say yes when it asks to go outside its sandbox |
| Anything else | `python tools/film.py setup` and `python tools/studio.py check`, then [more fixes](tools.md#resume-or-troubleshoot) or [ask](https://github.com/NikJagan/anime-director/issues) |

[Help test it](pilot.md) · [Words](words.md) · [Tools](tools.md) · [Who does what](departments.md)
