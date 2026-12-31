# From approved takes to delivery

For the source log, edits, benchmark and patch checks follow [post-production](post.md).

## Check the joins before buying more footage

The picture editor owns each transition. Record the incoming version and last six frames, outgoing version and first six, edit frame, screen side, pose, motion phase, gaze, scale, light, prop or damage state and sound across the boundary. Inspect the previous and following shots at speed. Check the first and last scene against the title and credits where applicable. Use the space director's map, the style reviewer's model sheets and the sound director's cue list.

If a cut jumps, compare a cut during the turn with a cut after settling. Check for a repeated attack or a reset to an earlier pose. Try a listening shot, an existing insert or starting sound before picture. Protect the action's landing. Keep the original next to a single-change trial at matched volume and include the lead-in and aftermath. See [cut trials](cut-trials.md).

## Lock the picture, then finish the sound

Settle the lengths first. The pacing editor's READY comes before the music is fitted, because every later change in time moves each word, hit and phrase after it. After the lock swap a shot only for one of the same length. If picture and sound stop matching near the end, change the picture and leave the mix alone. If the length really has to change, say so, and check time, sound and mix again.

## Match the colours

Do this after the lock. Run `python tools/frames.py shots CUT FOLDER` and look at one scene at a time. Is a shot warmer, darker or cleaner than its neighbours? Match it to the shot the director likes best in that scene, by skin and one neutral thing. Leave a change the story wants, such as a lamp or a memory. If no shot stands out, change nothing.

## Check the whole pass

1. Compare timed read and actual dialogue, listener response, subtitle reveals and score at normal speed. Check the whole runtime against the director's target. Run `python tools/beats.py cut CUT` and inspect the flagged times. Use [pacing](pacing.md) for line holds.
2. Listen once without picture. Watch once muted. Then play the export from opening through credits. For hiss compare the same quiet passage in the raw take, premix, music and export. Change only the source that needs it. Preserve breath, consonants and intended ambience. A meter cannot establish intelligibility.
3. Verify music phrases, foreground, intentional silence and sync with [sound direction](sound/depth.md). Check `python tools/sound.py CUT` and `python tools/sound_review.py check CUT CUES REVIEW` with real paths. Add `--action` for action. The independent mix checker needs actual listening evidence. An unheard mix stays open.
4. Complete `python tools/story.py review --stage cut --version edit01 --init` and rerun without `--init` after reviewing the actual cut. Reconcile the [whole-film review](whole-film.md), pacing READY, mix PASS and director's exact version choice. Preserve the prior export.

## Before you call it final

Go through these on the exported file. Name the file and tick each line in the film's notes.

- Every shot is the version the director approved. Run `python tools/compare.py LIKED CUT` with the last version they liked, and go through "Approved, must stay in" in PROJECT.md. Whatever is gone comes back, or gets a line in the notes that says why.
- Every approved sound is still there.
- No more than three hard flashes in one second, with extra care for strong red. Be as careful with stripes, spirals or speed lines that fill the screen and flicker. They can harm people with photosensitive epilepsy. When unsure, soften or remove one.
- Titles, names, credits and the end card are spelled right, stay long enough to read twice and sit clear of the buttons on a phone.
- Subtitles match what is said, and don't give away a turn before the face does.
- The end card promises only what exists.
- Picture and sound still match at the last line.
- The first frame is one you chose. No black and no title card before the first picture, unless the director wants it.
- The last frame is one you chose. `python tools/beats.py cut CUT` marks an ending that is black or stands still. Some apps stop on that frame. For an app that loops, end on about one second of a picture with the last music under it.
- Somebody new watched it once, without help, and told you the story.

Who owns what: the picture editor titles, credits, end card and flashes, the dialogue editor subtitles and any voice you record, the layout director the [poster, thumbnail and logo](posters-and-titles.md), the mix checker the last listen.

## Deliver separately

Keep original assets, project records, timeline, approved master mix, stems, captions, rights notes, versioned archive, viewing copy and a manifest of checksums. Confirm frame rate, dimensions, colour, duration, frame count, channels, sample rate and A/V start and end after decoding. Preserve the approved picture stream if possible and pair the original lossless or PCM mix with a supporting master container. Converting a compressed source to PCM cannot recover lost detail. Make a separate upload encode for the chosen destination. Check that file on the target screen, including titles, mono dialogue and the last frame.

For an audio-only patch compare video frames and lossless audio outside the specified ranges against the baseline before lossy encoding. Verify the exact sample offsets against frame rate. Do not apply a patch to a shifted timeline. See [worked examples](field-notes.md). Delivering a file does not grant publishing permission.
