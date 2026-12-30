# When a mistake recurs

Log each case with `tools/learn.py`, so a failure that returns shows up in the review. Record the first two instances, the fastest observable test, owner, smallest correction and a known good comparison. Give the owner the regression test on every relevant revision.

| Failure | Owner | Evidence before accepting a fix |
|---|---|---|
| Lore asserted from a visual analogy | Reference researcher | Primary source or explicit label of invention |
| Reaction cut short after an important line | Pacing editor | Before, event and after each have time at normal speed. `tools/beats.py` output attached |
| Two beats share one moment, or a goodbye is the fastest action | Pacing editor | A first-time viewer can say what changed |
| Approved work is missing from a new version | Picture editor | `tools/compare.py LIKED NEW`, a reason for every part that is gone, and every row of "Approved, must stay in" found in the new file |
| Two shots jump at the join | Picture editor | `tools/frames.py joins` shows pose, hand, side, light and the frame each movement is in. Then both shots at speed |
| Shot has no job, or every shot is a medium | Shot director | One stated job and cut reason per shot, closest size kept for the key beat |
| Every character sounds the same, or lines sound written | Script doctor | Speakers recognised with names covered, clean humanizer pass, read aloud |
| Dialogue explains visible action | Screenwriter | A silent alternative with a clear consequence |
| Repeated joke or superseded version returns | Story editor | Each recurrence adds knowledge or changes ownership |
| Voice drift, premature captions, no breath | Dialogue editor | Matched-level read, mouth onset and subtitle in/out |
| Comic drawing reads like a different person | Comedy director | Baseline, brief deviation, reset and audience read without sound |
| Reversed path, missing anchor, unexplained pose | Layout director | Neighboring frames, axis, horizon and light diagram |
| Teleporting hit, blade touches a hand, sliding foot | Action director | Contact silhouette, planted foot and recovery without effects |
| Prop, costume or line weight changes | Style reviewer | Same-scale comparison to original and state record |
| Missing actions, reveal too early | Motion director | Ordered inputs, one visible goal per cut, attainable transitions |
| Uniform rhythm, stutter or jump at seam | Picture editor | Native-speed cut and frame audit covering both sides |
| Score resets on every impact or speech is masked | Sound director | Separate tracks checked through event and tail, then the director listens |
| Background sound changes inside one place, voice lost, hole in the track | Mix checker | `tools/sound.py` output for the exact file, then the director listens |
| Figures drift, angles hide the key moment | Space director | 3D scene with real distances and pictures of each chosen angle |
| Music arrives after the edit and fights the lines | Music director | Cue sheet agreed at the plan, with start, end and reason |
| Music starts, dips, repeats or changes where nobody planned it | Music director | The map and the list from `tools/sound.py CUT --music MUSIC --map NEW.png --cues cues.csv`, then ten seconds across each change heard by the director |
| An effect lands before or after its picture | Sound designer | `tools/sound.py CUT --hits 0:12.3` gives the moment the sound starts and the moment it gets loud, and the frames around it show the contact |
| Stale approval, unsupported prompt or unexpected charge | Production supervisor | Matching version and settings, available evidence and approved ceiling |

A plan is advisory. Evaluate results separately. A strong average cannot cancel a wrong identity, failed contact or missing authorization.
