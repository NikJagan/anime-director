# Words you will meet

You don't need these on the first day. Look one up when you get stuck on it.

This is how the common ones fit together:

```mermaid
flowchart TD
  a[Beat<br/>one thing that changes] --> b[Shot<br/>one piece of film, with one or more beats]
  b --> c[Rough reel<br/>grey cards played at their real length]
  c --> d[Board<br/>finished pictures with numbers]
  d --> e[Prompt<br/>what happens, second by second]
  e --> f[Take<br/>the clip that comes back]
  f --> g[Cut<br/>the takes put together]
  g --> h[Mix<br/>voices, effects and music on top]
```

## Before you start

| Word | What it means here |
|---|---|
| **Terminal** | The window where you type commands. PowerShell on Windows, Terminal on a Mac |
| **Git**, clone | A program that copies a project from GitHub to your computer and brings updates later. To clone is to make that copy |
| **Python** | The language our tools are written in. It has to be on your computer, but you never write any |
| **FFmpeg** | A free program that cuts and measures video and sound |
| **Session** | One conversation in the app. A new one starts fresh and reads the folder again |
| **Model**, video model | The AI that makes a picture, or turns pictures and words into a clip |
| **Prompt** | The words you give to a model, such as the text that describes a clip |
| **Kling** | A video model. You pay for the seconds it makes |
| **Kie, Higgsfield** | Two companies that sell access to models such as Kling. The studio can order from Kie |
| **Key** | A long password for a paid service. It stays in your computer's settings, never in a chat or a file |

## The studio

| Word | What it means here |
|---|---|
| **Host** or app | The program you talk to: Claude Code, or OpenAI's Codex |
| **Skill** | One job the app knows how to do. You call it by name, such as `/anime-sound-check` |
| **Agent**, role, specialist | A helper with one task and its own instructions, such as the pacing editor |
| **Orchestrator** | The agent you talk to. It hands out the work, keeps the records, and nobody else changes files |
| **Reviewer** | A role that checks work it didn't make. There are five |
| **PASS, READY** | A reviewer found nothing wrong with the file. It doesn't mean the scene works. Only you can say that |
| **HOLD, REWORK** | Something has to change first |
| **Gate** | The point where a step waits for a PASS, a READY or your yes |
| **Hook** | A small check the app runs by itself, such as asking you before a paid call |
| **Intake** | The seven questions at the start of a film |
| **Package** | Everything for one picture or clip: the prompt, the pictures in order and the settings |

## The film

| Word | What it means here |
|---|---|
| **Shot** | One piece of film between two cuts |
| **Cut** | The moment one shot changes to the next. "The cut" also means the edited film |
| **Premise** | The story in one or two sentences: who, what they want and what it costs them |
| **Beat** | One thing that changes: a look, a line, a hit, a decision |
| **Hold** | Time where nothing new happens, so the viewer can feel the last beat |
| **Join**, transition | How one shot hands over to the next |
| **Take** | One clip that came back from a video model |
| **Handles** | Spare frames at both ends of a clip, so a cut can move |
| **Board** | A picture of a shot, or one sheet with several numbered pictures in order |
| **Rough reel** | Your boards or grey cards played at their planned length with your own voice. The cheapest way to find out that a scene is too fast |
| **Animatic**, rough cut | The same with finished boards, first music and silences |
| **Model sheet**, design sheet | One person, prop or place drawn from every side, so it stays the same |
| **Beat sheet** | A small table, `beats.csv`, with one row for each beat: when it starts and ends, which shot it is in, who acts, and the line. The studio fills it in with you, and you can open it in Excel |
| **Key beat** | A beat that matters most. A scene has two or three. Mark them with `y` in the beat sheet |
| **Benchmark** | A clip you approved as the example for later ones |

## Sound and files

| Word | What it means here |
|---|---|
| **Stems** | Voices, effects and music as separate files |
| **LUFS** | How loud a whole film sounds. We aim at -16 for uploads. A quieter film is not a fault |
| **dBTP** | The highest peak. We keep it under -1.5, because some players crackle above that |
| **Mono** | Both speakers play the same. Many phones do this |
| **Sidecar** | A small file beside the film, such as subtitles or a list of times |
| **fps** | Pictures in one second. Anime is usually finished at 24 |

## What Japanese crews say

Useful when you read about real productions. Watch for *cut*, which means one shot there.

| Word | Meaning | Nearest step here |
|---|---|---|
| **Ekonte** 絵コンテ | Storyboard with action, lines, sound and seconds for every shot | Storyboard |
| **Cut** カット | One shot. "Cut 12" is shot 12 | |
| **Settei** 設定 | Design sheets for people, props and places | Look |
| **Layout** レイアウト | The drawing that fixes camera, positions and background of one shot | Storyboard |
| **Genga** 原画, **douga** 動画 | Key drawings, and the drawings between them | Animate |
| **Sakkan** 作画監督 | Animation director, who corrects drawings until they match the designs | Style reviewer, who only checks |
| **Time sheet** | Which drawing shows on which frame | Beat sheet |
| **Satsuei** 撮影 | Compositing: drawings, backgrounds, light and camera together | Edit |
| **Rush** ラッシュ, **retake** | The screening where faults are found, and the shot that is done again | Takes |
| **Afureko** アフレコ | Voices recorded to the picture | Sound |
| **Dubbing** ダビング | The final mix of voices, effects and music. It doesn't mean translation | Sound |
