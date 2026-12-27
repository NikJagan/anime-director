"""Flag places where a script sheet or a finished cut may be rushed. Local only."""
import argparse
import csv
from pathlib import Path
import re
import shutil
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


def check_cut(cuts, duration, short=0.6):
    edges = [0.0, *[cut for cut in cuts if 0 < cut < duration], duration]
    shots = [(start, end - start) for start, end in zip(edges, edges[1:])]
    flags = [(start, f"Shot of {length:.2f} s") for start, length in shots if length < short]
    for first, last in similar_runs([length for _, length in shots]):
        sizes = ", ".join(f"{length:.1f}" for _, length in shots[first:last + 1])
        flags.append((shots[first][0], f"{last - first + 1} shots of about the same length ({sizes} s). Is that on purpose, and what breaks it?"))
    return shots, sorted(flags)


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
    args = parser.parse_args()
    if args.command == "sheet":
        report(check_sheet(load(args.file), args.after, args.speed))
    else:
        shots, flags = check_cut(*find_cuts(args.file, args.threshold), args.short)
        if args.list:
            for start, length in shots:
                print(f"{show(start)}  {length:.2f} s")
        print(f"{len(shots)} shots, average {sum(length for _, length in shots) / len(shots):.1f} s. "
              "Soft transitions and flashes can be miscounted.")
        report(flags)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
