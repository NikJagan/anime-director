# Benchmarks

A benchmark is a clip from this film that the director called good. New work of the same kind has to be at least as good. It beats general advice, including the rest of this toolkit.

```sh
python tools/benchmarks.py find --scene action
python tools/benchmarks.py find --beat dodge
```

Run this before a script, shot list, board or prompt, and give the card to everyone who works on it.

## What a card holds

The clip and its exact range, the prompt that was sent, reference pictures, settings, why it works, and what not to copy. Most of all, the time of each part: what the prompt asked for, and what the clip really gave.

## How to use one

1. Pick the card for the same kind of scene and the closest beat. Watch the clip at normal speed.
2. Take its order, its time per part and its way of wording. Don't take its words or its poses. A copy of a good shot is a weak shot.
3. Say in your work which card you used, and where you leave it on purpose.
4. The reviewer watches the new take beside the benchmark, muted and then with sound, and says for each part: as clear, or less clear.
5. No approved card for this kind of scene? Say so. A clip that nobody objected to is not a benchmark.

## When the director names one main reference show

Write the choice in the film folder, in the director's words, with what it covers, such as beats and comedy. It stays with that film. Then compare every beat with that show:

- Name the episode and what backs the comparison: a measured clip, an opened still, the makers, or a critic. No backing means "not checked".
- Give each beat one verdict: keep, retime, add a shot, or reanimate. Try them in that order.
- Take its sense of time and how it plays a joke. Don't take its characters, gags or pictures. Say where this film should differ.

## How a clip becomes one

- Any agent can suggest a card with `add`, starting from [benchmark.json](../../../templates/benchmark.json). Measure the times from the clip itself, frame by frame. Don't copy them from the prompt.
- Only the director approves. Save their exact words with `approve`. If they liked one part, make the card for that part only.
- When the director changes their mind, `retire` takes it off.
- Bring the director one short list, never one question per clip.

Cards stay in the film folder, under Benchmarks. What several cards have in common can move here as a general pattern through [the learning loop](learning.md).
