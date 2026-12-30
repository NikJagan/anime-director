# Using the tools

Run everything from the toolkit folder with `python`. On Mac or Linux it may be `python3`.

## Resume or troubleshoot

From the toolkit root, run `python tools/film.py use "../My film"` once with the path to your existing film, then `python tools/film.py status`. Check the selected path, latest note, stage and open decisions. If the wrong film appears, inspect `ANIME_FILM` and `film.local.txt`. Keep footage outside the toolkit.

For setup trouble run `python tools/film.py setup` and `python tools/studio.py check`. Check Python 3.11+, Git, hidden folders and the [host instructions](first-run.md). A missing media tool can wait until you need its feature. For a changed roster, follow [sync instructions](departments.md#change-the-team). For a recurring production issue, see [what to inspect](checks.md).

## Write and time a scene

Copy [beats.csv](../templates/beats.csv), [shots.md](../templates/shots.md) and [scene.md](../templates/scene.md) into the film folder. Mark the beats that matter most with `y` in the `key` column, then:

```sh
python tools/beats.py sheet path/to/beats.csv
python tools/beats.py cut path/to/film.mp4
python tools/beats.py holds path/to/film.mp4 path/to/beats.csv --voice path/to/voices.wav
```

The first finds key lines with no reaction after them, subtitles that are too fast to read and runs of equal shots. The second measures a finished video, and `--split 0:26 1:01` reports each scene on its own. The third shows how long we stay after each spoken line. It reads a beats.csv or an .srt, and `--voice` finds where the voice really stops when you have a clean voice track. All three point to places to look. The pacing editor decides.

## Start from good examples

```sh
python tools/benchmarks.py find --scene comedy
python tools/benchmarks.py add card.json --by Claude
python tools/benchmarks.py approve B261227-... --words "This one, yes"
python tools/references.py check path/to/shots.md
```

[Benchmarks](../skills/anime-director/references/benchmarks.md) are your own clips you called good. [Shot references](../skills/anime-director/references/finding-references.md) are real anime or manga moments, with what we take and what we change. A picture for a shot without one is refused.

## See why every scene exists

```sh
python tools/story.py check
python tools/story.py page --cut path/to/current-cut.mp4
```

This makes one page with each scene's reason, its threads through the story, tags, shots and real examples. [How to fill it in](../skills/anime-director/references/story-board.md).

## Block a scene in 3D

```sh
python tools/blockout.py build path/to/scene.json "path/to/Open the scene.html"
python tools/blockout.py pictures path/to/scene.json path/to/folder --every
```

Move the camera anywhere, look through a person's eyes, play the beats and keep your own angles. See [blocking a scene](../skills/anime-director/references/blocking.md). The page uses [three.js](../tools/blockout/vendor/three.LICENSE) and works without internet.

## Make a picture

Make a folder for each picture inside the film folder:

```text
pictures/girl-looks-up/
  prompt.txt
  refs/
    1-face.png
    2-costume.png
```

References are sent in filename order. The prompt should say what each number is for. Run the status command below once to create settings.json. Fill size, quality, purpose, model if paid and [the eight studio fields](../skills/anime-director/references/department-checks.md) before review. Use zero-padded filenames, for example 01 through 12. Then run status again for the version to review. The commands are examples. Use the actual verdict and version.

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

`settings.json` names the `shot`, or a list of shots for a board with several. Use `"for": "design"` for a character sheet, prop or place. It also takes a `brief` and the `rules` you used, so the [learning loop](../skills/anime-director/references/learning.md) can compare results.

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

If a file changes, the approval no longer counts. A script that sends paid work, for example to a video model, should call `spend.use(files, service, cost, unit)` just before the request.

This prevents accidents. It is not a lock, because an agent with a shell could go around it. Set a spending cap at the provider too, and keep keys out of the film and this toolkit.

## Checks that run by themselves

| When | What happens |
|---|---|
| Before a command or connector call | Recording your approval of a paid run, rule or benchmark asks you first. A connector that generates pictures, video or sound asks too. A direct call to a known paid service is stopped |
| When the agent finishes | If the team files are broken, it is sent back once to fix them |
| Before Claude Code shortens its memory | The summary is told what it must keep. Codex has no way to do this |
| When a session starts or resumes, or its memory was shortened | The newest progress note is shown. After a resume or shortening, the agent's [saved page](../skills/anime-director/references/memory.md) comes back too |

They only load when you open this toolkit folder itself, so add your film as a second folder with `--add-dir "../My film"`.

- **Claude Code** asks you to trust the folder, then loads `.claude/settings.json`. Blocking when a check breaks needs version 2.1.295 or newer.
- **Codex** loads `.codex/hooks.json` after you approve the checks in `/hooks`, and again after any change. Codex can't pause to ask, so you run approvals in your own terminal.

## Before making a take

For the optional paid still API, specify the current quoted model in `settings.json` before review. Put the package inside the selected film. Include settings, prompt and numbered references in the same order the command expects. Use distinct reviewer identities and their own evidence. See [the motion procedure](../skills/anime-director/references/animation.md) for a local handoff or [direct Kie generation](kie.md). The direct route can request approval in a private desktop dialog. Neither creative approval nor a successful tool check authorizes a provider call.

## Post-production

Use [sources, edits and verification](../skills/anime-director/references/post.md) for every assembly. Run `python tools/verify_patch.py --help` for an audio-only change. The test compares uncompressed float32 masters and optional unchanged encoded picture packets, including timing. This does not replace a full listen.
