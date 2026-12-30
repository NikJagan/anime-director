# Route the current request

Read the latest director message against the current decision and the actual files. A question can be answered without changing a cut. A new instruction supersedes only what it changes. A quoted conversation is context. The orchestrator owns the file changes, running time, dependencies, versions and record of decisions.

One part on its own, such as a sound check, a prompt or a question for the music director, has a small skill and skips this page. [One workflow on its own](one-workflow.md) lists the rules.

| Request | First move | Who returns what |
| --- | --- | --- |
| Start, resume or switch | [First run](../../../docs/first-run.md), status and intake. Confirm identity if ambiguous. | Orchestrator summarizes the brief, remaining runtime and next director choice. |
| “What if?” or “Why?” | Explain the trade-off and what the current version does. For a longer look count the frames the take really has. | Researcher checks disputed evidence. Story editor checks consequence. No automatic replacement. |
| “I have an idea for a scene” | Open the cut first. Say the time where it goes in, what plays just before and after, and the new running time. Say if it reopens an approved part, or needs something nobody has seen yet. Save it as open, in their words. | Story editor says what it gives the film and what it costs. Pacing editor checks the seconds around it. No full script yet. |
| “Turn this phone video into anime” | Use it for timing and poses, and take still frames as references. Ask before you use the face of a real person. | Story editor finds the scene in it. Layout designs the people new. Then the usual steps. |
| Script, joke, pause or translation | Listen to the read, mark the listener and preserve intended meaning. | Writer drafts. Script doctor uses [script pass](script-pass.md) and [Humanizer](../../humanizer/SKILL.md). Scene lead, dialogue and pacing check the result. Return changed lines with times to the director. A single changed line needs only the script doctor and pacing editor again. |
| Art, cast, location, prop, 3D | Inspect [sheet versions](design-sheets.md) and what changes. | Layout owns designs. Space owns maps. Shot director selects coverage. Director picks each look. |
| “Show a board” or “Fix panel 3” | Match incoming and outgoing action. Use the ordered [panel guide](prompts/numbered-boards.md). Say first whether the pictures are new or frames from the cut. If the director says “generate”, also offer new pictures for the panels that need them, with the price. Save the board in the scene's `Boards` folder. | Motion director drafts still prompts. Independent style and production checks before and after. Keep captions and dialogue in the sidecar. |
| “Generate” or “One more take” | Run [department checks](department-checks.md). Show pace, sound, exact input, seconds and price, also while a check is still open. | Motion director drafts. Reviewers check [the package](animation.md). Director approves the specific expense separately. |
| “This is good” or “Keep that” | Save it in their words, with the version, and add it to “Approved, must stay in”. | Orchestrator. A yes settles only what they were looking at. |
| “Go back to the old one, but keep …” | Build from the old version and bring over only that one thing, with its sound. | Picture editor builds. Production supervisor checks both joins. Say what else came along. |
| “This cut drags” or “It feels off” | Inspect both joins at speed with and without sound. Test an edit before a retake. | Picture editor isolates the cause, pacing reviews affected beats. Preserve a named benchmark. |
| “Just fix the subtitle at 0:14” | Make a new version beside the old one and check that spot. | Dialogue editor for subtitles, picture editor for titles, sound designer for one sound. Nothing else changes. |
| “I need a crowd here” or “a group shot” | Say what a [group shot](prompts/groups.md) can do today. Offer the short list of shots, and one version where we only hear the group. | Shot director plans it. Layout draws one picture of the whole crowd. Sound designer makes it sound like many. |
| “Which model?” or “Can this be cheaper?” | [Which model for which shot](prompts/README.md#which-model-for-which-shot), with how sure we are. | Motion director. Another model inside a scene needs a side by side first. |
| Music, hiss or sync | Compare raw source, stems and export at the same time and volume. For music draw [the map](sound/music.md#start-here) first. | Sound director chooses perspective, music director protects phrasing, designer checks contacts, dialogue editor checks speech, mix checker listens independently. |
| “Does this still look like her?” | Same size, side by side with the approved sheet, with the times. Name what changed even if it is still her. | Style reviewer judges. Layout owns the sheet. Director decides what counts as the same person. |
| A long note with several wishes | Say it back as a short shot order. | Director agrees, then the affected owners start. |
| “Make it shorter” | List what each scene does for the story. Take out a whole moment. | Story editor names the cost, picture editor cuts, pacing checks that nothing races. |
| Title, credits, poster, thumbnail, logo, teaser | [Endings, posters and titles](posters-and-titles.md) | Picture editor for titles, credits and teasers. Layout for poster, thumbnail and logo. |
| “I want to record my own voice” | Script lines with times, a quiet room, two takes of each line. | Dialogue editor picks and fits them. Director chooses the reading. |
| Final, export or upload | Verify the precise cut and [deliverables](finishing.md). | Picture editor checks the return file. Separate approval to publish. |
| “Check everything” | Start with the decision that is still open in PROJECT.md. Then one line for each area they named, with a time and a reason. | Pacing editor, style reviewer, production supervisor and mix checker, each alone. Say which points touch something already approved. |
| Pause, recap or correction | Record decisions, open items and next path. | Orchestrator updates the film. Only confirmed transferable lessons enter shared memory. |

Use `python tools/studio.py team` for responsibilities, `python tools/studio.py plan action sound` for relevant specialists and `python tools/studio.py stage motion --scene action` for order and required reviews. Assign only the affected work. Read-only reviewers inspect the version independently. A missing reviewer is an open check. Never sign for another role.
