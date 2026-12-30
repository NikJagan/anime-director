"""What changed between two versions of a cut: pictures that are gone, new or moved, and where the same picture sounds different. Local only."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import heapq
import math
import operator
import statistics
import sys

import beats
import frames
import sound

WIDE, HIGH = 32, 18  # Every picture is compared this small, so a new export looks the same and another shot doesn't.
SAME = 8  # Average difference, out of 255, up to which two pictures are the same. In our film a new colour grade gave 1 to 7, another shot 13 or more.
LEAST = 3  # Frames in a row. Anything shorter is only counted.
AHEAD = 48  # Frames looked at before choosing between places that look alike.
TINT = 3  # Out of 255, how far red, green or blue may move before it is named. A new export of the same pictures stays under 1.
LOUDER = 3.0  # dB. On seven real pairs of our cuts this names one to eight places.


def small(path, rate):
    """Every picture very small, and beside it red, green and blue of 48 fields."""
    data = frames.run(["-i", str(path), "-an", "-filter_complex",
                       f"fps={rate},split[a][b];[a]scale={WIDE}:{HIGH}:flags=area,format=gray[light];"
                       f"[b]scale=8:6:flags=area,format=gbrp,extractplanes=r+g+b[r][g][b];[r][g][b]hstack=3,pad={WIDE}:6[tones];[light][tones]vstack", "-f", "rawvideo", "-"])
    size, step = WIDE * HIGH, WIDE * (HIGH + 6)
    starts = range(0, len(data) - step + 1, step)
    return [even(data[start:start + size]) for start in starts], [data[start + size:start + step] for start in starts]


def even(picture):
    """The same light and contrast for every picture, so a new colour grade doesn't make it another shot."""
    middle = sum(picture) / len(picture)
    spread = max(math.sqrt(max(sum(map(operator.mul, picture, picture)) / len(picture) - middle ** 2, 0)), 6)
    return picture.translate(bytes(min(max(round(128 + (level - middle) * 40 / spread), 0), 255) for level in range(256)))


def coarse(picture):
    """The brightness of 24 fields, to find the likely places quickly."""
    return [sum(sum(picture[row * WIDE + left:row * WIDE + left + 4]) for row in range(top, top + 6)) // 24
            for top in range(0, HIGH, 6) for left in range(0, WIDE, 4)]


def far(one, two):
    return sum(map(abs, map(operator.sub, one, two))) / len(one)


def follow(old, new):
    """Runs of the same pictures: where each starts in the old film, where in the new one, and how many pictures it has."""
    signs, used, runs = [coarse(one) for one in new], bytearray(len(new)), []
    place = lost = after = 0

    def like(here, there):
        return 0 <= here < len(old) and 0 <= there < len(new) and not used[there] and far(old[here], new[there]) <= SAME
    while place < len(old):
        sign = coarse(old[place])
        near = heapq.nsmallest(12, (there for there in range(len(new)) if not used[there]), key=lambda there: (far(sign, signs[there]), abs(there - after)))
        best = (0, 0, 0)
        for there in {*near, min(after, len(new) - 1)}:
            score = step = 0
            while step < AHEAD and like(place + step, there + step):
                score += 1 - far(old[place + step], new[there + step]) / SAME
                step += 1
            best = max(best, (score, -abs(there - after), there))
        if best[0] < 1.5:
            lost += 1
            place += 1 + min(lost // 6, 5)  # In a long new part look at fewer pictures. The step back below finds its edge.
            continue
        there, end = best[2], runs[-1][0] + runs[-1][2] if runs else 0
        while place > end and like(place - 1, there - 1):
            place, there = place - 1, there - 1
        count = 0
        while like(place + count, there + count):
            count += 1
        used[there:there + count] = b"\1" * count
        runs.append((place, there, count))
        place, after, lost = place + count, there + count, 0
    return runs


def moved(runs):
    """The runs that left their order. The longest part that kept it counts as the film."""
    chains = []
    for index, (_, there, count) in enumerate(runs):
        weight, before = max(((chains[one][0], one) for one in range(index) if runs[one][1] < there), default=(0, None))
        chains.append((weight + count, before))
    kept, index = set(), max(range(len(runs)), key=lambda one: chains[one][0], default=None)
    while index is not None:
        kept.add(index)
        index = chains[index][1]
    return [run for index, run in enumerate(runs) if index not in kept and run[2] >= LEAST]


def gaps(spans, length):
    """What a list of (start, count) leaves out."""
    found, reached = [], 0
    for start, count in sorted(spans) + [(length, 0)]:
        if start > reached:
            found.append((reached, start - reached))
        reached = max(reached, start + count)
    return found


def tinted(old, new, runs, rate):
    """Stretches in which the same pictures got another colour: old start, end, new start, and red, green and blue."""
    found = []
    for here, there, count in runs:
        for step in range(count):
            one, two = old[here + step], new[there + step]  # The middle one of 48 fields, so a title or a subtitle doesn't count.
            change = [statistics.median(two[row * WIDE + left + at] - one[row * WIDE + left + at] for row in range(6) for at in range(8)) for left in (0, 8, 16)]
            if max(map(abs, change)) < TINT:
                continue
            if found and found[-1][1] == here + step and found[-1][2] + found[-1][1] - found[-1][0] == there + step:
                found[-1][1] += 1
                found[-1][3].append(change)
            else:
                found.append([here + step, here + step + 1, there + step, [change]])
    return [(start, end, there, [round(statistics.median(one)) for one in zip(*changes)]) for start, end, there, changes in found if end - start >= rate / 4]


def louder(old, new, runs, rate):
    """Half seconds in which the same picture got clearly louder or quieter: old time, new time, seconds, dB. Then how much of
    the film that is, and by how much the whole new one is louder. That is taken off first."""
    second = sound.RATE // sound.SLICE
    size, measured = second // 2, []

    def level(heard, start):
        part = heard[start:start + size]
        return 10 * math.log10(max(sum(10 ** (one / 10) for one in part) / size, 1e-9)) if len(part) == size else None
    for here, there, count in runs:
        for step in range(int(count / rate * 2)):
            before, now = level(old, round(here / rate * second) + step * size), level(new, round(there / rate * second) + step * size)
            if before is not None and now is not None and max(before, now) > -50:
                measured.append((here / rate + step / 2, there / rate + step / 2, now - before))
    usual = statistics.median(change for *_, change in measured) if measured else 0
    if sum(abs(change) < abs(usual) / 2 for *_, change in measured) > len(measured) / 10:
        usual = 0  # A tenth of the film kept its level, so it isn't the whole film that is louder.
    found = []
    for when, now, change in measured:
        change -= usual
        if abs(change) < LOUDER:
            continue
        if found and abs(found[-1][0] + found[-1][2] - when) < .01 and found[-1][3] * change > 0:
            start, moved, lasts, most = found[-1]
            found[-1] = (start, moved, lasts + .5, max(most, change, key=abs))
        else:
            found.append((when, now, .5, change))
    return found, sum(item[2] for item in found) / max(len(measured) / 2, .5), usual


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", help="The version the director liked")
    parser.add_argument("new")
    args = parser.parse_args()
    (wide, high, rate), (wide_now, high_now, _) = frames.look(args.old), frames.look(args.new)
    if abs(wide / high - wide_now / high_now) > .02:
        raise ValueError(f"The old film is {wide} by {high} and the new one {wide_now} by {high_now}. Another shape changes every picture, so there is nothing to compare.")

    def heard(path):
        try:
            return sound.levels(path)
        except ValueError:
            return []  # A silent draft.
    with ThreadPoolExecutor(4) as pool:
        jobs = [pool.submit(small, path, rate) for path in (args.old, args.new)] + [pool.submit(heard, path) for path in (args.old, args.new)]
        (old, old_tones), (new, new_tones), before, now = (job.result() for job in jobs)
    runs = follow(old, new)

    def when(place):
        return beats.show(place / rate)
    print(f"The old one is {when(len(old))} long, the new one {when(len(new))}.")
    trims = 0
    for title, spans, length in (("Gone, or shown for less time:", [(here, count) for here, _, count in runs], len(old)),
                                 ("New, held longer or shown again:", [(there, count) for _, there, count in runs], len(new))):
        found = gaps(spans, length)
        trims += sum(count for _, count in found if count < LEAST)
        found = [item for item in found if item[1] >= LEAST]
        if found:
            print(title)
        for start, count in found:
            print(f"  {when(start)} to {when(start + count)}  {count / rate:.1f} s")
    if moved(runs):
        print("In another place:")
    for here, there, count in moved(runs):
        print(f"  {when(here)} to {when(here + count)} is now at {when(there)}")
    if trims:
        print(f"Single pictures trimmed or added at a cut: {trims}")
    if runs:
        print(f"{when(sum(count for *_, count in runs))} of the old one is still there, picture for picture. A subtitle or a small repair doesn't show here.")
        painted = tinted(old_tones, new_tones, runs, rate)
        if painted:
            print("The same pictures, but in another colour. Didn't you ask for that? Then the export went wrong, mostly between two colour standards (bt601 and bt709):")
        for start, end, there, change in painted[:10]:
            print(f"  {when(start)} to {when(end)}, now at {when(there)}: " + ", ".join(f"{name} {step:+d}" for name, step in zip(("red", "green", "blue"), change)))
        if len(painted) > 10:
            print(f"  and {len(painted) - 10} more")
    else:
        print("These two share no picture. Another film, a mirrored picture or a new framing does that.")
    for name, track, pictures in (("old", before, old), ("new", now, new)):
        lasts = len(track) * sound.SLICE / sound.RATE
        if track and lasts < len(pictures) / rate - .5:
            print(f"The {name} one has no sound after {beats.show(lasts)}.")
    if runs and before and now:
        found, part, usual = louder(before, now, runs, rate)
        if abs(usual) >= 1.5:
            print(f"The whole new one is about {abs(usual):.0f} dB {'louder' if usual > 0 else 'quieter'}. What follows leaves that out.")
        if part > .4:
            print(f"The same pictures sound different for {part:.0%} of the time. That is another song or mix, or the same sound out of step with the picture. Listen to all of it.")
        if found:
            print("The same picture, but the sound changed:")
        for start, there, lasts, change in sorted(sorted(found, key=lambda item: -abs(item[3]))[:10]):
            print(f"  {beats.show(start)} for {lasts:.1f} s, now at {beats.show(there)}: {abs(change):.0f} dB {'louder' if change > 0 else 'quieter'}")
        if len(found) > 10:
            print(f"  and {len(found) - 10} smaller ones")
        if not found:
            print("Where the picture stayed, nothing got clearly louder or quieter. Another word or song, or a sound that comes a little late, doesn't show here.")
    elif bool(before) != bool(now):
        print(f"Only the {'old' if before else 'new'} one has sound.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
