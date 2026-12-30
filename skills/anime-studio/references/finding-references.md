# Start every shot from a real example

Before a shot, board or fight move is designed, find a real anime still or manga page that solves the same problem. Then make ours different on purpose.

## Search for the problem, not the style

Ask what the shot has to do: "a small person measured by a tall one", "a blade that just misses", "bad news heard from behind". Look in this order:

1. The film's own approved shots and [benchmarks](benchmarks.md), for how our people move and look
2. Official stills on a studio or series site, and official preview pages of manga
3. Key animation books, storyboards and interviews by the people who made the scene
4. A clip on an official channel, for timing and choreography

Three good examples are enough. After about ten pages stop, and say what you didn't find.

## Open the actual picture

Lists, wikis and AI answers often give the wrong episode, chapter or page. Open the still, clip or page yourself. Say what is in it and whether the number matches. Until someone has, the reference doesn't count.

A still shows framing, light, pose and how much detail a face has. It can't show timing, a lens or a camera move. For those, watch the moment at normal speed and step through it.

## Record it

```sh
python tools/references.py add "The leap" --kind manga --title "Title" --where "chapter 12, page 8" --link https://... \
  --take framing="low, from behind the knee" --take pose="back foot still on the ground" \
  --change "Ours is wet and at dusk, and she looks back" --checked "Opened page 8, the leap fills the top half" --by Claude
python tools/references.py check path/to/shots.md
```

`check` reads a shot list or a 3D scene and names every shot that has none. `tools/make_image.py` refuses a shot without one. For a character sheet, prop or place, put `"for": "design"` in settings.json. The director can let a shot go ahead with `waive`, in their own words.

The records and a readable page live in the film folder, under Shot references. Every agent uses that one list.

## Borrow the technique, not the drawing

- Name one or two things you take. If you take everything, it is a copy.
- Never trace a panel, reuse a character, or send someone else's frame to the image tool. Only the film's own drawings go in.
- Keep other people's pictures in the film folder as private study. The toolkit gets links and descriptions only.
- Two examples that disagree teach more than one. Say which you followed and why.
