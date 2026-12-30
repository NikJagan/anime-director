---
name: anime-transitions-check
description: Check how the shots join in one clip, scene or film without starting the whole studio. Finds people who jump to another place or pose, movement that repeats, light or costume that changes, and sound that breaks at the cut. Use for a transitions, joins or continuity check, or when a cut feels jarring. For how long shots last use anime-pacing-check.
argument-hint: "[a video, and a time if you know one]"
allowed-tools: Bash(python tools/frames.py *) Bash(python3 tools/frames.py *) PowerShell(python tools/frames.py *) Bash(python tools/sound.py *) Bash(python3 tools/sound.py *) PowerShell(python tools/sound.py *)
disallowed-tools: Edit Write NotebookEdit
---

# Transitions check

Follow [one workflow on its own](../../../skills/anime-director/references/one-workflow.md).

**Needs** one video. **Better with** the real cut times, if you know them.

## Run

```sh
python tools/frames.py joins "../My film/cut.mp4" "../My film/Checks/joins 1"
python tools/sound.py "../My film/cut.mp4"
python tools/frames.py still "../My film/cut.mp4@0:11.5" "../My film/Checks/mark 1.png"
```

The first draws every cut as a strip: the frames before it, a yellow line, the frames after it. `--at 0:41.5` shows one place, `--large` makes it bigger. The second marks where the background noise jumps. The third saves one full picture. Use it for a hand, a wound or a small mark, because a strip is too small to judge them.

**First check the list of cuts.** Fast movement can look like a cut, and a soft cut can be missed. If both sides of a yellow line are one shot, or the last picture is already another shot, run both again with the real times: `--cuts 0:02.1,0:05.4`. To find a time, run `python tools/frames.py shots` with `--from`, `--to` and `--all`. It shows every frame of a second or two.

## Who

1. `anime-picture-editor` looks at each strip. `anime-sound-director` says what carries over it.
2. `anime-production-supervisor` checks the same strips alone.

## Questions

1. Is everyone on the same side, at the same distance, facing the same way? Count the people and things at the back too. Generated clips move them at every cut. `python tools/frames.py board` puts every shot of one place on one sheet.
2. Does the pose go on from where it was, or does a movement repeat or skip?
3. Same hands, things, clothes, wounds, light and thickness of line?
4. Is the feeling the same, or do we see it change?
5. Had the face, the turn or the blow finished before the cut? How long after the last blow does the first line start?
6. Is anything frozen, slowed, looped or played backwards to hide the join?
7. What do we hear across it?
8. Could one cut do the work of three?
9. Which word fits the join: plain, movement, match, same camera, overlap or fade? If none does, nobody has decided it yet.

[Joins between shots](../../../skills/anime-director/references/transitions.md) says what can carry over a cut, what to try for a fight, a question or a memory, and the order of repairs. Start by taking something away.

## Ask the director to watch

The two or three worst joins, each from ten seconds earlier or from the start, at normal speed. "Did you notice the cut?" A strip can look wrong and still play well, so nothing is repaired on the strip alone.

<!-- Copied from skills/anime-transitions-check/SKILL.md by python tools/studio.py sync. Edit that page. -->
