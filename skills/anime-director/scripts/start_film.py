"""Create an empty anime project without importing or replacing another film."""
import argparse
from pathlib import Path

def start(root: Path, title: str):
    title = " ".join(title.split())
    if not title:
        raise ValueError("Use a title or working title.")
    if root.is_symlink() or (hasattr(root, "is_junction") and root.is_junction()):
        raise ValueError("Use a real, empty project directory.")
    if root.exists() and (not root.is_dir() or any(root.iterdir())):
        raise ValueError("Existing work found. Resume it or use a new sibling folder.")
    root.mkdir(parents=True, exist_ok=True)
    records = {
        "PROJECT.md": f"""# {title}

[Director choices](DIRECTION.md) | [Story](STORY.md) · [Visual direction](STYLE.md)

## Where we are
We are shaping the first idea. No creative choices or spending have been approved yet.

## What the director brought
Record the premise, goals, references and constraints as they arrive.

## Delivery and limits
Audience and viewing platform · aspect ratio · runtime · frame rate · spoken and subtitle languages · accessibility · deadline
Local storage and export folder · available tools · permitted uploads · spend ceiling and unit
Leave unknowns open. A ceiling never authorizes a charge.

## Next decision
What should the audience feel at the end? Replace this with the next unanswered question.

## Scene index and handoffs
Link the active scene, chosen take and next cut when they exist.

## Reviews
Record the version, decision, scope, what it replaces and what stays open.

## Production
Track estimates, explicitly authorised runs and actual charges separately. No credentials.
""",
        "DIRECTION.md": f"""# {title} | Director choices

The studio fills this in during conversation. Keep open choices unchecked. Tick only the director's choices and intentional omissions. Append the version, evidence and what stays flexible on the same line. Reopen dependent decisions when something changes. No tick authorizes a charge.

## First conversation

- [ ] Runtime | How long is the whole film including titles and credits? Hard limit or target range? Where will it play?
- [ ] Story | Who do we follow, what changes, and what should the last image make us feel?
- [ ] Art direction | What should the drawing, light and movement feel like? Anything to avoid?
- [ ] Cast | Who matters, how old are they, how do they relate and which designs exist?
- [ ] World | Where and when? What kinds of buildings, objects and spaces belong? Should we explore the set in 3D?
- [ ] Sound and delivery | Spoken language, subtitles, voice, music, silence, aspect, frame rate, resolution and destinations?
- [ ] Limits | What exists, where can work live, what may leave the computer, deadline and spend ceiling? Default to local planning.

## Director reviews before motion

- [ ] Script | Version, read-through duration, changes after the writer and independent script pass, director's choice.
- [ ] Look | Chosen style frame at delivery size. State which parts carry forward.
- [ ] Characters | Lead sheet, expressions, supporting cast and shared height lineup. Link approved versions in STYLE.md.
- [ ] Set and map | Chosen environment, props, location map and views or reason for skipping 3D. Identify the returning landmarks.
- [ ] Timing and sound | Scene durations plus titles and credits against total. Link approved animatic, listener, music changes and quiet.
- [ ] Board | Scene and panel range approved, numbered order, incoming and outgoing frame, timing risks resolved.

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

No style chosen yet. Link this film's images here as they are approved.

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
