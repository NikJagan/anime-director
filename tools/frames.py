"""Put pictures, shots or joins on one numbered sheet, so everybody looks at the same thing. Local only. Needs FFmpeg."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import functools
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

import beats
import studio

INK, CUT, WHITE = (19, 16, 29), (246, 184, 60), (255, 255, 255)  # Sheet and number box, the line at a cut, the numbers.
GREY = (74, 72, 84)  # A shot nobody has drawn yet.
PICTURES = {".png", ".jpg", ".jpeg", ".webp"}
NEAR = 6  # Frames looked at on each side of a cut.
STILL = 0.35  # Average change, out of 255, below which two frames look the same.
MOST = 600  # Pictures in one go.


def arc(x, y, rx, ry, start, stop, steps=16):
    turns = [math.radians(start + (stop - start) * step / steps) for step in range(steps + 1)]
    return [(x + rx * math.cos(turn), y + ry * math.sin(turn)) for turn in turns]


# Width and strokes of each sign in a box 1.4 high. Drawn here, so no font has to be installed.
SIGNS = {
    "0": (0.95, [arc(.47, .7, .33, .56, 0, 360)]),
    "1": (0.72, [[(.12, .42), (.44, .15), (.44, 1.26)]]),
    "2": (0.95, [[*arc(.47, .48, .34, .34, 180, 395), (.13, 1.25), (.85, 1.25)]]),
    "3": (0.95, [arc(.45, .43, .31, .29, 200, 450), arc(.45, .98, .36, .28, 270, 520)]),
    "4": (0.98, [[(.66, 1.27), (.66, .15), (.1, .93), (.9, .93)]]),
    "5": (0.95, [[(.8, .15), (.25, .15), (.18, .66), *arc(.46, .89, .35, .37, 235, 510)]]),
    "6": (0.95, [[(.72, .15), *arc(.6, .85, .46, .66, 255, 185)], arc(.47, .9, .33, .36, 0, 360)]),
    "7": (0.92, [[(.1, .15), (.82, .15), (.38, 1.27)]]),
    "8": (0.95, [arc(.47, .42, .29, .27, 0, 360), arc(.47, .97, .35, .29, 0, 360)]),
    "9": (0.95, [[(.22, 1.25), *arc(.34, .55, .46, .66, 75, 5)], arc(.47, .5, .33, .36, 0, 360)]),
    ":": (0.45, [[(.2, .48), (.2, .48)], [(.2, 1.1), (.2, 1.1)]]),
    ".": (0.45, [[(.2, 1.2), (.2, 1.2)]]),
}


def distance(x, y, one, two):
    (ax, ay), (bx, by) = one, two
    dx, dy = bx - ax, by - ay
    along = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy))) if dx or dy else 0
    return math.hypot(x - ax - along * dx, y - ay - along * dy)


@functools.lru_cache(maxsize=None)
def sign(char, high):
    """One sign as its width and how much of each pixel it covers, row by row."""
    wide, strokes = SIGNS[char]
    scale = high / 1.4
    width = math.ceil(wide * scale)
    half = (.15 if char in ":." else .115) * scale
    parts = [pair for stroke in strokes for pair in zip(stroke, stroke[1:])]
    return width, [max(0.0, min(1.0, half + .5 - scale * min(
        distance((x + .5) / scale, (y + .5) / scale, *pair) for pair in parts))) for y in range(high) for x in range(width)]


class Sheet:
    def __init__(self, width, height, colour=INK):
        self.width, self.height, self.data = width, height, bytearray(bytes(colour) * (width * height))

    def paste(self, x, y, width, height, pixels):
        for row in range(height):
            start = ((y + row) * self.width + x) * 3
            self.data[start:start + width * 3] = pixels[row * width * 3:(row + 1) * width * 3]

    def fill(self, x, y, width, height, colour):
        self.paste(x, y, width, height, bytes(colour) * (width * height))

    def label(self, x, y, text, high):
        """White numbers on a dark box. The box is 48 by 42 on a panel 960 wide."""
        size = round(high * 22 / 42)
        signs = [sign(char, size) for char in text]
        inside = sum(width for width, _ in signs)
        wide = max(round(high * 48 / 42), inside + round(high * .6))
        self.fill(x, y, wide, high, INK)
        left, top = x + (wide - inside) // 2, y + (high - size) // 2
        for width, cover in signs:
            for place, share in enumerate(cover):
                if share:
                    start = ((top + place // width) * self.width + left + place % width) * 3
                    self.data[start:start + 3] = bytes(round(dark + (light - dark) * share) for dark, light in zip(INK, WHITE))
            left += width

    def save(self, path):
        run(["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{self.width}x{self.height}", "-i", "-",
             "-frames:v", "1", "-q:v", "2", "-y", str(path)], bytes(self.data))
        return path


def run(options, data=None):
    try:
        done = subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-threads", "2", *options], input=data, capture_output=True)
    except FileNotFoundError:
        beats.need_ffmpeg()
        raise
    if done.returncode:
        raise ValueError("FFmpeg stopped. " + done.stderr.decode("utf-8", "replace").strip()[-300:])
    return done.stdout


def look(path):
    """Width, height and frames a second, as shown on screen."""
    beats.need_file(path)
    try:
        done = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-of", "json", "-show_entries",
                               "stream=width,height,avg_frame_rate:stream_side_data=rotation", str(path)], capture_output=True, text=True)
    except FileNotFoundError:
        beats.need_ffmpeg()
        raise
    streams = None if done.returncode else json.loads(done.stdout or "{}").get("streams")
    if not streams:
        raise ValueError("FFmpeg found no picture in " + str(path))
    width, height = streams[0]["width"], streams[0]["height"]
    if any(round(float(item.get("rotation", 0))) % 180 for item in streams[0].get("side_data_list", [])):
        width, height = height, width
    top, _, bottom = streams[0].get("avg_frame_rate", "25/1").partition("/")
    return width, height, float(top) / float(bottom or 1) if float(top) and float(bottom or 1) else 25.0


def grab(path, width, height, at=None, count=1, whole=False, rate=None):
    """Frames in a row from one moment, scaled to fill the panel, or whole with bars around it. Never stretched.

    Takes the frame nearest that moment, so a time read off a sheet always leads back to the same frame."""
    seek = [] if at is None else ["-ss", f"{max(at - .5 / (rate or look(path)[2]), 0):.6f}"]
    shape = (f"decrease:flags=lanczos,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=0x{bytes(INK).hex()}" if whole else
             f"increase:flags=lanczos,crop={width}:{height}")
    data = run([*seek, "-i", str(path), "-an", "-frames:v", str(count), "-vf",
                f"scale={width}:{height}:force_original_aspect_ratio={shape},setsar=1,setpts=PTS-STARTPTS",
                "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    size = width * height * 3
    frames = [data[start:start + size] for start in range(0, len(data) - size + 1, size)]
    if not frames:
        raise ValueError(f"There is no picture at {beats.show(at or 0)} in {path}")
    return frames


def outside(path):
    path = Path(path).expanduser().resolve()
    if path == studio.ROOT or studio.ROOT in path.parents:
        raise ValueError("Save pictures outside this toolkit, for example in your film's folder.")
    return path


def fresh(path):
    if path.exists():
        raise ValueError(f"{path} already exists. Choose a new name, so the earlier version stays.")
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def source(text):
    """A picture, or one moment of a video written as take.mp4@3.25"""
    path, at = Path(text), None
    if not path.is_file() and "@" in str(text):
        name, _, moment = str(text).rpartition("@")
        try:
            path, at = Path(name), beats.clock(moment)
        except ValueError:
            raise ValueError(f"Write a moment as take.mp4@3.25, not {text}") from None
    if not path.is_file():
        raise ValueError(f"There is no file {path}")
    if at is None and path.suffix.lower() not in PICTURES:
        raise ValueError(f"Say which moment of {path.name} to use, for example {path.name}@3.25")
    return path, at


def places(count, columns, rows, width, ratio):
    """Cells in reading order as x, y, width, height. A row with fewer panels gets larger ones."""
    rows = rows or [min(columns, count - start) for start in range(0, count, columns)]
    if not columns or min(rows) < 1 or sum(rows) != count:
        raise ValueError(f"The rows add up to {sum(rows)}, and there are {count} pictures.")
    full = rows if len(set(rows[:-1])) > 1 or rows[-1] > columns else [columns] * len(rows)
    cells, top = [], 0
    for held, across in zip(rows, full):
        wide = width // across
        high = round(wide * ratio[1] / ratio[0])
        cells += [(number * wide, top, wide, high) for number in range(held)]
        top += high
    return cells, top


def board(target, pictures, columns=2, rows=None, width=1920, ratio=(16, 9), fit=None):
    """The numbered reference board: finished pictures in reading order, a number in each corner, nothing else.

    With fit, dark bars fill the sheet out to that shape, for a video model that takes one start picture."""
    target, items = fresh(outside(target)), [source(item) for item in pictures]
    note = fresh(target.with_suffix(".json"))
    if target.suffix.lower() not in PICTURES - {".webp"}:
        raise ValueError("Save the board as .png or .jpg")
    if len(items) > 99:
        raise ValueError("Use at most 99 pictures.")
    cells, height = places(len(items), columns, rows, width, ratio)
    if fit:
        whole = round(width * fit[1] / fit[0])
        grid = min(width, math.floor(width * whole / height))
        grid -= grid % math.lcm(*(rows or [columns]), 2)
        cells, high = places(len(items), columns, rows, grid, ratio)
        cells, height = [(x + (width - grid) // 2, y + (whole - high) // 2, *size) for x, y, *size in cells], whole
    sheet, record = Sheet(width, height), []
    for number, ((path, at), (x, y, wide, high)) in enumerate(zip(items, cells), 1):
        edge = max(1, round(wide / 480))
        inner_wide, inner_high = wide - 2 * edge, high - 2 * edge
        real_wide, real_high, rate = look(path)
        sheet.paste(x + edge, y + edge, inner_wide, inner_high, grab(path, inner_wide, inner_high, at, rate=rate)[0])
        sheet.label(x + edge, y + edge, str(number), max(20, round(wide * 42 / 960)))
        kept = min(real_wide / real_high, ratio[0] / ratio[1]) / max(real_wide / real_high, ratio[0] / ratio[1])
        larger = max(inner_wide / real_wide, inner_high / real_high)
        with path.open("rb") as handle:
            digest = hashlib.file_digest(handle, "sha256").hexdigest()
        record.append({"panel": number, "file": str(path), "at": at, "sha256": digest, "cropped_percent": round(100 * (1 - kept), 1), "enlarged": round(larger, 2)})
    sheet.save(target)
    note.write_text(json.dumps({"board": target.name, "size": [width, height], "columns": columns, "rows": rows,
                                "ratio": list(ratio), "fit": fit and list(fit), "panels": record}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return target, record


def still(moment, target):
    """One clean frame at full size, to look at a face or a hand, or to use as a reference picture."""
    target = fresh(outside(target))
    if target.suffix.lower() not in PICTURES - {".webp"}:
        raise ValueError("Save the frame as .png or .jpg")
    path, at = source(moment)
    if at is None:
        raise ValueError(f"{path.name} is a picture already. Give one moment of a video, such as take.mp4@3.25")
    wide, high, rate = look(path)
    sheet = Sheet(wide, high)
    sheet.paste(0, 0, wide, high, grab(path, wide, high, at, rate=rate)[0])
    return sheet.save(target)


def pages(folder, name, groups, draw):
    """Save every page, or none, so a check that stops halfway never looks finished."""
    folder = outside(folder)
    targets = [folder / f"{name}-{number:02}.jpg" for number in range(1, len(groups) + 1)]
    for target in targets:
        fresh(target)
    try:
        return [draw(group).save(target) for group, target in zip(groups, targets)]
    except BaseException:
        for target in targets:
            target.unlink(missing_ok=True)
        raise


def shots(path, folder, every=None, listed=None, threshold=.25, start=0.0, end=None, each=False):
    """One frame from the middle of each shot, one every few seconds, or every single frame of a stretch."""
    wide, high, rate = look(path)
    columns = 3 if wide >= high else 6
    width = 1920 // columns - 4
    height = round(width * high / wide)
    rows = max(1, 2000 // (height + 4))
    film = beats.scan(path)
    end = min(film.end, film.end if end is None else end)
    if each:
        times = [(when, when) for when in film.times if start - .5 / rate <= when < end]
    elif every:
        times = [(start + step * every,) * 2 for step in range(math.ceil((end - start) / every - 1e-6))]
    else:
        cuts, _ = beats.cuts_of(path, threshold, listed)
        beats.warn_cuts(cuts, film.end, listed)
        edges = [0.0, *[cut for cut in cuts if 0 < cut < film.end], film.end]
        times = [(left, (left + right) / 2) for left, right in zip(edges, edges[1:]) if right > start and left < end]
    if not times:
        raise ValueError(f"There is nothing between {beats.show(start)} and {beats.show(end)}. The picture ends at {beats.show(film.end)}.")
    if len(times) > MOST:
        raise ValueError(f"That makes {len(times)} pictures. Choose a shorter stretch with --from and --to, or a larger --every.")
    times = [(number, (when, min(middle, film.times[-1]))) for number, (when, middle) in enumerate(times, 1)]

    def draw(group):
        sheet = Sheet(1920, math.ceil(len(group) / columns) * (height + 4))
        with ThreadPoolExecutor(4) as pool:
            frames = list(pool.map(lambda item: grab(path, width, height, item[1][1], rate=rate)[0], group))
        for place, ((number, (start, _)), frame) in enumerate(zip(group, frames)):
            x, y = place % columns * (width + 4) + 2, place // columns * (height + 4) + 2
            sheet.paste(x, y, width, height, frame)
            sheet.label(x, y, str(number), 30)
            sheet.label(x, y + height - 24, beats.show(start), 24)
        return sheet
    size = columns * rows
    return pages(folder, "shots", [times[start:start + size] for start in range(0, len(times), size)], draw), times


def change(one, two):
    """Average difference between two frames, from every sixth pixel."""
    one, two = one[1::18], two[1::18]
    return sum(abs(a - b) for a, b in zip(one, two)) / len(one)


def nearest(cuts, moment):
    """The cut somebody means by a time from memory. More than a second away it is another cut, so take the time itself."""
    cut = min(cuts, key=lambda cut: abs(cut - moment), default=math.inf)
    return cut if abs(cut - moment) <= 1 else moment


def joins(path, folder, at=None, listed=None, threshold=.25, large=False):
    """The frames on both sides of every cut. Yellow marks the cut."""
    cuts, length = beats.cuts_of(path, threshold, listed)
    cuts = [cut for cut in cuts if 0 < cut < length]
    if at:
        cuts = [nearest(cuts, moment) for moment in at]
    elif cuts:
        beats.warn_cuts(cuts, length, listed)
    if not cuts:
        raise ValueError("No cuts found. If you can see some, give their times, such as --cuts 0:02.1,0:05.4")
    wide, high, rate = look(path)
    columns = 2 if large else 4
    width = 1920 // columns - 4
    height = round(width * high / wide)
    rows = max(1, 2000 // (height + 4))

    def around(cut):
        before = min(NEAR, round(cut * rate))
        frames = grab(path, width, height, cut - before / rate, before + NEAR, rate=rate)
        old, new = frames[:before], frames[before:]
        if not old or not new:
            raise ValueError(f"There is no picture on both sides of {beats.show(cut)}")
        frozen = [len(side) == NEAR and all(change(a, b) < STILL for a, b in zip(side, side[1:])) for side in (old, new)]
        return ([old[-1], new[0]] if large else [old[0], old[-1], new[0], new[-1]]), frozen
    with ThreadPoolExecutor(4) as pool:
        found = list(zip(range(1, len(cuts) + 1), cuts, pool.map(around, cuts)))

    def draw(group):
        sheet = Sheet(1920, len(group) * (height + 4))
        for row, (number, cut, (frames, _)) in enumerate(group):
            y = row * (height + 4) + 2
            for place, frame in enumerate(frames):
                sheet.paste(place * (width + 4) + 2, y, width, height, frame)
            sheet.fill(956, y, 8, height, CUT)
            sheet.label(2, y, str(number), 30)
            sheet.label(columns // 2 * (width + 4) + 6, y, beats.show(cut), 24)
        return sheet
    return pages(folder, "joins", [found[start:start + rows] for start in range(0, len(found), rows)], draw), [
        (number, cut, frozen) for number, cut, (_, frozen) in found]


def subtitle(when):
    whole = round(when * 1000)
    return f"{whole // 3600000:02}:{whole // 60000 % 60:02}:{whole // 1000 % 60:02},{whole % 1000:03}"


def reel(sheet, pictures, target, voice=None, music=None, ratio=(16, 9), rate=24):
    """A rough reel: every shot of the beat sheet at its planned length, with your own voice and any song.

    A shot takes the picture that carries its name. A shot without one is a grey card, which is enough to judge time."""
    target = fresh(outside(target))
    if target.suffix.lower() != ".mp4":
        raise ValueError("Save the reel as .mp4")
    words = fresh(target.with_suffix(".srt"))
    rows, folder = beats.load(sheet), Path(pictures)
    shots = beats.shots_of(rows)
    if not shots:
        raise ValueError("Give every shot a name in the shot column of the beat sheet.")
    if not folder.is_dir():
        raise ValueError(f"There is no folder {folder}. Make it, even if it stays empty. A shot without a picture becomes a grey card.")
    for sound in filter(None, (voice, music)):
        beats.need_file(sound)
    found = {path.stem.casefold(): path for path in sorted(folder.iterdir()) if path.suffix.lower() in PICTURES}
    wide, high = (1280, 1280 * ratio[1] / ratio[0]) if ratio[0] >= ratio[1] else (1280 * ratio[0] / ratio[1], 1280)
    wide, high = round(wide / 2) * 2, round(high / 2) * 2
    zero = shots[0][1]
    edges = [round((start - zero) * rate) for _, start, _ in shots] + [round((max(row["end"] for row in rows) - zero) * rate)]
    made, texts = [], []
    for row in rows:
        text = row["text"] and (f"{row['who']}: {row['text']}" if row["who"] else row["text"]) or (f"({row['note']})" if row["note"] else "")
        if text and row["end"] > zero:
            texts.append(f"{len(texts) + 1}\n{subtitle(max(row['start'] - zero, 0))} --> {subtitle(row['end'] - zero)}\n{text}\n")
    with tempfile.TemporaryDirectory() as temp:
        listed = ["ffconcat version 1.0"]
        for number, ((name, _, _), first, last) in enumerate(zip(shots, edges, edges[1:]), 1):
            if last <= first:
                raise ValueError(f"Shot {name} has no time of its own. Check the start times in the sheet.")
            picture, small = found.get(name.casefold()), round(min(wide, high) / 18)
            card = Sheet(wide, high, INK if picture else GREY)
            if picture:
                card.paste(0, 0, wide, high, grab(picture, wide, high, whole=True)[0])
            card.label(0, 0, str(number), small * 2)
            card.label(0, high - small, f"{(last - first) / rate:.1f}", small)
            card.save(Path(temp) / f"{number}.png")
            listed += [f"file {number}.png", f"duration {(last - first) / rate:.6f}"]
            made.append((number, name, first / rate, (last - first) / rate, picture))
        listed.append(f"file {len(shots)}.png")  # FFmpeg forgets the last length without this.
        (Path(temp) / "list.txt").write_text("\n".join(listed) + "\n", encoding="utf-8")
        words.write_text("\n".join(texts), encoding="utf-8")
        inputs, extra = ["-f", "concat", "-i", str(Path(temp) / "list.txt")], []
        if texts:
            inputs, extra = [*inputs, "-i", str(words)], ["-map", "1:s", "-c:s", "mov_text", "-disposition:s:0", "default"]
        first = 2 if texts else 1
        for sound in filter(None, (voice, music)):
            inputs += ["-i", str(sound)]
        if voice and music:
            extra += ["-filter_complex", f"[{first + 1}:a]volume=0.35[low];[{first}:a][low]amix=inputs=2:duration=longest:normalize=0[out]", "-map", "[out]", "-c:a", "aac"]
        elif voice or music:
            extra += ["-map", f"{first}:a", "-c:a", "aac"]
        try:
            run([*inputs, "-map", "0:v", *extra, "-vf", f"fps={rate},format=yuv420p", "-c:v", "libx264", "-t", f"{edges[-1] / rate:.6f}", str(target)])
        except ValueError as trouble:  # A broken sound file. Leave nothing that blocks the next try.
            for part in (target, words):
                part.unlink(missing_ok=True)
            if "matches no streams" in str(trouble):
                raise ValueError("There is no sound in the file for --voice or --music.") from None
            raise
    return target, made


def shape(text):
    try:
        wide, high = (float(part) for part in text.split(":"))
        if wide > 0 and high > 0:
            return wide, high
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("write it as 16:9 or 9:16")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_subparsers(dest="command", required=True)
    item = command.add_parser("board", help="Build the numbered reference board from finished pictures, in reading order")
    item.add_argument("target", help="New .png or .jpg file outside the toolkit")
    item.add_argument("pictures", nargs="+", help="Pictures in order, or a moment of a video such as take.mp4@3.25")
    item.add_argument("--columns", type=int, default=2, help="Panels across (default 2)")
    item.add_argument("--rows", type=int, nargs="+", help="Panels in each row, for example 3 2 3. A row with fewer panels gets larger ones")
    item.add_argument("--width", type=int, default=1920)
    item.add_argument("--ratio", type=shape, default=(16, 9), help="Shape of each panel, for example 16:9 or 9:16")
    item.add_argument("--fit", type=shape, help="Add dark bars until the whole sheet has this shape, for use as a start picture")
    item = command.add_parser("reel", help="Play the boards, or grey cards, at the lengths in your beat sheet, before anyone draws")
    item.add_argument("beats", help="The beats.csv of the scene")
    item.add_argument("pictures", help="Folder with one picture for each shot, named after it, such as 3.png. It may be empty")
    item.add_argument("target", help="New .mp4 file outside the toolkit")
    item.add_argument("--voice", help="You reading the lines. A phone recording is fine")
    item.add_argument("--music", help="Any song that shows where the music should go")
    item.add_argument("--ratio", type=shape, default=(16, 9), help="Shape of the film, for example 16:9 or 9:16")
    item = command.add_parser("still", help="Save one clean frame at full size, for a close look or as a reference picture")
    item.add_argument("moment", help="Such as take.mp4@3.25")
    item.add_argument("target", help="New .png or .jpg file outside the toolkit")
    for name, help_text in (("shots", "One frame from every shot, for checking drawing, costume, place and light"),
                            ("joins", "The frames on both sides of every cut, for checking transitions")):
        item = command.add_parser(name, help=help_text)
        item.add_argument("film")
        item.add_argument("folder", help="New folder outside the toolkit")
        item.add_argument("--cuts", help="Cut times you checked by eye, such as 0:02.1,0:05.4, or a text file with one on each line. Used in place of the search")
        item.add_argument("--threshold", type=float, default=.25, help="Scene change sensitivity, lower finds more cuts")
        if name == "shots":
            item.add_argument("--every", type=float, help="Take one frame every so many seconds instead")
            item.add_argument("--all", action="store_true", help="Take every single frame. Add --from and --to")
            item.add_argument("--from", dest="start", type=beats.clock, default=0.0, metavar="TIME", help="Start here")
            item.add_argument("--to", dest="end", type=beats.clock, metavar="TIME", help="Stop here")
        else:
            item.add_argument("--at", type=beats.clock, nargs="+", help="Only the cuts nearest these times")
            item.add_argument("--large", action="store_true", help="Only the last and first frame, twice as wide")
    args = parser.parse_args()
    if args.command == "board":
        target, record = board(args.target, args.pictures, args.columns, args.rows, args.width, args.ratio, args.fit)
        for row in record:
            lost = f"  {row['cropped_percent']:.0f}% cut off to fit. Check faces, hands and exits." if row["cropped_percent"] >= 2 else ""
            lost += f"  Made {row['enlarged']:.1f} times larger, which thickens the lines." if row["enlarged"] > 1.1 else ""
            print(f"{row['panel']:>2}  {Path(row['file']).name}" + (f" at {beats.show(row['at'])}" if row["at"] is not None else "") + lost)
        print(f"{target}\nThe list of panels is saved beside it as {target.with_suffix('.json').name}. Open the board at the size you will send it, "
              "and check each number against the prompt.")
        return
    if args.command == "still":
        print(f"{still(args.moment, args.target)}\nA clean copy of that frame. Check it for subtitles, blur and a broken hand before you use it as a reference.")
        return
    if args.command == "reel":
        target, made = reel(args.beats, args.pictures, args.target, args.voice, args.music, args.ratio)
        for number, name, start, length, picture in made:
            print(f"{number:>2}  {beats.show(start)}  {length:.1f} s  shot {name}" + ("" if picture else "  grey card, no picture yet"))
        print(f"{target}\n{beats.show(sum(row[3] for row in made))} long. Turn the subtitles on, and watch it with sound at normal speed. "
              "Change the times in the beat sheet until it feels right. Then play it once to somebody who knows nothing about it and ask only: what happened? "
              "What they missed needs more time or a clearer picture. Draw after that.")
        return
    if args.command == "shots":
        if args.every is not None and args.every <= 0:
            raise ValueError("--every needs a number above zero")
        made, times = shots(args.film, args.folder, args.every, args.cuts, args.threshold, args.start, args.end, args.all)
        print(f"{len(times)} frames. " + ("The time on each is where it was taken." if args.every or args.all else
              "Each is the middle of a shot. The time is where the shot starts. A fault can sit between two of these. Look at fast movement with --from, --to and --all."))
        for when, text in beats.check_stills(beats.scan(args.film)):
            print(f"{beats.show(when)}  {text}")
    else:
        made, found = joins(args.film, args.folder, args.at, args.cuts, args.threshold, args.large)
        for place, (number, cut, (old, new)) in enumerate(found):
            quiet = " and ".join(name for name, frozen in (("before", old), ("after", new)) if frozen)
            asked = args.at[place] if args.at else cut
            print(f"{number:>2}  {beats.show(cut)}" + (f"  nothing moves in the {NEAR} frames {quiet} the cut" if quiet else "")
                  + (f"  The nearest cut to {beats.show(asked)}. If you mean that exact moment, add --cuts {beats.show(asked)}" if abs(asked - cut) > .05 else ""))
        if args.at and any(cut in args.at for _, cut, _ in found) and not args.cuts:
            print("A time with no cut near it is shown as you wrote it.")
        print("Each row is one cut. Yellow marks it. " + ("Left is the last frame, right is the first." if args.large else
              f"On its left are the frame {NEAR} back and the last one, on its right the first one and the {NEAR}th."))
    for path in made:
        print(path)
    print("Fast movement can look like a cut, and a soft change can be missed. These are stills. Watch the film at normal speed before you decide.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
