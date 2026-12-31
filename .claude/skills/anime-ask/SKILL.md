---
name: anime-ask
description: Bring in one specialist from the studio for one question or one draft, without starting a whole film. Use for story ideas, a scene or a line, a real anime example, a character, place or colour sheet, a shot list, a camera angle, a rough reel, another cut, music, one sound, titles, a teaser, a poster or an opinion on the whole film. For a check, a board or a prompt use the anime skill with that name.
argument-hint: "[what you need, and a file if there is one]"
---

# Ask one specialist

Follow [one workflow on its own](../../../skills/anime-studio/references/one-workflow.md).

**Needs** one question or one wish, in ordinary words. **Better with** the file it is about. If nothing was typed, show the first column as a short list, ask what they need and wait.

## Who

Take the row that fits and open only its page. If the director names a specialist, take that one. If two rows fit, take the earlier one and say so.

| They want | Answers | Checks alone | Page |
|---|---|---|---|
| Stories to choose from | `anime-screenwriter`, then `anime-story-editor` | `anime-script-doctor` | None. Two or three that differ in what somebody wants and what it costs them. Don't ask for a length first |
| An example from a real anime or manga | `anime-reference-researcher` | You open the link | [Examples](../../../skills/anime-studio/references/finding-references.md) |
| A scene or a line | `anime-screenwriter` | `anime-script-doctor` | [Script](../../../skills/anime-studio/references/script-pass.md) |
| A voice, a translation, subtitles | `anime-dialogue-editor` | `anime-script-doctor` | [Two languages](../../../skills/anime-studio/references/script-pass.md#working-in-two-languages) |
| A person, place, prop or colours | `anime-layout-director` | `anime-style-reviewer` | [Sheets](../../../skills/anime-studio/references/design-sheets.md) |
| A fight, a joke, a quiet scene, a talk | `anime-action-director`, `anime-comedy-director`, `anime-slice-of-life-director` or `anime-dialogue-director` | `anime-pacing-editor` | [Scenes](../../../skills/anime-studio/references/scenes/README.md) |
| The shots for a scene | `anime-shot-director` | `anime-pacing-editor` | [Shots](../../../skills/anime-studio/references/shot-selection.md) |
| A camera angle, or who stands where | `anime-space-director` | `anime-production-supervisor` | [3D](../../../skills/anime-studio/references/blocking.md) |
| A rough reel with grey cards | `anime-picture-editor` | `anime-pacing-editor` | [Rough reel](../../../docs/tools.md#see-and-hear-it-before-you-draw) |
| How something moves, or what a clip costs | `anime-motion-director` | `anime-production-supervisor` | [Movement](../../../skills/anime-studio/references/prompts/timing.md), [price](../../../docs/kie.md) |
| Another cut of one moment | `anime-picture-editor` | `anime-pacing-editor` | [Editing](../../../skills/anime-studio/references/editing.md) |
| What changed between two versions | `anime-picture-editor` | `anime-production-supervisor` | None. `python tools/compare.py OLD NEW` |
| Which music, and where it starts and stops | `anime-music-director` | `anime-mix-checker` | [Music](../../../skills/anime-studio/references/sound/music.md) |
| The sound of a step, a blow, a place | `anime-sound-designer` | `anime-mix-checker` | [Weight](../../../skills/anime-studio/references/sound/weight.md) |
| What we should hear first, and where silence | `anime-sound-director` | `anime-mix-checker` | [Sound](../../../skills/anime-studio/references/sound/README.md) |
| Titles, credits, a teaser | `anime-picture-editor` | `anime-pacing-editor` | [Titles](../../../skills/anime-studio/references/posters-and-titles.md) |
| A poster, a thumbnail, a logo | `anime-layout-director` | `anime-style-reviewer` | [Posters](../../../skills/anime-studio/references/posters-and-titles.md) |
| How to do it themselves, or what a word means | You, without a specialist | Nobody | [The guides](../../../README.md#guides). Read the one that fits and answer from it |
| An opinion on the whole film | `anime-story-editor` | `anime-script-doctor` | [Whole film](../../../skills/anime-studio/references/whole-film.md) |

## Steps

1. Say in one line who you ask and what comes back.
2. Open the file. If the answer hangs on one missing fact, ask for that fact. Otherwise say what you assumed.
3. The specialist answers or drafts. For a choice, bring two or three that really differ, and recommend one.
4. The person in the third column looks alone at anything the director may keep.
5. Hand it back with what was checked, what was not, and one question.

A new cut, reel or sheet goes beside the original as a new file. Making a picture or a clip, uploading and paying are separate steps, each with the director's yes. When one answer turns into a film, offer to [start one](../../../docs/first-run.md).

<!-- Copied from skills/anime-ask/SKILL.md by python tools/studio.py sync. Edit that page. -->
