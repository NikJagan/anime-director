"""Verify an audio-only revision of a CFR edit. Never modifies media."""
import argparse
from array import array
from fractions import Fraction
import json
import math
from pathlib import Path
import subprocess
import sys


def packets(path):
    raw = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0", "-show_packets",
        "-show_entries", "packet=pts,dts,duration,data_hash:stream=time_base,avg_frame_rate",
        "-show_data_hash", "sha256", "-of", "json", str(path)])
    data = json.loads(raw)
    scale = Fraction(data["streams"][0]["time_base"])
    frames = [(int(p["pts"]) * scale, int(p["dts"]) * scale, int(p["duration"]) * scale, p["data_hash"])
              for p in data["packets"]]
    if not frames:
        raise ValueError("No video packets.")
    return Fraction(data["streams"][0]["avg_frame_rate"]), frames


def samples(frame, fps, rate):
    position = frame * rate / Fraction(fps)
    if position.denominator != 1:
        raise ValueError("Frame edge is between samples. Use the edit's exact sample boundaries.")
    return int(position)


def compare(original, revised, ranges, fps, rate, channels, frames=None):
    """Inputs are headerless little-endian float32 masters, interleaved by channel."""
    width = 4 * channels
    size = original.stat().st_size
    if fps <= 0 or rate <= 0 or channels <= 0 or not size or size != revised.stat().st_size or size % width:
        raise ValueError("Check master lengths, sample rate, frame rate and channel count.")
    if frames is not None and samples(frames, fps, rate) * width != size:
        raise ValueError("Master length differs from picture length.")
    edges = [0]
    for start, end in sorted(ranges):
        a, b = samples(start, fps, rate) * width, samples(end, fps, rate) * width
        if a < edges[-1] or b <= a or b > size:
            raise ValueError("Check spans for overlap, order or bounds.")
        edges.extend([a, b])
    edges.append(size)
    peak = 0
    with original.open("rb") as old, revised.open("rb") as new:
        for index, (start, end) in enumerate(zip(edges, edges[1:])):
            different = False
            while old.tell() < end:
                count = min(end - old.tell(), 1024 * 1024)
                left, right = old.read(count), new.read(count)
                if len(left) != count or len(right) != count:
                    raise ValueError("Master changed during verification.")
                if left != right:
                    different = True
                    if not index % 2:
                        delta = next(i for i in range(count) if left[i] != right[i])
                        raise ValueError(f"Unexpected edit at sample {(old.tell()-count+delta)//width}.")
                values = array("f")
                values.frombytes(right)
                if sys.byteorder != "little":
                    values.byteswap()
                if not all(map(math.isfinite, values)):
                    raise ValueError("Non-finite audio samples.")
                peak = max(peak, max(map(abs, values)))
            if index % 2 and not different:
                raise ValueError(f"Expected a change inside span starting at sample {start // width}.")
    print(f"Matched outside {len(ranges)} spans. {size // width} samples per channel.")
    print(f"Revised sample peak {20 * math.log10(peak) if peak else -math.inf:.4f} dBFS")
    if peak > 1:
        raise ValueError("Sample peak above full scale.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--fps", type=Fraction, required=True)
    parser.add_argument("--rate", type=int, required=True)
    parser.add_argument("--channels", type=int, required=True)
    parser.add_argument("--span", nargs=2, type=int, action="append", required=True, metavar=("START", "END"))
    parser.add_argument("--picture", nargs=2, type=Path, metavar=("OLD", "NEW"))
    args = parser.parse_args()
    frames = None
    if args.picture:
        fps, before = packets(args.picture[0])
        if (fps, before) != packets(args.picture[1]) or fps != args.fps:
            raise ValueError("Video stream, timing or frame rate differs. Check the baseline.")
        frames = len(before)
        print(f"{frames} identical video packets and timings.")
    compare(args.before, args.after, args.span, args.fps, args.rate, args.channels, frames)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, IndexError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
