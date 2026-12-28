# Sound from the first board to the final cut

This is a working instruction for each scene. The sound director owns the listening plan. The independent mix checker can hold the cut. The director decides what feels right. Private drafts may be shown with missing checks labelled. Never promote one to a finished mix on a meter reading.

## Before boards lock

1. The scene lead marks the audience's change of feeling and the exact visible cause. The sound director identifies the listener, distance, single foreground sound, continuing environment and what recedes. Mark where each change starts and when it clears. Reserve a gap for the smallest meaningful gesture and the decay of the biggest event.
2. The reference researcher gives the designer a director-approved listening example when available. Log source, time in and out, what is audible just before, at and after the change, and one technique to test. Match listening level across examples. Compare an original and redesign only when you have heard the same action in both. Mark missing audio explicitly. Never lift a reference soundtrack or infer the creator’s sources from timbre.
3. The action director marks each distinct attack, miss, block, power onset, release and recovery at the working frame rate. Group repeated movement only when each contact still has its own frame. Give the designer material, direction, distance, speed and consequence. Mark deliberate exceptions such as an offscreen source. At the animatic, listen with eyes closed, then watch muted. If the two tell different stories, resolve the action before polishing the mix.
4. The music director marks the first and last audible frame of the phrase, the point it yields to speech or contact, and the sound that carries across each cut. The sound director resolves conflicts with the scene lead before rendering. Preserve a score-only copy when available.

## What the designer must do

| Event | Required audible decision | Reject or revise if |
|---|---|---|
| Quiet life and comedy | Hold a consistent near or far bed. Choose a detail tied to the acting, such as a sleeve catching on a bracelet. Cue it on the first visible change. Compare with it muted. Record deliberate silence if that wins. | The cue announces the joke, obscures a word or makes the room disappear. |
| Approach or dodge | Follow weight transfer, air, cloth and the obstacle passed. Let the listener hear the direction and what continues past them. | A clean miss has a body hit, a sword catches empty air or successive moves use the same sweep unchanged. |
| Contact or block | Locate first contact at normal speed and by frame. Give the onset, material and mass separate jobs. A near synchronous contact must start within one output frame. For a deliberate distance or viewpoint delay record the reason and offset. | The hit arrives before the cause, repeats on a reverse angle, or steel, cloth and flesh are interchangeable. |
| Transformation | Mark the first material change, growth, lock, completed silhouette and what the environment does afterwards. Assign a different audible texture to movement, solid contact and displaced air. Keep one continuous sound through changing angles. | A mechanical lock lands on wind, a deleted effect is still audible, or the sound resets at each edit. |
| Scale and aftermath | Decide what falls away before peak force. Reserve a unique detail for the largest event. Pair bass with a midrange cue that identifies the material on small speakers. Carry debris, ring, breath or room air until the next chosen stop. | Every strike has equal weight, speech clips, the effect depends entirely on sub-bass or the tail buries the reaction. |
| Camera or point of view | Mark the change in distance, stereo travel, high-frequency detail and reflections. Anchor the low end near centre. A deliberate static perspective needs a reason. | A close hand sounds like a distant field, panning follows the wrong object or a mono fold loses the cause. |

Audition the raw effect at matched gain before stacking it. Write down the attack, the weight that follows, and the tail. For large events test a short strike against a lower pitched, resonant body and a receding environmental response. Compare the lows (30–90 Hz), low mids (90–280 Hz), material detail and decay at 100 ms intervals with the reference when useful. These bands are diagnostic. Do not chase an absolute reference level or add bass to every cue. If removing sub-bass makes the event unrecognisable, repair the material and low mids. If the music alone supplies the size, change the effect itself.

Record the job of each audible layer. Mute one at a time in a busy moment. Remove layers that add no readable event, material, depth or emotion. A repeated signature preserves a recognisable identity with changes in pitch, distance, intensity or tail. Give each use the same signature name and an explicit variation in cues.csv.

Use the existing eight columns of cues.csv. Put the check date (YYYY-MM-DD) in "source and licence". For every repeated effect file, write "Signature: guard. Variation: distant, shorter" or "Source range: 1.2–1.8 s" with a distinct note for each use.

## After a cut changes

The picture editor supplies the new timebase and changed frame ranges. The designer checks each affected onset, decay and neighbouring join. Remove orphaned effects, including sounds baked into generated speech. Preserve the original file. Keep, split or replace each contaminated span. Hear the words solo and in context before accepting repair. Report consonant damage or inherited noise. The dialogue editor checks line and caption boundaries against this export. A music bridge can continue through a camera cut while the foreground effect changes.

## Independent review

The orchestrator runs the following from the toolkit. Use unique files for each variant. The first command measures the file. The second creates a blank listening record without overwriting an earlier one. The checker supplies findings and the orchestrator records them. The last command validates the evidence.

```sh
python tools/sound.py cut.mp4
python tools/sound_review.py new cut.mp4 cues.csv listen.json --action
python tools/sound_review.py check cut.mp4 cues.csv listen.json --action
```

Omit `--action` only for scenes without physical exchanges or transformations. Record each meaningful event, including deliberate quiet, in `events`. Copy the object for additional events. Frames start at zero. The last frame in a range is inclusive. Use the actual audible onset for a contact and the closest approach for a miss. For a miss, mark contact false and identify the clearance. For a silent beat leave the sound frame null and identify the surviving bed. Use a separate contact row if a power locks. The strongest event names its exclusive detail. Give exact source paths relative to cues.csv, recorded provenance and the date checked. List component sources separately. A cue entry may cover one timed family of variations if the note gives each placement. References remain outside the mix.

Use a constant-frame-rate video with audio. Choose hit (including a lock), miss, power, gesture, quiet or other for kind. Use contact true only for hit. Enter cue_rows as a list of one-based data row numbers excluding the header. At least one must overlap the audible frame. Name the listener, enter observations in each field, record any unavailable isolated tracks or handset explicitly, and leave unresolved findings in open_issues. Only the independent listener can attest independent_full_listen. The checker verifies structure and timing. A human or listening-capable reviewer must reconcile missing events, source rights and what the words actually claim.

Listen to the exact exported version in stereo at normal speed, then in mono with a small-speaker simulation. Log ranges and findings. State whether a real handset was tested. Compare at matched gain against the earlier cut. Check foreground effects alone, music and effects under each line, then the full scene including adjacent cuts. For an inseparable production recording state the limitation and listen to the closest available isolation. Log each measurement flag by time with an audible explanation or a repair. Check the listener can identify the source, direction, contact or clearance, scale and recovery. A silent scene still needs a listening check for leaks.

**HOLD** if the record is missing, stale, out of bounds, inconsistent with the picture, based on an unheard master, or a listed rejection is unresolved. Name the time, failure, smallest fix and element to preserve. A blocked playback device is an unverified listen. Arrange an actual listening pass by the director or another authorised reviewer. Never infer success from a waveform. Repeat the affected checks on the new export and listen through once. A valid record covers evidence only. The independent checker still gives a verdict, and the director owns creative sign-off.

## Source choices

Search the project's licensed local library first. Try separate material, movement and room recordings. [Soundstripe](https://www.soundstripe.com/library/sound-effects) and [Soundly](https://getsoundly.com/) can supply candidates. [Taira Komori](https://taira-komori.net/magic01.html) offers stylised accents. Check each asset's current licence, attribution and audience limits before use. An account or preview grants no automatic production rights. For a missing layer, describe a single dry event with a defined start and decay to [ElevenLabs](https://elevenlabs.io/docs/help-center/product/core-capabilities/sound-effects/what-is-sound-effects). Follow approval rules before uploading or spending. Record provider, exact source, terms, date and edit in the cue log.
