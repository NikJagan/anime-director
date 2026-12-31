# Give every beat its time

First evidence: 20 image-to-video clips from one film, 4 to 27 seconds long, made with Kling 4.5 in December 2026. Their beats were measured frame by frame and by sound level. A second reader measured 137 of the 731 beats again without seeing the first numbers. Half matched within about 0.02 s, and nine in ten ends within 0.33 s. The two disagreed most about where a look or settling pose ends. Treat the numbers as a start for that model, not a law.

## What the model did

- **It obeys the clock for cuts.** Cuts mostly landed within 0.1 s of the time in the prompt.
- **It does not protect what is only described.** Pauses, looks and reactions asked for in words, without seconds, got about half a second (176 beats, middle half 0.3 to 0.75 s). Words like "a moment" or "a breath" don't make them longer.
- **With their own seconds, they got about nine tenths of what was asked** (46 beats), with wide swings either way.
- **The last thing in a shot pays for everything before it.** A late line or long move eats the reaction and final hold. Final holds of 0.5 to 0.75 s shrank to between 0.08 and 0.4 s in several clips.
- **Quick actions get squeezed too.** A dodge asked for at 1.08 s came back in 0.71 s. Ask for a few spare moving frames on both sides of a join, so the edit has something to cut on.
- **Actions that should follow a line often happen during it.** A nod, smile or thumbs-up slides under the words.

So a rushed reaction usually starts in our prompt. We gave it no time, or too little.

## How to write it

1. **Give each key reaction its own shot or its own time range.** The cut is the one thing the model keeps, so let a cut protect the pause.
2. **Ask for what you need on screen, plus a margin.** The [table of pauses](../pacing.md#starting-numbers) has a length to ask for and a length to keep. These are starting points to test.
3. **One change for each range.** If a range holds a line, a look and a gesture, only the line is safe. In the 20 clips 27 of the 731 beats never showed. 24 of those had no seconds of their own, and most were small: a nod, a swallow, a trembling chin.
4. **Say when the voice stops.** "Her last word ends by 4.2. From 4.2 to 5.7 nobody speaks. She looks at the cup." Then the reaction has a place to be.
5. **Give the pause something to do.** Breath, a blink, eyes, fingers on cloth. An empty hold gets skipped or filled with an invented move. Other makers saw a short movement played backwards to fill the clip, so give it a last pose or order a shorter clip.
6. **Put the important beat before the end.** Add a spare second after it that you can lose. Never let the final hold carry the point.
7. **Too many beats? Split the clip.** Don't shorten the reactions to make it fit.
8. **Write "cut" or a shot number where you want a cut.** The model's guide says a time range alone doesn't mean one. For no cuts, write "one continuous shot".
9. **When a key moment gets rushed, remove an action before it.** The guide says adjectives won't fix it, and neither will "slowly".
10. **Put silence in the sound part too, with its times.** Otherwise music or a voice may fill the pause.
11. **Add up the order:** action, line, hold, spare. The [editing guide](../editing.md) says what the hold is for.

## Shot length, a suggestion to test

One storyboard we studied, an everyday and battle episode of a TV series, averages 5.5 seconds a shot. Its dinner jokes average 6.3 and its order to kill 2.3. The writer also marks one or two seconds of waiting after some lines. A second reader still has to check those counts, and it is one episode. If your quiet scenes average under three seconds a shot, try one version with fewer and longer shots before writing new material.

## Check before sending

Make one row for each beat: what happens, from, to, and what the viewer must notice. Add the lines at reading speed. If a key reaction has no seconds of its own, the prompt isn't ready.

## Check after the take

Watch once at normal speed, muted. Then step through and write what each key beat got beside what you asked. Short by more than a third? First look for a hold you can extend or a cut you can move in the edit. Only then think about another take.
