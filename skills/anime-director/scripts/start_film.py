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

[Story](STORY.md) · [Visual direction](STYLE.md)

## Where we are
We are shaping the first idea. No creative choices or spending have been approved yet.

## What the director brought
Record the premise, goals, references and constraints as they arrive.

## Next decision
What should the audience feel at the end? Replace this with the next unanswered question.

## Scene index and handoffs
Link the active scene, chosen take and next cut when they exist.

## Reviews
Record the version, decision, scope, what it replaces and what stays open.

## Production
Track estimates, explicitly authorised runs and actual charges separately. No credentials.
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
