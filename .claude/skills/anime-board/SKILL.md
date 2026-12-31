---
name: anime-board
description: Make or check one numbered reference board from finished pictures or film frames, without starting the whole studio. Two panels across, a small number in each corner, nothing else on the picture, and a key that says what each number is for. Use to build, order or check a storyboard or reference sheet. Never makes new pictures.
argument-hint: "[some pictures, or a video and times]"
allowed-tools: Bash(python tools/frames.py *) Bash(python3 tools/frames.py *) PowerShell(python tools/frames.py *)
---

# Numbered board

Follow [one workflow on its own](../../../skills/anime-studio/references/one-workflow.md). [Numbered boards](../../../skills/anime-studio/references/prompts/numbered-boards.md) has the exact structure and a sample.

**Needs** three to twelve pictures, usually six, or a film and the times of the frames. **Better with** one sentence about what happens.

## Who

1. `anime-shot-director` puts the pictures in order and gives each number one job.
2. `anime-layout-director` checks sides, sizes, hands and light from panel to panel.
3. `anime-style-reviewer` checks the finished board alone.

## Build

```sh
python tools/frames.py board "../My film/Boards/board 1.png" "../My film/one.png" "../My film/two.png" "../My film/three.png" "../My film/four.png"
python tools/frames.py board "../My film/Boards/board 2.png" "../My film/take.mp4@3.25" "../My film/take.mp4@5" "../My film/three.png" "../My film/four.png"
```

`take.mp4@3.25` is one moment of a video. Add `--fit 16:9` when the board will be the first picture of a video. The tool never overwrites, and it says when a picture was cut or enlarged.

## Check

1. Can somebody new tell the story from the pictures alone?
2. Where everyone is, the start of the action, the closest moment, what it led to, the recovery, and a pose the next shot can leave from. Which one is missing?
3. Do size, height and pose change from panel to panel? Do people, sides, clothes, working hand, sky and place stay? Is each change one that the story wants?
4. Is there a face, hand or blade under a number?
5. Do two panels show the same thing?
6. Is there a subtitle, a blur or a damaged hand on a film frame? Move a few frames.

## What to hand back

When asking for shot or video approval, show the [reference board and timed script](../../../skills/anime-studio/references/director-loop.md#shot-approval-in-chat) together in chat. Embed the numbered image and write out the time ranges before the question.

The board, then the key:

| No. | File and time | Job, and what it does not decide | Seconds in the shot | Camera side, and who stands where | Hands | Line or sound | Shot, or detail only |
|---|---|---|---|---|---|---|---|

If a picture is missing, say exactly what it must show. Making one is a separate step with its own checks, and with a cost if it uses a paid service.

<!-- Copied from skills/anime-board/SKILL.md by python tools/studio.py sync. Edit that page. -->
