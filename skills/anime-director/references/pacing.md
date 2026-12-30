# Giving beats time

The pacing editor asks one question: could someone seeing this for the first time notice what changed before the next thing arrives?

## A beat has three parts

| Part | What the audience does | Common mistake |
|---|---|---|
| Before | Sees what the person expects or wants | The scene starts on the event |
| Event | Sees or hears the change | Two events share one moment |
| After | Watches someone take it in | The cut lands on the last syllable |

The part after is lost most often. Generated clips have a fixed length, so dialogue gets squeezed to fit and the reaction is what goes.

## At the script

- List the beats that change what someone knows, wants or feels. Mark the two or three key ones.
- Give each key beat a listener and an action that fills the time after it. "Pause" is not playable. "He stops tying the knot" is.
- Add up the time: speech at an unhurried read, then the reactions, then the joins. If it does not fit, remove a beat. Do not speed up the speech.
- Read the script aloud with a stopwatch and write the time beside each scene. One Japanese script page runs about 1 to 1.5 minutes, so time your own pages. Give the core scene more and take it from the others.

## At the boards

- Put the reaction on the shot list with its own length, even when it stays in the same shot.
- Split a generated take at a settled pose, never inside a reaction.
- Between scenes, give the audience a place, a sound or a movement to arrive with.
- Someone leaving needs about three steps before the cut. After one step they have only moved.
- A huge event needs time after it. Plan two or three shots of falling debris, dust and fading sound. An explosion that is over in five seconds sounds small.
- Unsure how long? Time yourself doing it.
- Choose a base length, then break it on purpose. In a talk, shots of about three seconds can set an even pulse. One short shot then startles, and one long shot lets a feeling settle. A run that nothing breaks feels mechanical.

## At the cut

The director watches at normal speed, once with sound and once without. The pacing editor works from frames, times and these measurements.

```sh
python tools/beats.py cut film.mp4
python tools/beats.py sheet beats.csv
```

The tool flags places to look. It cannot tell a good short pause from a bad one, or a chosen pulse from a dull one. A person decides by watching.

| Look here first | Question |
|---|---|
| The film's warmest line | Does anyone get to receive it? |
| A goodbye | Is it slower than the action around it? |
| A threat or demand | Do we see it land on the person threatened? |
| A joke | Does the face change before the next line or caption? |
| A lie or a reveal | Can the audience get there just before the character? |
| A fast exchange | Is there one still moment before the decision or after contact? |

The editor's own guide to joins, holds and music is [cutting the film together](editing.md). `python tools/beats.py holds` measures what follows each line.

## Finding time in existing footage

Try these in order. Each costs less than the next.

1. Move the caption or the next line later.
2. Use unused frames from the start or end of the take.
3. Hold a settled drawing. Keep hair, light or sound moving so it does not look frozen.
4. Let sound from the next scene start under the held shot.
5. Remove a weaker beat nearby.
6. Ask for a pickup, with its length and its first and last pose.

## Starting numbers

The first two come from an experienced TV anime director, the rest from reviewing one film at 24 fps. They are a first guess to test, never a rule.

| Moment | First test |
|---|---|
| Someone has to think before answering | About 1 second more. About 3 when badly troubled |
| A thing passes from hand to hand | 6 frames at least between the grip and the release |
| Look before a dry reply | 8 to 20 frames |
| After a key line, before the cut | 12 to 24 frames more than feels necessary at the desk |
| Exaggerated comic face | 10 to 12 frames, then back to the normal drawing |
| Arrival in a new place without dialogue | 2 to 3 seconds |

## Check bursts before and after generation

Show the director the shot count, the fastest cluster and the uninterrupted reaction in seconds before quoting. Three cuts within a rolling second is a studio warning. A shorter montage may work intentionally. Screen it at normal speed, then test the same duration with one moving angle. A new speaker does not automatically justify a cut. A listener needs enough time to register a change.

Run the beats sheet on both the take and the joined sequence. A separate shot interrupting the written hold can leave a fraction of the planned screen time. Mark audio-only overlaps with no new shot. Run beats.py cut on the actual clip and assembly. Confirm flagged cuts by eye because motion and flashes can trigger detection. For an intentional interruption record the director's reason. For an accidental burst first remove the redundant angle, then extend the hold or split the take. No artificial freeze or blanket slowdown.
