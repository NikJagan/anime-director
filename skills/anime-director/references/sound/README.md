# The sound department

Sound is planned before anyone draws, because it needs a gap in the picture and a person who hears it.

For a sob, music return, heavy impact or dialogue transition open the [studio cases](../field-notes.md). Listen to the approved reference and the actual join. Test the foreground and score separately before adding more layers.

| Role | Hands over | Joins at |
|---|---|---|
| **Sound director**, lead | Whose ears we have, the one leading sound of each moment, the silences, the final balance | Plan, animatic, cut |
| **Music director** | Themes and cues with a start, an end and a reason. See [music](music.md) | Plan, shots, animatic, cut |
| **Sound designer** | Effects, places, signature sounds, what to keep from each clip, licences | Plan, animatic, cut |
| **Mix checker** | Independent listening, measurements, evidence check, PASS or HOLD | Cut |

The dialogue editor keeps the voices. The scene's lead says what must be felt, and the sound director answers with one leading sound. If a voice, a cue and an effect all want the same frame, the scene's lead chooses.

Everything goes into [cues.csv](../../../../templates/cues.csv): what plays, from when to when, why, and where it came from.

## Rules

Apply [sound depth and listening checks](depth.md) from planning through sign-off. Each action scene and transformation requires the action checks. If a hit feels thin or needs more bass, use [weight](weight.md).

| Rule | Check |
|---|---|
| One sound leads at a time | Count simultaneous foreground jobs in each busy passage. If over five or three alike, simplify and retest. Multiple files can serve one job. |
| Start with the background each clip came with, at its own level. Add wind, air or a room recording only for something the picture shows, and offer it as a separate choice | Listen between the lines. `tools/sound.py` finds jumps at cuts, because generated clips change their background at almost every join. See [quiet scenes](depth.md#quiet-scenes) |
| A hit has a before, a contact and an after. The tail runs under the next move | Air or cloth, then contact on the contact frame, then debris or ring. For something huge, ask for shots after it so the tail can fade |
| The biggest hit has one layer no other hit has | Name it |
| A character or power can own a sound | A card with material, start, stop and "used by nobody else" |
| No identical effect repeats unchanged | For repeat uses of an effect file name the signature and variation or the distinct source range in each note |
| Choose whose ears we have. In first person bring breath and body close and dull the rest, then switch at once on the cut outside | Every shot says a name or "camera" |
| Sound matches distance and focus | A wide and a close-up of one action differ in level and brightness |
| A comic sound is something real, pushed. One for each joke, on the change of face, never before it | Watch once without it |
| Match one or two walkers step by step. Treat three or more as a group | The pace, weight, floor, mood and space are right |
| Place breath or effort only where the acting supports it | Listen to the voice track alone |
| Something carries over each scene join | Name it, and for how many frames |
| Silence is what is left | Name the last sound still there |

If the picture is unclear, fix the picture. More sound won't. A plain picture is different: it can carry one richer sound, and a crowded one can lose one.

To find what is missing, go through four groups: the place, cloth and feet, things people hold, made-up sounds. An empty group is fine.

## Sound inside generated clips

| Verdict | When | Do |
|---|---|---|
| Keep | Right voice, no music, clean end | Trim and match the level. Leave its own background in |
| Split | Good acting, bad background | Separate the voice and rebuild the rest |
| Replace | Wrong voice or words, or music under speech | A new voice, or play the line on the listener |

Ask for voice and natural sound, and no music. Add music, signatures and big hits in the edit. Always keep the original clip. Voice conversion sends audio to another company and may cost money, so ask the director first.

## Measuring

```sh
python tools/sound.py cut.mp4
python tools/sound.py cut.mp4 --voice voice.wav --rest rest.wav --picture sound.png
```

It checks loudness, peaks, holes, jumps at cuts, voice against everything else, and what a phone speaker loses. The target of -16 LUFS with peaks under -1.5 dBTP is our choice for uploads to YouTube and Instagram, which publish no exact number. Netflix, broadcasters and festivals have their own. A quieter film isn't a fault in the mix: one our director approved sits at -19.7. Decide the level at export, with plain gain.

- Keep voices, clip sound, effects and music on separate tracks to the end.
- Change loudness with plain gain and a limiter. One pass of FFmpeg's `loudnorm` flattened the difference between quiet and loud when we tested it.
- Listen when playback is available. Name the listener, export and actual limits. Missing listening evidence means HOLD. The director judges performance, identity, comedy and impact.

## Where to find sounds

Use [the post-production procedure](../post.md) for the Pixabay and YouTube Audio Library workflow, audition ranges, approved two-effect example, cue records and patch verification. Additional places to check include [Sound Effect Lab](https://soundeffect-lab.info/agreement/), [Sonniss](https://sonniss.com/gdc-bundle-license/) and [Freesound](https://freesound.org/help/faq/). Inspect the actual terms for each file and intended release. Record proof before release.

[Scene research](../../../../docs/scene-research.md#sound)
