"""Measure the sound of a clip or a finished cut. Points to places to listen to. It can't judge acting, jokes or weight."""
import argparse
import array
from concurrent.futures import ThreadPoolExecutor
import itertools
import math
from pathlib import Path
import re
import statistics
import subprocess
import sys

import beats
import frames

RATE, SLICE = 16000, 320  # 20 ms
LIMITS = {"loudness": -16.0, "peak": -1.5, "jump": 6.0, "voice": 4.0, "fold": 3.0, "dip": 8.0, "copy": 8.0}
ROW, ALL = 60, (96, 93, 110)  # Seconds in one row of the map, and the grey for all sound together.


def ffmpeg(path, chain, *tail, binary=False):
    done = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af", chain, *(tail or ("-f", "null", "-"))],
                          capture_output=True)
    if done.returncode:
        raise ValueError(f"No readable sound in {path}")
    return done.stdout if binary else done.stderr.decode("utf-8", "replace")


def loudness(path, before=""):
    text = ffmpeg(path, before + "ebur128=peak=true")
    threes = [(float(when), float(level)) for when, level in re.findall(r"t:\s*([\d.]+)\s.*?S:\s*(-?[\d.]+)", text)]
    text = text[text.rindex("Summary:"):]

    def number(pattern):
        found = re.search(pattern, text)
        return float(found.group(1)) if found else -math.inf
    return {"loudness": number(r"I:\s+(-?[\d.]+|-inf) LUFS"), "range": number(r"LRA:\s+(-?[\d.]+) LU"),
            "peak": number(r"Peak:\s+(-?[\d.]+|-inf) dBFS"), "threes": threes}


def weakest(whole, phone):
    """Where a phone speaker loses most, among the loud parts: how much goes, and when those three seconds start."""
    loud = max((level for _, level in whole["threes"]), default=0)
    return max(((level - small, max(when - 3, 0)) for (when, level), (_, small) in zip(whole["threes"], phone["threes"])
                if when >= 3 and level > loud - 10), default=None)


def quiet(path, level, shortest):
    text = ffmpeg(path, f"silencedetect=n={level}dB:d={shortest}")
    starts = [max(float(item), 0) for item in re.findall(r"silence_start: (-?[\d.]+)", text)]
    ends = [float(item) for item in re.findall(r"silence_end: (-?[\d.]+)", text)]
    return list(zip(starts, ends + [math.inf] * (len(starts) - len(ends))))


def levels(path):
    """Level of every 20 ms in dB."""
    data = array.array("h", ffmpeg(path, "anull", "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-", binary=True))
    found = []
    for index in range(0, len(data) - SLICE + 1, SLICE):
        power = sum(one * one for one in data[index:index + SLICE]) / SLICE
        found.append(10 * math.log10(max(power, 1e-3) / 32768 ** 2))
    return found


def floor(part):
    return sorted(part)[len(part) // 10]


def jumps(heard, cuts, limit):
    """Cuts where the background changes level, comparing the quietest tenth of the second on each side.

    A pause in the talk does that too, so the sound right beside the cut has to change with it."""
    found, second = [], RATE // SLICE
    for cut in cuts:
        middle = round(cut * second)
        before, after = heard[max(middle - second, 0):middle], heard[middle:middle + second]
        if min(len(before), len(after)) > second // 5:
            size, beside = floor(after) - floor(before), statistics.median(after[1:9]) - statistics.median(before[-9:-1])
            if abs(size) > limit and size * beside > 0 and abs(beside) > limit / 2:
                found.append((cut, size))
    return found


def clicks(path, least=22, rate=24000, step=120):
    """Sounds of a few thousandths of a second that stand far above both sides. Often a cut made in the middle of a sound."""
    data = array.array("h", ffmpeg(path, "highpass=f=4000,highpass=f=4000", "-ac", "1", "-ar", str(rate), "-f", "s16le", "-", binary=True))
    heard = [10 * math.log10(max(sum(one * one for one in data[start:start + step]) / step, 1e-3) / 32768 ** 2) for start in range(0, len(data) - step + 1, step)]
    found = []
    for place in range(10, len(heard) - 11):
        if heard[place] > -55 and heard[place] == max(heard[place - 6:place + 7]):
            if heard[place] - max(statistics.median(heard[place - 10:place - 2]), statistics.median(heard[place + 3:place + 11])) >= least:
                if not found or place * step / rate - found[-1] > 0.3:
                    found.append(place * step / rate)
    return found


def twice(path, rate=2500, piece=1000, step=500, near=1000, reach=15000, least=.45):
    """Where the same recording is heard a second time within six seconds, also faintly under other sound.

    Music hides a faint voice below 1,300 Hz, so only 1,300 to 3,700 Hz is compared. Every fifth of a second, 0.4 seconds of sound are
    laid over all that follows. Each sample becomes 16 bits of one very long number, and a few multiplications do the whole comparison.
    Returns start, end, distance, how alike (0 to 1) and how many dB louder the first one is."""
    data = array.array("f", ffmpeg(path, "aformat=channel_layouts=mono,highpass=f=1300,lowpass=f=3700,aeval=val(0)*cos(2*PI*2500*t)|val(0)*sin(2*PI*2500*t):c=stereo",
                                   "-ar", str(rate), "-f", "f32" + ("le" if sys.byteorder == "little" else "be"), "-", binary=True))
    waves, half = (data[0::2], data[1::2]), piece // 2
    total = list(itertools.accumulate((one * one + two * two for one, two in zip(*waves)), initial=0.0))
    size = len(total) - 1
    # Bring every moment to the same strength, so a loud word and its faint copy look alike. No sum can then pass 15 bits.
    scale = [3 / math.sqrt(max((total[min(place + half, size)] - total[max(place - half, 0)]) / piece, 1e-10)) for place in range(size)]
    even = [[round(one * by) for one, by in zip(wave, scale)] for wave in waves]
    power = list(itertools.accumulate((one * one + two * two for one, two in zip(*even)), initial=0))

    def packed(values):
        row = array.array("H", [one + 2 ** 15 for one in values])
        if sys.byteorder == "big":
            row.byteswap()
        return row.tobytes()

    def lift(many):
        return int.from_bytes(b"\0\x80" * many, "little")

    def number(text, start, end):
        return int.from_bytes(text[2 * start:2 * end], "little") - lift(end - start)

    def read(value, many):
        row = array.array("H", (value + lift(many)).to_bytes(2 * many, "little")[2 * (piece - 1):2 * (many - piece + 1)])
        if sys.byteorder == "big":
            row.byteswap()
        return row
    forward, backward, found = [packed(wave) for wave in even], [packed(reversed(wave)) for wave in even], []
    for start in range(0, size - piece - near + 1, step):
        loud, own, end = total[start + piece] - total[start], power[start + piece] - power[start], min(start + near + reach + piece, size)
        if loud / piece < 1e-8:
            continue
        one, two = (number(text, start + near, end) for text in forward)
        three, four = (number(text, size - start - piece, size - start) for text in backward)
        first, many = three * (one + two), end - start - near + piece - 1
        both = read(first - two * (three - four), many), read(first - one * (three + four), many)
        if max(max(row) - 2 ** 15 for row in both) < .4 * least * own and min(min(row) - 2 ** 15 for row in both) > -.4 * least * own:
            continue  # Nothing comes near.
        alike = [((one - 2 ** 15) ** 2 + (two - 2 ** 15) ** 2) / max(after - before, 1) for one, two, before, after in
                 zip(*both, itertools.islice(power, start + near, None), itertools.islice(power, start + near + piece, None))]
        for _ in range(2):
            best = max(alike)
            if best < least ** 2 * own:
                break
            at = alike.index(best)
            there = total[start + near + at + piece] - total[start + near + at]
            found.append((start / rate, (near + at) / rate, math.sqrt(best / own), 10 * math.log10(max(loud, 1e-12) / max(there, 1e-12))))
            for place in range(max(at - 50, 0), min(at + 50, len(alike))):
                alike[place] = 0
    groups = []
    for one in found:  # The same distance a moment later is still the same sound.
        for group in groups:
            if abs(group[-1][1] - one[1]) < .003 and one[0] - group[-1][0] < .45:
                group.append(one)
                break
        else:
            groups.append([one])
    return [(group[0][0], group[-1][0] + piece / rate, statistics.median(one[1] for one in group), max(one[2] for one in group),
             statistics.mean(one[3] for one in group)) for group in groups if len(group) > 1]


def copies(found, least=LIMITS["copy"]):
    """Splits what twice() found. A much quieter copy is mostly a voice left in the music or in a clip. An equally loud one is mostly music that repeats."""
    faint, same = [], []
    for start, end, later, _, louder in found:
        if abs(louder) >= least:
            loud, copy = (start, start + later) if louder > 0 else (start + later, start)
            faint.append((copy, copy + end - start, loud, abs(louder)))
    for start, end, later, _, louder in found:
        if abs(louder) < least and not any(low < end + move and start + move < high for low, high, *_ in faint for move in (0, later)):
            same.append((start, start + later))
    return sorted(faint), sorted(same)


def begins(heard, when, reach=.5):
    """Where the sharpest rise near this moment starts, where it is steepest, and how far it stands above the quarter second before.

    A whoosh grows, and a swing leads into a blow. So walk back from the steepest place to where the sound leaves the calm before it."""
    second, best = RATE // SLICE, (0, 0)
    for place in range(max(round((when - reach) * second), 1), min(round((when + reach) * second), len(heard))):
        before = heard[max(place - second // 4, 0):place]
        best = max(best, (heard[place] - 10 * math.log10(max(sum(10 ** (one / 10) for one in before) / len(before), 1e-9)), place))
    if best[0] < 6:
        return None
    place = best[1]
    calm = statistics.median(heard[max(place - second // 2, 0):max(place - second // 5, 1)])
    while place > 1 and heard[place - 1] > calm + 3 and heard[place - 1] < heard[place] + 1:
        place -= 1
    return place / second, best[1] / second, best[0]


def talking(voice):
    """The level above which a voice track holds speech. An empty track has none."""
    return max(max(voice, default=-90) - 25, -60)


def under(voice, rest, limit):
    """Moments where speech is less than the limit above everything else."""
    speaking, found = talking(voice), []
    for index in range(0, min(len(voice), len(rest)) - 24, 25):  # Half a second at a time
        said = [one for one in voice[index:index + 25] if one > speaking]
        if len(said) > 12:
            gap = sum(said) / len(said) - sum(rest[index:index + 25]) / 25
            if gap < limit:
                found.append((index / 50, gap))
    return found


def played(heard):
    """Where a music track can be heard, in seconds. Gaps under half a second count as part of it."""
    second, limit, spans = RATE // SLICE, max(max(heard, default=-90) - 40, -60), []
    for index, level in enumerate(heard):
        if level > limit:
            if spans and index - spans[-1][1] <= second // 2:
                spans[-1][1] = index + 1
            else:
                spans.append([index, index + 1])
    return [(start / second, end / second) for start, end in spans if end - start >= second // 2]


def dips(heard, deep=LIMITS["dip"]):
    """Places where music falls for a second or more and is back within six: when, how long, how far."""
    second, total, found = RATE // SLICE, [0.0], []
    for level in heard:
        total.append(total[-1] + 10 ** (level / 10))

    def mean(start):
        return 10 * math.log10(max((total[start + second] - total[start]) / second, 1e-12))
    index = 4 * second
    while index + second < len(heard):
        usual = 10 * math.log10(max((total[index] - total[index - 4 * second]) / (4 * second), 1e-12))
        if usual < -50 or usual - mean(index) < deep:
            index += 5
            continue
        end, low = index, mean(index)
        while end + second < len(heard) and end - index < 6 * second and mean(end) < usual - deep / 2:
            low, end = min(low, mean(end)), end + 5
        if end - index < 6 * second and end + second < len(heard):
            found.append((index / second, (end - index) / second + 1, usual - low))
        index = end + second
    return found


def planned(path, kind="music"):
    """The music or silence rows of a cue sheet: start, end, what it is and what it is for."""
    rows = [row for row in beats.table(path) if (row.get("kind") or "").strip().lower() == kind]
    if not rows and kind == "music":
        raise ValueError(f"No row in {path} has the kind music. Write down where it starts and stops first.")
    try:
        found = [(beats.clock(row["start"]), beats.clock(row["end"]), (row.get("sound") or "").strip(), (row.get("job") or "").strip()) for row in rows]
    except (KeyError, ValueError):
        raise ValueError(f"Every {kind} row in {path} needs a start and an end, such as 0:12.5") from None
    if any(end <= start for start, end, *_ in found):
        raise ValueError(f"A {kind} row in {path} ends before it starts.")
    return found


def against(cues, silences, spans, off=.5, tail=1.0):
    """Where the music really plays, held against the plan. Cues that touch count as one, because one song may fade into the next."""
    plan, found = [], []
    for start, end, *_ in sorted(cues):
        if plan and start - plan[-1][1] <= off:
            plan[-1][1] = max(plan[-1][1], end)
        else:
            plan.append([start, end])
    for start, end in plan:
        real = [span for span in spans if min(end, span[1]) - max(start, span[0]) > 0]
        if not real:
            found.append((start, f"Music is planned to {beats.show(end)} and none plays"))
            continue
        for wanted, heard, word, least in ((start, real[0][0], "starts", off), (end, real[-1][1], "stops", tail)):
            if abs(heard - wanted) > least:
                found.append((wanted, f"Music {word} {abs(heard - wanted):.1f} s {'late' if heard > wanted else 'early'}, at {beats.show(heard)}"))
        found.extend((one[1], f"Music stops and comes back at {beats.show(two[0])}. Nobody planned that") for one, two in zip(real, real[1:]))
    found.extend((start, f"Music plays to {beats.show(end)} and nobody planned it") for start, end in spans
                 if not any(min(end, high) - max(start, low) > 0 for low, high in plan))
    for start, end, *_ in silences:
        loud = sum(max(min(end, high) - max(start, low), 0) for low, high in spans)
        if loud > .3:
            found.append((start, f"Music plays for {loud:.1f} s of the silence you planned to {beats.show(end)}"))
    return sorted(found)


def draw_map(target, path, cuts, length, heard=(), music=(), cues=()):
    """The film as a row of pictures, a minute to a row. Under it all sound in grey, the music in yellow and the planned cues."""
    wide, high, rate = frames.look(path)
    tall = 160 if high > wide else round(160 * high / wide)
    across, scale, deep = round(tall * wide / high), 1920 // ROW, 120
    row = tall + deep + 58
    whole = max(length, len(heard) * SLICE / RATE)  # Sound can run on after the picture.
    sheet = frames.Sheet(1920, math.ceil(whole / ROW) * row)
    spots = [step * 5 + 2.5 for step in range(math.ceil(length / 5)) if step * 5 + 2.5 < length] or [0]
    with ThreadPoolExecutor(4) as pool:
        for when, picture in zip(spots, pool.map(lambda spot: frames.grab(path, across, tall, spot, rate=rate)[0], spots)):
            sheet.paste(round(when % ROW * scale) - across // 2, int(when // ROW) * row, across, tall, picture)
    step = RATE // SLICE / scale
    for track, colour in ((heard, ALL), (music, frames.CUT)):
        for column in range(min(math.ceil(len(track) / step), math.ceil(whole * scale))):
            up = round((max(track[int(column * step):int((column + 1) * step) + 1], default=-60) + 60) * deep / 60)
            if up > 0:
                up = min(up, deep)
                sheet.fill(column % 1920, column // 1920 * row + tall + deep + 4 - up, 1, up, colour)
    for cut in cuts:
        sheet.fill(min(round(cut % ROW * scale), 1918), int(cut // ROW) * row + tall + 4, 2, deep, frames.WHITE)
    for number, (start, end, *_) in enumerate(cues, 1):
        for line in range(int(start // ROW), math.ceil(min(end, length) / ROW)):
            left, right = max(start - line * ROW, 0) * scale, min(min(end, length) - line * ROW, ROW) * scale
            if right > left:
                sheet.fill(round(left), line * row + tall + deep + 8, max(round(right - left), 1), 20, frames.CUT)
        if start < length:
            sheet.label(min(round(start % ROW * scale), 1890), int(start // ROW) * row + tall + deep + 8, str(number), 20)
    for ten in range(0, math.ceil(whole), 10):
        sheet.label(ten % ROW * scale, ten // ROW * row + tall + deep + 32, f"{ten // 60}:{ten % 60:02}", 20)
    return sheet.save(target)


def draw_sound(target, path, cuts, length, across=1600, tall=300, strip=34):
    """What an ear would hear, for a reader who has only eyes: time to the right, high sounds at the top, 20 seconds to a row."""
    row = max(20, math.ceil(length / 80) * 10)  # Ten marks to a row, each on a whole second.
    rows = math.ceil(length / row - 1e-6)

    def part(number):
        start, lasts = number * row, min(row, length - number * row)
        wide = max(round(across * lasts / row), 1)
        for more in (":drange=90", ""):  # FFmpeg before 5.1 doesn't know drange.
            done = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{lasts:.3f}", "-i", str(path), "-lavfi",
                                   f"aformat=channel_layouts=mono,showspectrumpic=s={wide}x{tall}:legend=0:stop=12000:color=magma:scale=log{more}",
                                   "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
            if len(done.stdout) >= wide * tall * 3:
                return wide, done.stdout
        return wide, None  # The sound can end before the picture does.
    sheet = frames.Sheet(across, rows * (tall + strip))
    with ThreadPoolExecutor(4) as pool:
        for number, (wide, pixels) in enumerate(pool.map(part, range(rows))):
            if pixels:
                sheet.paste(0, number * (tall + strip), wide, tall, pixels)
    for cut in cuts:
        sheet.fill(min(round(cut % row * across / row), across - 3), int(cut // row) * (tall + strip) + tall, 3, 10, frames.CUT)
    for mark in range(math.ceil(length / row * 10)):
        when = mark * row / 10
        sheet.label(mark % 10 * across // 10 + 4, mark // 10 * (tall + strip) + tall + 12, f"{int(when // 60)}:{int(when % 60):02}", 20)
    return sheet.save(target)


def check(path, target=LIMITS["loudness"], cuts=None, voice=None, rest=None, silences=()):
    with ThreadPoolExecutor() as pool:
        whole = pool.submit(loudness, path)
        phone = pool.submit(loudness, path, "highpass=f=250,pan=stereo|c0=.5*c0+.5*c1|c1=.5*c0+.5*c1," if channels(path) > 1 else "highpass=f=250,")
        holes, still, heard, clicked = pool.submit(quiet, path, -80, 0.04), pool.submit(quiet, path, -50, 0.25), pool.submit(levels, path), pool.submit(clicks, path)
        again = pool.submit(twice, path)
        spoken, other = (pool.submit(levels, voice), pool.submit(levels, rest)) if voice and rest else (None, None)
        whole, phone, holes, still, heard, clicked = (item.result() for item in (whole, phone, holes, still, heard, clicked))
        faint, same = copies(again.result())
        whole.update(weakest=weakest(whole, phone), clicks=clicked, length=len(heard) * SLICE / RATE, faint=faint, again=same)
        flags = [(when, f"The sound at {beats.show(loud)} is here a second time, about {far:.0f} dB quieter") for when, _, loud, far in faint]
        if abs(whole["loudness"] - target) > 1:
            flags.append((-1, f"Loudness is {whole['loudness']:.1f} LUFS and the upload target is {target:.0f}. Decide it at export. It isn't a fault in the mix"))
        if whole["peak"] > LIMITS["peak"]:
            flags.append((-1, f"Highest peak is {whole['peak']:.1f} dBTP. Stay under {LIMITS['peak']}"))
        if whole["loudness"] - phone["loudness"] > LIMITS["fold"]:
            flags.append((-1, f"A phone speaker loses {whole['loudness'] - phone['loudness']:.1f} LU. Something important sits in the bass or in one side"))
        flags += [(start, f"Total silence for {end - start:.2f} s. Planned?" if end < math.inf else "Total silence to the end. Planned?") for start, end in holes
                  if not any(low - .1 <= start and min(end, whole["length"]) <= high + .1 for low, high, *_ in silences)]
        if max(heard[-5:], default=-90) > -30:
            flags.append((whole["length"], "The sound is still loud when it ends. Cut off, or made to loop?"))
        flags += [(cut, f"Background jumps {size:+.0f} dB at this cut. Fine for a new place, a fault inside one") for cut, size in jumps(heard, cuts or [], LIMITS["jump"])]
        if spoken:
            speech, loud = spoken.result(), talking(spoken.result())
            whole["speech"] = sum(level > loud for level in speech) * SLICE / RATE
            flags += [(when, f"Voice is only {gap:.0f} dB over the rest") for when, gap in under(speech, other.result(), LIMITS["voice"])]
        return whole, still, sorted(flags)


def channels(path):
    done = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,channels", "-of", "csv=p=0", str(path)],
                          capture_output=True, text=True)
    found = [row.strip().split(",") for row in done.stdout.splitlines()]
    if done.returncode or not any(row[1] in ("audio", "video") and row[0] != "ansi" for row in found if len(row) > 1):  # FFmpeg reads plain text as "ansi" video.
        raise ValueError(f"FFmpeg can't read {path}. It is damaged, unfinished, or not a video or sound file.")
    spoken = [row for row in found if row[1:2] == ["audio"]]
    if not spoken:
        raise ValueError(f"{path} has no sound, so there is nothing to measure yet. To plan its music on the picture add --map, and --cues if you have them.")
    return int(spoken[0][2])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--target", type=float, default=LIMITS["loudness"], help="Loudness in LUFS. Default -16")
    parser.add_argument("--voice", help="The voice track alone")
    parser.add_argument("--rest", help="Everything except voices")
    parser.add_argument("--picture", help="Save a picture of the sound in this new file beside the film, to see hidden voices, joins in the music and clicks")
    parser.add_argument("--map", help="Save a picture of where the music goes in this new file beside the film: the film, all sound in grey, music in yellow")
    parser.add_argument("--music", help="The music track alone, as long as the cut. Lists where it starts, stops and falls")
    parser.add_argument("--cues", help="Your cues.csv. Puts the planned music on the map, also before there is any. With --music it says where the two differ")
    parser.add_argument("--hits", metavar="TIMES", help="Only this: where exactly does the sound start near these moments? Such as 0:12.3,0:15.6")
    parser.add_argument("--cuts", help="Cut times you checked by eye, such as 0:02.1,0:05.4, or a text file with one on each line")
    parser.add_argument("--no-cuts", action="store_true", help="Skip looking for cuts in the video")
    args = parser.parse_args()
    if bool(args.voice) != bool(args.rest):
        raise ValueError("Give --voice and --rest together.")
    if args.cues and not (args.map or args.music):
        raise ValueError("Add --map with the name of a new picture to see the planned music, or --music with the real track to compare the two.")
    for path in filter(None, (args.file, args.voice, args.rest, args.music, args.cues)):
        beats.need_file(path)
    beats.need_ffmpeg()
    if args.hits:
        heard, found = levels(args.file), []
        for when in beats.typed(args.hits):
            near = begins(heard, when)
            if not near:
                print(f"{beats.show(when)}  No sound starts suddenly within half a second of it")
                continue
            start, loud, rise = near
            print(f"{beats.show(when)}  A sound starts at {beats.show(start)}" + (f" and gets loud at {beats.show(loud)}" if loud - start > .03 else "") +
                  f", {rise:.0f} dB above what was there")
            found.append(beats.show(loud))
        if found:
            print(f'See the frames around them, with a new folder: python tools/frames.py joins "{args.file}" FOLDER --cuts {",".join(dict.fromkeys(found))}\n'
                  "The yellow line is where it gets loud. Does the hit, the step or the door land there?")
        return
    picture = frames.fresh(frames.outside(args.picture)) if args.picture else None
    chart = frames.fresh(frames.outside(args.map)) if args.map else None
    cues, silences = (planned(args.cues), planned(args.cues, "silence")) if args.cues else ([], [])
    music = levels(args.music) if args.music else []
    cuts, length = [], 0
    if not args.no_cuts and subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_type", "-of", "csv=p=0", args.file],
                                           capture_output=True, text=True).stdout.strip():
        cuts, length = beats.cuts_of(args.file, listed=args.cuts)
        beats.warn_cuts(cuts, length, args.cuts)
        length *= length > 1  # The cover of a song is no film.
    elif args.cuts:
        raise ValueError("--cuts needs a video with a picture. Leave it out for a sound file.")
    if chart:
        if not length:
            raise ValueError("A map needs a video with a picture. Leave out --no-cuts.")
        try:
            heard = levels(args.file)
        except ValueError:
            heard = []  # A silent rough cut is the best moment to plan music.
        draw_map(chart, args.file, cuts, length, heard, music, cues)
        print(f"Saved {chart}")
    for number, (start, end, name, job) in enumerate(cues, 1):
        print(f"Planned {number}: {beats.show(start)} to {beats.show(end)}  {name}" + (f". {job}" if job else "") + ("  It starts after the film ends." if start >= length else ""))
    if music:
        print("Music plays " + (", ".join(f"{beats.show(start)} to {beats.show(end)}" for start, end in played(music)) or "nowhere"))
        for when, lasts, far in dips(music):
            print(f"{beats.show(when)}  The music falls {far:.0f} dB and is back after {lasts:.1f} s. Listen across it. Is that wanted?")
        if cues:
            differ = against(cues, silences, played(music))
            print("The plan and the track differ:" if differ else "The music starts, stops and stays out where you planned it.")
            print("".join(f"  {beats.show(when)}  {text}\n" for when, text in differ), end="")
        print("Falls shorter than a second are not in this list. " + ("Look along the yellow at every hit, and listen there." if chart else "Listen at every hit."))
    if chart and not heard:
        print("The cut has no sound yet, so there is nothing to measure.")
        return
    whole, still, flags = check(args.file, args.target, cuts, args.voice, args.rest, silences)
    if picture:
        draw_sound(picture, args.file, cuts, max(length, whole["length"]))
        print(f"Saved {picture}. Time runs to the right, high sounds are at the top, a yellow mark is a cut. Stacked wavy lines are a voice, so look for them where "
              "nobody should speak. A thin line from top to bottom is a click. When the top goes dark all at once, one recording often ends there and another begins.")
    if length and abs(length - whole["length"]) > .5:
        print(f"The picture ends at {beats.show(length)} and the sound at {beats.show(whole['length'])}. Is that wanted?")
    print(f"Loudness {whole['loudness']:.1f} LUFS, range {whole['range']:.1f} LU, peak {whole['peak']:.1f} dBTP, {len(cuts)} cuts checked")
    if whole["weakest"] and whole["weakest"][0] > LIMITS["fold"]:
        far, when = whole["weakest"]
        print(f"A phone speaker loses most from {beats.show(when)} to {beats.show(when + 3)}, {far:.1f} LU. If that is a big moment, play it on a phone.")
    if "speech" in whole:
        print(f"Voice heard for {whole['speech']:.1f} s of {whole['length']:.1f} s.")
    if whole["clicks"]:
        print("Very short clicks: " + ", ".join(map(beats.show, whole["clicks"])) + ". Often a sound cut off in the middle. A drum, a blade or a glint does it too, so listen to each")
    if whole["again"]:
        print("Heard again just as loud: " + ", ".join(f"{beats.show(first)} at {beats.show(second)}" for first, second in whole["again"]) +
              ". Music does this. If it is an effect or a line, did you mean it?")
    if still:
        print("Quiet stretches: " + ", ".join(f"{beats.show(start)} to {beats.show(end) if end < math.inf else 'the end'}" for start, end in still))
    print("\n".join(f"{beats.show(when) if when >= 0 else 'Whole file'}  {text}" for when, text in flags) or "Nothing flagged. Still listen to it.")
    if whole["faint"]:
        print("A quiet second time is mostly a voice that is still in the music or in a clip's own sound. Play each track alone to find it. Then build that "
              "track again from its own file, because moving it moves the copy too.")
    missing = [text for text, given in (("Does music or an effect cover a line? Add the tracks with --voice and --rest", args.voice),
                                        ("Where does the music start, stop and fall? Add it alone with --music", args.music),
                                        ("Is there an echo, or a second voice under loud music? Only repeats after 0.4 to 6 seconds are found, and not very faint ones", None)) if not given]
    print("Not checked here, so somebody has to listen for it:\n  " + "\n  ".join(missing))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
