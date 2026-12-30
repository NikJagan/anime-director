# From the director's board to one take

The motion director drafts. The orchestrator maintains the files. Choose [direct Kie](../../../docs/kie.md) for supported Kling models, or a manual handoff. The motion tool handles local checks for both. If working entirely by hand, use the same timing, approval and review routine.

## 1. Rehearse the film

Start with [director choices](../../../docs/first-run.md), [the sheet library](design-sheets.md) and the approved script. Keep the whole running time in STORY.md, including cards. Read the lines, time the listener and use temporary sound early. Build the numbered [board](prompts/numbered-boards.md) and play an animatic at the target rate before paying for motion. Budget usable seconds separately from billed seconds, handles, minimums and repeated takes. Show a smaller plan if necessary.

For the example below assume the selected film is ../My film and its scene is Platform. Replace names and IDs. Fill scene-record.json with real reasons, shots and status. See [story records](story-board.md). Index each active scene with unique film-wide shot IDs such as Platform-01. The printed board can still use panel 1. Register checked study references under the exact shot names using [the reference procedure](finding-references.md). Only the director can waive a missing study. A study reference need never be uploaded.

```sh
python tools/story.py save "../My film/Scenes/Platform/scene-record.json"
python tools/story.py check
python tools/story.py review --stage script --version draft01 --init
```

Complete the printed [whole-film review](whole-film.md) from the actual script. Run again without `--init`. Resolve open items. Check the scene lead, pacing editor, director choices and both adjoining shots. For changed scene records use a new review ID.

## 2. Prepare the package

```sh
python tools/studio.py plan prompt
python tools/studio.py stage motion --scene dialogue
python tools/motion.py init "../My film/Scenes/Platform/Take01"
```

- Fill `beats.csv` in seconds relative to this take. Use the columns in [the example](../../../templates/beats.csv), mark the protected line or action with y and include the reaction or hold. Keep music and effects in the scene's cues.csv. Run `python tools/beats.py sheet "../My film/Scenes/Platform/Take01/beats.csv"`.
- Inspect the actual references. Place clean, permitted files beside the prompt. Set `references` to ordered filenames and `shots` to the indexed shot names, both JSON arrays. Use an empty reference list only for deliberate text-only motion. Never supply a contact sheet as a literal starting frame unintentionally.
- Fill `motion.json` with verified service, model, duration in seconds, resolution, aspect ratio, audio mode, script_version (draft01 here), entry, exit, approved design versions, map check, sound plan, director board decision, timing approval and [studio evidence](department-checks.md). Give the current total quote as a number and its unit. Zero means a verified free run. Unknown costs stay open. Leave timing_exception null unless the director explicitly accepts a flagged timing choice.
- Have the motion director write `prompt.txt` from [the guide](prompts/README.md). Draft one action per clear moment. For [action](prompts/action.md) budget the follow-through. Check the example, director notes, provider limits, exact reference order and the final text together.

## 3. Check the version and approval

```sh
python tools/motion.py status "../My film/Scenes/Platform/Take01"
```

Send the complete displayed ID, exact files and criteria to the independent style reviewer and production supervisor. Both return PASS or HOLD with evidence. Record each actual result using the following syntax, replacing the values. Never copy a proposed verdict as an approval.

```sh
python tools/motion.py review "../My film/Scenes/Platform/Take01" ROLE VERDICT --version ID --by "REVIEWER" --note "EVIDENCE"
```

Roles are `style-reviewer` and `production-supervisor`. A HOLD requires correction. A change to the timing sheet, prompt, settings, reference contents or script review changes the input ID. Review the changed version. Keep the old folder once handed off.

Show the director one quote with the service, current model, input order, output settings, duration, number of runs, maximum total, units, budget left and retry policy. Check upload permission separately. For **direct Kie**, follow the [preview, confirmation, submit and poll steps](../../../docs/kie.md) and skip the manual handoff below. For a manual paid run the director records a one-use approval in their terminal. From the toolkit root, use `python tools/spend.py approve PROMPT SETTINGS REF1 REF2 --service SERVICE --top-cost CAP --unit UNIT --words "DIRECTOR WORDS"`. Replace the file arguments with the exact quoted paths printed by status in order, using as many media files as shown. SETTINGS means motion.json. Include beats.csv and the script review as the last two local approval inputs. Never upload those records.

```sh
python tools/motion.py handoff "../My film/Scenes/Platform/Take01" --version ID
```

This consumes a paid approval locally and records one manual handoff. It does not prove submission or billing. Submit only the agreed prompt, settings and permitted media once through the chosen service. Keep internal notes private. Record job ID, actual charge, status and path locally. If the job is uncertain, look it up before any retry. Never silently resubmit.

## 4. Inspect the result

Save the provider original beside the prompt. Run status with `--take result.mp4`. Inspect the video at speed and frame by frame against both neighbours. Record each independent verdict with the same review syntax plus `--take result.mp4` and the **output** ID. Check timing, design drift, map, mouth cues, audio, both joins and usability. If the take fails, preserve it, isolate the fault and try an edit first. Track the director's choice in the scene and [finish in context](finishing.md).
