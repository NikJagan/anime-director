# From the director's board to one take

The motion director drafts. The orchestrator maintains the files. Choose [direct Kie](../../../docs/kie.md) for supported Kling models, or a manual handoff. The motion tool handles local checks for both. If working entirely by hand, use the same timing, approval and review routine.

## 1. Rehearse the film

Start with [director choices](../../../docs/first-run.md), [the sheet library](design-sheets.md) and the approved script. Keep the whole running time in STORY.md, including cards. Read the lines, time the listener and use temporary sound early. Build the numbered [board](prompts/numbered-boards.md) and play an animatic at the target rate before paying for motion. Budget usable seconds separately from billed seconds, handles, minimums and repeated takes. Plan to buy two to four times the seconds you will show. Show a smaller plan if necessary.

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
- Inspect the actual references. Place clean, permitted files beside the prompt, at full size. A panel cut out of a board is small, and the take comes out soft. Set `references` to ordered filenames and `shots` to the indexed shot names, both JSON arrays. Use an empty reference list only for deliberate text-only motion. Never supply a contact sheet as a literal starting frame unintentionally.
- Fill `motion.json` with verified service, model, duration in seconds, resolution, aspect ratio, audio mode, script_version (draft01 here), entry, exit, approved design versions, map check, sound plan, director board decision, timing approval and [studio evidence](department-checks.md). Give the current total quote as a number and its unit. Zero means a verified free run. Unknown costs stay open. Leave timing_exception null unless the director explicitly accepts a flagged timing choice.
- Have the motion director write `prompt.txt` from [the guide](prompts/README.md). Draft one action per clear moment. For [action](prompts/action.md) budget the follow-through. Check the example, director notes, provider limits, exact reference order and the final text together.

## 3. Check the version and approval

```sh
python tools/motion.py status "../My film/Scenes/Platform/Take01"
```

It also reads your prompt against the beat sheet and names time ranges that overlap or leave a gap, a pause without seconds of its own, and a line that isn't there word for word. Settle those first.

Send the complete displayed ID, exact files and criteria to the independent style reviewer and production supervisor. Both return PASS or HOLD with evidence. Before you send it to them, add up the seconds: each key beat, its pause and the spare frames at both ends. Three shots inside two and a half seconds is a fault on paper, and paper is free. Record each actual result using the following syntax, replacing the values. Never copy a proposed verdict as an approval.

```sh
python tools/motion.py review "../My film/Scenes/Platform/Take01" ROLE VERDICT --version ID --by "REVIEWER" --note "EVIDENCE"
```

Roles are `style-reviewer` and `production-supervisor`. A HOLD requires correction, or the director's own words to go on (see [AGENTS.md](../../../AGENTS.md#the-order)). A change to the timing sheet, prompt, settings, reference contents or script review changes the input ID. Review the changed version. Keep the old folder once handed off.

Show the director [one quote](scene-and-production.md#present-one-priced-run) with the service, current model, input order, output settings, duration, number of runs, maximum total, units, budget left and retry policy. Check upload permission separately. For **direct Kie**, follow the [preview, confirmation, submit and poll steps](../../../docs/kie.md) and skip the manual handoff below. For a manual paid run the director records a one-use approval in their terminal. From the toolkit root, use `python tools/spend.py approve PROMPT SETTINGS REF1 REF2 --service SERVICE --top-cost CAP --unit UNIT --words "DIRECTOR WORDS"`. Replace the file arguments with the exact quoted paths printed by status in order, using as many media files as shown. SETTINGS means motion.json. Include beats.csv and the script review as the last two local approval inputs. Never upload those records.

```sh
python tools/motion.py handoff "../My film/Scenes/Platform/Take01" --version ID
```

This consumes a paid approval locally and records one manual handoff. It does not prove submission or billing. Submit only the agreed prompt, settings and permitted media once through the chosen service. Keep internal notes private. Record job ID, actual charge, status and path locally. If the job is uncertain, look it up before any retry. Never silently resubmit.

## 4. Inspect the result

Save the provider original beside the prompt. Run status with `--take result.mp4`. It counts the shots too, so a missing one shows up.

**Time first.** The scene's lead and the pacing editor watch it at normal speed between its neighbours. Only movement and time count now: what each key beat got beside what you asked, the pauses, both joins. The pacing editor says READY or REWORK, recorded with the review syntax above, `--take result.mp4` and the **output** ID. The tool takes no drawing verdict before that READY, because nobody should repair a face in a take that is too fast.

**Then everything else.** The style reviewer and production supervisor check it frame by frame: drawing, map, mouths, hands, costume, sound and whether it can be used. Each records PASS or HOLD the same way.

| What is wrong | Who takes it | Try first |
| --- | --- | --- |
| A beat has no time, a line races, picture and sound are out of step | Pacing editor finds it, picture editor fixes it | Move the cut, hold a drawing that is already still, borrow from the tail |
| Face, body or line drifts from the design | Style reviewer finds it, motion director fixes the order | Another part of the take, a crop, then a better reference picture |
| Lips, a flicker, a frozen or looping body | Dialogue editor, picture editor | Cut to the listener, trim |
| Wrong colour or light | Style reviewer, layout director | Grade the shot |
| Wrong place, side or distance | Space director | A tighter crop, or the reverse angle you already have |
| Background noise, a stray voice | Sound designer | The clip's own sound from another take |

Look through every take you already own first, also rejected ones and later scenes. The missing second is often at the end of one. Then ask one question before you pay again: **was it in the order, in numbers?** If the prompt never gave the pause its seconds, fix the prompt. **The same fault twice?** Write down the cause before anybody pays a third time. Other words rarely cure it. Fix the picture, split the shot, cut to the listener or solve it in the edit. Keep the failed take. Show the director every take they paid for, its fault first. Only they drop one. `python tools/spend.py total "../My film"` adds up what the paid runs on record cost so far. Write the director's choice in the scene and [finish in context](finishing.md).
