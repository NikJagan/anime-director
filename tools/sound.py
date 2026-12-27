"""Measure the sound of a clip or a finished cut. Points to places to listen to. It can't judge acting, jokes or weight."""
import argparse
import array
from concurrent.futures import ThreadPoolExecutor
import math
import re
import shutil
import subprocess
import sys

import beats

RATE, SLICE = 16000, 320  # 20 ms
LIMITS = {"loudness": -16.0, "peak": -1.5, "jump": 6.0, "voice": 4.0, "fold": 3.0}


def ffmpeg(path, chain, *tail, binary=False):
    done = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af", chain, *(tail or ("-f", "null", "-"))],
                          capture_output=True)
    if done.returncode:
        raise ValueError(f"No readable sound in {path}: " + done.stderr.decode("utf-8", "replace").strip().splitlines()[-1])
    return done.stdout if binary else done.stderr.decode("utf-8", "replace")


def loudness(path, before=""):
    text = ffmpeg(path, before + "ebur128=peak=true")
    text = text[text.rindex("Summary:"):]

    def number(pattern):
        found = re.search(pattern, text)
        return float(found.group(1)) if found else -math.inf
    return {"loudness": number(r"I:\s+(-?[\d.]+|-inf) LUFS"), "range": number(r"LRA:\s+(-?[\d.]+) LU"),
            "peak": number(r"Peak:\s+(-?[\d.]+|-inf) dBFS")}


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
    part = sorted(part)
    return part[len(part) // 10] if part else None


def jumps(heard, cuts, limit):
    """Cuts where the background changes level, comparing the quietest tenth of the second on each side."""
    found, second = [], RATE // SLICE
    for cut in cuts:
        middle = round(cut * second)
        before, after = floor(heard[max(middle - second, 0):middle]), floor(heard[middle:middle + second])
        if before is not None and after is not None and abs(after - before) > limit:
            found.append((cut, after - before))
    return found


def under(voice, rest, limit):
    """Moments where speech is less than the limit above everything else."""
    speaking = max(max(voice, default=-90) - 25, -60)  # An empty voice track has no speech
    found = []
    for index in range(0, min(len(voice), len(rest)) - 24, 25):  # Half a second at a time
        said = [one for one in voice[index:index + 25] if one > speaking]
        if len(said) > 12:
            gap = sum(said) / len(said) - sum(rest[index:index + 25]) / 25
            if gap < limit:
                found.append((index / 50, gap))
    return found


def check(path, target=LIMITS["loudness"], cuts=None, voice=None, rest=None):
    with ThreadPoolExecutor() as pool:
        whole = pool.submit(loudness, path)
        phone = pool.submit(loudness, path, "highpass=f=250,pan=stereo|c0=.5*c0+.5*c1|c1=.5*c0+.5*c1," if channels(path) > 1 else "highpass=f=250,")
        holes, still, heard = pool.submit(quiet, path, -80, 0.04), pool.submit(quiet, path, -50, 0.25), pool.submit(levels, path)
        spoken, other = (pool.submit(levels, voice), pool.submit(levels, rest)) if voice and rest else (None, None)
        whole, phone, holes, still, heard = (item.result() for item in (whole, phone, holes, still, heard))
        flags = []
        if abs(whole["loudness"] - target) > 1:
            flags.append((-1, f"Loudness is {whole['loudness']:.1f} LUFS. The target is {target:.0f}"))
        if whole["peak"] > LIMITS["peak"]:
            flags.append((-1, f"Highest peak is {whole['peak']:.1f} dBTP. Stay under {LIMITS['peak']}"))
        if whole["loudness"] - phone["loudness"] > LIMITS["fold"]:
            flags.append((-1, f"A phone speaker loses {whole['loudness'] - phone['loudness']:.1f} LU. Something important sits in the bass or in one side"))
        flags += [(start, f"Total silence for {end - start:.2f} s. Planned?" if end < math.inf else "Total silence to the end. Planned?") for start, end in holes]
        flags += [(cut, f"Background jumps {size:+.0f} dB at this cut. Fine for a new place, a fault inside one") for cut, size in jumps(heard, cuts or [], LIMITS["jump"])]
        if spoken:
            flags += [(when, f"Voice is only {gap:.0f} dB over the rest") for when, gap in under(spoken.result(), other.result(), LIMITS["voice"])]
        return whole, still, sorted(flags)


def channels(path):
    done = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels", "-of", "csv=p=0", str(path)],
                          capture_output=True, text=True)
    if not done.stdout.strip():
        raise ValueError(f"No sound in {path}")
    return int(done.stdout.split()[0].strip(","))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file")
    parser.add_argument("--target", type=float, default=LIMITS["loudness"], help="Loudness in LUFS. Default -16")
    parser.add_argument("--voice", help="The voice track alone")
    parser.add_argument("--rest", help="Everything except voices")
    parser.add_argument("--picture", help="Save a picture of the sound here, to look for hidden music")
    parser.add_argument("--no-cuts", action="store_true", help="Skip looking for cuts in the video")
    args = parser.parse_args()
    if bool(args.voice) != bool(args.rest):
        raise ValueError("Give --voice and --rest together.")
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        raise ValueError("Install FFmpeg first.")
    cuts = []
    if not args.no_cuts and subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=codec_type", "-of", "csv=p=0", args.file],
                                           capture_output=True, text=True).stdout.strip():
        cuts = beats.find_cuts(args.file)
        cuts = cuts[0] if isinstance(cuts, tuple) else cuts
    whole, still, flags = check(args.file, args.target, cuts, args.voice, args.rest)
    if args.picture:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", args.file, "-lavfi", "showspectrumpic=s=1600x600:legend=1", args.picture], check=True)
    print(f"Loudness {whole['loudness']:.1f} LUFS, range {whole['range']:.1f} LU, peak {whole['peak']:.1f} dBTP, {len(cuts)} cuts checked")
    if still:
        print("Quiet stretches: " + ", ".join(f"{beats.show(start)} to {beats.show(end) if end < math.inf else 'the end'}" for start, end in still))
    print("\n".join(f"{beats.show(when) if when >= 0 else 'Whole file'}  {text}" for when, text in flags) or "Nothing flagged. Still listen to it.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
