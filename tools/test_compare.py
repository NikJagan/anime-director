"""Two versions of a small film whose differences are known."""
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import unittest

import compare

TOOL = Path(compare.__file__)


def shot(number, first=0, last=32):
    """A drawing of 24 fields with a white line that moves one step in every picture, so each has its own place."""
    fields = random.Random(number).choices(range(30, 170), k=24)
    return [bytes(255 if left == step else fields[row // 6 * 8 + left // 4] for row in range(compare.HIGH) for left in range(compare.WIDE)) for step in range(first, last)]


class FollowTests(unittest.TestCase):
    def test_the_same_film(self):
        film = shot(1) + shot(2)
        self.assertEqual(compare.follow(film, film), [(0, 0, 64)])
        self.assertEqual(compare.gaps([(0, 64)], 64), [])

    def test_a_new_colour_grade_is_not_another_shot(self):
        [one], [other] = shot(1, 5, 6), shot(2, 5, 6)
        graded = bytes(min(round(level * .7 + 60), 255) for level in one)
        self.assertGreater(compare.far(one, graded), compare.SAME)
        self.assertLess(compare.far(compare.even(one), compare.even(graded)), 2)
        self.assertGreater(compare.far(compare.even(one), compare.even(other)), 2 * compare.SAME)

    def test_gone_new_trimmed_and_moved(self):
        old = shot(1) + shot(2) + shot(3) + shot(4) + shot(5, 0, 20)
        new = shot(1) + shot(9) + shot(3, 0, 22) + shot(5, 0, 20) + shot(4)
        runs = compare.follow(old, new)
        self.assertEqual(compare.gaps([(here, count) for here, _, count in runs], len(old)), [(32, 32), (86, 10)])  # Shot 2, and the end of shot 3.
        self.assertEqual(compare.gaps([(there, count) for _, there, count in runs], len(new)), [(32, 32)])  # Shot 9.
        self.assertEqual(compare.moved(runs), [(128, 86, 20)])  # The short one moved, not the long one.

    def test_a_drawing_held_for_less_time(self):
        still = [shot(1)[0]]
        runs = compare.follow(shot(2) + still * 48 + shot(3), shot(2) + still * 24 + shot(3))
        self.assertEqual(sum(count for *_, count in runs), 88)  # The same picture is never counted twice.

    def test_nothing_in_common(self):
        self.assertEqual(compare.follow(shot(1) + shot(2), shot(3) + shot(4)), [])

    def test_how_loud(self):
        def louder(new):
            return compare.louder([-30.0] * 200, new, [(0, 0, 96)], 24)  # Four seconds in which the picture stayed.
        self.assertEqual(louder([-20.0] * 200), ([], 0, 10))  # The whole film is louder, so nothing in it stands out.
        self.assertEqual(louder([-30.0] * 150 + [-28.0] * 50)[0], [])
        self.assertEqual(louder([-30.0] * 150 + [-26.0] * 50)[0], [(3, 3, 1, 4)])
        self.assertEqual(louder([-30.0] * 75 + [-24.0] * 125), ([(1.5, 1.5, 2.5, 6)], .625, 0))  # More than half of it, but not the whole film.


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
class FilmTests(unittest.TestCase):
    def test_two_versions(self):
        with tempfile.TemporaryDirectory() as temp:
            def make(name, parts, quiet, size="320x180", grade="null", less=0, more=""):
                """Moving pictures in the given order, two seconds each, and a tone that drops for a second. The first may lose frames."""
                looks = {"a": "null", "b": "negate", "c": "hflip,hue=s=0"}
                inputs = [part for number, _ in enumerate(parts) for part in ("-f", "lavfi", "-i", f"testsrc2=s={size}:r=24:d={2 - (0 if number else less / 24):.6f}")]
                chain = ";".join(f"[{index}]{looks[part]}[v{index}]" for index, part in enumerate(parts))
                chain += ";" + "".join(f"[v{index}]" for index in range(len(parts))) + f"concat=n={len(parts)},{grade}[v]"
                sound = f"sine=f=440:d={2 * len(parts)},volume='if(between(t,{quiet},{quiet}+1),0.05,1)':eval=frame{more}"
                subprocess.run(["ffmpeg", "-v", "error", *inputs, "-f", "lavfi", "-i", sound, "-filter_complex", chain, "-map", "[v]", "-map", f"{len(parts)}:a",
                                "-pix_fmt", "yuv420p", str(Path(temp) / name)], check=True)
            make("old.mp4", "abc", 9)
            make("new.mp4", "ac", 1)
            make("tall.mp4", "a", 9, "180x320")
            make("darker.mp4", "abc", 9, grade="eq=brightness=-0.1:contrast=0.9")
            make("purple.mp4", "abc", 9, grade="colorchannelmixer=gg=0.93:enable='gte(t,4)'")
            make("titled.mp4", "abc", 9, grade="drawbox=y=130:w=200:h=30:color=white:t=fill")
            make("quieter.mp4", "abc", 9, more=",volume=0.3")
            make("song.mp4", "abc", 9, more=",volume='if(lt(mod(t,2),1),0.1,1)':eval=frame")
            make("shorter.mp4", "abc", 9, less=2, more=",atrim=end=3")
            make("other.mp4", "c", 9, grade="vflip")

            def run(new):
                return subprocess.run([sys.executable, str(TOOL), str(Path(temp) / "old.mp4"), str(Path(temp) / new)], capture_output=True, text=True, encoding="utf-8")
            text = run("new.mp4").stdout
            self.assertIn("Gone, or shown for less time:\n  0:02.00 to 0:04.00  2.0 s", text)
            self.assertNotIn("New, held longer", text)
            self.assertIn("0:04.00 of the old one is still there", text)
            self.assertRegex(text, r"0:01\.00 for 1\.0 s, now at 0:01\.00: 2\d dB quieter")
            for name in ("old.mp4", "darker.mp4"):
                same = run(name).stdout
                self.assertNotIn("Gone", same, name)
                self.assertIn("nothing got clearly louder or quieter", same)
            for name in ("old.mp4", "quieter.mp4", "titled.mp4"):  # A title covers part of the picture and doesn't tint the rest.
                self.assertNotIn("in another colour", run(name).stdout, name)
            text = run("purple.mp4").stdout  # Rebuilt shots came back like this twice, and nobody was told.
            self.assertIn("in another colour", text)
            self.assertRegex(text, r"0:04\.\d\d to 0:0[56]\.\d\d, now at 0:04\.\d\d: red [-+]\d, green -\d+, blue [-+]\d")
            self.assertRegex(run("quieter.mp4").stdout, "The whole new one is about 1[01] dB quieter")
            self.assertIn("another song or mix", run("song.mp4").stdout)
            text = run("shorter.mp4").stdout
            self.assertIn("trimmed or added at a cut: 2\n", text)
            self.assertIn("The new one has no sound after 0:03.00", text)
            text = run("other.mp4").stdout
            self.assertIn("share no picture", text)
            self.assertNotIn("Where the picture stayed", text)
            self.assertIn("Another shape changes every picture", run("tall.mp4").stderr)
