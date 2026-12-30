"""Flag places where a script sheet or a finished cut may be rushed. Local only."""
import argparse
import csv
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import sys

COLUMNS = ["start", "end", "shot", "kind", "key", "who", "text", "note"]
KINDS = {"line", "action", "reaction", "hold", "join"}


def clock(value):
    """Read seconds, m:ss or h:mm:ss."""
    total = 0.0
    for part in str(value).strip().split(":"):
        total = total * 60 + float(part)
    return total


def show(seconds):
    return f"{int(seconds // 60)}:{seconds % 60:05.2f}"


def load(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = set(COLUMNS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
        rows = []
        for number, raw in enumerate(reader, 2):
            row = {name: (raw[name] or "").strip() for name in COLUMNS}
            if not any(row.values()):
                continue
            try:
                row["start"], row["end"] = clock(row["start"]), clock(row["end"])
            except ValueError:
                raise ValueError(f"Row {number}: write times as 12.5 or 1:12.5") from None
            if row["end"] <= row["start"]:
                raise ValueError(f"Row {number}: end must be after start")
            if row["kind"] not in KINDS:
                raise ValueError(f"Row {number}: kind must be one of " + ", ".join(sorted(KINDS)))
            row["key"] = row["key"].lower() in {"y", "yes", "1", "key", "x"}
            rows.append(row)
    if not rows:
        raise ValueError("The sheet is empty.")
    return sorted(rows, key=lambda row: (row["start"], row["end"]))


def similar_runs(lengths, run=4, spread=0.2):
    """Return (first, last) indexes where neighbouring lengths stay within a spread of their mean."""
    found, first = [], 0
    while first < len(lengths):
        last = first
        while last + 1 < len(lengths):
            group = lengths[first:last + 2]
            mean = sum(group) / len(group)
            if max(abs(item - mean) for item in group) > spread * mean:
                break
            last += 1
        if last - first + 1 >= run:
            found.append((first, last))
            first = last + 1
        else:
            first += 1
    return found


def shots_of(rows):
    """Every stretch between two cuts, as [name, start, end]. A shot we return to counts again."""
    shots = []
    for row in rows:
        if row["shot"]:
            if not shots or shots[-1][0] != row["shot"]:
                shots.append([row["shot"], row["start"], row["end"]])
            shots[-1][2] = max(shots[-1][2], row["end"])
    return shots


def snap_cuts(times, window=1.0):
    """One warning per cluster of three or more cuts inside a rolling second."""
    times = sorted(set(times))
    start = last = None
    for i in range(2, len(times)):
        if times[i] - times[i - 2] <= window + 1e-8:
            if start is None:
                start = i - 2
            last = i
        elif start is not None:
            yield times[start], f"Snap cuts: {last - start + 1} cuts through {times[last]:.2f}s. Try one sustained angle."
            start = None
    if start is not None:
        yield times[start], f"Snap cuts: {last - start + 1} cuts through {times[last]:.2f}s. Try one sustained angle."


def check_sheet(rows, after=0.75, speed=20.0, shortest=5 / 6):
    flags = []
    shots = shots_of(rows)
    for row in rows:
        label = f'"{row["text"]}"' if row["text"] else row["note"] or row["kind"]
        if row["kind"] == "line":
            length = row["end"] - row["start"]
            if length < shortest:
                flags.append((row["start"], f"{label} is on screen for {length:.2f} s"))
            rate = len(row["text"]) / length
            if rate > speed:
                flags.append((row["start"], f"{label} needs {rate:.0f} characters a second to read"))
        if row["key"]:
            limits = [("the next line", other["start"]) for other in rows
                      if other["kind"] == "line" and other is not row and (
                          other["start"] >= row["end"] - 0.01 or
                          row["kind"] == "line" and other["start"] > row["start"] and other["end"] > row["end"])]
            if row["shot"]:
                # The last stretch of this shot the row reaches, so a cutaway during a line is not its end.
                shot_end = [end for name, start, end in shots if name == row["shot"] and start <= row["end"]][-1]
                covered = any(other["kind"] in {"reaction", "hold"} and abs(other["start"] - shot_end) < 0.05
                              for other in rows)
                if not covered:
                    limits.append(("the cut", shot_end))
            if limits:
                what, when = min(limits, key=lambda item: item[1])
                gap = when - row["end"]
                last = max(other["end"] for other in rows)
                if gap < after and not (what == "the cut" and when >= last):
                    flags.append((row["end"], f"KEY {label}: only {max(gap, 0):.2f} s before {what}"))
            answered = any(other["kind"] in {"reaction", "hold"} and 0 <= other["start"] - row["end"] < 1.5
                           for other in rows)
            if not answered:
                flags.append((row["end"], f"KEY {label}: no reaction or hold is written after it"))
    flags.extend(snap_cuts(start for _, start, _ in shots[1:]))
    for key in (r for r in rows if r["key"]):
        hold = next((r for r in rows if r["kind"] in ("reaction", "hold")
                     and 0 <= r["start"] - key["end"] < 1.5), None)
        if not hold:
            continue
        interrupt = min((r["start"] for r in rows if r["kind"] != "line" and r is not hold
                         and r["shot"] != hold["shot"] and hold["start"] <= r["start"] < hold["end"]),
                        default=hold["end"])
        if interrupt - hold["start"] < after and interrupt < hold["end"]:
            flags.append((interrupt, f"Reaction interrupted after {interrupt - hold['start']:.2f} s. Check the next picture."))
    lengths = [end - start for _, start, end in shots]
    for first, last in similar_runs(lengths):
        sizes = ", ".join(f"{item:.1f}" for item in lengths[first:last + 1])
        flags.append((shots[first][1], f"Shots {shots[first][0]} to {shots[last][0]} run about the same length ({sizes} s). Is that on purpose, and what breaks it?"))
    return sorted(flags)


def find_cuts(film, threshold=0.25):
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise ValueError(f"{tool} is needed for this command. Install FFmpeg first.")
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(film)],
                           capture_output=True, text=True)
    if probe.returncode:
        raise ValueError("FFmpeg could not read " + str(film))
    scan = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(film), "-an", "-vf",
                           f"scale=320:-2,select='gt(scene,{threshold})',showinfo", "-f", "null", "-"],
                          capture_output=True, text=True, errors="replace")
    if scan.returncode:
        raise ValueError("FFmpeg could not scan " + str(film))
    return [float(item) for item in re.findall(r"pts_time:([0-9.]+)", scan.stderr)], float(probe.stdout)


def cuts_of(film, threshold=0.25, listed=None):
    """Cuts found by FFmpeg, or read from a checked list. Fast movement in drawn shots often looks like a cut."""
    cuts, duration = find_cuts(film, threshold)
    if listed:
        cuts = sorted(clock(row.split()[0]) for row in Path(listed).read_text(encoding="utf-8-sig").splitlines() if row.strip())
    return cuts, duration


def check_cut(cuts, duration, short=0.6):
    edges = [0.0, *[cut for cut in cuts if 0 < cut < duration], duration]
    shots = [(start, end - start) for start, end in zip(edges, edges[1:])]
    flags = [(start, f"Shot of {length:.2f} s") for start, length in shots if length < short]
    flags.extend(snap_cuts(edges[1:-1]))
    for first, last in similar_runs([length for _, length in shots]):
        sizes = ", ".join(f"{length:.1f}" for _, length in shots[first:last + 1])
        flags.append((shots[first][0], f"{last - first + 1} shots of about the same length ({sizes} s). Is that on purpose, and what breaks it?"))
    return shots, sorted(flags)


def by_part(shots, splits, duration):
    """Average, middle and longest shot in each part of the film. A shot belongs to the part it starts in."""
    edges = [0.0, *sorted(item for item in splits if 0 < item < duration), duration]
    parts = []
    for start, end in zip(edges, edges[1:]):
        lengths = [length for when, length in shots if start <= when < end]
        if lengths:
            parts.append((start, end, len(lengths), sum(lengths) / len(lengths), statistics.median(lengths), max(lengths)))
    return parts


def lines_of(path):
    """Spoken lines as [start, end, text, key], from a beats sheet or an .srt file."""
    path = Path(path)
    if path.suffix.lower() != ".srt":
        return [[row["start"], row["end"], row["text"], row["key"]] for row in load(path) if row["kind"] == "line"]
    found = []
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig").replace("\r", "").strip()):
        rows = block.split("\n")
        at = next((number for number, row in enumerate(rows) if "-->" in row), None)
        if at is not None:
            start, end = (clock(item.strip().split()[0].replace(",", ".")) for item in rows[at].split("-->"))
            found.append([start, end, " ".join(rows[at + 1:]).strip(), False])
    return sorted(found)


def find_silences(voice, level=-38.0, least=0.15):
    """Where a clean voice track goes quiet. Background sound or music in the file makes this useless."""
    scan = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(voice), "-vn", "-af",
                           f"silencedetect=noise={level}dB:d={least}", "-f", "null", "-"],
                          capture_output=True, text=True, errors="replace")
    if scan.returncode:
        raise ValueError("FFmpeg could not read the sound in " + str(voice))
    return [float(item) for item in re.findall(r"silence_start: (-?[0-9.]+)", scan.stderr)]


def measure_holds(lines, cuts, duration, silences=None):
    """What follows each line: seconds to the next cut and next line, and the longest unbroken shot in between."""
    rows = []
    for number, (start, end, text, key) in enumerate(lines):
        following = lines[number + 1][0] if number + 1 < len(lines) else duration
        stops = [item for item in silences or [] if start + 0.1 < item <= min(end + 1.0, max(following, start + 0.2))]
        stop = max(stops) if stops else end
        quiet = max(following - stop, 0.0)
        # A caption often leaves on the cut itself, so allow one frame.
        edges = [stop, *[cut for cut in cuts if stop - 0.045 < cut < following], max(following, stop)]
        rows.append({"start": start, "stop": stop, "text": text, "key": key, "heard": bool(stops), "quiet": quiet,
                     "cut": next((max(cut - stop, 0.0) for cut in cuts if cut > stop - 0.045), duration - stop),
                     "room": max(max(b - a, 0.0) for a, b in zip(edges, edges[1:]))})
    return rows


def check_holds(rows, key=1.5, plain=0.5):
    flags = []
    for row in rows:
        label = f'"{row["text"]}"'
        if row["key"] and row["room"] < key:
            flags.append((row["stop"], f"KEY {label}: the longest quiet shot after it is {row['room']:.2f} s"))
        elif not row["key"] and row["cut"] < plain and row["cut"] < row["quiet"]:
            flags.append((row["stop"], f"{label}: we cut {round(row['cut'] * 24)} frames after it, before anyone replies"))
    for one, two, three in zip(rows, rows[1:], rows[2:]):
        trio = [item["cut"] for item in (one, two, three)]
        if max(trio) - min(trio) <= 0.125 and max(trio) < 2:
            flags.append((one["stop"], f"Three lines in a row are followed by a cut after the same time ({min(trio):.2f} to {max(trio):.2f} s)"))
    return sorted(flags)


def report(flags):
    for when, message in flags:
        print(f"{show(when)}  {message}")
    print(f"{len(flags)} places to look at. Watch each one at normal speed before changing it.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_subparsers(dest="command", required=True)
    sheet = command.add_parser("sheet", help="Check a beats.csv")
    sheet.add_argument("file")
    sheet.add_argument("--after", type=float, default=0.75, help="Seconds wanted after a key beat (default 0.75)")
    sheet.add_argument("--speed", type=float, default=20.0, help="Most subtitle characters a second (default 20)")
    cut = command.add_parser("cut", help="Measure shot lengths in a finished video")
    cut.add_argument("file")
    cut.add_argument("--threshold", type=float, default=0.25, help="Scene change sensitivity, lower finds more cuts")
    cut.add_argument("--short", type=float, default=0.6, help="Flag shots shorter than this many seconds")
    cut.add_argument("--list", action="store_true", help="Print every shot")
    cut.add_argument("--split", nargs="+", type=clock, default=[], metavar="TIME", help="Report each part on its own, for example 0:26 1:01")
    holds = command.add_parser("holds", help="Measure what follows each spoken line in a finished video")
    holds.add_argument("file")
    holds.add_argument("lines", help="The lines with their times: a beats.csv with key lines marked, or an .srt")
    holds.add_argument("--voice", help="A clean voice track of the same length, to find where each voice really stops")
    holds.add_argument("--level", type=float, default=-38.0, help="Quieter than this many dB counts as silence in the voice track")
    holds.add_argument("--key", type=float, default=1.5, help="Seconds of quiet shot wanted after a key line (default 1.5, our own number)")
    holds.add_argument("--threshold", type=float, default=0.25, help="Scene change sensitivity, lower finds more cuts")
    for item in (cut, holds):
        item.add_argument("--cuts", help="A text file with one checked cut time on each line, used in place of the search")
    args = parser.parse_args()
    if args.command == "holds":
        cuts, duration = cuts_of(args.file, args.threshold, args.cuts)
        rows = measure_holds(lines_of(args.lines), cuts, duration, find_silences(args.voice, args.level) if args.voice else None)
        for row in rows:
            mark = "KEY" if row["key"] else "   "
            print(f"{show(row['stop'])}  {mark}  cut after {row['cut']:.2f} s, next line after {row['quiet']:.2f} s, "
                  f"longest quiet shot {row['room']:.2f} s  {row['text'][:48]}")
        guessed = sum(not row["heard"] for row in rows)
        if guessed:
            print(f"{guessed} of {len(rows)} lines are timed from the caption or the sheet. Captions often stay after the voice, so the real hold may be longer.")
        report(check_holds(rows, args.key))
    elif args.command == "sheet":
        report(check_sheet(load(args.file), args.after, args.speed))
    else:
        shots, flags = check_cut(*cuts_of(args.file, args.threshold, args.cuts), args.short)
        if args.list:
            for start, length in shots:
                print(f"{show(start)}  {length:.2f} s")
        print(f"{len(shots)} shots, average {sum(length for _, length in shots) / len(shots):.1f} s. "
              "Soft transitions and flashes can be miscounted.")
        for start, end, count, average, middle, longest in by_part(shots, args.split, sum(length for _, length in shots)) if args.split else []:
            print(f"{show(start)} to {show(end)}: {count} shots, average {average:.1f} s, middle {middle:.1f} s, longest {longest:.1f} s")
        report(flags)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
