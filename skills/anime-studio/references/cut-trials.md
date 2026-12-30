# Review one change before making it a rule

A first comparison answers a local editing question. The formal [learning loop](learning.md) handles recurring lessons across fresh shots. Keep the two separate.

## One short brief

- What should the viewer notice, feel or understand? Ask one question.
- What stays fixed? Give the time range plus the lead-in and exit, current cut, a real example, and any locked dialogue, screen direction or musical cue.
- What could go wrong? Name the visible failure and how to detect it. A reaction that explains the punchline too soon matters more than a smaller file.
- What will you show? Start with existing takes, handles and stems. Save the baseline and test as separate versions. Keep the source intact. New paid work needs its own authorization.

## Give each review a job

Ask the picture editor to identify the first frame a reaction becomes legible. Ask the sound reviewer to listen for the word clipped at a join or a broken musical phrase. Ask a fresh viewer what they thought happened, before showing the maker's explanation. Only call the people relevant to that decision. Keep required style, production and spending checks independent.

Use a script for counts, duration, frame rate, broken links and media identity. Watch the actual export in context at normal speed with sound and once muted. Verify the boundary after a change. Avoid repeating unrelated checks whose inputs have not changed. Keep uncertainty explicit. A second look is useful for a specific unresolved issue.

## Run a local cut trial

Log both results through tools/learn.py log, with stage cut, same shot, same maker, same brief, same rules and separate unjudged outputs inside the film. Use matching exports with identifying labels and metadata removed. The tool checks hashes and names. It cannot judge shot equivalence, inspect embedded titles or remove metadata.

```sh
python tools/cut_trial.py prepare FILM BASE_ID ALT_ID --change "One extra step" --question "Which pause feels natural and why?"
python tools/cut_trial.py record FILM TRIAL reviewer A --why "Their exact independent reason"
python tools/cut_trial.py record FILM TRIAL director B --why "Director's exact feedback"
python tools/cut_trial.py report FILM TRIAL
python tools/cut_trial.py score FILM
```

Replace the examples, including A and B, with real choices. Either may choose same. Give only the Watch folder to each viewer. Keep the key, notes, timing measurements and other votes away from them. This is local label blinding, not access control. Each vote is write-once. The report waits for both. If the director has not replied, leave that slot empty. The report cannot approve a take, create a lesson, change a live skill or authorize spending.

## When several people have an idea

For a cut that nobody likes yet, ask each affected department head for one version made from the same footage: pacing, picture, story, sound. Each writes one line about what the viewer should feel. Show them under neutral names. On our first film a comparison like this gave the cut the director chose. It costs time, so keep it for the scenes that matter most. A small fix can run in a separate chat while the main one carries on.

## Teach the reviewer from real choices

A description of somebody's taste is a weak guide. Their actual picks, with their reasons, are a better one. Before a new trial, run `score` and give its list to the reviewer as past choices. Never include the open trial. Where the reviewer missed, ask what they looked at and what the director saw instead. Keep the answer as a guess.

`score` counts finished trials only and never shows an open vote. Under ten trials it proves nothing. Even a good score only helps to sort drafts. The director still picks.

## Improve the work method

Test an isolated copy with the same input, task and quality criteria. Record wall time with its boundaries, tool actions if observable, paid calls and measured cost. Mark missing data unknown. Count retries and rejected attempts when comparing total effort. Do not infer token cost from duration. Compare against a fresh task before carrying a change forward. Where a verification step keeps recurring, make it a tested local tool. Avoid shortcuts that weaken quality checks or make performances shorter to save compute.
