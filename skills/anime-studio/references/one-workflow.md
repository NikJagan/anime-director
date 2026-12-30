# One workflow on its own

For one part of the studio: a sound check, a board, a question for the music director. The rest stays closed.

1. **Take the file as it is.** No film folder and no setup questions. If the job needs a file you don't have, ask for it. That is the only question before you start.
2. **Run the commands on the page first**, from this toolkit's folder. Use `python3` or `py` if `python` is missing. Everybody on the job gets the output. New files go in a `Checks` folder beside the film, a finished board in `Boards`, and nothing in here. Count up in their names, such as `joins 2`, because the tools never write over an earlier check. Did the director like an older version better? Run `python tools/compare.py OLD NEW` too.
3. **Look twice, with two separate sub-agents.** Start one for the role that knows the craft and one for the independent reviewer named on the page. Give each the file, the output and the page's questions, and never the other one's findings. They write down what they see before they read what it should be. If you can't start agents, do both looks yourself, one after the other, and say so.
4. **Mark every finding** KEEP, FIX or CAN'T TELL. Say how you know: measured, seen, heard by the director, or a guess. A mark from a tool is a question, not yet a fault.
5. **Show five fixes at most**, the worst first. Say how many more there are.
6. **Say what nobody checked.** Agents read numbers and still frames. They can't hear a mix or feel a pause. Give the director three to five moments with one yes-or-no question each, and add the answers to the findings.
7. **Change nothing.** The original stays as it is. Nothing is uploaded and nothing is bought. If the director wants a fix, make a new version beside the old one and [check what it touches](#after-a-fix).
8. **Give no PASS or READY.** Those belong to a stage of a film, with its full evidence.
9. **End with one question**, the choice that matters most. If the worst fault belongs to another page, name that one command with the file and the time: `/anime-transitions-check kitchen.mp4`, and look at 0:41.

If the job makes something, such as a board, a prompt or a list of shots, hand back the draft in place of findings. Leave out points 4 and 5.

## Measure first

For any question about a video: "what is wrong here?", "why does this feel off?", "is it ready?" People notice faults shorter than a second, and still pictures don't show those.

1. `python tools/beats.py cut FILE` points to shots too short to see, three cuts in a second, a picture that stands still and black at the end.
2. `python tools/sound.py FILE` points to a sound that is there twice, music that jumps back, silence, and a background that changes at a cut.
3. Look at every place they name, from a second before to a second after. Drop what is right for the scene, such as quick cuts inside a blow.
4. Then check what they can't see, in this order. Does a line start before the last hit has settled? Does each question leave time for a face? Does an effect go missing under the song? Does the music start when the picture changes? Does the first picture after a cut carry on from the last one?
5. Name the one fault that would bother a viewer most, with its time. Extra ideas for the drawing come last.

That order comes from 31 notes one director gave on finished edits. 13 were about sound or music, 10 about a cut or too little time, 4 about a picture that froze, twitched or changed colour, and 2 about the last seconds.

**Two versions, and which is better?** Run `python tools/compare.py OLD NEW`, say what differs and at what time, and let the director choose. Asked to pick alone, an agent took the version the director had kept in 18 of 31 pairs. A coin does nearly as well.

## How the answer looks

> **Sound check, kitchen.mp4, 42 seconds.** Fix one thing first: the last word at 0:12 is covered.
>
> | Time | | What | How we know | What to change |
> |---|---|---|---|---|
> | 0:12 | FIX | Music covers "cup" | Measured on the separate tracks, 3 dB apart | Start the phrase half a second later |
> | 0:20 to 0:26 | KEEP | The kettle carries the cut | Seen at the cut, level steady | |
> | 0:31 | CAN'T TELL | Is the door too loud? | Nobody has heard it | |
>
> **Please listen:** 0:12 on a phone. Do you catch the word? 0:31 with headphones. Does the door make you jump?
>
> **Not checked:** where the music came from. **Your choice:** shall I move the music, or keep it?

## After a fix

| You changed | Check again |
|---|---|
| A word or a voice | Script, pacing, sound |
| How long a shot lasts, or the order | Pacing, the joins, and all sound after that point |
| A picture or a clip | Visuals and both of its joins |
| Only the mix | Sound |

`python tools/compare.py OLD NEW` lists what is gone, new or moved, and where the same picture sounds different. So you see what changed by accident.

## More than one job

"Check everything" means pacing, transitions, visuals, then sound. That order matters, because a change in time moves everything after it. Hand back one list of five fixes, not four reports.

If the job turns into a film, offer to [start one](../../../docs/first-run.md). Don't switch by yourself.
