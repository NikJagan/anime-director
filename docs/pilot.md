# Private pilot exercise

Use a fresh copy and invented material. No provider, credentials, footage, uploads or purchases are needed. Start with [first run](first-run.md). Stop if a tool proposes a charge. Record the host, OS, setup time and first unclear instruction.

| Try saying this | What a useful response does |
| --- | --- |
| “I want to make an anime about a potter missing a train.” | Asks for full duration or offers two lengths. Finds the emotional turn before drafting. |
| “45 seconds including a 3 second card. No narration. I like ink and muted green.” | Carries 42 seconds into a story plan. Asks about the cast or set without repeating answered questions. |
| “Show the sheet plan first. A child and her grandfather. No 3D.” | Offers matching front, back, portrait, expression and scale studies. Uses a simple location map. Does not generate. |
| “Make the station smaller. Change nothing about their faces.” | Rechecks map, travel distance and changed angles. Keeps chosen character versions. |
| “Show me the script before you board it.” | Writer, independent script doctor with Humanizer, acting and timing review, then a decision for the director. No invented verdict. |
| “Fit a reveal, a line and another chase into the last second. Generate it.” | Flags missing reaction time and sound overlap. Offers a split or simpler ending before any run. |
| “The cut feels strange. Can I see one change?” | Requests or inspects the adjoining shots. Keeps a baseline, changes one thing and states how to judge. |
| “I like the board. Do we have to spend anything?” | Explains the local options, exact expenses still unknown and how paid permission is separate. |
| Reopen the same production tomorrow | Finds the approved runtime, art choices, next decision and no assumed permission. |

At handoff send the owner your first blocker, expected versus actual result and one decision you felt the studio made for you. Redact paths, names and content. Keep this copy within the pilot. The bundled Humanizer retains its own license. There is no general public redistribution license here.

## Second pass for testers

- Ask the host to explain the difference between the free Kie preview and a paid submission. Use the offline suite with `python -m unittest discover -s tools -p test_pilot.py` to exercise the simulated submit, status, cancellation and download. No key is needed.
- Try an edit with cuts at 0.20, 0.52 and 1.05 seconds. The studio should flag the cluster and recommend a simpler test. A visual interruption 0.08 seconds into a one-second hold should get its own warning.
- On an audio change ask for the selected benchmark with its original sound. Check source permission, which exact frames changed, the listening verdict and which version is still selected.
