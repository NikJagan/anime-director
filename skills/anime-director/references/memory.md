# When your memory gets shortened

Long sessions get summarised by the app. The summary is written fast and leaves things out. In a film, a lost detail means a healed wound, a rejected idea that comes back, or money spent twice.

## What must survive

| What | Why it gets lost |
|---|---|
| The director's decisions, in their words | They blend with our suggestions |
| What the director rejected | It returns as a fresh idea |
| Spending approvals, and whether each was used | An old yes looks like a new one |
| Scene, shot and stage, with its approved references and benchmarks | The next picture starts from the wrong model |
| Tears, wounds, armour, weapons, hands, places, light | Nobody repeats them in talk, so the summary drops them |
| Exact files and versions | "The latest prompt" stops meaning anything |
| Open questions, and who we wait for | Silence starts to look like a yes |
| Work by others, and running jobs | Two people change the same file |
| What failed, and what nobody has checked | It gets reported as done |

## Save your page

Copy [state.md](../../../templates/state.md), fill in every part, then:

```sh
python tools/state.py save my-page.md --by "Claude - fight"
```

Save it:

- after each decision, rejection or approval by the director
- when the look of a person or place changes in the story
- before and after a paid run
- when you finish a piece of work or start a long one

Point to files instead of repeating them. Your earlier pages are kept. Never save over another agent's page: the name says whose job it is.

## What happens by itself

| Moment | Claude Code | Codex |
|---|---|---|
| Just before | A hook tells the summary what to keep | Codex has no check for this, so the saved page matters more |
| Just after, and when you resume | Your page and the newest progress note come back | The same |

## Then, before you work on

1. Compare your summary with the page. The director's latest words win. If the summary is newer, save the page again.
2. Open the actual picture, prompt or cut before you change it.
3. Treat every approval as used until `tools/spend.py show` says otherwise.
4. If something is in neither place, look in the full conversation or the film's notes. Then ask. Don't fill the gap with a guess.
