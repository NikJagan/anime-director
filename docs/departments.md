# Six departments, one film

The human director sets the brief, chooses what to keep and authorises spending. One orchestrator performs two duties. Film direction checks the story across all scenes. The production desk records the current cut, assigned owner, evidence, dependencies, costs and next decision. Only the parent writes files or executes authorised calls. Run `python tools/studio.py team` for live assignments and `python tools/studio.py stage pictures` for the sequence.

## Responsibility at each handoff

1. **Development**. The story editor connects research and writing across the film. When asked for several stories, compare the character’s objective, difficult choice, price and consequence. Show one scene that could only happen in each. If the choice and ending stay the same, label the difference as a change in order or delivery. Keep the writer separate from the script doctor. A readable script can still leave a director cold.
2. **Direction and storyboarding**. One shot director owns how the sequence plays. Select the scene specialist for the main change in performance. Give a change in tone to another specialist only where it needs a second opinion. Carry one shot list through the change. Plan voice and music early.
3. **Art and design**. The layout director supplies a versioned design packet or points to an approved one. Include the model, costume, props, expressions, environment, palette and staging. Call space direction when blocking is uncertain. The independent style reviewer checks the work.
4. **Prompts and animation**. The motion director drafts stills and motion. Give this agent the approved design, ordered references, purpose, neighbouring poses, constraints and known budget. The parent assembles the exact package. Reviewers check it independently before and after generation. A changed input needs review again. Only the director can approve the quoted charge. Preserve any required external verdict.
5. **Editing and finishing**. The picture editor tracks source ranges, timing, compositing, colour, captions and full playback. Check the actual export, including neighbouring scenes, and return a change list. Work from [the editing guide](../skills/anime-director/references/editing.md), and measure the time after key lines with `tools/beats.py holds`. The orchestrator owns final delivery.
6. **Sound**. The sound director coordinates music, effects, room tone and delivery with the dialogue and picture editors from planning onward. Bring cue versions to the board cut. Independent mix review uses the actual master.

## Prompt responsibility

For every production prompt and revision collect [six department contributions](../skills/anime-director/references/department-checks.md). The space director owns the location map across scenes. The picture editor owns the incoming and outgoing transitions. Everyone checks the relevant sources. The motion director turns the evidence into a single prompt. The style reviewer and production supervisor then inspect the exact inputs independently and repeat that check on the result.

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

Sync rebuilds both hosts’ agent and skill entry points, the README roster and the [full production map](production-map.md). Edit the sources to make changes survive the next sync. See [the production studies](studio-practice.md) for why the handoffs matter.
