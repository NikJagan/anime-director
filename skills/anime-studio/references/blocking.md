# Blocking a scene in 3D

Use it when distance, height, a weapon, a crowd or a camera move decides whether the scene works. Skip it for two people alone at a table. With others in the room use it, or draw who sits where, because generated clips move the people at the back at every cut.

```sh
python tools/blockout.py check scene.json
python tools/blockout.py build scene.json "Open the scene.html"
python tools/blockout.py pictures scene.json folder --every
```

The page opens in Chrome or Edge without internet. The director can move the camera anywhere, play the beats in order and keep their own angles. "Copy list" gives you those angles back as text.

Read the whole scene first: what it means, who faces whom, what the shots before and after show, and what is just outside the frame. Then stand inside the space and walk the camera around the people.

Worth the time for: moving cameras, first person, many people or objects, matching heights, and a talk whose positions must stay exact. Weak at gags and wild poses, which need free drawing. Settle people and props before posing, because changing one later alters shots already chosen.

## Order

1. Copy [templates/blockout.json](../../../templates/blockout.json) into the scene folder.
2. Set the ground, landmarks, people's real heights and the sun. One unit is one metre. The camera normally looks from +z.
3. Write one beat per change in the story, with its length in seconds. A beat keeps what the last one set unless you change it.
4. Pose only what matters: feet, hands, lean, where each person looks.
5. Write what has changed for good under `state`, such as `{"Her sleeve": "torn", "The step": "wet"}`. It carries on to later beats until you change it. An empty text clears it.
6. Give each beat two or three cameras that show different things, and mark one with `"pick": true`.
7. Look at the pictures yourself before showing anyone. Fix hidden faces, missed contacts and cameras inside objects.
8. Send the page to the director with one question: which angles would you change?

## Cameras

| Kind | Fields |
|---|---|
| Free | `at`, `look`, and `to` for one move |
| First person | `"eyes": "name"` |
| Over a shoulder | `"over": "name"`, with `side` and `back` |

All take `lens` in millimetres. 20 to 28 feels wide and close to danger, 35 to 50 is natural, 85 and more flattens distance.

## Before handing over

- Each person keeps a side of the screen, or we see them cross. With two people, the map draws the line between them. Keep the cameras on one side of it.
- There is a home angle, and the scene returns to it when the balance changes.
- No more than two moving cameras in a row.
- The angle for the key moment is not used earlier.
- Notes say what each chosen camera hides.
- Each beat's state matches the drawing: tears, marks, dropped things, wet ground, footprints.
- The artist gets a second set of pictures with the grid on: `--grid`. Squares are one metre and the red line is the horizon at camera height.

The stand-ins judge place, height and angle. Acting, costume and drawing style come later, and the drawing should push the pose further than the stand-in.
