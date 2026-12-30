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
- Unsure how long? Act it out with a stopwatch, as animators do. One of them timed a worried breath: in for 18 frames, held for 30, out for 15. That is [2.6 seconds](https://youtu.be/JSHtt624Wjg?t=57) before anybody speaks.
- Put a calm moment right beside the loudest scene. Give it something to see and something to hear.
- Choose a base length, then break it on purpose. In a talk, shots of about three seconds can set an even pulse. One short shot then startles, and one long shot lets a feeling settle. A run that nothing breaks feels mechanical.

## At the cut

The director watches at normal speed, once with sound and once without. The pacing editor works from frames, times and these measurements.

```sh
python tools/beats.py cut film.mp4
python tools/beats.py sheet beats.csv
```

The tool flags places to look. It cannot tell a good short pause from a bad one, or a chosen pulse from a dull one. It gave the same score to two versions a director turned down and the one they kept. A person decides by watching.

| Look here first | Question |
|---|---|
| The film's warmest line | Does anyone get to receive it? |
| A goodbye | Is it slower than the action around it? |
| A threat or demand | Do we see it land on the person threatened? |
| A joke | Was the setup long enough to believe? Does the face change before the next line or caption? |
| A reaction | Has its cause finished? The line ends, then the eyes move, then the body |
| A lie or a reveal | Can the audience get there just before the character? |
| A fast exchange | Is there one still moment before the decision or after contact? |

The editor's own guide to joins, holds and music is [cutting the film together](editing.md). `python tools/beats.py holds` measures what follows each line.

## Finding time in existing footage

Try these in order. Each costs less than the next.

1. Move the caption or the next line later.
2. Use spare frames from the start or end of any take you own, also a rejected one.
3. Hold a settled drawing for up to about 15 frames. Keep breath, hair or cloth moving, or it looks frozen. For longer than that use real footage of a nearly still face.
4. Let sound from the next scene start under the held shot.
5. Remove a weaker beat nearby.
6. Ask for a pickup, with its length and its first and last pose.

## Starting numbers

This is the one table for pauses. Other pages link here. Frames are at 24 a second. The thinking pause and the hand-over come from an experienced TV anime director, the rest from reviewing two short films. They are a first guess to test, never a rule.

| Moment | In the finished cut | Ask a video model for |
|---|---|---|
| Between two people talking | 20 to 40 frames. With 6 or 7 a calm talk races | The same, written as silence with its own times |
| An eager or cheeky answer | At once, after 2 to 4 frames. A pause takes the joke out | The same |
| A small reaction the viewer must read | 1 second or more | 1.2 to 1.5 seconds |
| After a line that matters, before the next cut or line | 1.5 to 3 seconds | 2 to 3.5 seconds |
| The pause the scene exists for | 2 seconds or more | 2.5 or more, then a spare second |
| Thinking before an answer | About 1 second more. About 3 when badly troubled | The same |
| Look before a dry reply | 8 to 20 frames | At least half a second |
| After a silent gesture or a finished face, before a hard cut | 17 to 32 frames. 12 was too few | 1 to 1.5 seconds |
| A listener between two questions | About 32 frames of a real, nearly still face | 1.5 seconds |
| Eyes answering a word | They move about 3 frames after it lands and settle 15 frames later. Never before it | |
| From the last blow to the next line | Nearly 3 seconds, in one shot of the recovery | 3 to 4 seconds in one shot |
| A memory inside a talk | About 3 seconds, one moving shot | 4 seconds |
| Exaggerated comic face | 10 to 12 frames, then the normal drawing | Its own picture |
| A thing passes from hand to hand | 6 frames between the grip and the release | |
| Arrival in a new place without dialogue | 2 to 3 seconds | 3 to 4 seconds |

**Time only counts when nothing interrupts it.** In one film the same 2.8 seconds failed when two angles shared them, and worked when one shot kept them.

A hold always feels too long at the desk. Add half a second to what feels enough, then watch it once from 30 seconds earlier.

`beats.py` marks anything under 0.75 seconds. That is a warning light. It isn't a target.

## How much more time

When a director says a passage is rushed, the first new version is usually too careful. Half a second in one place can't be felt. These passages of one finished film were called too fast. The last column is what the director kept.

| What was wrong | Turned down | Kept |
|---|---|---|
| A joke "a bit fast" | 5 seconds | 8 seconds. The look, the thing she looks at, the silence before the dry line, the blank face and the tongue all got more |
| Five lines after a fight, too close together | 0.2, 0.4, 0.8 and 1.0 seconds of silence between them | 0.9, 1.5, 1.5 and 4.0 seconds. The whole passage went from 23 to 31 seconds |
| No breath between the last blow and the next line | 2.2 seconds with three cuts in it, then 1.8 with one | 2.8 seconds, most of it one shot of the recovery |
| A line that began in the middle of a slash | 0.2 seconds after the cut | 0.8 seconds, once the fighter had straightened up |

So the passages grew by a third to a half and more, and no voice was slowed.

1. List every moment in the passage: the look, what they look at, the silence before a line, the line landing, the reaction.
2. Give each of them more. Don't put it all in one place. Leave an eager or cheeky answer quick, because the time belongs to the looks around it.
3. Take out what interrupts. Between a blow and the recovery that means every extra shot, because one of two left in still jumps.
4. Show the generous version first and give its new length. Going halfway back is easy to ask for.
5. Before you show it, measure every pause between two lines in both versions. None of them may be shorter than before. One slips easily when lines are moved by hand.

For comparison, one finished short of 3 minutes 32 seconds has about 86 shots, counted by eye. They average 2.5 seconds, about 3 in the calm part and 1.9 in the fight.

## Check bursts before and after generation

Show the director the shot count, the fastest cluster and the uninterrupted reaction in seconds before quoting. Three cuts within a rolling second is a studio warning. A shorter montage may work intentionally. Screen it at normal speed, then test the same duration with one moving angle. A new speaker does not automatically justify a cut. A listener needs enough time to register a change.

Run the beats sheet on both the take and the joined sequence. A separate shot interrupting the written hold can leave a fraction of the planned screen time. Mark audio-only overlaps with no new shot. Run beats.py cut on the actual clip and assembly. Confirm flagged cuts by eye because motion and flashes can trigger detection. For an intentional interruption record the director's reason. For an accidental burst first remove the redundant angle, then extend the hold or split the take. No artificial freeze or blanket slowdown. A burst can work when one thing keeps its size and place through all of it. A shot of a few frames can be read when it shows one simple thing. A long, nearly still shot is fine too, when the director can say what we should feel by its end.
