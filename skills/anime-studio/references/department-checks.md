# Before any still, board, animation or revision

The orchestrator gathers six contributions. The motion director writes one prompt. The style reviewer and production supervisor judge the exact version independently, before and after generation. Give reviewers the work, sources, criteria and IDs without the maker's preferred verdict. Do not ask the director to fill out production records.

## Pacing first

Before quoting, run the [pacing check](pacing.md) on the planned timeline. Identify the shortest readable reaction and any cluster of cuts. Show what can play through on one angle. Use this first for every generation request, and repeat on the actual result.

## Start with evidence

Run `python tools/studio.py plan prompt`. Add the scene lead and affected specialists. Search `python tools/benchmarks.py find --scene action` with the actual scene type and repeat with `--beat dodge` or the relevant action. Give the closest director-approved card and [matching case](field-notes.md) to the team. If there is no local benchmark, say so. Use [checked references](finding-references.md) and a craft example. Never claim the example is the new director's choice.

Each owner opens the relevant actual sources and supplies one concrete observation, its version or time and the constraint on the prompt. On revision carry a previous contribution only after checking its dependencies have not changed. Mark its source and why it holds. If a specialist is unavailable use the role brief for a clearly identified manual check. Do not invent an agent, a viewing or a verdict.

| Local key | Department owner | Ask before drafting |
| --- | --- | --- |
| development | Story editor | What must change? What may the viewer know now? Check the approved script, Humanizer pass and callbacks. |
| direction | Shot director with scene lead | Can we see the cause, performance, listener, consequence and recovery? Which moment needs longer? Check body mechanics and camera motivation. |
| art | Layout director with space director | Do approved sheets match age, hands, state, costume, light and materials? Compare location map, route, scale, camera side and eyelines at both ends. |
| prompts | Motion director | Which exact source wins each conflict? Are the action, stillness, reference order, model limits and requested duration feasible? |
| editing | Picture editor | Own entry and exit. Compare last six frames into first six, motion phase, direction, screen position and room for a cut. Check the join into the following shot too. |
| sound | Sound director with music and effects | Whose ears, which voice, what carries over, where do score, quiet and effects enter and leave? Check sync and what must be silent in generation. |

For a design still, sound might specify a closed resting mouth for a silent listener. Editing might need both feet visible for the height lineup. A reasoned “silent model study, no timed audio” is useful. An unexplained “OK” is not.

## Make the warning visible

Before offering a run, state the total runtime and remaining scene allowance. Show the protected beat, actual spoken time, available reaction time, movement in the hold, both joins and one sentence about the sound. Check the timed animatic at normal speed. Use `python tools/beats.py sheet PATH`. A short or missing hold, identical shot lengths, a crowded reveal, a missing recovery or a subtitle that steals the reaction needs a warning. Compare more room against removing a competing beat. Never speed up speech, freeze a face or shorten a scene merely to fit credits.

Example response to the director

> The line finishes at 4.6 seconds in a five-second shot. That leaves 0.4 seconds to see her hand stop. I'd keep that beat, move the reply into the next shot and let the clip's own sound carry the cut. We can also extend the shot and recheck the cost.

These are prompts for judgment. The timing checker marks anything under 0.75 seconds. That is a warning light. The lengths to aim for are in [one table](pacing.md#starting-numbers). If the director intentionally wants a hard interruption, preserve the exception and reason. A cut that exceeds the requested duration needs a revised plan.

## Record the evidence

The local `studio` object in settings.json for stills or motion.json for video contains the six keys above plus `example` (card ID or source, specific lesson and departure) and `references` (ordered filenames, jobs, exclusions and conflicts). The tools create blank fields for new packages. Add them manually on an older package. Keep notes local. The model receives the final prompt, approved media and applicable provider settings only.

Read the final prompt back against the actual sources in order. The style reviewer checks identity, line, scale, costume, environment and lighting. The production supervisor checks evidence, timing, feasibility, transitions, settings and authorization scope. Recheck changed inputs. On return, inspect the real output, playback and both adjoining shots. A tool validates recorded fields. It cannot verify that someone really watched or listened.
