# From approved takes to delivery

For the source log, edits, benchmark and patch checks follow [post-production](post.md).

## Check the joins before buying more footage

The picture editor owns each transition. Record the incoming version and last six frames, outgoing version and first six, edit frame, screen side, pose, motion phase, gaze, scale, light, prop or damage state and sound across the boundary. Inspect the previous and following shots at speed. Check the first and last scene against the title and credits where applicable. Use the space director's map, the style reviewer's model sheets and the sound director's cue list.

If a cut jumps, compare a cut during the turn with a cut after settling. Check for a repeated attack or a reset to an earlier pose. Try a listening shot, an existing insert or starting sound before picture. Protect the action's landing. Keep the original next to a single-change trial at matched volume and include the lead-in and aftermath. See [cut trials](cut-trials.md).

## Check the whole pass

1. Compare timed read and actual dialogue, listener response, subtitle reveals and score at normal speed. Check the whole runtime against the director's target. Run `python tools/beats.py cut CUT` and inspect the flagged times. Use [pacing](pacing.md) for line holds.
2. Listen once without picture. Watch once muted. Then play the export from opening through credits. For hiss compare the same quiet passage in the raw take, premix, music and export. Change only the source that needs it. Preserve breath, consonants and intended ambience. A meter cannot establish intelligibility.
3. Verify music phrases, foreground, intentional silence and sync with [sound direction](sound/depth.md). Check `python tools/sound.py CUT` and `python tools/sound_review.py check CUT CUES REVIEW` with real paths. Add `--action` for action. The independent mix checker needs actual listening evidence. An unheard mix stays open.
4. Complete `python tools/story.py review --stage cut --version edit01 --init` and rerun without `--init` after reviewing the actual cut. Reconcile the [whole-film review](whole-film.md), pacing READY, mix PASS and director's exact version choice. Preserve the prior export.

## Deliver separately

Keep original assets, project records, timeline, approved master mix, stems, captions, rights notes, versioned archive, viewing copy and a manifest of checksums. Confirm frame rate, dimensions, colour, duration, frame count, channels, sample rate and A/V start and end after decoding. Preserve the approved picture stream if possible and pair the original lossless or PCM mix with a supporting master container. Converting a compressed source to PCM cannot recover lost detail. Make a separate upload encode for the chosen destination. Check that file on the target screen, including titles, mono dialogue and the last frame.

For an audio-only patch compare video frames and lossless audio outside the specified ranges against the baseline before lossy encoding. Verify the exact sample offsets against frame rate. Do not apply a patch to a shifted timeline. See [worked examples](field-notes.md). Delivering a file does not grant publishing permission.
