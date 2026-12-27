# The learning loop

Every result teaches something, but one result proves nothing. Generation is partly luck. So everything is logged, and only what wins on fresh shots becomes a rule.

```sh
python tools/learn.py rules path/to/film pictures
python tools/learn.py log path/to/film --stage pictures --shot "girl looks up" --brief "we see she knows" --output path/to/film/take-01.png --maker "app and model"
python tools/learn.py react path/to/film R261227-101500-ab12 keep --words "I like this one"
python tools/learn.py review path/to/film
```

`tools/make_image.py` logs its pictures by itself when the picture folder is inside the chosen film. Log clips, script drafts and cuts by hand. A comparison needs the maker on both results, and takes the director has not judged yet.

## The five steps

| Step | What happens | Who |
|---|---|---|
| 1. Log | Every result, with prompt, references, settings, checks and cost. Never rewritten | Tools and orchestrator |
| 2. React | The director's exact words. Silence is saved as nothing, never as approval | Orchestrator copies them |
| 3. Suggest | The same thing shows up in two different shots. One situation, one action, 30 words at most | Any agent |
| 4. Compare | Fresh pairs, same shot, maker and other lessons. Save each take under its own name. The director sees A and B without knowing which is new | Director picks |
| 5. Keep | Three wins, no loss, two or more shots, and the director's yes | Director |

When the director says "always" or "never", save it at once with `approve path/to/film --stage pictures --when "..." --do "..." --words "their words"`. A wish needs no proof.

## Rules of the loop

- Read `rules` for the stage before writing a prompt, script or brief. Name the ids you used when you log.
- Save the director's words before explaining them. Keep a cause as a guess.
- A better second take proves nothing. The next one is often better by chance.
- Test with scripts and pictures from your plan first. Never buy a clip to test a lesson unless the director approves that run.
- Five rules for each stage at most. A new one replaces an old one.
- If a script can check it, write the check and retire the lesson.
- Lessons about the agents or the order of work use the stage name `team`.
- When a rule loses a later comparison, `review` says so. The director decides if it goes.
- The loop never changes spending rules, automatic checks, pass marks or its own tests.

## When to review

At the end of a scene or after ten results, run `review`. A reviewer who did not make the work opens the results behind each suggestion, including those against it. Bring the director three changes at most.

## Sharing with other films

`share` offers a tested rule to the toolkit in general words, with counts only. It becomes a toolkit rule after six wins, one loss at most and two films. Names, story, pictures and file paths stay in the film folder.

## Is it helping?

`review` shows how often the first take is kept and how many takes a kept shot needs. Compare every 30 results. Scenes differ, so treat it as a hint. If it gets worse, stop adding rules and find out why.

These numbers are our starting point, based on [research into agents that learn from notes](../../../docs/studio.md#a-team-that-learns).

For an early comparison of two existing edits, use [one-change cut trials](cut-trials.md). The director and a fresh reviewer choose separately. A trial does not add a win to a lesson.
