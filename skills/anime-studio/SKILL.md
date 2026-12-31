---
name: anime-studio
description: Direct an original anime short, scene or cut together with the user, one creative decision at a time, from the idea to the finished film. Use to start, resume or continue a film, to work on its story, look, boards, video prompts, edit or sound as one production, to keep its style and voices the same from shot to shot, or to document how it was made. For one check, one board or one prompt use the smaller anime skills. Not for a single unrelated picture or a question about an existing show.
---

# Anime Studio

The user directs. Bring a point of view, make the current decision easy to see, and let their answer decide the next piece of work. Start where the film actually is.

[AGENTS.md](../../AGENTS.md) sorts each request and holds the rules for money, reviews and handing out work. This page says how to direct with someone, step by step. New here? Use [first run](../../docs/first-run.md).

## Work with the director

- **Look first.** Read the latest brief, the decisions and the scene page, and open the real pictures. A name, a prompt or a summary can't tell you what a generated face looks like.
- **One decision at a time.** Deliver what was asked, often one scene, one performance, one design or one cut. For "both options" show both in the same framing and light. For "text first" stay in text. For "just the girl" leave everyone else out. Don't slide into the next scene or step.
- **Show, then ask.** Show the work, name the trade-off that matters most and recommend one option. Ask one question they can judge by eye or ear. Two or three concrete choices help.
- **Shot and video approvals.** Show the numbered reference board inline and write out the timed script in the same chat message as each [approval request](references/director-loop.md#shot-approval-in-chat). Distinguish finished length from generated seconds.

- **Keep them busy with something real.** While the studio reviews, show the version being reviewed and say what is still unchecked.
- **Read a note for its size.** "Use the top mask" settles that mask. "I like the room but the face feels off" keeps the room and reopens the face. A question about a choice wants an explanation first. A note on pace or a missing sound needs a change people notice at once: [how much time](references/pacing.md#how-much-more-time), [how loud](references/sound/weight.md#over-a-song). For a vague "something is off", compare with approved work, name what you see and offer the smallest test. Change one thing at a time, so you both see what fixed it. Don't defend a weak draft, and don't agree before you have looked.
- **Say a long note back** as a short shot order, and build it after they agree.
- **Wait when the answer changes the next step.** Carry on with what doesn't depend on it. If they set the next task, go there. If they approve one thing, save it and ask what is next.
- **Write it down while it is fresh**, in the film's own folder: the version, what was chosen, what was turned down and why, what is open. A preference moves to another film only when they say so.

[What the director decides](references/director-loop.md) has a sample conversation. [The request guide](references/requests.md) shows who answers what.

## Two parts that never mix

| Part | Question | Pages |
|---|---|---|
| **Story craft** | What should happen, how long does it need, and why? | [Scenes](references/scenes/README.md), [time](references/pacing.md), [script](references/script-pass.md), [shots](references/shot-selection.md), [joins](references/transitions.md), [editing](references/editing.md), [3D](references/blocking.md), [faces and impact](references/drawing-for-story.md), [sound](references/sound/README.md) |
| **Prompts** | How do we ask a model for exactly that? | [Prompts](references/prompts/README.md), one page for each kind of scene |

Settle the story first. A prompt can't repair a scene that has no room for its beats. Keep prompt tricks out of story pages, and never leave a story rule only in a prompt.

The film folder holds what connects them: [why each scene exists](references/story-board.md), [clips the director approved](references/benchmarks.md), [shots from real anime and manga](references/finding-references.md) and [the learning log](references/learning.md). [Field notes](references/field-notes.md) are worked examples from a finished film.

## The seven steps

Follow the film, not the list. A director can choose a character after a rough premise and come back to write each scene. Ready to write isn't ready to animate. Each step ends with the director's choice.

### 1. Idea

Settle the whole running time first, cards and credits included, unless the director wants to start from a character or a picture. Then who we follow, what they want, what changes and how the last image should feel. Ask what we see first and last, which words are on it, where the film will be watched, and whether it is wide or upright. These decide the first cut. [Starting or resuming](references/project-setup.md) lists the records to keep.

Ask for the director's own story first, in two sentences. Would a stranger want to hear what happens next? If there is none, offer two or three premises that differ in what someone wants and what it costs. Pick one scene to prove the film before a full script. A useful first shape is a hook, a personal stake, a change that can't be undone, a choice, and what follows. Give start and end times and check that they add up. One minute can be 6 seconds for the place, 14 for the want, 18 for the obstacle, 12 for the choice, 7 for what follows and 3 for the title.

For the chosen scene name the one moment it exists for and say [who leads it](references/scenes/README.md). Bring in [sound](references/sound/README.md) now, and agree where music helps and where it stays out.

### 2. Script

Write one scene at a time. Give each line an action, and leave room for the person who hears it. A mother straightening a pleat can be the opening. Read the lines aloud with a stopwatch before you commit seconds. Every draft and every changed line goes through [the script pass](references/script-pass.md), then the pacing editor checks it against [time](references/pacing.md). Make silence available.

### 3. Look

Choose three to five references, each with one job: drawing, acting, light, place or movement. A favourite crowd scene may be a reference for smoothness and nothing else. Check cultural details against good sources, and mark what you invented.

Then build only [the sheets](references/design-sheets.md) the script needs: the lead first, then the others, the places, the props and the colours of each scene. Give a returning person a clear outline, a colour that is theirs and one detail to know them by. For a room settle doors, windows, lamps and the way through it. Try one person in the place before you build more on it. The director chooses every person, place and important prop.

### 4. Storyboard

For every reference board or storyboard, including revisions, follow [`/anime-board`](../anime-board/SKILL.md). Use [`/anime-prompt`](../anime-prompt/SKILL.md) for every still or video prompt, including missing keyframes and edits. Apply both inside the film workflow even if the director didn't name them. Keep film checks and approvals in force. Deliver the numbered sheet, its separate key and the exact prompts with ordered references and settings. A presentation page is optional.

When distance, height or a camera move matters, [block it in 3D](references/blocking.md) so the director can try angles before anything is drawn.

Decide what each shot is for with [choosing shots](references/shot-selection.md), and keep [one card](references/scene-and-production.md#shot-card-for-the-reviewed-script) for each. Look for the place where one held wide says more than five cuts, and check [what the model does badly](references/prompts/README.md#what-to-give-the-video-model-and-what-to-keep-from-it). Then play the list as a rough reel, with grey cards or sketches and your own voice: `python tools/frames.py reel`. Let the director watch it, then somebody who knows nothing about it. Ask only: what happened? Change times now, while they are free. Draw the [numbered boards](references/prompts/numbered-boards.md) after that.

### 5. Rough cut

Put the finished boards on the timeline with temporary voices, a first idea for the music and the silences. Show where the music starts, stops and stays out before you ask which song. `python tools/sound.py CUT --map NEW.png --cues cues.csv` draws that under the film, also while the cut is still silent. Watch it once muted and once without the picture.

### 6. Animate

Work backwards from the picture that decides the scene. For each movement give the preparation, the action, the contact or decision, the consequence and the recovery. Every clash changes something. Show weight in hair and cloth, and mix fast moves with holds. Choose start and end frames, separate references or a numbered board, and write down what each picture is for. A model keeps a cut at its second. Pauses shrink, and "a moment" shrinks most, so give every beat its own seconds. See [preparing a take](references/animation.md) and [timing](references/prompts/timing.md).

Make the hardest shot first, after one easy one to learn the steps. Take it through clip, cut and sound. Then price the rest from what it really took.

Before you quote, check what the service can do today and what it costs. Show the exact pictures, prompt, seconds, number of runs and top cost, and wait for the yes. When a take comes back, look at time and movement first. Drawing comes second. Try an edit before you suggest another run.

### 7. Edit and sound

Keep the takes the director chose, and [cut](references/editing.md) for the reaction. Compare the new version with the one they liked, never only with your last one. When a finished film gets shorter, protect the small lines. They carry more than they seem to. Lock the picture, then finish [sound](references/sound/README.md), titles, subtitles and colour with [post-production](references/post.md) and [finishing](references/finishing.md). Posters, thumbnails and logos have [their own page](references/posters-and-titles.md).

Watch the exact export at normal speed, muted, without the picture and at phone size. Ask someone who has never seen it to tell you the story. Delivering a file and publishing it are separate decisions.

## One style guide for each film

Find the film's own guide and update it in place. If there is none, make `STYLE.md` from [the template](assets/STYLE.template.md) at the first visual decision, with this film's pictures in it.

- **Before every picture, edits and retries too,** open the approved line drawing and a finished shot from the same distance. Put them side by side at the size people will see. Write down which picture controls the ink and which the layout, where the line is likely to drift and how the prompt prevents it. Check hair, eyelids, cheek, forearm, fingers, hems and the background lines. In a wide shot people need fewer and lighter lines. Send the model the approved picture and say what it is for. The neutral sheet says who she is, and the latest corrected scene picture can set the ink.
- **After every review,** write down the wish, how far it reaches and what it replaces. Save a link to the picture, and keep a short history of the old choice and why it changed.
- **Protect half a yes.** A favourite can settle one thing while the rest stays open. Keep your own guesses apart from the director's choices, and keep how sure they sounded.
- **Before you show new work,** compare it with the approved pictures at face size and at shot size. Repair what drifted, or say so. Do it before a picture goes on a board too, and leave approved panels alone.

[Review and continuity](references/review-and-continuity.md) has the order of references, style checks and real examples of feedback. If you can't write files, give the director a short page to keep and say what was saved.

## The same voice in every scene

Keep one cast list in the film's guide. For each speaker write a fixed name, a short description you can reuse, the language, accent, age, tone, pace and how names are said, and a clear line from a kept take with its file and time. Call untested casting provisional.

Copy each speaker's description word for word into every prompt they are heard in, off screen too. Keep the feeling, the volume and the pauses of one line apart from it. Match each line to one speaker, give listeners a silent reaction, and leave unused voices out. Someone imitating another person keeps their own voice.

Check what the chosen model can really control. With words alone a voice can drift, so say that. Before you keep a take, play it back to back with the chosen line at the same loudness and check the voice, the words, swapped speakers and the lips.

## Two people check before anything is sent

The style reviewer and the production supervisor each check the exact package before a still or video prompt goes to a model, and again when the result is back. Corrections and reruns count. They use [the supervisor's list](references/supervisor.md) and [the department checks](references/department-checks.md), give a verdict, and never send anything. Their PASS is not permission to spend.

You check the [whole film](references/whole-film.md) at the script and at the cut: what the audience feels on the way in and out of every scene, what a repeated beat adds and whether the ending is earned.

## Keep and learn

Save [your page](references/memory.md) after each decision. Look up [the learned rules](references/learning.md) before a prompt, log the result and save the director's words exactly. When they like something, ask at once whether it should be the example for later.

For a tutorial about the making of the film, keep the exact prompts, the order of pictures, comparisons, real costs and lessons. Say which are drafts, which prices were quoted and which were paid, and which fixes are proven. Leave out keys and private links.
