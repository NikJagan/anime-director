"""Flag places where a script sheet or a finished cut may be rushed. Local only."""
import argparse
from collections import namedtuple
import csv
import functools
import io
import math
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import sys

COLUMNS = ["start", "end", "shot", "kind", "key", "who", "text", "note"]
KINDS = {"line", "action", "reaction", "hold", "join"}
GET_FFMPEG = {"win32": "winget install Gyan.FFmpeg", "darwin": "brew install ffmpeg-full, then brew link --force ffmpeg-full"}.get(sys.platform, "sudo apt install ffmpeg")


def need_ffmpeg():
    """The same words from every tool, with the way out."""
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        raise ValueError(f"FFmpeg is missing. To get it: {GET_FFMPEG}. Then open a new terminal, and a new session in your app.")


def need_file(path):
    if not Path(path).is_file():
        raise ValueError(f"There is no file {path}")
    return Path(path)


def clock(value):
    """Read seconds, m:ss or h:mm:ss."""
    parts, total = str(value).strip().replace(",", ".").split(":"), 0.0
    if len(parts) > 3 or not all(re.fullmatch(r"\d+\.?\d*|\.\d+", part) for part in parts):  # 00:00:01:12 from an editing app ends in a frame number.
        raise ValueError(f"Write {value} as seconds or m:ss, such as 1.5 or 1:12.5")
    for part in parts:
        total = total * 60 + float(part)
    return total


def typed(text):
    """Times written in one go. With spaces or semicolons between them, a comma inside a time is a decimal point."""
    parts = re.split(r"[\s,;]*[;\s][\s,;]*", str(text).strip(" ,;"))
    if len(parts) == 1:
        parts = parts[0].split(",")
        if any(":" in one for one in parts) and any(one.isdigit() for one in parts):  # Is 0:02,1 one time or two?
            raise ValueError(f"Write every time the same way, such as 0:02.1,0:05.4. Not this: {text}")
    return [clock(one) for one in parts]


def show(seconds):
    return f"{int(seconds // 60)}:{seconds % 60:05.2f}"


def table(path):
    """The rows of a sheet, saved with commas or with the semicolons some versions of Excel use."""
    try:
        text = need_file(path).read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError(f"The letters in {path} can't be read. Save it again as CSV UTF-8.") from None
    head = text.partition("\n")[0]
    return csv.DictReader(io.StringIO(text, newline=""), delimiter=";" if head.count(";") > head.count(",") else ",")


def load(path):
    reader = table(path)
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
            raise ValueError(f"Row {number}: kind must be one of " + ", ".join(sorted(KINDS)) + ". Use hold for a place with nobody in it.")
        row["key"] = row["key"].lower() in {"y", "yes", "1", "key", "x"}
        rows.append(row)
    if not rows:
        raise ValueError(f"The beat sheet is empty: {path}. Write one row for each beat. templates/beats.csv shows how.")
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


def bursts(times, window=1.0):
    """The cuts of every cluster of three or more inside a rolling second."""
    times = sorted(set(times))
    start = last = None
    for i in range(2, len(times)):
        if times[i] - times[i - 2] <= window + 1e-8:
            if start is None:
                start = i - 2
            last = i
        elif start is not None:
            yield times[start:last + 1]
            start = None
    if start is not None:
        yield times[start:last + 1]


def snap_cuts(times, window=1.0):
    for group in bursts(times, window):
        yield group[0], f"Snap cuts: {len(group)} cuts through {group[-1]:.2f}s. Try one sustained angle."


def packed(shots, window=2.5):
    """Three or more whole shots of a plan inside two and a half seconds."""
    first = 0
    while first + 2 < len(shots):
        last = first + 2
        while last < len(shots) and shots[last][2] - shots[last - 2][1] <= window + 1e-8:
            last += 1
        if last > first + 2:
            yield shots[first][1], (f"{last - first} shots in {shots[last - 1][2] - shots[first][1]:.1f} s. Can somebody new read each of them? "
                                    "Changing it costs nothing now. Try one angle less")
            first = last
        else:
            first += 1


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
    flags.extend(packed(shots))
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


def pick_cuts(changes, threshold=0.25, reach=6):
    """A frame is a cut when it changes a lot, or at least three times as much as the frames around it.

    The second part finds cuts between dark or similar pictures, where a fixed level sees nothing."""
    sizes, found = [size for _, size in changes], []
    for place, (when, size) in enumerate(changes):
        around = sorted(sizes[max(0, place - reach):place] + sizes[place + 1:place + 1 + reach])
        calm = around[-3] if len(around) > 4 else 0  # Leave out the two largest. They may be cuts too.
        if size > threshold or size > max(threshold / 3, 3 * calm):
            if found and place - found[-1][0] == 1:  # One odd frame changes the picture twice. Keep the larger change.
                if size <= found[-1][2]:
                    continue
                found.pop()
            found.append((place, when, size))
    return [when for _, when, _ in found]


Film = namedtuple("Film", "times sizes end still black")  # Each frame's time and change, where the picture ends, and stretches as (start, end).


@functools.lru_cache(maxsize=4)
def read_film(film, saved):
    done = subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-i", film, "-an", "-vf",
                           "scale=320:-2,freezedetect=n=0.0005:d=0.4,blackdetect=d=0.08:pic_th=0.999,select='gte(scene,0)',metadata=print:file=-", "-f", "null", "-"],
                          capture_output=True, text=True, errors="replace")

    def every(name):
        return [float(item) for item in re.findall(name + r"([0-9.]+)", done.stdout)]
    times = every("pts_time:")
    if done.returncode or not times:
        raise ValueError(f"FFmpeg can't read a picture in {film}. It is damaged, unfinished, or has only sound.")
    end = times[-1] + ((times[-1] - times[0]) / (len(times) - 1) if len(times) > 1 else 1 / 24)

    def stretches(name):
        starts, ends = every(name + "_start="), every(name + "_end=")
        return list(zip(starts, ends + [end] * (len(starts) - len(ends))))
    return Film(times, every("scene_score="), end, stretches("freeze"), stretches("black"))


def scan(film):
    """Look at every frame once. The answer is kept, so asking again costs nothing."""
    need_ffmpeg()
    return read_film(str(film), need_file(film).stat().st_mtime_ns)


def find_cuts(film, threshold=0.25):
    seen = scan(film)
    return pick_cuts(list(zip(seen.times, seen.sizes)), threshold), seen.end


def checked_times(text):
    """Cut times somebody checked by eye: a text file with one on each line, or written out as 0:02.1,0:05.4"""
    try:
        if Path(text).is_file():
            return sorted(clock(row.split()[0]) for row in Path(text).read_text(encoding="utf-8-sig").splitlines() if row.strip())
        return sorted(typed(text))
    except ValueError:
        raise ValueError(f"--cuts takes times such as 0:02.1,0:05.4, or a text file with one time on each line. Not this: {text}") from None


def cuts_of(film, threshold=0.25, listed=None):
    """Cuts found by FFmpeg, or a checked list. Fast movement in drawn shots often looks like a cut."""
    cuts, duration = find_cuts(film, threshold)
    if not listed:
        return cuts, duration
    cuts = checked_times(listed)
    outside = [cut for cut in cuts if not 0 < cut < duration]
    if outside or not cuts:  # Otherwise a list in frame numbers would quietly check nothing.
        raise ValueError((f"{len(outside)} of {len(cuts)} times in {listed} fall outside this film, which ends at {show(duration)}." if cuts else
                          f"There are no times in {listed}.") + " Write them as seconds or m:ss, such as 3.5 or 1:12.5")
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


def check_stills(film):
    """Black pictures, and drawings in which nothing at all moves. A quiet face that breathes is neither."""
    flags = [(start, "Black " + (f"for the last {end - start:.2f} s. Is that the ending you chose? Some apps stop on the last frame" if end >= film.end
                                 else f"for {end - start:.2f} s")) for start, end in film.black]
    return sorted(flags + [(start, f"Nothing at all moves for {end - start:.1f} s. A title, or a frozen drawing?") for start, end in film.still
                           if not any(low - .05 <= start and end <= high + .05 for low, high in film.black)])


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
    path = need_file(path)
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


def said(text):
    """One spoken line typed into the command: 0:08.5-0:09.3 KEY You look tired."""
    found = re.fullmatch(r"\s*([\d:.,]+)\s*-\s*([\d:.,]+)\s+(KEY\s+)?(\S.*?)\s*", text)
    try:
        start, end = clock(found[1]), clock(found[2])
        if end > start:
            return [start, end, found[4], bool(found[3])]
    except (TypeError, ValueError):
        pass
    raise ValueError(f'Write a line as --line "0:08.5-0:09.3 You look tired." with KEY before the words that matter most. Not this: {text}')


def spoken(listed, typed, duration):
    """The lines of a film, from a file or typed into the command. A list that can't belong to this film is refused."""
    if not listed and not typed:
        raise ValueError('Which words are said, and when? Give a beats.csv or an .srt. Without one, run frames.py shots with --every 0.25 to see when each '
                         'subtitle comes and goes, or ask the director. Then type every line as --line "0:08.5-0:09.3 You look tired." with KEY before the words that matter most.')
    lines = sorted([said(text) for text in typed or []] + (lines_of(listed) if listed else []))
    late = [line for line in lines if line[0] >= duration]
    if late or not lines:
        raise ValueError(f"{len(late)} of {len(lines)} lines start after this film ends at {show(duration)}. Is it the list for this film, and does it start at 0:00?"
                         if lines else f"There is no spoken line with a time in {listed}.")
    return lines


def find_silences(voice, level=-38.0, least=0.15):
    """Where a clean voice track goes quiet and comes back. Background sound or music in the file makes this useless."""
    done = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(voice), "-vn", "-af",
                           f"silencedetect=noise={level}dB:d={least}", "-f", "null", "-"],
                          capture_output=True, text=True, errors="replace")
    if done.returncode:
        raise ValueError("FFmpeg could not read the sound in " + str(voice))
    starts, ends = ([float(item) for item in re.findall(rf"silence_{side}: (-?[0-9.]+)", done.stderr)] for side in ("start", "end"))
    return list(zip(starts, ends + [math.inf] * (len(starts) - len(ends))))


def measure_holds(lines, cuts, duration, silences=None):
    """What follows each line: seconds to the next cut and next line, and the longest unbroken shot in between."""
    rows = []
    for number, (start, end, text, key) in enumerate(lines):
        following = lines[number + 1][0] if number + 1 < len(lines) else duration
        # A silence that is over before the line is, is only a breath.
        stops = [quiet for quiet, back in silences or [] if start + 0.1 < quiet <= min(end + 1.0, max(following, start + 0.2)) and back > min(end, following) - 0.1]
        stop = max(stops) if stops else end
        quiet = max(following - stop, 0.0)
        # A caption often leaves on the cut itself, so allow one frame.
        edges = [stop, *[cut for cut in cuts if stop - 0.045 < cut < following], max(following, stop)]
        rows.append({"start": start, "stop": stop, "text": text, "key": key, "heard": bool(stops), "quiet": quiet,
                     "cut": next((max(cut - stop, 0.0) for cut in cuts if cut > stop - 0.045), duration - stop),
                     "room": max(max(b - a, 0.0) for a, b in zip(edges, edges[1:]))})
    return rows


def check_holds(rows, key=1.5, plain=0.5, answer=10 / 24, ending=1.0):
    """Lines that nobody gets to take in. A quick cut to a listener who then has time isn't one."""
    flags = []
    for row in rows:
        label, last = f'"{row["text"]}"', row is rows[-1]
        if last and row["quiet"] < (key if row["key"] else ending):
            flags.append((row["stop"], f"{'KEY ' * row['key']}{label}: the film ends {row['quiet']:.2f} s after it. Let the last face stay, and keep a title off it"))
        elif row["key"] and row["room"] < key:
            flags.append((row["stop"], f"KEY {label}: the longest quiet shot after it is {row['room']:.2f} s"))
        elif row["quiet"] >= answer and row["room"] < plain:
            flags.append((row["stop"], f"{label}: we cut {round(row['cut'] * 24)} frames after it, and no shot lasts half a second before the next line"))
        if row["quiet"] < answer and not last:
            flags.append((row["stop"], f"{label}: the next line comes {round(row['quiet'] * 24)} frames after it. A calm talk needs 20 to 40"))
    for one, two, three in zip(rows, rows[1:], rows[2:]):
        trio = [item["cut"] for item in (one, two, three)]
        if max(trio) - min(trio) <= 0.125 and max(trio) < 2:
            flags.append((one["stop"], f"Three lines in a row are followed by a cut after the same time ({min(trio):.2f} to {max(trio):.2f} s)"))
    return sorted(flags)


def check_starts(lines, cuts, room=1.5):
    """A line that begins while the viewer is still catching up with a burst of cuts."""
    flags, groups = [], list(bursts(cuts))
    for number, (start, _, text, _) in enumerate(lines):
        before = lines[number - 1][1] if number else 0.0
        ends = [group[-1] for group in groups if before <= group[-1] <= start]
        if ends:
            edges = [ends[-1], *[cut for cut in cuts if ends[-1] < cut < start], start]
            calm = max(b - a for a, b in zip(edges, edges[1:]))
            if calm < room:
                flags.append((start, f'"{text}" comes {calm:.2f} s after a burst of cuts. Give one whole shot to the recovery first'))
    return flags


def report(flags):
    for when, message in flags:
        print(f"{show(when)}  {message}")
    print(f"{len(flags)} places to look at. That isn't a score. A better cut can have more. Watch each one at normal speed before changing it.")


def warn_cuts(cuts, duration, listed=None):
    """Say when the search probably went wrong, before anybody works with its numbers."""
    if listed or duration <= 2:
        return
    if not cuts and duration > 5:
        print(f"No cuts found in {duration:.0f} seconds. If you can see some, give their times, such as --cuts 0:02.1,0:05.4")
    elif len(cuts) > duration:
        print(f"{len(cuts)} cuts in {duration:.0f} seconds. Many of these may be new drawings or fast movement, not cuts. "
              "Look at them with python tools/frames.py joins, then give the real ones, such as --cuts 0:02.1,0:05.4")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_subparsers(dest="command", required=True)
    sheet = command.add_parser("sheet", help="Check a beats.csv")
    sheet.add_argument("file")
    sheet.add_argument("--after", type=float, default=0.75, help="Seconds wanted after a key beat (default 0.75)")
    sheet.add_argument("--speed", type=float, default=20.0, help="Most subtitle characters a second (default 20)")
    sheet.add_argument("--target", type=clock, help="The length you planned, such as 0:45, to compare with")
    cut = command.add_parser("cut", help="Measure shot lengths in a finished video")
    cut.add_argument("file")
    cut.add_argument("--threshold", type=float, default=0.25, help="Scene change sensitivity, lower finds more cuts")
    cut.add_argument("--short", type=float, default=0.6, help="Flag shots shorter than this many seconds")
    cut.add_argument("--list", action="store_true", help="Print every shot")
    cut.add_argument("--split", nargs="+", type=clock, default=[], metavar="TIME", help="Report each part on its own, for example 0:26 1:01")
    holds = command.add_parser("holds", help="Measure what follows each spoken line in a finished video")
    holds.add_argument("file")
    holds.add_argument("lines", nargs="?", help="The lines with their times: a beats.csv with y in the key column for the lines that matter most, or an .srt")
    holds.add_argument("--line", action="append", metavar='"0:08.5-0:09.3 KEY You look tired."', help="Without a file, type each line here. KEY marks one that matters most")
    holds.add_argument("--voice", help="A clean voice track of the same length, to find where each voice really stops")
    holds.add_argument("--level", type=float, default=-38.0, help="Quieter than this many dB counts as silence in the voice track")
    holds.add_argument("--key", type=float, default=1.5, help="Seconds of quiet shot wanted after a key line (default 1.5, our own number)")
    holds.add_argument("--threshold", type=float, default=0.25, help="Scene change sensitivity, lower finds more cuts")
    for item in (cut, holds):
        item.add_argument("--cuts", help="Cut times you checked by eye, such as 0:02.1,0:05.4, or a text file with one on each line. Used in place of the search")
    args = parser.parse_args()
    if args.command == "holds":
        cuts, duration = cuts_of(args.file, args.threshold, args.cuts)
        warn_cuts(cuts, duration, args.cuts)
        lines = spoken(args.lines, args.line, duration)
        rows = measure_holds(lines, cuts, duration, find_silences(args.voice, args.level) if args.voice else None)
        for row in rows:
            mark = "KEY" if row["key"] else "   "
            print(f"{show(row['stop'])}  {mark}  cut after {row['cut']:.2f} s, next line after {row['quiet']:.2f} s, "
                  f"longest quiet shot {row['room']:.2f} s  {row['text'][:48]}")
        guessed = sum(not row["heard"] for row in rows)
        if guessed:
            print(f"{guessed} of {len(rows)} lines are timed from the caption or the sheet. Captions often stay after the voice, so the real hold may be longer.")
        report(sorted(check_holds(rows, args.key) + check_starts(lines, cuts)))
    elif args.command == "sheet":
        rows = load(args.file)
        length = max(row["end"] for row in rows)
        print(f"{len(shots_of(rows))} shots, {show(length)} long." + ("" if args.target is None else
              f" The plan is {show(args.target)}, so {abs(args.target - length):.1f} s are " + ("left." if length <= args.target else "too much. Take out a beat.")))
        report(check_sheet(rows, args.after, args.speed))
    else:
        cuts, duration = cuts_of(args.file, args.threshold, args.cuts)
        warn_cuts(cuts, duration, args.cuts)
        shots, flags = check_cut(cuts, duration, args.short)
        if args.list:
            for start, length in shots:
                print(f"{show(start)}  {length:.2f} s")
        print(f"{len(shots)} shots, average {sum(length for _, length in shots) / len(shots):.1f} s. "
              "Soft transitions and flashes can be miscounted.")
        for start, end, count, average, middle, longest in by_part(shots, args.split, sum(length for _, length in shots)) if args.split else []:
            print(f"{show(start)} to {show(end)}: {count} shots, average {average:.1f} s, middle {middle:.1f} s, longest {longest:.1f} s")
        report(sorted(flags + check_stills(scan(args.file))))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
