# Trace every scene

The story board page answers three questions for each scene: why does it exist, what does it do for the whole story, and which real examples stand behind its shots?

```sh
python tools/story.py save scene.json
python tools/story.py check
python tools/story.py page --cut path/to/current-cut.mp4
```

Start from [scene-record.json](../../../templates/scene-record.json). The page collects the shot references and approved benchmarks by itself, so don't write those twice.

Track active material as “script only”, “boards only” or “in the cut”. Keep “idea only” and “replaced” separate from the [whole-film review](whole-film.md). Use one stable order number per active scene.

## What a scene record holds

- **Why.** The reason, who wanted it, and where that is written. "Not written down" is a fair answer. A reason invented afterwards is not.
- **In the whole story.** What would break later if this scene were cut.
- **Threads.** Anything that returns: an object, gesture, line, sound, colour or fear. Each appearance plants, reminds, turns or pays off.
- **Tags.** Feeling, people, place, light, technique. Use the same words each time, so the page can filter.
- **Shots.** The angle we see and its one job.

Mark each thread as written in a note, visible in the film, or our reading. A clever link that the director never intended stays "our reading" until they agree.

## Foreshadowing

- Plant it while the viewer is busy with something else. If the shot exists only for the hint, they will notice.
- Let it change meaning when it returns. The same gesture with the same meaning is only a repeat.
- A big payoff usually needs a plant and one reminder. Check the distance between them in the cut.
- `check` lists threads that never pay off and payoffs that nobody prepared. An open thread can be right in an unfinished film. Decide it on purpose.

## When to update it

Save the record at the plan, then after the script, the shot list and the cut. Earlier versions are kept. Make the page again after each one, and look at it before starting the next scene.

A reference shows that a shape has worked for someone else. It doesn't prove that ours works. The director, watching the cut, decides that.
