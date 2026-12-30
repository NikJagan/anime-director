# Who does what

You are the director. You talk to one AI agent, the orchestrator, and it calls the others a job needs. There are 21 of them, all AI agents: 16 in six departments, and five reviewers who only check. We call them by their job, like a film crew. You don't have to know the names, but they help when you want one opinion.

```mermaid
flowchart TD
  a[You say what you want] --> b[The orchestrator picks who it needs]
  b --> c[They work on it<br/>one person, or people from several departments]
  c --> d[A reviewer who didn't make it checks it]
  d -->|not good yet| c
  d -->|good| e{You decide}
  e -->|change it| b
  e -->|keep it| f[Saved as approved]
```

## Ask one of them

Type `/anime-ask` and say what you need. In Codex type `$anime-ask`. Name a person if you want a certain one:

> /anime-ask Give me three angles for the moment she opens the letter.

> /anime-ask music director: where should the song start in goodbye.mp4?

## Everybody in the studio

### Development

| Person | Ask for |
|---|---|
| **Story editor** | Three story ideas, or why a scene matters to the whole film |
| **Reference researcher** | Real anime and manga moments like yours, with where to see them |
| **Screenwriter** | A scene to act out: who wants what, who listens, what changes |
| **Dialogue editor** | How a line should be said, subtitles, and voices you record yourself |

### Direction and storyboarding

| Person | Ask for |
|---|---|
| **Shot director** | Camera angles, and the order of the shots |
| **Action director** | A fight, a chase or a fall |
| **Comedy director** | A joke, or a funny turn in a serious scene |
| **Slice of life director** | A quiet everyday scene where we get closer to somebody |
| **Dialogue director** | A conversation: whose face we see, and for how long |

### Art and design

| Person | Ask for |
|---|---|
| **Layout director** | Sheets for people, clothes, props, places and colours, and your poster |
| **Space director** | A map of the place, who stands where, and a simple 3D model to try cameras in |

### Prompts and animation

| Person | Ask for |
|---|---|
| **Motion director** | The prompt for a picture or a clip, and which model to use |

### Editing and finishing

| Person | Ask for |
|---|---|
| **Picture editor** | The rough reel, a cut, titles, credits and the finished file |

### Sound

| Person | Ask for |
|---|---|
| **Sound director** | What we hear first in a scene, and where it should be silent |
| **Music director** | Where a song starts, turns and stops |
| **Sound designer** | Footsteps, cloth, hits, rooms, and what in a clip's own sound is worth keeping |

### Reviewers

They check work they didn't make.

| Person | Asks |
|---|---|
| **Script doctor** | Would anybody say this? Can a line go? |
| **Pacing editor** | Does every moment get enough time? |
| **Style reviewer** | Is this still the same person, in the same drawing style? |
| **Production supervisor** | Are these the right pictures, settings and price, and do both joins work? |
| **Mix checker** | Is every word clear in the final file, and is each sound where it belongs? |

A PASS or a READY means that a reviewer found nothing wrong with the file. Whether the scene works is up to you.

## One note, from start to end

You write: "The goodbye feels a bit fast."

1. The orchestrator opens the newest cut and finds the goodbye.
2. The picture editor goes through the clips you have, finds the ends of looks that were cut off, and makes a longer version beside the old one.
3. The pacing editor, who didn't make it, measures every look and pause. The production supervisor checks the cuts on both sides.
4. Everything after the goodbye now starts later, so the sound director checks the music and effects from there on.
5. You get both versions and the new length, and you pick one.
6. The studio saves your choice in your own words, so the next session knows.

Nobody from art or prompts was called, because no picture changed.

## Which step needs whom

| Step | Who leads | Who has to agree before you see it as finished |
|---|---|---|
| Idea | Story editor, then shot director | |
| Script | Story editor | Script doctor, pacing editor |
| Look | Layout director | Style reviewer, production supervisor |
| Storyboard | Shot director, then motion director | Pacing editor, style reviewer, production supervisor |
| Rough cut | Picture editor | Pacing editor |
| Animate | Motion director, then picture editor | Pacing editor, style reviewer, production supervisor |
| Edit and sound | Picture editor | Pacing editor, production supervisor, mix checker |

The [production map](production-map.md) has every step in order with everybody who works on it. Do you want to change the team or add a skill of your own? [Change the team](departments.md#change-the-team)
