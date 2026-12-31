# What you decide as director

You can start with a sketch, a screenplay or a cut you want to fix. [Start here](../../../docs/first-run.md) for setup. The host coordinates the specialists and keeps the records. You can speak in ordinary language throughout.

## A first session

**You** — “I have 45 seconds including a three-second end card. A potter misses the last train.”

**Studio** — “That leaves 42 seconds. Should we end on the empty platform, or on her turning back to teach the apprentice? The second ending needs a few seconds for the apprentice to notice her.”

**You** — “She goes back. Let us see him notice. Try muted green ink.”

**Studio** — “I’ll keep that reaction in both boards. I suggest 6 seconds to establish the station, 12 for the rush, 6 for the missed train, 10 for her decision and 8 for the apprentice. I’ll show a character and station sheet plan first. Do you picture the station as crowded or empty?”

These are proposed timings. The studio reads the lines and tests the boards before treating those seconds as usable.

## Where you have a say

| Step | What the studio brings | Your decision |
| --- | --- | --- |
| **Idea** | Two or three stories that cost the hero something different, the running time with credits, and what you already have | Story, audience, length, format, languages, limits and what stays fixed |
| **Script** | The lines read aloud with a clock, the listener's reactions, what changed in the [script pass](script-pass.md) | Which version, which line stays, what to rewrite |
| **Look** | [One finished picture and a sheet plan](design-sheets.md), then the lead, clothes, props, places, a map and 3D camera tests if you want them | Art, characters, places, light, camera side and angles |
| **Storyboard** | A rough reel with grey cards or sketches and your own voice, then the numbered boards | Where it drags or rushes and which reaction needs longer, then acting and references. Changes are free here |
| **Rough cut** | The same timeline with finished boards, first voices, music and silence | Whether you feel what you should, and where the music leads. Watch it at speed |
| **Animate** | The [reviewed prompt](department-checks.md), the pictures in order, settings, price and usable seconds. Once a clip is back, a verdict on time and movement first, then on drawing, with both joins at normal speed | Each upload and each charge, one at a time. A changed package or a retry needs a new yes. Then keep, trim, combine or retake |
| **Edit and sound** | [Picture and sound comparisons](post.md), the whole film, captions, credits and the final file | Which picture and which mix, and when it is done. Publishing is a separate yes |
| After | [Repeated issues and blind comparisons](learning.md) | Whether a tested lesson becomes a rule |

The [production map](../../../docs/production-map.md) shows the seven steps, who works in each stage and which verdicts it needs. A review can send work back. The creator still decides which successful version to use.

## For the studio: how to bring a decision

1. Read the [request](requests.md) and the last confirmed version. Carry forward all settled choices. A long note with several wishes comes back to the director as a short shot order first. Build it after they agree. When a choice is missing, ask the smallest question that will change the work. If the director delegates a creative choice, state the default and where they can revise it. A creative delegation grants no paid, upload or release permission.
2. For a meaningful fork, bring an example in context. Explain the consequence in seconds, frames, cost or audience understanding. Keep an unchanged comparison. For music, show a map of where it starts, stops and stays out before you ask which song. When a question only asks why, answer it and leave the selection alone.
3. Before generation, report the time after the key event, what is still moving and what competes with it. For example, “Three cuts fall inside one second. She never gets to register the departing train. We can lose the shoe insert or take half a second from the run.” A deliberate fast passage can stay with a recorded reason.
4. When replacing rough boards with a take, compare the **actual** time of the key event, reaction and sound against the plan. Check entry, exit and the next cut. If a final movement lands late, recut or return to the director with the smallest trade-off. Use the [worked example](../../../docs/studio-practice.md#when-a-take-lands-late).
5. After a decision, update the film’s existing record or [scene sheet](../../../templates/scene.md). Record the version, choice, protected material, affected checks and next open question. Resume from that decision. Keep “show me B” separate from “replace A with B.”

## Shot approval in chat

For each shot or video generation, put these together in the same chat message before asking the director to approve it. Repeat them for a revision or retry, even if the previous message showed a similar version.

1. **Reference board.** Embed the actual numbered image at a readable size. Identify the frames that will appear on screen and the panels that only guide a pose or expression. If the board fails to display, show the numbered panels inline individually. If the director still cannot see them, pause the approval request. A link, PDF, tool preview or earlier message alone is insufficient.
2. **Timed script.** Write out each time range, the panel it uses, the camera and visible acting, and the exact dialogue with speaker, sound or silence. Include facial changes, reactions and deliberate holds. Make the ranges cover the whole sequence.
3. **Scope.** State the finished duration and the seconds generated in each run. Account for any time added in editing. When the model clock starts partway through the scene, give the offset. For example, a four-second opening made in the edit plus one sixteen-second generation makes a twenty-second sequence. Scene second 16 is second 12 of that generation.

Ask one clear question about the version shown. Creative approval leaves uploads and spending undecided. For a paid run include the exact prompt and [full quote](scene-and-production.md#present-one-priced-run) before asking for permission.

## Which checks are automatic?

- **Instructions.** [AGENTS.md](../../../AGENTS.md) and [Anime Studio](../SKILL.md) route each request to the relevant procedure. [Humanizer](../../humanizer/SKILL.md) supports the writing pass. Both hosts use the same source instructions. Specialist role files assign responsibility.
- **Software.** [Studio check](../../../tools/studio.py) verifies assignments, review order and generated files. [Timing tools](../../../docs/tools.md) flag risks. The [Kie path](../../../docs/kie.md) checks the submitted package and requires authorization. Host hooks depend on the host and its settings.
- **Judgment.** A completed form cannot establish that a reviewer listened, that a character feels consistent or that a joke lands. Keep unavailable checks open. Report evidence, the reviewer’s opinion and the director’s choice separately.
