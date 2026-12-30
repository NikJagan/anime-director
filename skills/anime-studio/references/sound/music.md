# Music

Music is planned with the script, because it needs room in the picture. Write each cue in [cues.csv](../../../../templates/cues.csv). Begin its `job` with the shot and the moment, such as "Platform-04, when she smiles". After a change in the cut the times are old, but the shot still says where the music belongs.

## Start here

1. **Where does the main theme land in full?** Once, at the turn. Mark every other use. Early on, play only a piece of it.
2. **Who goes first in this scene?** Music first, tempo first or picture first. Write it down before the boards.
3. **Where must there be no music?** Agree this before choosing any.
4. **Can the director see it?** Nobody can pick a song without knowing where it goes. Put the starts and stops in cues.csv and draw them under the film: `python tools/sound.py CUT --map NEW.png --cues cues.csv`. Once there is a music track, add `--music music.wav`. Then it lists where the track differs from the plan, and where the music falls away.

A short film can cut the picture first and score to it. A song or dance scene needs its music first.

## Give the picture room for a phrase

At shots, mark which cue leads a walk, turn or reveal. Write the action we follow, the discovery at the end, the proposed pulse or free timing and the sound carried into the next shot. A cue can continue through an effect. An intentional break needs a story reason.

At animatic, the music director listens with the picture editor and sound director. Compare the original length with one phrase of extra time. Protect the listener and hide the reveal until its moment. Use the shorter version if the extra beats only repeat information. Record the result and any untested timing in the scene review.

## Rules

| Rule | Check |
|---|---|
| One tune, many moods. Change the instrument, speed and rhythm | Hum the happy cue and the sad cue. Same tune? |
| Every cue has one viewpoint: the hero, an outsider or the viewer | Name it. A change needs a reason |
| In a fight, the music can change character with whoever is leading, such as graceful for one and a full choir for the other | Eyes closed, can you tell who has the upper hand? |
| Music doesn't know what comes next | Play a comic cue alone. Does it hint at sadness? |
| Joke to heartbreak: play the joke honestly, stop on the fact that changes it, leave room, start the new cue on the reaction | The new cue never starts before the face |
| Home, threat and past each have their own sounds | Eyes closed, can you tell them apart? |
| A returning place keeps its tune and changes its temperature | Only speed, players or density change |
| When a person changes, their theme's arrangement does too | Name both changes |
| Grief stays simple | One lead line, few players, nothing new under the key words |
| A fight cue enters on a decision and builds in layers. It leaves when control is settled | Name the decision and the settled question |
| Bring a big song in early and quietly. A version without words can start under the last lines, so the full drum lands on the first attack | Nobody says the song came late, or stepped on the line |
| Never stop one song dead to start the next | Play ten seconds across the change with your eyes closed |
| Hold one level under a talk. One step down when a long talk starts, one step up when it ends | You never hear the music move for a single line |
| A full stop is a rare hit | One in a short film, with its length in frames |
| One maker lands the joke: voice, effect or music | The other two hold steady or stay out |
| A song that will hurt later is heard whole and happy first | Someone in the scene has a reason to sing |

## Fit it to the picture

- Frames in one beat = 1440 ÷ BPM at 24 frames a second. At 72 BPM a beat is 20 frames.
- Put the biggest change within a frame of a beat, and three hits at most in a cue. If everything lands on the beat, nothing stands out.
- When a phrase needs room, ask the scene's lead for a flat stretch or a longer hold.
- To take time out of a finished song, remove whole beats and put a short crossfade, about 14 to 20 frames, under a spoken word. To add time, repeat a phrase where the tune repeats, with about half a second of crossfade.
- Leave the lead instrument out under speech.
- Play the scene without music first. Then try the thinnest version.

## Three starting points

| Feels like | Habit to learn from | Good for |
|---|---|---|
| One Piece | Clear tunes on real instruments, familiar pieces saved for key moments | Adventure, meals, shared songs |
| Bleach | Guitar, strings, choir and synth, always changing | Threat, cool arrivals |
| Naruto | Traditional instruments carrying the tune over rock. Themes held back, then returned | Home, loss, rivalry |

Learn the habit. Never copy a melody.

## Instruments that belong to a culture

A local instrument beside a modern band can be what listeners abroad remember. Find out what it is played for before using it. Let it carry the tune or the pulse. If the cue still works without it, it is decoration.

For South Indian settings:

| Instrument | Carries | Take care |
|---|---|---|
| Nadaswaram and thavil | Weddings, processions, auspicious starts | Not a sound for danger. Too loud under talk |
| Mridangam | An inner pulse that follows the lead | Constant fills fight the lines |
| Veena | Close, sliding, voice-like | Its modern form dates from the 1600s |
| Venu | Village, tenderness | Strong link with Krishna |
| Tambura | A drone, stillness, the home note | Tune every cue to it |

Procession music for a deity, sacred words, the conch and the parai all have meanings that can hurt people when used as decoration. Have a musician from the tradition hear any ritual cue before release.

## Ask a musician or a tool for

For a person who writes music, two lines are enough: where it plays and what we should feel. Leave the instruments to them.

- 48 kHz, 24-bit WAV. The full mix plus separate tracks for lead, harmony, drums, low end and voices, all starting at the same point.
- A real ending, a middle that can loop, and two spare seconds at each end.
- Two different ideas for each key cue before polishing one.

For an AI tool, describe instruments, playing, speed, metre, how the mood changes over time, "instrumental only" and the ending. Never name an artist, song or show, or upload someone else's recording. Never keep music that came inside a generated clip, because it changes at each cut.

## Rights

Read the terms on the day and save a copy with the cue. When we checked on 27 December 2026:

- [ElevenLabs Music](https://elevenlabs.io/music-terms) excluded film, TV and radio on every plan below Enterprise Music.
- [Suno](https://suno.com/terms) allowed commercial use only for songs made and downloaded on its paid plans.
- [AIVA](https://www.aiva.ai/legal/1) gave the copyright on its Pro plan.
- Music under a non-exclusive or Creative Commons licence [can't be registered](https://support.google.com/youtube/answer/2605065) with YouTube's Content ID.

This is not legal advice. Terms change often.

Sources, and which rules are our own conclusions: [scene research](../../../../docs/scene-research.md#music).
