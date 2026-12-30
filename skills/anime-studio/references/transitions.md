# Joins between shots

The picture editor makes each join. The sound director says what we hear across it. Somebody who made neither checks it.

One question decides a join: does anyone watching at normal speed notice it, and does the story want them to?

The numbers here come from one finished film at 24 frames a second, compared with the versions its director turned down. Test them on yours.

## 1. Take something out first

Most bad joins have one shot too many. Remove the extra angle, the extra blow or the run-up, and watch again before you add anything. In that film the join from the last blow to the next line took about 35 tries. The one that worked had one cut fewer, and gave the person one whole shot to stand up, breathe and turn. Take out every extra shot at once. With one of two left in, it still jumps.

The same 2.8 seconds failed when two angles shared them. Time only helps when nothing interrupts it.

## 2. Say what goes across

Name one thing that crosses the cut. If you can't, finish the shot properly and cut hard. That works nearly always.

| What crosses | How |
|---|---|
| A finished face or gesture | Stay 17 to 32 frames after it ends, then a hard cut. 12 was too few |
| A look | Cut to what they see for about a second. Come back while the eyes are still on it |
| A movement | Cut inside a turn and finish it in the next shot, or leave before its first drawing. Two frames into it looks like a mistake |
| A line | Start it 6 to 12 frames before the cut, or let its end run up to 0.4 seconds over the next picture |
| A sound | Start it about 8 frames early. Keep the background level |
| One object, same size, angle and place | Then everything around it can change on a hard cut |
| Light | Let the shot fall toward the next place's colour for about two seconds, then cut |
| Something passing the camera: cloth, dust, a body | Changing side in a fight, once. It never covers the contact |

A fade or a dissolve says that time passes. Keep it for that, and check that no jump hides under it.

Write one word for each join in the shot list, as animators do on their boards: **plain**, **movement**, **match**, **same camera**, **overlap** or **fade**. A blank means nobody has decided.

## Joins people ask for

| From, to | Try this |
|---|---|
| Last blow, into talk | One shot of the recovery. The line starts nearly 3 seconds after the blow, inside that shot or just after a cut on the turn |
| Insult, into the answer | Let the face finish. Cut hard to the face that received it. Then the hand |
| Question, into question | Stay on the speaker to the end of the line. Give the listener about 32 quiet frames. Start the next close shot on its first strong sound |
| Threat, into calm | Show the face it lands on before anyone speaks |
| Attack, into a wound | Show the stroke that did it. Leave while the blade still runs off the edge. Same side, same grip |
| Into a memory | Cut hard from a small action. One moving shot of about 3 seconds. Try a short hush before it, and try its sound a few frames early |
| Out of a memory | Cut hard to a settled face. The last sound runs over the cut and fades within a second. No words in the last second |
| Two takes of one person | Put another subject between them for about 22 frames, or change size and side clearly |
| Into a new place | 2 to 3 seconds to arrive when nobody speaks. A sound can come first |
| Into a poster, or the end | See [endings](posters-and-titles.md) |

All other lengths are in the [table of pauses](pacing.md#starting-numbers).

## Look at both sides

```sh
python tools/frames.py joins film.mp4 "../My film/Checks/joins"
python tools/sound.py film.mp4
```

The first draws every cut as a strip: the last frames before it, a yellow line, the first frames after it. The second marks where the background noise jumps. First check the list. Fast movement can look like a cut, and a soft cut can be missed. Then run both again with the real times, such as `--cuts 0:02.1,0:05.4`. For a hand or a small mark save the full picture with `python tools/frames.py still`. Then compare, for everyone in the shot:

| Compare | The join jumps when |
|---|---|
| Side of the picture, distance, facing | Someone swaps sides or stands closer than a moment ago |
| Pose and the stage of the movement | An arm goes back to where it was, or skips ahead |
| Eyes | They look at a different place |
| Hands and things | The other hand holds it, or it has gone |
| Clothes, wounds, hair, light | One side is wet, torn or lit from the other side |
| Size of the face and thickness of the line | It looks like another film |
| People and things at the back | Somebody has changed seats, or there is one more of them |
| Feeling | Shocked on one side, calm on the other |
| Sound | The air changes on the exact frame of the cut |

A person should be moving soon after the cut. The camera shouldn't: starting on a camera move that is already running feels like a bump.

Three cuts in a second usually confuse. They can work when one thing stays in the same place in all of them, so the eye has nothing to look for.

## When a join still jumps

Work down this list and stop when the join disappears. The order is ours. Test it and write down what worked.

1. Cut off the bad ends: the first frames, and the last part where movement slows.
2. Move the cut up to half a second, into a movement.
3. Skip or repeat 2 to 4 frames.
4. Lay one sound over it that starts before and ends after.
5. Match colour to one master shot, using skin and one neutral thing.
6. Put a shot between: hands, water, the listener. It must add a fact.
7. Change size or angle clearly. Two almost equal framings look like a mistake.
8. Look through every take you already own, also rejected ones and later scenes. The missing second is often at the end of one.
9. Ask for the clip again, from a good frame before the slowdown.

**Don't:**

- Cross-fade over a jump. We see two faces.
- Mirror a shot to fix a direction. Clothes and sword hands change sides.
- Freeze a drawing and push in on it, slow a whole shot, loop a hand, or play frames backwards. People see it.
- Enlarge a clip to twice its size. The drawing style seems to change.
- Put two still shots in a row. It looks like slides.
- Hide a jump behind a flash. A white frame belongs on contact, for one or two frames. It may carry a cut when something in the story makes the flash, and never excuses two pictures that don't fit.

## Between scenes

- Something carries over: a line, a step, weather, the end of a note.
- Someone who was out of breath still is.
- Somebody leaving takes about three steps before the cut. After one step they have only moved.
- Say where we are and how much time has passed, in the picture.

## Before you buy a clip

Write the join into the shot list: the last pose of the shot before, the first pose of this one, which side the camera is on, and what we hear across it. Ask for spare moving frames at both ends. Most joins that can't be repaired were never planned.

## What to hand back

For each join: its time, KEEP, FIX or CAN'T TELL, what you saw on both sides, and the change to try. For the one that matters most, make two versions a quarter of a second apart and let the director choose with a [cut trial](cut-trials.md). In that film three versions passed every check, and the director still saw what was wrong with each. A PASS says the file is sound. Only watching says the cut works.

More faults a director noticed at once are in the [editing guide](editing.md#faults-a-director-saw-at-once).
