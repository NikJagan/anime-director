# Cutting the film together

The picture editor joins the clips, the talk and the music so that nobody notices the joins and everybody notices the faces. The [pacing editor](pacing.md) then checks it from outside. Never let one agent do both.

Marks: **source** means working editors or a study say it. **Ours** is a number we chose to test. We found nobody who gives a standard number of frames to hold after a line, so all our pause lengths sit in [one table](pacing.md#starting-numbers). How to get from one shot to the next is in [joins](transitions.md).

## Before any clip is ordered

Length is decided on the boards. A trim can fix a cut that comes too early, but only if the clip has spare frames.

1. Lay the boards on a timeline and read every line aloud over them, or use rough voices. Add or remove frames until a person could really have thought and answered. (source)
2. Give each scene its own pace. Quiet scenes and fights never share one average. (source) First test: 4 to 6 seconds a shot at home, with one of 10 or more, and 1.5 to 2.5 in a fight. (ours)
3. Order each clip as **action, line, hold, spare**. Write what we see in the hold: a swallow, eyes dropping, hands stopping. If the answer is "nothing", the clip isn't ready to order. (source for the hold)
4. Ask for a spare second at both ends of a quiet shot, half a second in a fight. (ours) The end is where a generated clip slows down or squeezes. See [beat timing](prompts/timing.md).

## Putting it together

| Rule | Check |
|---|---|
| After a line that matters, stay until something in the face finishes (source) | The length is in the [table of pauses](pacing.md#starting-numbers) (ours). Or cut to a listener who gets that time |
| Cut when the thought is complete (source) | Say the shot's thought in five words. Step through the last 6 frames for a half-closed eye |
| Sound crosses every join (source) | A line, a step, music or the clip's own background carries over the cut. No sound starts or stops exactly on a cut, unless the cut should jolt |
| Something moves just after the cut (source) | The person is moving within 3 frames (ours). Don't start on a camera move that is already running |
| A match that feels right beats an exact one (source) | Try the join exact, with 2 to 4 frames skipped, and with 2 to 4 repeated |
| Never show the same movement twice by accident (source) | Compare the last and first frames. Generated clips often start from a still pose |
| The eye doesn't hunt (source) | Lay the last frame over the next first frame. In short shots the subject stays near the same place |
| Let a blow come to rest before the cut (source) | Name the contact, the rest and the shot with the result |
| Comedy: talk cut tight, then one stop (source) | Cause, face, plain shot, no line over it. Try the gap out, then in. Try the music running low under it before you try it stopped |
| A cut in a quiet scene tells us something new | If you can't say what, take the cut out |

If you freeze a frame to make a pause, breath, hair and water stop too. Keep something moving, or ask for the shot again.

## Faults a director saw at once

Every fault here was named by a director watching a finished short at normal speed. The last column is what to try first. Compare it with your own cut before you keep it.

| What the viewer sees | Why | Try first |
|---|---|---|
| Somebody talks in the middle of a slash | The cut leaves while the next wind-up has started | Stop before that wind-up. Show the attacker settle. Then start the line |
| The conversation races | Lines moved to other shots lost their gaps. They had 6 or 7 frames between them, and the scene they came from had 20 or more | Give the lines back the gaps of the clip they came from |
| A masked or turned head looks out of sync | A close-up made for one line sits under another. Heads move with speech, even when no mouth shows | Use the close-up with its own line, or a wider shot |
| A shocked face is suddenly calm | The step between the two faces is missing | Show the shock let go before the cut. Open the next shot in the state the last one ended in |
| The drawing style seems to change | A small clip was enlarged to about twice its size, or a borrowed shot has other hair, costume or arms | Use a full-size shot, first from the same clip as the shot before it |
| The shot looks looped | It was played forwards and back to make it longer | Play it once. Slow only the part that barely moves |
| A fighter jumps to another place | Side, distance or facing differ across the cut | Compare the last and first drawings. Show the move between them, or cut off a run-in that starts further away |
| A hand moves for no reason | The action comes before its cause | Show the cause, then the hand going to it |
| A line still feels cut off after a longer hold | The recording itself was trimmed | Find the end of the line in the voice track. A caption can stop earlier or later |

## Music

1. Cut the pictures without music. Then add voices, effects and music, in that order. (source) A montage or one big musical moment can work the other way, picture to finished music. (source)
2. Play each scene dry. If it works, it stays dry. (source)
3. Start a cue on a decision or a discovery, not on a line. (source) Write its start reason and end reason in cues.csv.
4. After the best line compare two versions: the music running low, then the music gone. (ours) In one film the low version won each time, because a stop tells people a joke is coming. End a cue under a sound or a movement.
5. At the turn to danger, take music away before adding any. (source)

## When a clip was slowed or held

Play it at its own speed and look for repeated frames. Say for each range whether it is moving footage, a held drawing or a change of sound only. A board that passed as a still has not passed as motion.

## Finding the frame

An agent can't feel a cut. For one that matters, make two or three versions a quarter of a second apart, each starting about 30 seconds earlier, and let the director pick with a [cut trial](cut-trials.md). Never judge one cut alone, over and over.

## Measure, then watch

```sh
python tools/beats.py cut film.mp4 --split 0:26 1:01 1:50
python tools/beats.py holds film.mp4 lines.csv --voice voices.wav
```

The first gives average, middle and longest shot for each scene. The second gives what follows each line: seconds to the next cut, to the next line, and the longest quiet shot. Mark the lines that matter with `y` in `key`. `--voice` needs a clean voice track the length of the film. Without one it uses the caption times, which often run longer than the voice.

The search takes fast movement in drawn shots for a cut, and misses soft ones. Before you quote a number, look at the frame before and after each cut and save the true ones, one time on each line, for `--cuts`. Keep a fight out of the average for a quiet scene.

A long hold with nothing in it is still a bad hold. The numbers only say where to look.

## Hand over

- The cut, its version, and a list of what changed.
- Any join still showing, with its time and what was tried.
- Every key line with its hold, and what happens in it.
- Clips that must be made again, with the length of action, line, hold and spare.
- What needs the director's ears: acting, joins in sound, whether music helps.

Sources: [scene research](../../../docs/scene-research.md#editing).
