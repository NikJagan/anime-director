# Using the tools

Run everything from the toolkit folder with `python`. On Mac or Linux it may be `python3`.

## Resume or troubleshoot

From the toolkit root, run `python tools/film.py use "../My film"` once with the path to your existing film, then `python tools/film.py status`. Check the selected path, latest note, stage and open decisions. If the wrong film appears, inspect `ANIME_FILM` and `film.local.txt`. Keep footage outside the toolkit.

For setup trouble run `python tools/film.py setup` and `python tools/studio.py check`. Check Python 3.11+, Git, hidden folders and the [host instructions](first-run.md). A missing media tool can wait until you need its feature. For a changed roster, follow [sync instructions](departments.md#change-the-team). For a recurring production issue, see [what to inspect](checks.md).

## Do by hand what the studio does while you talk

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

## Write and time a scene

`python tools/film.py scene "Platform" --type dialogue` makes a folder for a scene, with the [beat sheet](../templates/beats.csv), the [shot list](../templates/shots.md) and the [scene page](../templates/scene.md) in it. Mark the beats that matter most with `y` in the `key` column, then:

```sh
python tools/beats.py sheet path/to/beats.csv
python tools/beats.py cut path/to/film.mp4
python tools/beats.py holds path/to/film.mp4 path/to/beats.csv --voice path/to/voices.wav
python tools/beats.py holds path/to/film.mp4 --line "0:08.5-0:09.3 KEY You look tired." --line "0:10-0:11 Do I?"
```

The first reads the plan. It finds key lines with no reaction after them, subtitles that are too fast to read, shots squeezed into too little time and runs of equal shots. The second measures a finished video. It also names black pictures and drawings that stand completely still, and `--split 0:26 1:01` reports each scene on its own. The third shows how long we stay after each spoken line. It reads a beats.csv, an .srt or lines you type, and `--voice` finds where the voice really stops when you have a clean voice track. All of them point to places to look. The pacing editor decides.

**The list of cuts can be wrong.** Fast movement in a drawn film can look like a cut, and a soft or dark cut can be missed. `--threshold 0.15` finds softer ones. Better, give the real times, as `--cuts 0:02.1,0:05.4` or as a text file with one time on each line. This works in `beats.py`, `frames.py` and `sound.py`.

A sheet saved in Excel may use semicolons and commas in its numbers. That is fine. Save it as "CSV UTF-8" so names with accents survive.

## See and hear it before you draw

```sh
python tools/frames.py reel path/to/beats.csv path/to/Boards "path/to/reel 1.mp4" --voice "path/to/my voice.m4a"
```

This plays every shot at its planned length. Put a picture in the folder and give it the name of the shot, such as `Platform-01.png`. A shot without one is a grey card with its number. Lines and notes from the beat sheet become subtitles you can switch on. `--music` adds a song, quietly. `--ratio 9:16` makes it tall. Earlier reels are never overwritten.

## Look at pictures, shots and joins

```sh
python tools/frames.py board "path/to/board 1.png" one.png two.png three.png four.png
python tools/frames.py still "path/to/take.mp4@3.25" "path/to/Checks/face 1.png"
python tools/frames.py shots path/to/cut.mp4 "path/to/Checks/shots 1"
python tools/frames.py shots path/to/take.mp4 "path/to/Checks/every frame 1" --from 0 --to 2 --all
python tools/frames.py joins path/to/cut.mp4 "path/to/Checks/joins 1" --at 0:12
```

`board` puts clean pictures on one [numbered board](../skills/anime-studio/references/prompts/numbered-boards.md) and writes a key beside it. `take.mp4@3.25` is one moment of a video, and `still` saves it as a clean picture at full size. `shots` shows one frame from each shot, `--every 0.5` one each half second, and `--all` every single frame between two times. Use that for fast movement, where a fault can last two frames. `joins` shows the last and first frames around each cut, which is where a jump comes from. `--at` shows one place, `--large` makes it bigger.

## See what a new version lost

```sh
python tools/compare.py "path/to/the cut you liked.mp4" "path/to/the new cut.mp4"
```

It names every part of the older cut that is gone or shorter, every part that is new, longer or shown again, and what moved. It also says where the same picture became louder or quieter. Three minutes of film take about half a minute. A new colour, a subtitle, a small repair or another word at the same level doesn't show.

## Listen with a ruler

```sh
python tools/sound.py path/to/cut.mp4 --picture "path/to/Checks/sound 1.png"
python tools/sound.py path/to/cut.mp4 --map "path/to/Checks/music 1.png" --cues path/to/cues.csv --music path/to/music.wav
```

The first line measures loudness, peaks, holes, clicks, jumps at the cuts and the moment a phone speaker loses most. It also finds a line that comes back faintly within six seconds, which happens when a voice stays in the music and the music is moved. It draws every sound as a picture and tells you how to read it: a voice where nobody should speak shows up there. The second draws your film with the music under it: what you planned in cues.csv, what is there now, or both. With both it also lists where the two differ. It works on a silent cut too, so you can choose where music goes before you choose a song.

**Is a hit late?** `python tools/sound.py path/to/cut.mp4 --hits 0:12.3,0:15.6` finds where the sharpest sound near each time starts and where it gets loud, because a swing comes before its blow. It names the command that shows the frames around it. That sound can be a word or a drum, so check that it is the one you mean.

With `--voice voices.wav --rest "music and effects.wav"` it also finds words that are covered. From one finished file it can't, and says so. No tool can hear whether a word is clear or the music is right. That takes your ears.

## Start from good examples

```sh
python tools/benchmarks.py find --scene comedy
python tools/benchmarks.py add card.json --by Claude
python tools/benchmarks.py approve B261227-... --words "This one, yes"
python tools/references.py check path/to/shots.md
```

[Benchmarks](../skills/anime-studio/references/benchmarks.md) are your own clips you called good. [Shot references](../skills/anime-studio/references/finding-references.md) are real anime or manga moments, with what we take and what we change. A picture for a shot without one is refused.

## See why every scene exists

```sh
python tools/story.py check
python tools/story.py page --cut path/to/current-cut.mp4
```

This makes one page with each scene's reason, its threads through the story, tags, shots and real examples. [How to fill it in](../skills/anime-studio/references/story-board.md).

## Block a scene in 3D

```sh
python tools/blockout.py build path/to/scene.json "path/to/Open the scene.html"
python tools/blockout.py pictures path/to/scene.json path/to/folder --every
```

Move the camera anywhere, look through a person's eyes, play the beats and keep your own angles. See [blocking a scene](../skills/anime-studio/references/blocking.md). The page uses [three.js](../tools/blockout/vendor/three.LICENSE) and works without internet.

## Make a picture

Make a folder for each picture inside the film folder:

```text
pictures/girl-looks-up/
  prompt.txt
  refs/
    1-face.png
    2-costume.png
```

References are sent in filename order. The prompt should say what each number is for. Run the status command below once to create settings.json. Fill size, quality, purpose, model if paid and [the eight studio fields](../skills/anime-studio/references/department-checks.md) before review. Use zero-padded filenames, for example 01 through 12. Then run status again for the version to review. The commands are examples. Use the actual verdict and version.

Have the two reviewers check the package, then make it. `ask` gets a verdict from a separate read-only Codex run and files its own words. `review` files a verdict from any other separate agent.

```sh
python tools/make_image.py status "../My film/pictures/girl-looks-up"
python tools/make_image.py review "../My film/pictures/girl-looks-up" style-reviewer PASS --version 3f9a1c07be52 --by "Claude agent" --note "Face and ink match reference 1"
python tools/make_image.py ask "../My film/pictures/girl-looks-up" production-supervisor "She has just realised he lied"
python tools/make_image.py make "../My film/pictures/girl-looks-up" --with codex
```

`status` prints the version code of the package and of each take. Give `review` the code the reviewer looked at, so a verdict never lands on a file that changed. A picture made by Codex also needs one reviewer outside Codex. That can be you: `review ... --by "the director"`. The tool looks for the word Codex in `--by`, so write it when the reviewer ran in Codex and leave it out when not.

| `--with` | Uses | Cost |
|---|---|---|
| `codex` | ChatGPT's image tool through the Codex CLI | Counts toward your ChatGPT plan |
| `chatgpt` | Writes a sheet to paste into ChatGPT. File the result with `accept` | Counts toward your ChatGPT plan |
| `api` | OpenAI's image API with `OPENAI_API_KEY` from your environment | Paid per picture. Needs `--expected-cost` and your approval, see [paid runs](#paid-runs) |

`settings.json` names the `shot`, or a list of shots for a board with several. Use `"for": "design"` for a character sheet, prop or place. It also takes a `brief` and the `rules` you used, so the [learning loop](../skills/anime-studio/references/learning.md) can compare results.

Each request makes one picture and is never repeated for you. If you change the prompt, a reference or a setting, both reviews are needed again. Review the finished picture the same way with `--take take-01.png`.

Set up Codex once:

```sh
npm install -g @openai/codex
codex login
```

If PowerShell blocks `codex`, run `codex.cmd` instead.

## Use Codex as a team member

Any specialist can run in Codex, which gives you a second model's opinion:

```sh
python tools/codex_cli.py script-doctor "@../My film/draft.txt" --film "../My film"
python tools/codex_cli.py style-reviewer "Compare picture 1 with reference 2" --film "../My film" --image "../My film/result.png" --image "../My film/face.png"
```

Codex runs read-only here and uses your own sign-in and plan. Use this command when a reviewer must not be able to change files. Agents started inside a Codex session share that session's permissions, whatever their file says. `tools/ask-codex.ps1` is an older Windows helper for a single question.

## Paid runs

An approval covers these exact files, one service and a top cost, and works once.

```sh
python tools/spend.py approve "../My film/pictures/girl-looks-up/prompt.txt" "../My film/pictures/girl-looks-up/settings.json" "../My film/pictures/girl-looks-up/refs/1-face.png" "../My film/pictures/girl-looks-up/refs/2-costume.png" --service openai --top-cost 0.25 --unit USD --words "Yes, make this one"
python tools/spend.py show "../My film/pictures/girl-looks-up/prompt.txt" "../My film/pictures/girl-looks-up/settings.json" "../My film/pictures/girl-looks-up/refs/1-face.png" "../My film/pictures/girl-looks-up/refs/2-costume.png"
```

`python tools/spend.py total "../My film"` adds up the paid runs on record. Your real bill is with the service.

If a file changes, the approval no longer counts. A script that sends paid work, for example to a video model, should call `spend.use(files, service, cost, unit)` just before the request.

This prevents accidents. It is not a lock. The studio asks before the paid calls it knows, and it can't see all of them, for example inside a script an agent wrote. So set a spending cap at the service too, and keep keys out of the film and this toolkit.

## Checks that run by themselves

| When | What happens |
|---|---|
| Before a command or connector call | Recording your approval of a paid run, a rule, a benchmark or a shot without an example asks you first. So does a connector that makes pictures, video or sound, and a command that sends data with a key to a service we don't know. A direct call to a paid service we know is stopped, because paid work goes through the studio's own tools |
| Before a command | A video, sound or picture that was in your film before your last message is never written over. The agent is told to use the next number. Deleting one asks you first. It only reads plain FFmpeg, copy, move and delete commands, and leaves `Checks` alone |
| When you send a message | If the newest result has no reaction from you yet, or a newer video was never logged, the agent sees the commands that save it with your exact words. Nothing is saved by itself |
| When the agent finishes | If the team files are broken, it is sent back once to fix them |
| Before Claude Code shortens its memory | The summary is told what it must keep. Codex has no check for this |
| When a session starts or resumes, or its memory was shortened | The newest progress note is shown. After a resume or shortening, the agent's [saved page](../skills/anime-studio/references/memory.md) comes back too. Without a film, the agent is told to offer the short menu |

They need Python. If it doesn't start, the spending check holds commands and tells you so. The others stay quiet.

They only load when you open this toolkit folder itself, so add your film as a second folder with `--add-dir "../My film"`.

- **Claude Code** asks you to trust the folder, then loads `.claude/settings.json`. Blocking when a check breaks needs version 2.1.295 or newer. On Windows it runs them through Git for Windows, so install that first.
- **Codex** loads `.codex/hooks.json` after you approve the checks in `/hooks`, and again after any change. Codex can't pause to ask, so you run approvals in your own terminal.

## Before making a take

For the optional paid still API, specify the current quoted model in `settings.json` before review. Put the package inside the selected film. Include settings, prompt and numbered references in the same order the command expects. Use distinct reviewer identities and their own evidence. See [the motion procedure](../skills/anime-studio/references/animation.md) for a local handoff or [direct Kie generation](kie.md). The direct route can request approval in a private desktop dialog. Neither creative approval nor a successful tool check authorizes a provider call.

## Post-production

Use [sources, edits and verification](../skills/anime-studio/references/post.md) for every assembly. Run `python tools/verify_patch.py --help` for an audio-only change. The test compares uncompressed float32 masters and optional unchanged encoded picture packets, including timing. This does not replace a full listen.
