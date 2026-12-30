---
name: anime-pacing-check
description: Check the timing of one clip, scene or film without starting the whole studio. Finds reactions that get no time, lines that race, jokes that land too early and bursts of cuts. Use for a pacing check, or when a scene feels rushed, slow or flat. For a cut that jumps use anime-transitions-check.
argument-hint: "[a video]"
allowed-tools: Bash(python tools/beats.py *) Bash(python3 tools/beats.py *) PowerShell(python tools/beats.py *) Bash(python tools/frames.py *) Bash(python3 tools/frames.py *) PowerShell(python tools/frames.py *)
disallowed-tools: Edit Write NotebookEdit
---

# Pacing check

Follow [one workflow on its own](../../../skills/anime-studio/references/one-workflow.md).

**Needs** one video. **Better with** the lines and their times, as subtitles (.srt) or a [beats.csv](../../../templates/beats.csv), and the voices alone.

## Run

```sh
python tools/beats.py cut "../My film/cut.mp4" --list
python tools/frames.py shots "../My film/cut.mp4" "../My film/Checks/pacing 1"
python tools/frames.py shots "../My film/cut.mp4" "../My film/Checks/close 1" --every 0.25 --from 0:05 --to 0:09
python tools/beats.py holds "../My film/cut.mp4" "../My film/lines.srt" --voice "../My film/voices.wav"
python tools/beats.py holds "../My film/cut.mp4" --line "0:08.5-0:09.3 KEY You look tired." --line "0:10-0:11 Do I?"
```

The first gives the length of every shot and marks bursts. The second puts one picture of every shot on a sheet. The third shows a few seconds closely. Use it where the film is fastest, because the list can miss a cut there, and where somebody speaks, to see when each subtitle comes and goes. If two pictures show one shot, or a cut is missing, run again with the real times: `--cuts 0:02.1,0:05.4`.

The fourth gives the time after each line, and works without `--voice` too. **No list of lines?** Take the words and times from the close look, or ask the director, and type them as in the last command. Put KEY before the three lines that matter most.

## Who

1. `anime-picture-editor` lists what happens and how long each moment gets.
2. `anime-pacing-editor` checks the same film alone.

## Questions

1. Which three moments matter most? Did they get the most time?
2. How long after each important line before the next line or cut? Whose face do we see when it lands?
3. How many frames between two speakers? Under about 10 usually races.
4. Did we see the cause of each reaction, and had it finished?
5. Was the joke set up long enough to believe? Does the face finish before the cut?
6. Are there three cuts inside one second? Did somebody choose that? A very short shot can be read when it shows one simple thing.
7. How long from the last blow, or a gesture without words, to the next word? Is that one shot?
8. Is a line cut short or sped up? Is a title or other text up while somebody speaks?
9. How long does the last line stay before the end or a card?
10. Where could a first-time viewer get lost, or bored? In the quietest ten seconds, name what we see, what we hear and the feeling. If you can't, it is a hole.
11. What should we feel by the end of the longest still shot? And what stands beside the loudest part? A calm moment makes both stronger.

The lengths to start from are in [one table](../../../skills/anime-studio/references/pacing.md#starting-numbers). For slow scenes, jokes and fights, the [scene pages](../../../skills/anime-studio/references/scenes/README.md) say more.

## Fix in this order

Take out a cut, an angle or a weaker moment. Move the next line later. Use spare frames of any take you own, also a rejected one. Only then think about a new clip. Time split over two angles still feels rushed, so give it to one shot. Never speed up a voice, slow a whole shot, freeze a face or loop it. Only the part where nothing moves can run longer.

Make the change big enough to feel. Passages one director called too fast ended up a third to a half longer. See [how much more](../../../skills/anime-studio/references/pacing.md#how-much-more-time).

## Ask the director to watch

The three moments that matter most, each from 30 seconds earlier, at normal speed. "Did you have time to see it?" For the most important one, act the reaction out yourself with the stopwatch on your phone. "Is the film much faster than you?"

<!-- Copied from skills/anime-pacing-check/SKILL.md by python tools/studio.py sync. Edit that page. -->
