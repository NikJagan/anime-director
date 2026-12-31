---
name: anime-prompt
description: Write or check one image or video prompt from finished pictures, without starting the whole studio. All six departments add to it and two reviewers check it. Stops before anything is sent or paid. Use for a Kling or image prompt, or to find out why a take went wrong.
argument-hint: "[some pictures and what should happen]"
allowed-tools: Bash(python tools/frames.py *) Bash(python3 tools/frames.py *) PowerShell(python tools/frames.py *)
---

# Prompt for one shot

Follow [one workflow on its own](../../../skills/anime-studio/references/one-workflow.md).

**Needs** what happens and the length in seconds. **Better with** the pictures the model will get, the shot before and after, the lines, and a take the director liked. Don't hold the prompt back because there are no pictures: see step 2 under [write it](#write-it).

```sh
python tools/frames.py still "../My film/take.mp4@3.25" "../My film/Checks/clean frame 1.png"
```

This saves a clean frame of a film, without a number on it, to send as a picture.

## Who

1. Each department adds one thing it checked in the pictures: `anime-story-editor`, `anime-shot-director`, `anime-layout-director`, `anime-picture-editor`, `anime-sound-director`. The [department checks](../../../skills/anime-studio/references/department-checks.md) list their questions. For one loose prompt outside a film, the motion director may answer for all five, one line each.
2. `anime-motion-director` writes one prompt.
3. `anime-style-reviewer` and `anime-production-supervisor` check it alone, against the pictures.

## Write it

1. Pick the pattern: a [numbered board](../../../skills/anime-studio/references/prompts/numbered-boards.md), a [fight](../../../skills/anime-studio/references/prompts/action.md), or [another kind of shot](../../../skills/anime-studio/references/prompts/README.md).
2. Give every picture one job and say which one wins for face, clothes, place and light. Say who stands or sits where, also at the back. **No pictures yet?** Write both: first the words for the start picture, to paste into any picture tool, then the clip prompt that begins from it. Choose the look yourself and say so in one line. Mark the clip prompt NOT CHECKED AGAINST A PICTURE, and ask for the finished picture as your one question.
3. Give each beat its own seconds. The reaction gets its own too. See [beat timing](../../../skills/anime-studio/references/prompts/timing.md). If the pauses can't all fit the length, say that first, with the length that would fit.
4. Say one change for each time range, the word "cut" where you want one, one camera instruction, exact lines, and where it is silent. **No words yet?** Write [HER LINE], say how many words fit, mark the prompt NOT READY, and make the line your one question.
5. Leave a spare second at the end.

## Check it

- Do opening, beats and spare time add up to the length?
- Does each number and picture appear in the prompt, and the other way round?
- Does a word fight a picture? In our takes the picture won every time, so correct the picture.
- What does the provider allow today for size, shape, length and sound? See [direct Kling](../../../docs/kie.md).

## What to hand back

When asking for shot or video approval, show the [reference board and timed script](../../../skills/anime-studio/references/director-loop.md#shot-approval-in-chat) together in chat. Embed the numbered image and write out the time ranges before the question.

The prompt as plain text, the pictures in order, the settings, and the riskiest moment with a simpler version of it. If the job was to find out why a take failed, say which line or picture caused it.

**Stop here.** Sending it leaves the computer and may cost money. That needs the director's yes for that exact version and its highest cost.

<!-- Copied from skills/anime-prompt/SKILL.md by python tools/studio.py sync. Edit that page. -->
