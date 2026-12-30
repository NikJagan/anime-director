"""Draws the picture of the studio in README.md. Names and commands come from studio.py, which writes the files on sync."""
from html import escape
from textwrap import wrap

NIGHT, CARD, EDGE, GOLD, CREAM, SOFT = "#0a0f24", "#141b38", "#2f3966", "#e9b54e", "#faeccc", "#c3c0cf"
FONT = 'font-family="Segoe UI, Helvetica Neue, Helvetica, Arial, sans-serif"'
CODE = 'font-family="Consolas, Menlo, Liberation Mono, monospace"'
SAY = "You say it in plain words"
PICK = "The studio picks who it needs"
SHORT = "The gold words are shortcuts you can use"
SIZES = (("/anime-ask", "for one person"), ("/anime-director", "for a whole film"))
CHECK = "Another agent checks the work"
KEEP = "You keep it or change it"


def together(names):
    """Shot director, action director -> Shot and action directors."""
    lasts = {name.split()[-1] for name in names}
    if len(names) > 1 and lasts == {"director"}:
        return listed([name.rsplit(" ", 1)[0] for name in names]) + " directors"
    return listed(names)


def listed(names):
    names = [names[0], *(name[0].lower() + name[1:] for name in names[1:])]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def words(departments, checkers):
    """The same picture for people who can't see it."""
    rooms = " ".join(f"{name}: {together(people)}." for name, people, _ in departments)
    return f"{SAY}. {PICK}. {rooms} {CHECK}: {listed(checkers)}. {KEEP}."


def draw(departments, checkers, tall=False):
    """departments: (name, people with the lead first, commands). Returns the SVG as text."""
    width, side, gap, columns = (340, 14, 10, 1) if tall else (860, 40, 14, 3)
    big, small, code, letters = (17, 13.5, 13.5, 42) if tall else (16, 13, 13, 36)
    card = (width - 2 * side - (columns - 1) * gap) / columns - (12 if tall else 0)  # The way back up needs room at the side.
    middle, half, parts, y = width / 2, 126 if tall else 150, [], 18

    def text(x, line, size, colour, anchor="middle", weight=400, font=FONT):
        return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" {font} font-size="{size}" font-weight="{weight}" fill="{colour}">{escape(line)}</text>'

    def pill(line):
        return [f'<rect x="{middle - half:g}" y="{y:g}" width="{2 * half}" height="38" rx="19" fill="{GOLD}"/>',
                text(middle, line, 15 if tall else 16, NIGHT, weight=700).replace(f'y="{y:g}" text-', f'y="{y + 25:g}" text-')]

    def arrow():
        return f'<path d="M{middle:g} {y + 4:g}V{y + 15:g}M{middle - 5:g} {y + 11:g}L{middle:g} {y + 17:g}L{middle + 5:g} {y + 11:g}" fill="none" stroke="{GOLD}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'

    first = y + 19
    parts += pill(SAY)
    y += 38
    parts.append(arrow())
    y += 40
    parts.append(text(middle, PICK, big + 1, CREAM, weight=600))
    y += 22
    parts.append(text(middle, SHORT, small, SOFT))
    for call, reach in SIZES:
        y += 20
        parts.append(f'<text x="{middle:g}" y="{y:g}" text-anchor="middle" {CODE} font-size="{code}" fill="{GOLD}">{call}<tspan dx="8" {FONT} font-size="{small}" fill="{SOFT}">{reach}</tspan></text>')
    y += 16
    lines = {name: wrap(together(people), letters) for name, people, _ in departments}
    for start in range(0, len(departments), columns):
        row = departments[start:start + columns]
        high = 42 + 17 * max(len(lines[name]) for name, _, _ in row) + 18 * max(len(calls) for _, _, calls in row) + 10
        top = y
        for place, (name, _, calls) in enumerate(row):
            x, y = side + place * (card + gap), top
            parts.append(f'<rect x="{x:g}" y="{y:g}" width="{card:g}" height="{high}" rx="10" fill="{CARD}" stroke="{EDGE}"/>')
            y += 26
            parts.append(text(x + 14, name, big, CREAM, "start", 600))
            y += 4
            for line in lines[name]:
                y += 17
                parts.append(text(x + 14, line, small, SOFT, "start"))
            y = top + high - 14 - 18 * (len(calls) - 1)
            for call in calls:
                parts.append(text(x + 14, call, code, GOLD, "start", font=CODE))
                y += 18
        y = top + high + gap
    y += 14 - gap
    parts.append(arrow())
    y += 40
    parts.append(text(middle, CHECK, big, CREAM, weight=600))
    y += 3
    for line in wrap(listed(checkers), letters if tall else 120):
        y += 19
        parts.append(text(middle, line, small, SOFT))
    y += 8
    parts.append(arrow())
    y += 24
    last = y + 19
    parts += pill(KEEP)
    y += 38 + 18
    edge = width - (10 if tall else 18)
    parts.insert(0, f'<path d="M{middle + half:g} {last:g}H{edge - 12:g}Q{edge:g} {last:g} {edge:g} {last - 12:g}V{first + 12:g}Q{edge:g} {first:g} {edge - 12:g} {first:g}H{middle + half + 8:g}'
                    f'M{middle + half + 14:g} {first - 5:g}L{middle + half + 7:g} {first:g}L{middle + half + 14:g} {first + 5:g}" fill="none" stroke="{GOLD}" stroke-width="2" opacity=".8" stroke-linecap="round" stroke-linejoin="round"/>')
    return "\n".join([f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {y:g}" width="{width}" height="{y:g}" role="img" aria-label="{escape(words(departments, checkers))}">',
                      f'<rect width="{width}" height="{y:g}" rx="14" fill="{NIGHT}"/>', *parts, "</svg>", ""])
