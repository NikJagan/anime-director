"""Create an empty anime project without importing or replacing another film."""
import argparse
from pathlib import Path

# One question at a time. The words before the bar are the name used by python tools/film.py answer.
# What follows "Then" can wait until the first part is answered.
QUESTIONS = """\
- [ ] Runtime | How long is the whole film, titles and credits included, and where will people watch it? Then: wide or upright, and is that length a hard limit or a wish?
- [ ] Story | Who do we follow, and what changes for them? Then: what should the last picture leave us feeling?
- [ ] Look | How should it be drawn? Two or three pictures you like help most. Then: colour, light, camera, anything to avoid.
- [ ] Cast | Who matters, and what does each of them want? Then: names, ages, and which designs exist already.
- [ ] World | Which places do we come back to? Then: when it happens, and whether you want to walk through a place in 3D.
- [ ] Sound | Which language do they speak? Then: subtitles, and where music leads and where silence does.
- [ ] Tools and limits | What is the most you will spend, and may anything leave this computer? Then: your tools for pictures and video, and a date."""
REVIEWS = """\
- [ ] Idea | Which of the two or three stories, and the one moment the first scene is for.
- [ ] Script | Version, read-through duration, changes after the writer and the independent script pass, director's choice.
- [ ] Style frame | One finished picture at delivery size. State which parts carry forward.
- [ ] Characters | Lead sheet, expressions, supporting cast and shared height lineup. Link approved versions in STYLE.md.
- [ ] Set and map | Chosen environment, props, location map and views, or the reason for skipping 3D. Name the returning landmarks.
- [ ] Timing and sound | Scene durations plus titles and credits against the total. Link the approved animatic, the listener, music changes and quiet.
- [ ] Board | Scene and panel range approved, numbered order, incoming and outgoing frame, timing risks resolved."""

NO_STYLE = "No style chosen yet."
HIDDEN = {".ds_store", "desktop.ini", "thumbs.db"}
BROUGHT = {".png", ".jpg", ".jpeg", ".webp", ".heic", ".gif", ".psd", ".clip", ".mp4", ".mov", ".mkv", ".webm",
           ".wav", ".mp3", ".m4a", ".flac", ".ogg", ".srt", ".txt", ".rtf", ".docx", ".pdf", ".fdx", ".fountain"}


def brought(root: Path):
    """Pictures, clips, sounds and scripts that lie loose in the folder."""
    return [item for item in sorted(root.iterdir()) if item.is_file() and item.suffix.lower() in BROUGHT]


def free(root: Path):
    """A new folder, or one with nothing in it but what the director brought."""
    return not root.exists() or root.is_dir() and all(item.name.lower() in HIDDEN or item in brought(root) for item in root.iterdir())


def start(root: Path, title: str):
    title = " ".join(title.split())
    if not title:
        raise ValueError("Use a title or working title.")
    if root.is_symlink() or (hasattr(root, "is_junction") and root.is_junction()):
        raise ValueError("Use a real, empty project directory.")
    if not free(root):
        raise ValueError(f"There is already work in {root}. Nothing was changed. If that is a film you started, run: python tools/film.py use \"{root}\"\n"
                         "For a new film give a new folder beside it. Only loose pictures, clips, sounds and scripts may be in it already.")
    root.mkdir(parents=True, exist_ok=True)
    records = {
        "PROJECT.md": f"""# {title}

[Director choices](DIRECTION.md) | [Story](STORY.md) · [Visual direction](STYLE.md)

## Where we are
We are shaping the first idea. No creative choices or spending have been approved yet.

## What the director brought
Record the premise, goals, references and constraints as they arrive.

## Delivery and limits
Audience and viewing platform, with its limits looked up today · wide or upright · runtime · frame rate · spoken and subtitle languages · accessibility · deadline
Local storage and export folder · available tools · permitted uploads · spend ceiling and unit
Leave unknowns open. A ceiling never authorizes a charge.

## Next decision
The first open question in DIRECTION.md. Replace this line with whatever is open next.

## Scene index and handoffs
Link the active scene, chosen take and next cut when they exist.

## Approved, must stay in
Every shot, line, song, sound and mix the director liked. Look for each row in every new cut.

| What | File and time | Their words | Date | In the current cut at |
| --- | --- | --- | --- | --- |

## Reviews
Record the version, decision, scope, what it replaces and what stays open.

## Production
Track estimates, explicitly authorised runs and actual charges separately. No credentials.
""",
        "DIRECTION.md": f"""# {title} | Director choices

The studio fills this in during conversation. Save an answer with `python tools/film.py answer Runtime "their words"`. Tick only what the director chose or chose to leave out. Add the version, the evidence and what stays flexible on the same line. When something changes, reopen what depends on it. No tick authorizes a charge.

## First conversation

{QUESTIONS}

## Director reviews before motion

{REVIEWS}

For later scenes link a separate dated decision per scene in scene.md. Never reuse a tick for a new version.
""",
        "STORY.md": f"""# {title} · Story

[Project](PROJECT.md)

## Premise and emotional turn

## Audience, format and runtime

## Cast and world

## Beats and time budget

## Dialogue, language and sound

## Open questions
""",
        "STYLE.md": f"""# {title} · Visual direction

[Project](PROJECT.md)

{NO_STYLE} Link this film's images here as they are approved.

## Current decisions

## Picture references and the job of each

## Drawing, light and movement

## Reference sheet register

| ID and version | Subject and state | Source file | Use for | Ignore | Director decision and date | Dependent scenes |
| --- | --- | --- | --- | --- | --- | --- |

## Location continuity

Link each approved overhead map, world axes, scale, landmarks, light and camera views. Track damage and time changes by scene.

## Corrections and replaced versions

## Next visual check
"""
    }
    for name, text in records.items():
        with (root / name).open("x", encoding="utf-8") as handle:
            handle.write(text)
    return root

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("title")
    args = parser.parse_args()
    try:
        print(start(args.directory.expanduser(), args.title))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
