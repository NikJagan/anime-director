---
name: anime-script-check
description: Check one script, scene or set of subtitles without starting the whole studio. Finds lines that explain the picture, sound machine-written, could belong to anyone, or leave no time to react. Use for a script or dialogue check, or to make dialogue sound human. Not for inventing a story.
argument-hint: "[a script or some subtitles]"
disallowed-tools: Edit Write NotebookEdit
---

# Script check

Follow [one workflow on its own](../../../skills/anime-director/references/one-workflow.md).

**Needs** the script as text or a file. **Better with** who the people are to each other, the language it is spoken in, and the length you want.

## Who

1. `anime-script-doctor` reads it cold and marks each line. The [script pass](../../../skills/anime-director/references/script-pass.md) says how. For a short scene its table is enough. For a longer script open the [Humanizer](../../../skills/humanizer/SKILL.md) too.
2. `anime-dialogue-editor` checks the voices, the language and the subtitles.
3. `anime-pacing-editor` checks alone whether every turn has time.

## Questions

1. What does each speaker want from the listener right now?
2. Does a line say what we can already see? If you cut it, who carries its fact now?
3. Cover the names. Who is speaking?
4. Which line is the setup for the turn or joke? Keep it, even if it looks spare.
5. Where does nobody speak, and what do they do there?
6. How long is it, read aloud with the pauses? An agent can only guess, so ask the director to read it with a clock.
7. Is it a new story, or the old one in another order?

## What to hand back

The two or three lines that work best, and why. Then every changed line in this shape:

> **Before:** I'm sorry, I was helping at the temple and lost track of time.
> **After:** I was helping at the temple.
> **Why:** The lie is stronger without the apology. She looks at the tree, and we get there first.

Then the clean script, the time for each scene, and any line in a language nobody here could check, marked UNCHECKED.

The director chooses. Their own wording wins over a neater one.

<!-- Copied from skills/anime-script-check/SKILL.md by python tools/studio.py sync. Edit that page. -->
