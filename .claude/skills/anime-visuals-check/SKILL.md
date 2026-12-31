---
name: anime-visuals-check
description: Check the drawing in one picture, clip or film without starting the whole studio. Finds faces, line, hands, clothes, jewellery, props, light and places that drift away from the approved look. Use for a visuals, style or character check, or when a shot looks like another film. Not for making or repairing pictures.
argument-hint: "[a picture, a folder or a video]"
allowed-tools: Bash(python tools/beats.py *) Bash(python3 tools/beats.py *) PowerShell(python tools/beats.py *) Bash(python tools/frames.py *) Bash(python3 tools/frames.py *) PowerShell(python tools/frames.py *)
disallowed-tools: Edit Write NotebookEdit
---

# Visuals check

Follow [one workflow on its own](../../../skills/anime-studio/references/one-workflow.md).

**Needs** one picture or video. **Better with** an approved picture of the same person or place, and the film's style page. Without one, compare the shots with each other and say so.

## Run, for a video

```sh
python tools/frames.py shots "../My film/cut.mp4" "../My film/Checks/visuals 1"
python tools/frames.py shots "../My film/take.mp4" "../My film/Checks/take 1" --every 0.5
python tools/frames.py shots "../My film/take.mp4" "../My film/Checks/take start 1" --from 0 --to 2 --all
python tools/frames.py still "../My film/take.mp4@3.25" "../My film/Checks/face 1.png"
python tools/beats.py cut "../My film/take.mp4"
python tools/frames.py board "../My film/Checks/kitchen 1.png" "../My film/kitchen.png" "../My film/cut.mp4@3.2" "../My film/cut.mp4@9"
```

The first shows the middle of every shot, numbered. The second shows one take every half second. The third shows every single frame between two times. Use it for the first two seconds and for every fast movement, because the worst faults last two frames and fall between the other pictures. The fourth saves one full picture, for faces, hands and small marks. The fifth names a drawing that stands completely still. The last puts one place or one person on one sheet, the approved picture first and then every shot of it.

## Who

1. `anime-layout-director` goes through the questions. Add `anime-space-director` when the place is the problem.
2. `anime-style-reviewer` checks the same pictures alone.

## Look in this order

1. **The first two seconds** of a generated clip, frame by frame. A leftover board, border or number?
2. **All shots on one sheet.** Say in five words what each one shows. A shot that can't be read has a bigger problem than its lines. Then, which one looks like another film?
3. **Faces at the same size**, ear to nose, with the time beside each. Eye, iris, lids, nose, jaw, ear, hairline, age. Cover the hair and jewellery. Is it still the same person? Name what changed even if it is.
4. **Line.** Hair, eyelids, jaw, fingers, cloth, then the smallest person. Was a small picture enlarged? That thickens it.
5. **Hands.** Left or right, thumb, grip, and what the free hand does. Does the grip change between shots? In every fast move count the blades, the fingers and the arms.
6. **Clothes, jewellery, wounds, marks.** Count, side and colour. Does a mark come and go? Did something in the story change it?
7. **Place.** Landmarks, sides, walls, where the light comes from. On one sheet, do doors, lamps and people keep their side, and does anybody grow? On flat ground a level line at the horizon crosses people of one height at the same part of the body. If it doesn't, somebody floats or has shrunk.
8. **People at the back.** Copies of each other, or somebody nobody asked for?
9. **Night, lamp and fire.** Did somebody choose the colour of skin and clothes in that light? Is one shot warmer, darker or cleaner than its neighbours, without a reason in the story? See [match the colours](../../../skills/anime-studio/references/finishing.md#match-the-colours).
10. **Movement.** Mouths closed when nobody speaks. A frozen drawing, a loop, or somebody who was crouching and now stands? In a long close-up, does the person ever blink, or did somebody choose that?
11. **Once at normal speed, and once at phone size.** Can you still find the lead?

[Shot comparison and style](../../../skills/anime-studio/references/design-sheets.md) says how the sheets work. The film's own style page wins over any general rule.

## For each fault

Name the frame, the part, what it should be and which approved picture shows it. Say first whether a crop or another part of the take hides it. A new picture comes last. Words rarely beat a wrong picture, so correct the picture you send.

## Ask the director

Show the approved face and the new one side by side at the same size. "Is this the same person?"

<!-- Copied from skills/anime-visuals-check/SKILL.md by python tools/studio.py sync. Edit that page. -->
