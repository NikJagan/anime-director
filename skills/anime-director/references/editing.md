# Cutting the film together

The picture editor joins the clips, the talk and the music so that nobody notices the joins and everybody notices the faces. The [pacing editor](pacing.md) then checks it from outside. Never let one agent do both.

Marks: **source** means working editors or a study say it. **Ours** is a number we chose to test. We found nobody who gives a standard number of frames to hold after a line.

## Before any clip is ordered

Length is decided on the boards. A trim can fix a cut that comes too early, but only if the clip has spare frames.

1. Lay the boards on a timeline and read every line aloud over them, or use rough voices. Add or remove frames until a person could really have thought and answered. (source)
2. Give each scene its own pace. Quiet scenes and fights never share one average. (source) First test: 4 to 6 seconds a shot at home, with one of 10 or more, and 1.5 to 2.5 in a fight. (ours)
3. Order each clip as **action, line, hold, spare**. Write what we see in the hold: a swallow, eyes dropping, hands stopping. If the answer is "nothing", the clip isn't ready to order. (source for the hold)
4. Ask for a spare second at both ends of a quiet shot, half a second in a fight. (ours) The end is where a generated clip slows down or squeezes. See [beat timing](prompts/timing.md).

## Putting it together

| Rule | Check |
|---|---|
| After a line that matters, stay until something in the face finishes (source) | 1.5 to 3 seconds as a first test (ours). Or cut to a listener who gets that time |
| Cut when the thought is complete (source) | Say the shot's thought in five words. Step through the last 6 frames for a half-closed eye |
| Sound crosses every join (source) | One unbroken background under the scene. No sound starts or stops exactly on a cut, unless the cut should jolt |
| Something moves just after the cut (source) | The new shot is moving within 3 frames (ours) |
| A match that feels right beats an exact one (source) | Try the join exact, with 2 to 4 frames skipped, and with 2 to 4 repeated |
| Never show the same movement twice by accident (source) | Compare the last and first frames. Generated clips often start from a still pose |
| The eye doesn't hunt (source) | Lay the last frame over the next first frame. In short shots the subject stays near the same place |
| Let a blow come to rest before the cut (source) | Name the contact, the rest and the shot with the result |
| Comedy: talk cut tight, then one stop (source) | Cause, face, plain shot, no line or music over it. Try the gap out, then in |
| A cut in a quiet scene tells us something new | If you can't say what, take the cut out |

If you freeze a frame to make a pause, breath, hair and water stop too. Keep something moving, or ask for the shot again.

## When two clips don't join

Work down the list and stop when the join disappears. This order is ours. Test it and log what worked.

1. Cut off the bad ends: the first frames, and the last part where movement slows.
2. Move the cut up to half a second, into a movement.
3. Skip or repeat 2 to 4 frames.
4. Lay one sound over it that starts before and ends after.
5. Match colour to one master shot, using skin and one neutral thing.
6. Put a shot between: hands, water, the listener. It must add a fact.
7. Change size or angle clearly. Two almost equal framings look like a mistake.
8. Ask for the clip again, from a good frame before the slowdown.

Don't cross-fade over a jump, because we see two faces. Don't mirror a shot to fix a direction, because clothes and sword hands change sides.

## Music

1. Cut the pictures without music. Then add voices, effects and music, in that order. (source) A montage or one big musical moment can work the other way, picture to finished music. (source)
2. Play each scene dry. If it works, it stays dry. (source)
3. Start a cue on a decision or a discovery, not on a line. (source) Write its start reason and end reason in cues.csv.
4. Keep music out of the gap after the best line. End a cue under a sound or a movement. (ours)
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
