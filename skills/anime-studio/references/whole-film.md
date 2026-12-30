# Whole-film review

The orchestrator owns this review on every scene. The person directing the film decides creative choices. Specialists supply evidence. A local PASS cannot tell us whether the whole story works.

## Before animation

Plan the whole story from opening image to final consequence before the first motion request, or before the next one on an existing film. Give each scene a written concept, script or silent action, audience turn, musical plan, transitions and eventual payoff. Map a fight all the way through its finish, including the rule each move teaches, the cost, the counter and the aftermath. Compare alternatives on paper. Preserve the current cut. Do not spend on a local improvement that would break a later payoff.

Use the active scene records for the review. Mark written but unboarded scenes as “script only”, timed boards as “boards only”, and rendered scenes as “in the cut”. Keep unused alternatives as “idea only” or “replaced”. Review every active scene for both stages. Label any unrendered ending as provisional. An empty inventory, missing ending, unresolved writing or absent full-story plan blocks motion. The orchestrator checks the actual plan and the director's decision. A completed sheet grants no spending permission.

## Run the check

1. Read the complete current script, including any ending still on boards. At cut review watch the current assembly in order with sound and captions. Record any missing material or unverified viewing. Verify that scene records cover the full version, including the opening, transitions and ending. Keep alternative ideas out of the active story. If the ending exists only on boards, say so.
2. Use `python tools/story.py review --stage script --version draft01 --init` and fill the new sheet under the selected film's Story board/Reviews. Run the same command without `--init` to check. Repeat with `--stage cut --version edit01`. Give each revision a new version. Never mix notes from competing cuts. A tracking check can find gaps, but only a viewer can judge a payoff.
3. Every scene needs the following evidence. Keep each answer short, with a page, line, frame or timestamp. For a quiet scene a shift in attention or intimacy is enough. No extra gag or exposition is required.
4. Before advancing the script and cut, require a complete review and resolve each REWORK or record the director's explicit decision. Bring the filmmaker the strongest unresolved choice. At shots and animatic compare the intended turn to the timed version. Revisit any scene affected by changes, including distant setups and payoffs. Carry unchanged evidence forward after checking it against the new version. No new paid take merely to repair a tolerated cosmetic mismatch.

## What must the audience experience?

- **Feeling in and feeling out.** Write what a viewer expects or fears before the scene, the desired change, and the exact beat that earns it. Distinguish hopes from observed viewer feedback. Give a fresh viewer a neutral question before revealing the goal.
- **Choice and voice.** What does this person want from this listener? What do they know, do or conceal? Check the line against their voice, performance, original audio and subtitle reveal. Remove a line mentally. What would be lost?
- **Cause and consequence.** Name what led here and why the next event follows. Check place, elapsed time, relationships, damage, power limits and tone across cuts. What changes if the whole scene goes?
- **Setups and payoffs.** Trace every returning idea in story order. Cite the first legible clue, what later beats add, what a viewer can now predict and how the payoff rewards or overturns it. A simple setup can pay off directly. Test removing the middle mention. If the joke or turn survives unchanged, the repetition needs a new job or a cut. Show unfinished threads as open or deliberately unresolved. Do not invent a callback for a scene that stands alone.
- **Music and time.** Choose score, tempo, picture or silence to lead. Name the phrase, space for the listener, visual accent and sound across each join. Put the cue in cues.csv and the corresponding turn in the shot list. Let a look, walk or reveal play for a phrase only when the audience has something to discover. Preserve speech intelligibility and the musical tail.
- **Decision.** Protect the working beat. Identify the weakest link, the smallest test and the observable result that would justify keeping it. Distinguish a change to timing, caption, mix or performance from new animation. Record KEEP or REWORK. An unresolved problem stays visible.

## Before a cut is called final

Scenes and sound often get approved in separate sessions, so the newest full film can miss them. List every scene, shot, song and mix approved since the last full cut, from the notes and the progress log. Find each one in the new cut by its time. `python tools/compare.py LIKED CUT` lists the pictures that are gone. If something approved is missing, say so in the first lines of the handoff, with the reason. Never leave it for the director to notice.

Keep one current cut and name it in PROJECT.md. Only that one may be called final. Every version the director liked stays playable, with its own sound, so one good moment can be carried back later.

## Different kinds of payoff

| Mode | What to build | What to check |
|---|---|---|
| Theme | A value revealed in an ordinary choice | Does a later choice under pressure change how the first one reads? |
| Quiet life | A routine, a place, someone noticing a detail | Do we know these people better when the phrase ends? |
| Comedy | An expectation and a private contradiction | Can a viewer anticipate just enough, see the reversal and enjoy the reaction before the next line? |
| Emotion | A small act of care or an unmet want | Is there enough time to see the listener take it in without the score announcing it early? |
| Action | A readable ability, danger or limit | Can we predict the problem, see contact, then see a decision or cost that changes the next exchange? |

A long gap can make a callback stronger. A repeated phrase can make it weaker. Treat the audience's memory as a question to test.
