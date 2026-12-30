# Six departments, one film

The human director sets the brief, chooses what to keep and authorises spending. One orchestrator performs two duties. Film direction checks the story across all scenes. The production desk records the current cut, assigned owner, evidence, dependencies, costs and next decision. Only the orchestrator writes files or makes authorised calls. Run `python tools/studio.py team` for live assignments and `python tools/studio.py stage pictures` for the sequence.

## Responsibility at each handoff

1. **Development**. The story editor connects research and writing across the film. When asked for several stories, compare the character’s objective, difficult choice, price and consequence. Show one scene that could only happen in each. If the choice and ending stay the same, label the difference as a change in order or delivery. Keep the writer separate from the script doctor. A readable script can still leave a director cold.
2. **Direction and storyboarding**. One shot director owns how the sequence plays. Select the scene specialist for the main change in performance. Give a change in tone to another specialist only where it needs a second opinion. Carry one shot list through the change. Plan voice and music early.
3. **Art and design**. Its own step, the look, comes before the storyboard. The layout director supplies a versioned design packet or points to an approved one. Include the model, costume, props, expressions, environment, staging and [the colours of each scene](../skills/anime-director/references/design-sheets.md). Poster, thumbnail and logo belong here too. Call space direction when blocking is uncertain. The independent style reviewer checks the work.
4. **Prompts and animation**. The motion director drafts stills and motion. Give this agent the approved design, ordered references, purpose, neighbouring poses, constraints and known budget. The orchestrator assembles the exact package. Reviewers check it independently before and after generation. A changed input needs review again. Only the director can approve the quoted charge. Preserve any required external verdict.
5. **Editing and finishing**. The picture editor times the rough reel before anything is drawn, then tracks source ranges, timing, compositing, colour, titles, credits, end card, hard flashes and full playback. The dialogue editor owns the subtitles and any voice you record. Check the actual export, including neighbouring scenes, and return a change list. Work from [the editing guide](../skills/anime-director/references/editing.md), and measure the time after key lines with `tools/beats.py holds`. The orchestrator owns final delivery.
6. **Sound**. The sound director coordinates music, effects, the sound inside each clip and delivery with the dialogue and picture editors from planning onward. Bring cue versions to the board cut. The final fit starts when the picture is locked. Independent mix review uses the actual master.

## Prompt responsibility

For every production prompt and revision collect [six department contributions](../skills/anime-director/references/department-checks.md). The space director owns the location map across scenes. The picture editor owns the incoming and outgoing transitions. Everyone checks the relevant sources. The motion director turns the evidence into a single prompt. The style reviewer and production supervisor then inspect the exact inputs independently and repeat that check on the result. A returned clip goes to the pacing editor first, because time is the fault that comes back most.

## How to use the structure

Department owners are accountable for their outputs. Owner labels do not add automatic calls. The orchestrator collects advice directly, keeps specialist work read-only and consults only relevant briefs. Script doctor, pacing editor, style reviewer, production supervisor and mix checker give independent verdicts. Each has a craft area for routing and reports outside the making team. Keep both visual decisions separate.

For an existing cut, start at the affected stage. Identify the exact change and retained ranges. Track the cut in [the scene record](../templates/scene.md) and reopen dependent work when a source changes. Narrative or timing changes still require their existing reviews. A finished local sequence never substitutes for checking the whole story.

## Workload

Use archived packages to compare missed constraints, revision count, elapsed time and measured spend. Department names alone cost no calls. New still drafting and a fresh design can add work where these tasks were previously implicit. Reuse approved packet versions. Leave missing measurements unknown.

See [studio research](studio.md) for background.

## Change the team

Edit [role briefs](../team/roles.json), [stage order](../team/pipeline.json) or [scene types](../team/scenes.json). Keep film-specific choices in the film folder. Run these commands from the toolkit root, inspect the diff and restart the host.

```sh
python tools/studio.py sync
python tools/studio.py check
python -m unittest discover -s tools
```

### Add a small workflow

A job you call by name, such as a subtitle check, is one page. Copy `skills/anime-pacing-check` to a new folder whose name starts with `anime-`, use the same name inside, and change the questions, the command and the two roles: one who looks first, and one of the five reviewers who looks alone. Run the three commands above. It then appears in both apps, in the menu and in the README. The check tells you in plain words what is missing.

### What sync does

Sync rebuilds both hosts’ agent and skill entry points, the README roster and the [full production map](production-map.md). Edit the sources to make changes survive the next sync. See [the production studies](studio-practice.md) for why the handoffs matter.

### Update after your own changes

`git pull --ff-only --autostash` sets your changes aside, brings the new version and puts them back. If Git reports conflicts, nothing is lost. A spare copy waits in `git stash list`.

1. Look at `team/` and `skills/` first. Where both versions changed one sentence, keep what both wanted and show the director the place.
2. Run `python tools/studio.py sync`. It writes the README tables, the map and both apps' copies again, so don't mend those by hand.
3. Run `git reset -q`, or Git refuses the next update. Then run `python tools/studio.py check`.
4. Drop the spare copy with `git stash drop` once the director has seen that their change is there.

Did you save changes as a commit of your own? Then Git refuses `--ff-only`. Ask your app to join the two versions and to show you every place where both changed.
