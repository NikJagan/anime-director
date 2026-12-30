# Starting or resuming an anime

Use [first run](../../../docs/first-run.md) and the selected film's DIRECTION.md for a new director. The orchestrator maintains this page with their answers. Start with total runtime and where people will watch, because that also sets the shape: wide, tall or square. In December 2026 YouTube treats a square or tall video of [up to three minutes](https://support.google.com/youtube/answer/15424877) as a Short, and Instagram [doesn't suggest reels over three minutes](https://www.socialmediatoday.com/news/instagram-will-recommend-longer-reels/737913/) to people who don't follow you yet. Look these up again, because they change. A finished film is hard to shorten. Then the emotional turn, existing material and the visual direction. If the director begins with a character, a place or a picture, begin there and settle the runtime before the script. Decide who needs a [model sheet](design-sheets.md), what the set must allow and whether the director wants a 3D study before committing to scene boards.

## Choose the film first

Follow the current request and the film directory the director selected. For a new idea, use a fresh folder in their preferred workspace. If they explicitly request a different film from inside an existing one, create a sibling project and keep that film's records isolated. If multiple existing projects fit and no title or path disambiguates them, ask which one. Do not import an earlier film's cast, colours, tone, frame rate, provider, dialogue language, approvals or spending permissions. Borrow a technique or a reference when requested and record its limited role.

For an existing film, read the local instructions, project index or workbook, newest approved decisions, current scene page, actual art and prior shot ending. Map the functions below to its existing names. Check links before marking anything ready. Don't create duplicate competing records. A missing optional asset should not block writing, planning or discussion.

For a new film, run `python tools/film.py new "/path/to/film" "Working title"` from the toolkit folder, unless the film exists already. It needs a new folder, or one with nothing but the director's own pictures, clips and scripts in it, and it also chooses the film. Without the toolkit, run [start_film.py](../scripts/start_film.py) with the same two values, or create the records by hand. Replace empty sections with decisions, proposals or outstanding questions as the conversation progresses. If no filesystem is available, return a short portable checkpoint.

## Orient the director in one minute

Name the seven steps in one line: idea, script, look, storyboard, rough cut, animate, edit and sound. Tell them what they already have, what you can make, and what you need them to decide now. No mandatory upload checklist. If all they have is a mood, turn it into two distinct story possibilities.

Ask one consequential question at a time, in the order of the [seven questions](../../../docs/first-run.md#4-answer-seven-questions). When they have no answer yet, ask what they want the audience to feel by the last image, or what moment made them want to make the film. Offer two or three concrete options and allow freeform direction. Once the premise is clear, propose a realistic runtime and story beats. Confirm format, audience, languages, subtitle preferences and constraints as they become relevant. Do not repeatedly collect information they have already supplied. If asked to begin from a character, start there.

Example first response when the user brings just an idea

> We can start from that image of the train leaving. I’ll keep the story, artwork and shot decisions together for this film. We have the setting. First the frame it has to fit in: how long should the whole film be, with titles, and where will people watch it? After that we find out why she stays behind.

## Records to maintain by stage

| When | Default record for a new project | What earns a ready mark |
|---|---|---|
| Start | PROJECT.md | Film identity, active stage, decisions and sources, next question, links to current records, cost permissions and actual charges kept separate |
| Story | STORY.md | Premise, audience, emotional turn, runtime budget, beat order, characters and any fixed dialogue. Refine timing when readings or edits change. |
| First visual decision | STYLE.md and art/ | Actual approved pictures by role, keep/change decisions and superseded studies. Use the [illustrated style pattern](../assets/STYLE.template.md) to expand the starting note. |
| Scene | Scenes/&lt;name&gt;/ with the scene page, shot list and beat sheet, made with `python tools/film.py scene "<name>" --type comedy`, or an existing film's own page | Link previous and next states. Keep acting, dialogue, sound, shot timing, staging map when useful and unapproved decisions together. The rough reel sits beside them. |
| Before a take | A versioned folder inside the scene | Reviewable board or real frame(s), role map, exact prompt, source dialogue, provider settings, clip clock, plan for trimming and priced scope when relevant |
| After a take | Same take folder and an updated project index | Original, clean cut, correctly timed captions as needed, checks, feedback, actual cost, version status and next transition |
| Edit | edit/ and the index | The last picture and the words on it, settled before the first cut. Running time, handoffs and chosen takes. Keep the master separate from subtitled, muted and comparison copies. |

Create the later records when needed. A silent piece needs sound direction but no dialogue script. A solo scene may need no turnarounds for extras. A rough sketch or prior frame can resolve a shot composition without a full 3D model. If a file is missing, state its purpose in plain language and offer or create the next useful piece. Accept equivalents and intentional omissions.

## Close each review

Update the local source of truth and downstream notes. Record what changed, the scope, what remains open and what the director explicitly approved. A review can approve the acting while leaving anatomy or continuity open. Record the exact frame used at the next cut. The next session should be able to explain where the film stands and show the relevant asset without relying on chat memory. Keep private links and secrets out of reusable records.
