# Make a board and a prompt

A video model follows your pictures more than your words, so get the pictures right before you write the prompt. This page takes one scene all the way: a woman runs for the last train and misses it.

```mermaid
flowchart TD
  a[What happens, in one sentence] --> b[Give every moment its seconds]
  b --> c[Draw one picture for each moment]
  c --> d[Put them on a numbered board]
  d --> e{Can a friend follow it?}
  e -->|no| c
  e -->|yes| f[Write the prompt]
  f --> g{Does it match the board?}
  g -->|no| f
  g -->|yes| h[Make the clip]
```

## Let the studio do it

You need the studio [set up](first-run.md). Open the **anime-studio** folder in your app and say what you have. In Codex type `$` instead of `/`.

> /anime-board Put these six pictures in order. She runs for the last train and misses it.

> /anime-prompt Write the Kling prompt for this board. 14 seconds, no talking. I want to feel the moment after the train is gone.

You get the board, a list that says what each number is for, and a prompt to copy. No pictures yet? Then you also get the words for the first picture. Nothing is sent and nothing costs money. The rest of this page shows how to do it by hand, or how to judge what you got.

## 1. Give every moment its seconds

Write one line for each thing that changes. The clip opens on your board for a quarter of a second, and you cut that off later. So the story starts at 0.25.

| Seconds | What happens |
|---|---|
| 0.25 to 2.5 | The train waits. She runs for it, far away |
| 2.5 to 4.75 | Closer. Her scarf flies, her bag swings |
| 4.75 to 6 | Her hand almost reaches the door |
| 6 to 8.25 | The train leaves. She slows down and stops |
| 8.25 to 10.75 | Alone on the platform, from behind. She puts the bag down |
| 10.75 to 14 | Her face. She looks after the train |

Order a whole number of seconds, such as 14. Kling 4.5 takes 3 to 45 through Kie, Kling 3.0 Pro takes 3 to 15, and other sites may offer less.

Reactions need the most care. In the clips we measured, a pause that was only described ("she waits a moment") came back as about half a second. A pause with its own seconds got about nine tenths of the time.

## 2. Draw the pictures

One finished picture for each moment, in the style and shape of your film. ChatGPT, Codex or any other picture tool will do. Ask for one at a time, because a whole sheet asked for at once usually gives one good panel.

Start with the picture that shows her face large, and try until you like her:

```text
One picture, 16:9. Flat 2D anime, clean shapes without outlines, purple and orange
evening sky. Close on the face of a woman with black hair in a bun, a mustard coat and
a teal scarf. She looks to the left. No text, no numbers, no border.
```

Attach that picture to every next request, and say what stays and what changes:

```text
Same woman, same clothes, same sky and same drawing style as the attached picture. New
picture, 16:9: she runs to the left along an empty platform, a brown bag in her hand.
We see her whole body from the side. The train stands on the left. No text, no
numbers, no border.
```

Compare each picture with the one before it:

- She stays on the same side, and so do the train and the light.
- Clothes, hair and the hand that holds the bag stay the same.
- Size and angle change from picture to picture.
- The top left corner is free of faces and hands, because the number goes there.

Fix a wrong hand in the picture. Words in the prompt won't repair it.

## 3. Put them on a board

Only one moment, without a cut? Skip the board. Use one full-screen picture as the start picture, leave the INPUT part out and begin the prompt with "One continuous shot, no cut".

![Six numbered pictures: the train and a small running figure, the run, a hand near the door, the train leaving, the woman alone from behind, and her face](../skills/anime-studio/assets/board-example.svg)

Two pictures across and three down, with a small white number in the top left corner of each and nothing else on it. The numbers are the order in time. This command builds the board, and your own pictures stay as they are. Run it in a terminal in the **anime-studio** folder. It needs FFmpeg, and tells you how to get it if it is missing.

```sh
python tools/frames.py board "../My film/board 1.png" "../My film/1.png" "../My film/2.png" "../My film/3.png" "../My film/4.png" "../My film/5.png" "../My film/6.png" --fit 16:9
```

`--fit 16:9` adds dark bars, so the board has the same shape as the film. Is your film upright? Then end the command with `--ratio 9:16 --fit 9:16`. If the tool says that something was "cut off to fit", look at that picture again. A changed board needs a new name, such as `board 2.png`.

Show the board to somebody who doesn't know the story. If they can't tell you what happened, change a picture before you write a prompt.

## 4. Write the prompt

This is the whole prompt for the board above. Copy it and change the parts you need.

```text
A woman runs for the last train at sunset and misses it. 14 seconds, 16:9, one scene.

INPUT. The picture is a numbered guide with 6 panels. Hold it still and silent from
0.00 to 0.25. At 0.25, HARD CUT to one full-screen moving shot based on panel 1. Do
not zoom out of a panel or pan across the sheet. After the cut show no numbers,
borders or captions.

PEOPLE. Exactly one person, the same woman in all panels: black hair in a bun, mustard
coat, teal scarf, brown bag. Nobody else is on the platform or in the train windows.

DRAWING. Flat 2D anime, clean shapes without outlines, purple and orange evening sky
as in panel 1. Panel 6 decides her face.

PLACE. The train is always on the left. She comes from the right and runs left.

0.25-2.50 Panel 1. Wide, the camera holds still. The train waits. She runs towards it,
small in the picture.
2.50-4.75 CUT, panel 2. She runs closer. The scarf flies behind her, the bag swings.
4.75-6.00 CUT, panel 3. Close on her hand. It reaches for the door handle and misses
by a finger.
6.00-8.25 CUT, panel 4. The train pulls away to the left. She takes two slower steps
and stops. Her arm stays up a little too long.
8.25-10.75 CUT, panel 5. From behind. The train is small now. She lets the bag down
beside her and stands still.
10.75-14.00 CUT, panel 6. Her face. She breathes out. Her eyes follow the train, then
drop. Nobody speaks. The last second is spare.

SOUND. Running steps, wind, the train leaving, then only wind and one breath. No
music, no voice.
```

What each part is for:

| Part | Without it |
|---|---|
| INPUT | The board stays on screen too long, or the camera zooms out of the first panel |
| PEOPLE, with the exact number | Strangers turn up |
| DRAWING | The style changes from shot to shot |
| PLACE | People and trains change sides |
| A new line with seconds for each moment | The reactions get squeezed |
| SOUND, also where it is silent | The model adds music or a voice of its own |

If somebody speaks, write the exact line once, say who says it, and say when the voice stops: "Her last word ends by 4.2. From 4.2 to 5.7 nobody speaks."

## 5. Check it before you pay

1. Do the seconds run from 0 to the end without a gap?
2. Does every number on the board appear in the prompt, and the other way round?
3. Does every important reaction have its own line?
4. Does the text say something a picture doesn't show, such as the bag in the other hand? The picture wins, so correct the picture.
5. Is there a spare second at the end that you can lose?

Then [make the clip](kling.md).

## Which model

Start with Kling 4.5 and keep it for the whole film. Higgsfield, a company that sells video models, used only Kling 4.5 for its own anime, crowds included. Two cases are different:

| Shot | Try |
|---|---|
| A short extra shot without talking, such as a black and white memory | Kling 3.0 Pro. A second costs less than half. The shortest clip is 3 seconds, so trim it. We tried this in one film |
| A wide place without people | No video model. Cut one picture into layers, such as sky, trees and houses, and let them slide slowly past each other in the edit |

Crowds are hard for every model we looked at. Show everybody for a second or two, then cut to faces. [How to plan a group shot](../skills/anime-studio/references/prompts/groups.md)

## When the clip comes back wrong

| What you see | What to change |
|---|---|
| No time to feel anything | Give the reaction its own line and its own seconds, or take out an action before it |
| Her face changes | Add one or two pictures with a large face |
| A stranger sits on an empty chair | Say what we see there, name everybody who is present and give the total |
| The wrong hand holds the cup | Correct the picture |
| The board shows for a moment | Normal. Cut those frames off, with their sound |
| It zooms out of the first panel | Keep the words "HARD CUT" and "Do not zoom out of a panel" |
| Cuts you didn't ask for | Look if the word CUT stands only where you want one. For a clip without any cut write "one continuous shot" |
| The camera goes its own way or hardly moves | Say who it moves with and when it stops: "The camera rises with her and stops when she stands." Draw the view where it ends as one of the pictures |
| The camera tilts where you wanted a cut | "Cut down to the knife" can mean both. Write "CUT. Close on the knife." |
| Music you didn't ask for | Write "No music" and say what we hear in its place |

Most of these numbers come from one film, made with Kling 4.5 in December 2026. Test again when the model changes.

## More for one kind of scene

[A fight](../skills/anime-studio/references/prompts/action.md) · [Talking](../skills/anime-studio/references/prompts/dialogue.md) · [A joke](../skills/anime-studio/references/prompts/comedy.md) · [Everyday life](../skills/anime-studio/references/prompts/slice-of-life.md) · [Groups](../skills/anime-studio/references/prompts/groups.md) · [All the board rules](../skills/anime-studio/references/prompts/numbered-boards.md) · [Seconds, measured](../skills/anime-studio/references/prompts/timing.md)
