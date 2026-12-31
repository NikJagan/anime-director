# Fix a scene you already have

Use this for any video: a clip from Kling, a scene or a whole film, including one that wasn't made here. You need the studio [set up](first-run.md) with FFmpeg, and the video in your film folder.

The checks work with one finished video. For most repairs the studio also needs what it was made from: the full clips, and the voices, music and effects as separate files. Without them it can take something out, but it can't bring back a look that was cut off, or move music that is mixed with the voices.

```mermaid
flowchart TD
  a[Your video] --> b{Know what's wrong?}
  b -->|yes| c[Say it, with the time]
  b -->|no| d[Run one check]
  d --> e[You get a list with times]
  e --> c
  c --> f[The studio makes a new version beside the old one]
  f --> g[Another agent compares both]
  g --> h{Which is better?}
  h -->|the new one| i[It becomes the current version]
  h -->|the old one| j[Say what was better in it]
  j --> c
```

## Say what bothers you

Open the **anime-studio** folder in your app, with your film folder beside it. Then write the way you would to an editor. A time helps, and you don't need the right word for it.

| You write | What the studio does |
|---|---|
| "The goodbye at 0:40 is a bit fast" | Gives every look and pause there more time, from the clips you already have. The passage often gets a third to a half longer |
| "The cut at 1:12 is jarring" | Looks at both sides of the cut, takes extra shots out first, then tries another cutting point |
| "The music jumps at 0:55" | Draws a picture of where the music starts, stops and gets quieter, then moves the place where the song was cut |
| "I can't hear the punch" | Measures the finished sound at that hit and makes room for it in the song |
| "Go back to version 4, but keep the new ending" | Starts from version 4 and brings over only the ending |
| "Two shots look warmer than the rest" | Matches them to the shot you like best in that scene, by skin and one neutral thing. A change the story wants stays, such as a lamp or a memory |
| "I like the rain shot, keep it" | Writes it on the list of things that must stay |
| "Would it be better without the last line?" | Tells you what you win and what you lose. Nothing changes. Say "show me both" if you want to see it |

Several notes at once are fine. The studio says them back as a short list, you correct it, and then it starts.

## Not sure what is wrong? Run a check

Each check takes one file. It changes nothing and costs nothing beyond your Claude or ChatGPT plan. In Codex type `$` instead of `/`.

| Type this | It finds |
|---|---|
| `/anime-pacing-check goodbye.mp4` | Lines that follow each other too fast, looks that are too short, cuts that crowd each other |
| `/anime-transitions-check goodbye.mp4` | Cuts that jump, and what would fix each one |
| `/anime-sound-check goodbye.mp4` | A line you hear twice, music that jumps, noise that changes at a cut. Covered words too, if you add the voices and the music as separate files |
| `/anime-visuals-check goodbye.mp4` | Faces, clothes, hands and rooms that change from shot to shot |
| `/anime-script-check script.txt` | Lines that explain too much, or that nobody would say |

Two agents look at the same file, and neither sees what the other one found. The answer looks like this:

> **Sound check, kitchen.mp4, 42 seconds.** Fix one thing first: the last word at 0:12 is covered.
>
> | Time | | What | What to change |
> |---|---|---|---|
> | 0:12 | FIX | Music covers "cup", measured on the separate files | Start the phrase half a second later |
> | 0:20 to 0:26 | KEEP | The kettle carries the cut | |
> | 0:31 | CAN'T TELL | Is the door too loud? | Listen with headphones |

Then say which ones you want: "Do the first one. Leave the rest."

## Compare the two versions

The new version gets a new name, so the old one is still there. Watch the same ten seconds of each, one after the other. If you want to see what changed, ask:

> What did version 5 lose or change against version 4?

Or run it yourself:

```sh
python tools/compare.py "../My film/cut 4.mp4" "../My film/cut 5.mp4"
```

It lists what is gone or shorter, what is new or longer, what moved, and where the same picture sounds louder or quieter. It doesn't notice a new subtitle or a small repair.

## How to write a good note

Say how it should feel. "She should look hurt before she answers" works better than "add 12 frames". Name what you want to keep too, or a good moment can go missing while something else gets fixed.

The first new version is usually too careful. "More, about twice that" is a good answer. And try the timing before you buy a new clip. Often the look you miss is already in the clip and was cut off.

## What you have to judge yourself

Agents measure sound and look at still pictures. They can't tell you if a joke lands, if a song fits or if a face feels right. Watch it at normal speed and listen once on a phone. If something feels off, say so, whatever the report says.
