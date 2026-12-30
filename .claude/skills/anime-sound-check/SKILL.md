---
name: anime-sound-check
description: Check the sound of one clip, scene or film without starting the whole studio. Finds lost words, music that jumps or covers a line, noise that changes at a cut, and effects that are late, doubled or not needed. Use for a sound check or a mix check, or when something sounds off. Not for writing music or changing the mix.
argument-hint: "[a video or sound file]"
allowed-tools: Bash(python tools/frames.py *) Bash(python3 tools/frames.py *) PowerShell(python tools/frames.py *) Bash(python tools/sound.py *) Bash(python3 tools/sound.py *) PowerShell(python tools/sound.py *)
disallowed-tools: Edit Write NotebookEdit
---

# Sound check

Follow [one workflow on its own](../../../skills/anime-director/references/one-workflow.md).

**Needs** one video or sound file. **Better with** the voices alone, the music alone, and the list of sounds the director chose.

## Run

```sh
python tools/sound.py "../My film/cut.mp4" --picture "../My film/Checks/sound 1.png"
python tools/frames.py shots "../My film/cut.mp4" "../My film/Checks/sound shots 1"
python tools/sound.py "../My film/cut.mp4" --hits 0:02.5,0:07
python tools/sound.py "../My film/cut.mp4" --music "../My film/music.wav" --map "../My film/Checks/music 1.png"
python tools/sound.py "../My film/cut.mp4" --voice "../My film/voices.wav" --rest "../My film/music and effects.wav"
```

The first and the third work with any file that has sound. The second needs a picture. The first lists loudness, clicks, jumps at the cuts, a sound that comes back faintly and the moment a phone loses most, and says how to read its picture. Does the director hear a line twice? Give both times and how much quieter the copy is, and name the line from the subtitles or the script. A jump is normal when the place changes and usually a fault inside one place. The loudness target is for uploads, so a quieter film isn't a fault in the mix. The second shows every shot, so you know what should be heard. The third takes the times of a blow, a step or a door, finds where the sharpest sound near each one starts and gets loud, and names the command that shows the frames around it. Is it the sound you meant, and not a word or a drum?

The other two need separate tracks. The map shows all sound in grey and the music in yellow, and lists where the music starts, stops and falls. Falls shorter than a second are only in the drawing, so look along the yellow at every hit. Has the film a cues.csv? Add `--cues` with it, and the list also says where the music differs from the plan. Where yellow reaches the top of the grey, little else can be heard.

## Who

1. `anime-sound-director` goes through the questions.
2. `anime-mix-checker` checks the same file alone.

## Questions

With one finished file, skip what needs separate tracks and say so. Turn it into a question for the director.

1. Whose ears do we have in each shot, and which one sound leads?
2. Is every word clear, whole to its last sound, and heard only once? Does anybody speak before their mouth opens? A stray voice can hide in the music or in a clip's own sound, so play each track alone.
3. Where does the music come in, move and stop? Can you hear it move under a line or a hit? Does one song stop dead before the next starts, or turn dull or bright all at once? After the last change in the cut, does each start still sit on the moment it was written for?
4. Does the background belong to the picture? Was wind, air or hiss added that nothing on screen explains?
5. Which action on screen has no sound? Does each effect land on its frame, and can you hear who it is, how heavy and on what floor? Switch every added sound off in turn. Keep it only if you miss it.
6. What carries the loudest moment, and is it quieter just before it? Does a long bass tail hide the next move? With separate tracks, listen once without the effects and once without the music.
7. After a jump, a lift or a blow, is there a breath, and does the next line sound like it?
8. Where is it quiet, and what is the last sound left?
9. Is each sound the director approved still there, with its source and licence? Did one vanish when the song was replaced?

## Read only what the problem needs

- Levels, backgrounds, clips: [the sound department](../../../skills/anime-director/references/sound/README.md)
- A calm scene: [quiet scenes](../../../skills/anime-director/references/sound/depth.md#quiet-scenes)
- A thin hit: [weight](../../../skills/anime-director/references/sound/weight.md)
- Where a song starts and stops: [music](../../../skills/anime-director/references/sound/music.md)
- Hiss, or a patch that must change nothing else: [post-production](../../../skills/anime-director/references/post.md)

## Ask the director to listen to

The line that matters most, the loudest moment, the first second of the music, and any marked cut that stays in one place. Once with headphones, once on a phone.

<!-- Copied from skills/anime-sound-check/SKILL.md by python tools/studio.py sync. Edit that page. -->
