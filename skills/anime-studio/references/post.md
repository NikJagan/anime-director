# Post-production from the first board to the master

Start at the plan. The picture editor keeps the frame list. The sound director chooses whose ears we have, what is foreground and what should drop away. The music director maps phrases and the sound designer auditions material. The director decides. Keep the mix checker independent. Reopen affected checks after every edit.

## 1. Source sounds before adding layers

- Listen to the native clip, original score and production recordings first. Compare with dialogue alone. Mark the few moments that need help. Native ambience, footsteps or music may already be inside the shot.
- Browse [Pixabay sound effects](https://pixabay.com/sound-effects/) by physical source. Try “stone fracture dry”, “gravel grit slide”, “earthquake rumble cracking” or “heartbeat real rhythm”. Audition the attack, body and tail separately. Record the exact item and licence evidence at acquisition. Review [Pixabay terms](https://pixabay.com/service/terms/) and [content licence](https://pixabay.com/service/license-summary/). Keep originals in the private film library. Do not redistribute a standalone library in the toolkit.
- For music and effects in [YouTube Studio Audio Library](https://support.google.com/youtube/answer/3376882), filter by duration, mood or instrument. Keep the title, creator, track licence and exact attribution when required. Check the destination separately for other platforms. Treat ordinary YouTube clips as study references unless separate permission covers the intended use. An upload title claiming “no copyright” is insufficient proof.
- Prefer legitimate provider downloads and the creator's own files. Never scrape libraries, extract recordings from benchmark videos or assume a subscription covers a new release. When retrieval or proof is unavailable mark the cue temporary. No new purchases or third-party uploads without permission.
- Each scene starts with [sources.csv](../../../templates/sources.csv), [cues.csv](../../../templates/cues.csv) and [edits.csv](../../../templates/edits.csv). On older projects use equivalent logs. Give each item a local ID, origin URL, asset ID, creator, acquisition date, proof, permitted platforms, credits and status. Link it to the cue, original hash, selected time range and processed version. Keep raw recordings separate from renders. Hold release for unresolved rights.

## 2. Listen against a real example

These are listening exercises from the production notes. Confirm timings against the version you can actually play. They describe perceptions of a stereo mix. They do not identify its source files.

| Study | Listen for | Try in your own cut |
| --- | --- | --- |
| [Realistic redesign](https://www.youtube.com/watch?v=3UcyR34P6m0) 11–15 s | Low body gives way to brittle fragments, then exposed ticks | Keep the weight low and leave room before acceleration |
| Same study, 20–27 s | Air and fabric without hard contact | Differentiate a miss from a hit |
| [Modern redesign](https://www.youtube.com/watch?v=knJn7stsgO8) 10–16 s | Space and small details before a sharp crack | Compare a short pause against adding more bass |
| Same study, 27.5–31 s | Pressure, dry attack, hollow tail | Let high detail decay before the low end, then check masking |

A worked library search used item IDs 515256 and 487673 for the impact, 204997 for grit and 379298 for rolling debris. A separate trial used 54250 for a real pulse. These are search leads from the original local filenames. Recheck availability, attribution and permission from the source for each production. No audio is bundled. See [impact layers](sound/weight.md).

## 3. Build the edit around one change

Whenever a take replaces a board or an earlier take, compare the two versions at speed. In the scene record, mark the key action frame, the next competing event and the time between them in each version. Check how the voice, subtitle and music land against the new action. Equal shot lengths can conceal a lost reaction. If the change harms the scene, show one edit against the approved version before proposing a retake. See [a worked replacement at 24 fps](../../../docs/studio-practice.md#when-a-take-lands-late).

1. Index source ranges as inclusive start and exclusive end. Set frame rate, zero frame, timebase, channels and sample rate once. Keep separate dialogue, native background, Foley, designed effects, music and review mix tracks. Mark live animation, held drawing, retime or insert in the edit list.
2. Watch uninterrupted at normal speed. Locate the first wrong frame. Check preparation, action, clearance and recovery. Cut during purposeful movement and avoid restarting the same move. Try less coverage first. A numbered panel need never become a literal cut. Run `python tools/beats.py cut CUT --list` on the sequence and the actual export. Check snap clusters, flashes and false positives. Also run `python tools/beats.py holds CUT BEATS --voice VOICE` when an aligned solo dialogue stem exists.
3. Review the **whole pause**, from the last mouth movement of the previous line to the next consonant. Check speaker, listener, mouth at rest, subtitle reveal and time to react. Two static drawings back to back can look like slides. Prefer a continuing live gaze or the tail of a movement. An audio lead or tail across picture may be enough. Keep an impact on the real contact frame.
4. For a joke compare lowering one continuous music phrase against stopping it. Return on the next cue of movement. For sustained dialogue make a considered change in level or texture and hold it. Avoid a fresh music dip for every line. Check the last word and the next cue together. For subjective memories try the cry entering under the gaze, and try a short hush before the cut. Both have worked. Let it peak in the memory and fade within a second of the return. Keep the selected wide and close versions separate.
5. For hiss compare the raw take, bed, score, effects and pre-encode master at the same timestamp and matched dialogue level. Mute one layer at a time. Fix the source only where needed and verify consonants, drum transients and intentional ambience. An added breeze can sound like broadband noise. Avoid global cleanup by habit.
6. Make a short contextual comparison before rebuilding the whole film. For a **known benchmark**, keep the director's original file with original sound alongside neutrally labelled alternatives. Record its SHA-256 and verify it before each comparison. Log its source in/out and the same story event on each timeline, for example the first closed-eye frame. Align the player start to equal lead-in, leave each tail intact and never stretch the control. Record separate winners for picture, voice, music and effects. This is outside the [blind trials](cut-trials.md) and their scoring.

## 4. Apply only the approved patch

For a replacement, return to the clean stem or remove the old cue once. Ask whether a supplied patch already contains cancellation or a music dip. Add that prepared difference at unity to the matching uncompressed master with no additional processing. Compare the input version, sample format and timeline first. Rebuild from stems if the source changed.

Worked check with a 24 fps, 48 kHz stereo production. The editor selected only the stone break and a heartbeat. Each frame corresponds to 2,000 samples per channel. The first change starts at sample 8,308,000 and the second at 9,280,000. For other productions compute offsets from their actual timebase. In a terminal use your own paths and frame ranges.

```sh
python tools/verify_patch.py before.f32 after.f32 --fps 24 --rate 48000 --channels 2 --span 4154 4206 --span 4640 4810 --picture old.mp4 new.mp4
```

Use interleaved little-endian float32 raw masters of equal duration. The optional picture check is for an unchanged encoded video stream with the same packet timing. A re-encode needs a separate decoded-frame comparison. This verifies changes are confined to the allowed spans and that each span changed. It cannot tell whether the right effect was chosen. Never compare AAC outside the spans for sample equality.

## 5. Release check

Run `python tools/sound.py CUT`. Start an evidence record with `python tools/sound_review.py new CUT CUES REVIEW`. Use `--action` on both new and check for action. Finish the actual listening pass in stereo and mono, on a small speaker and with effects isolated. Record anything unheard. Recheck cue sources, transitions, rights and measured peak. Run `python tools/sound_review.py check CUT CUES REVIEW`. Hand the actual export and notes to the independent mix checker. Finish with [the archive and upload procedure](finishing.md).
