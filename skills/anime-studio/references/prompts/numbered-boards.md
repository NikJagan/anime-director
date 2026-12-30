# Numbered boards

One picture that holds several finished pictures, each with a number. The director reads the action from it. The video model gets the same pictures, and the prompt says what each number is for. Everybody then talks about the same thing: "panel 4, her hand".

## What the board looks like

![Six numbered panels, two across and three down. A traveller runs along a platform and misses the last train.](../../assets/board-example.svg)

| Part | Our structure |
|---|---|
| Panels | Finished pictures in the film's own style and shape, usually 16:9. Six panels, two across and three down, for one action. Our boards had three to twelve. If you can't read a face or a hand at the size you will send, use fewer panels or two boards |
| Order | Left to right, then down. The numbers are time |
| Number | White, in a small dark box, flush in the top left corner. On a panel 960 wide the box is 48 by 42 |
| Gaps | Narrow and dark, 4 pixels between panels |
| On the picture | Nothing else. No captions, arrows, times or lens notes. Those go in the table below it |
| Never changes | Who is there, who stands on which side, clothes, marks, the working hand, sky, place and time of day. The one exception is a change that happens in this take |
| Changes | Shot size, camera height, pose and how much of the place we see |

Six panels usually run: where everyone is, the start of the action, the closest moment, what it led to, the recovery, and a last pose that the next shot can leave from.

```sh
python tools/frames.py board "../My film/Scenes/Platform/board.png" one.png two.png three.png four.png five.png six.png
```

It numbers a copy, so your clean pictures stay clean. It never stretches a picture, and tells you when it had to cut or enlarge one. `--rows 3 2 3` sets the panels in each row. A frame from a take goes in as `take.mp4@3.25`. Keep the top left corner of every picture free of faces, hands and blades. Check that a crop didn't cut a face, a hand or the side somebody leaves by.

## Two kinds of number

Say in the prompt which kind you use.

| | Action board | Reference board |
|---|---|---|
| A number means | A moment in time | A job, such as face, body shape, room or light |
| Panels | Film frames only | Portraits, costume figures, props and places |
| The prompt gives | A time range for each number | Which number wins for face, clothes, place and light |
| Becomes a shot | Usually. Name the ones that are detail only | Often never. Say so |

## Build it

1. Open the film's style page and the last frame of the last chosen shot, at the same figure size. Write what carries over and what changes: the way through the place, light, line weight, costume and damage, screen side, the foot that carries the weight, working hand, where the eyes go.
2. Draw one picture at a time, or two that share a moment. A whole sheet asked for in one go usually gives one good panel. Put the approved drawing nearest to this figure size first, then the film frame, then one picture each for face or pose.
3. Give every number one job, and say what it does not decide. Panel 4 is only the grin. It doesn't decide her clothes, hair or ink, and her eyes still meet the other person. A portrait can fix the face while another picture fixes the ink. A difficult shape, such as a weapon or wings, gets a panel of its own. Correct a wrong hand or prop in the picture itself. In our takes the picture won over the words every time.
4. For each speaking person include one or two close pictures of the face. A tiny face on a full figure drifts. Show one version of each person: a second age, outfit or wound on the same board confuses the model. If the change happens in this take, show before and after, and write the number and the second where it changes.
5. Somebody who comes in later needs an empty place in the picture. One maker showed the whole family at the table and wrote that the father comes later, and the model put a strange child on his chair. Write what we see there, such as the wall behind the chair, name everybody who is present and give the total. Draw every person in a crowd differently, or one of them comes back many times. More in [group shots](groups.md).
6. Compare line weight at the same face size with an approved picture, and look at the smallest person too. A figure a fifth as high needs fewer marks. A dark outline around every small person makes them look pasted on, so check extras, animals, buildings and shadows against the lead too.
7. Fill in the key below the board: number, file, job, seconds, camera side, hands, line or sound, shot or detail only. What has to stay the same from shot to shot goes in [shots.md](../../../../templates/shots.md).
8. Show the director the board. Ask one question. Record what is approved and what must never be used again. When a look changes later, correct the style page and every board that uses it before you pay for another take.

## Three ways to use it

| Use | Attach | Remember |
|---|---|---|
| Show the director | Nothing leaves the computer | Always first |
| Opening picture | The board as the only start picture, in the film's shape. Add `--fit 16:9` for dark bars. No end picture. The last panel only suggests how the shot ends | The model holds the sheet for a moment, then cuts into the film. Those frames are cut off afterwards |
| Separate pictures | The clean single pictures in panel order, `@image_1` onward, each named in the prompt | The opening can still flash the pictures. Kie's own page says so |

One unbroken action with an exact first pose doesn't need a board. Use the real full-screen first frame, and an end frame only when the landing must match. The best end frame is the first frame of the shot that follows.

**What we measured.** One director's film, 34 takes that opened on a board, Kling 4.5, December 2026. 31 cut away cleanly, most after 4 to 6 frames where 6 were asked for. 3 zoomed out of panel 1 for about a second. The words "hard cut" gave 25 clean openings out of 26. "Cut directly" and "then cut" gave 3 out of 5. That is one film and one model. Test again on yours.

## The prompt

    [Scene, length including the opening and the tail, shape]
    INPUT. The picture is a numbered guide with [N] panels. Hold it still and silent from 0.00 to 0.25. At 0.25, HARD CUT in one frame to one full-screen moving shot based on panel [number]. Do not zoom out of a panel, pan across the sheet or dissolve. After the cut show no numbers, borders, captions, subtitles or plain grey backgrounds.
    STORY. [Place, time, relationship, desire, emotional change.]
    KEY. [Number → one job. Who appears in more than one, how many people exist, which number wins.]
    DRAWING AND MOTION. [The finish follows picture [number], not the others. Line, colours, edges, eye shapes, light level, weight, contact, ordinary secondary motion. What to avoid, and what the model is free to choose.]
    STAGING. [What carries over from the last shot, the place, the side of the camera.]
    [from–to] [CUT, if there is one. Size and camera move or hold.] [Task, trigger, response, consequence and handoff. A reaction that matters gets its own time.]
    [speaker, to whom, why] “[exact words]”
    [repeat for each beat]
    END. [Last action still in motion, a spare second, what belongs to the next shot.]
    CAST. [For speech, each voice exactly as the film guide describes it.]
    SOUND. [Voices in order, who listens, breath, objects, silence with its times. Music or none. No extra words, no narrator.]

Leave speech out of a wordless scene. Write each line once, in the language it is spoken in. Give each beat its own time with [beat timing](timing.md). Leave room to anticipate, touch, react and recover. Be exact about the few things that would break the story, and let the model find the movement inside each range. Don't direct every joint. When weight shifts, let a shoulder, cloth, a shadow or a prop follow a beat later. One breeze or one moving patch of light over people and place ties them together. Say how one person changes the other, and give the listener something to do.

### Example for a silent exchange

    0.00–0.25  Silent board. HARD CUT to the platform.
    0.25–3.00  Locked wide. A porter pulls a heavy case onto the step. The handle tugs his sleeve taut. His passenger is already reaching for it when the latch clicks.
    3.00–4.25  Cut on her reach. She tests the weight and looks up at him.
    4.25–5.75  She lets out a small surprised laugh. He releases his grip only when her feet settle.
    5.75–6.00  Keep the case settling into her coat. Station air, latch and breath only.

## Check

Before sending, add up the times: opening, beats and tail. Read the numbers against the prompt in both directions. Check the provider's limits for size, shape, length, sound, prompt length and price. Save the exact package. An approved board is not an approved cost.

After the take:

1. Step through the first two seconds, frame by frame. Look for the sheet, a zoom out of a panel, or a number left in the corner.
2. Cut those frames off together with their sound, and correct the edit clock. If the grid stays, a person appears twice or the camera tours the panels, cutting doesn't help. Try a simpler board, or a real first frame and separate shots.
3. Watch at normal speed, muted and then with sound. Check dropped beats, voices, stray music, hands, whether they look at each other, and the join into the next shot. Step through the last frames as well.
4. Compare with the last approved take at the same face size.
5. Write down what happened, the real cost and what the director said. Keep that apart from guesses about why.

## Where this comes from

[ITOKIRI](https://higgsfield.ai/guides/itokiri-anime) opens its takes on a numbered sheet, asks for six held frames and a hard cut, and checks every take frame by frame because the real count varies. Its sheets carry two close pictures of the lead's face, and its prompts repeat the same description of her eyes. [Higgsfield's scene breakdown](https://higgsfield.ai/@higgsfield.studio/blogs/anime-studio-full-anime-scene-breakdown) also shows the other way: one clean 16:9 collage of cast and place, without text or borders. Both are examples from the company that sells the tool. Use the method, not their claims.
