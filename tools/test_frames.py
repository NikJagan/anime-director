"""Numbered boards, shot sheets and join sheets, checked against made-up video. Needs FFmpeg."""
import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

import frames
import kie
import studio


def middle(pixels, width, x, y):
    start = (y * width + x) * 3
    return tuple(pixels[start:start + 3])


class Signs(unittest.TestCase):
    def test_numbers_can_be_told_apart(self):
        seen = {char: tuple(round(share, 1) for share in frames.sign(char, 22)[1]) for char in frames.SIGNS}
        self.assertEqual(len(set(seen.values())), len(frames.SIGNS))
        for char in frames.SIGNS:
            width, cover = frames.sign(char, 22)
            self.assertEqual(len(cover), width * 22)
            self.assertGreater(max(cover), .99)

    def test_places(self):
        cells, height = frames.places(6, 2, None, 1920, (16, 9))
        self.assertEqual(height, 1620)
        self.assertEqual(cells[0], (0, 0, 960, 540))
        self.assertEqual(cells[1][:2], (960, 0))
        self.assertEqual(cells[-1], (960, 1080, 960, 540))
        cells, height = frames.places(8, 2, [3, 2, 3], 1920, (16, 9))
        self.assertEqual([cell[2] for cell in cells], [640, 640, 640, 960, 960, 640, 640, 640])
        self.assertEqual(height, 360 + 540 + 360)
        self.assertEqual(frames.places(5, 2, None, 1920, (16, 9))[0][-1], (0, 1080, 960, 540))
        for rows in ([3, 2], [0, 6]):
            with self.assertRaises(ValueError):
                frames.places(6, 2, rows, 1920, (16, 9))


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
class Pictures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.root = Path(tmp.name).resolve()

        def make(name, *options):
            subprocess.run(["ffmpeg", "-v", "error", *options, "-y", str(cls.root / name)], check=True)
            return cls.root / name
        colours = ["-f", "lavfi", "-i", "color=red:s=320x180:r=24:d=1", "-f", "lavfi", "-i", "color=lime:s=320x180:r=24:d=1",
                   "-f", "lavfi", "-i", "color=blue:s=320x180:r=24:d=1", "-filter_complex", "concat=n=3", "-pix_fmt", "yuv420p"]
        cls.film = make("film.mp4", *colours)
        # Every frame is a little brighter than the one before it, so each one can be recognised.
        cls.steps = make("steps.mkv", "-f", "lavfi", "-i", "nullsrc=s=64x36:r=24:d=2,geq=lum='16+N*4':cb=128:cr=128", "-c:v", "ffv1")
        cls.odd = make("odd.mkv", "-f", "lavfi", "-i", "nullsrc=s=64x36:r=24000/1001:d=2,geq=lum='16+N*4':cb=128:cr=128", "-c:v", "ffv1")
        cls.late = make("late.mp4", "-i", str(cls.film), "-f", "lavfi", "-i", "sine=d=5")  # The sound runs on after the picture.
        cls.tall = make("tall.png", "-f", "lavfi", "-i", "color=yellow:s=90x160", "-frames:v", "1")
        cls.wide = make("wide.png", "-f", "lavfi", "-i", "color=white:s=160x90", "-frames:v", "1")

    def setUp(self):
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = Path(tmp.name).resolve()

    def test_board(self):
        target, record = frames.board(self.out / "board.png", [str(self.wide), f"{self.film}@0.5", f"{self.film}@1.5", str(self.tall)])
        self.assertEqual(frames.look(target)[:2], (1920, 1080))
        pixels = frames.grab(target, 1920, 1080)[0]
        for place, want in (((480, 270), (255, 255, 255)), ((1440, 270), (255, 0, 0)), ((480, 810), (0, 255, 0)), ((1440, 810), (255, 255, 0))):
            for got, wanted in zip(middle(pixels, 1920, *place), want):
                self.assertAlmostEqual(got, wanted, delta=6)
        self.assertEqual(middle(pixels, 1920, 960, 300), frames.INK)  # The gap between two pictures
        self.assertEqual(middle(pixels, 1920, 4, 4), frames.INK)  # The number box sits in the corner
        self.assertEqual([row["panel"] for row in record], [1, 2, 3, 4])
        self.assertEqual(record[0]["cropped_percent"], 0)
        self.assertGreater(record[3]["cropped_percent"], 60)
        saved = json.loads((self.out / "board.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["panels"], record)
        self.assertGreater(record[0]["enlarged"], 5)
        with self.assertRaises(ValueError):  # An earlier board is never replaced
            frames.board(self.out / "board.png", [str(self.wide)])
        (self.out / "scene.json").write_text("two weeks of work", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "scene.json already exists"):  # Nor anything else with the name of its list
            frames.board(self.out / "scene.png", [str(self.wide)])
        self.assertFalse((self.out / "scene.png").exists())

    def test_board_with_bars(self):
        target, _ = frames.board(self.out / "start.png", [str(self.wide)] * 6, fit=(16, 9))
        self.assertEqual(frames.look(target)[:2], (1920, 1080))
        pixels = frames.grab(target, 1920, 1080)[0]
        self.assertEqual([middle(pixels, 1920, x, 200) == frames.INK for x in (100, 700, 1300, 1800)], [True, False, False, True])
        for fit, rows in (((9, 16), None), ((1, 1), [4, 2]), ((21, 9), [3, 2, 1])):
            name = "-".join(map(str, fit)) + ".png"
            target, _ = frames.board(self.out / name, [str(self.wide)] * 6, rows=rows, fit=fit)
            wide, high, _ = frames.look(target)
            self.assertAlmostEqual(wide / high, fit[0] / fit[1], delta=.01)

    def test_board_refuses(self):
        for items in ([str(self.film)], ["nothing.png"], [f"{self.film}@soon"], [f"{self.film}@99"]):
            with self.assertRaises(ValueError):
                frames.board(self.out / "new.png", items)
        with self.assertRaises(ValueError):
            frames.board(studio.ROOT / "board.png", [str(self.wide)])
        with self.assertRaises(ValueError):
            frames.board(self.out / "board.txt", [str(self.wide)])
        self.assertFalse(list(self.out.glob("*")))

    def test_picture_size_agrees_with_ffmpeg(self):
        for name, size in (("a.jpg", "750x300"), ("b.png", "301x640"), ("c.jpg", "1921x1081")):
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"testsrc=s={size}", "-frames:v", "1", str(self.out / name)], check=True)
            self.assertEqual("%dx%d" % kie.picture_size((self.out / name).read_bytes()), size)

    def test_frames_on_both_sides(self):
        """The last frame before a cut and the first after it, not one off."""
        seen, real = [], frames.grab

        def watch(*args, **more):
            seen.append(real(*args, **more))
            return seen[-1]
        with mock.patch.object(frames.beats, "find_cuts", return_value=([1.0], 2.0)), mock.patch.object(frames, "grab", watch):
            frames.joins(self.steps, self.out / "joins")
        self.assertEqual([self.number(frame) for frame in seen[0]], list(range(18, 30)))  # The cut is at frame 24

    @staticmethod
    def number(frame):
        return round(frame[0] * 219 / 255 / 4)

    def test_a_time_on_a_sheet_leads_back_to_its_frame(self):
        for film in (self.steps, self.odd):
            times = frames.beats.scan(film).times
            for number in (0, 1, 7, 13, 26, 40, len(times) - 1):
                again = frames.beats.clock(frames.beats.show(times[number]))
                self.assertEqual(self.number(frames.grab(film, 64, 36, again)[0]), number, (film.name, times[number]))

    def test_joins(self):
        made, found = frames.joins(self.film, self.out / "joins")
        self.assertEqual([round(cut, 2) for _, cut, _ in found], [1, 2])
        self.assertEqual([frozen for _, _, frozen in found], [[True, True], [True, True]])
        pixels = frames.grab(made[0], *frames.look(made[0])[:2])[0]
        for x, want in ((300, 0), (700, 0), (1200, 1), (1700, 1)):
            colour = middle(pixels, 1920, x, 150)
            self.assertEqual(colour.index(max(colour)), want, (x, colour))
        made, found = frames.joins(self.film, self.out / "one", at=[1.9], large=True)
        self.assertEqual([round(cut, 2) for _, cut, _ in found], [2])
        _, found = frames.joins(self.film, self.out / "between", at=[.4, 2.9], listed="0:02")  # Too far from any cut, so the time itself.
        self.assertEqual([cut for _, cut, _ in found], [.4, 2])

    def test_no_cuts_is_said(self):
        with self.assertRaisesRegex(ValueError, "No cuts found"):
            frames.joins(self.steps, self.out / "joins", threshold=1)
        self.assertFalse((self.out / "joins").exists())

    def test_shots(self):
        made, times = frames.shots(self.film, self.out / "shots")
        self.assertEqual([round(when, 1) for _, (_, when) in times], [.5, 1.5, 2.5])
        pixels = frames.grab(made[0], *frames.look(made[0])[:2])[0]
        for x, want in ((320, 0), (960, 1), (1600, 2)):
            colour = middle(pixels, 1920, x, 150)
            self.assertEqual(colour.index(max(colour)), want, (x, colour))
        _, times = frames.shots(self.film, self.out / "every", every=1)
        self.assertEqual(len(times), 3)

    def test_steps_stop_with_the_picture(self):
        for name, film, every, count in (("a", self.late, .5, 6), ("b", self.odd, .1, 21), ("c", self.odd, .04, 51)):
            self.assertEqual(len(frames.shots(film, self.out / name, every=every)[1]), count)

    def test_every_frame_of_a_stretch(self):
        _, times = frames.shots(self.steps, self.out / "all", start=.5, end=.75, each=True)
        self.assertEqual([round(when * 24) for _, (when, _) in times], [12, 13, 14, 15, 16, 17])
        _, times = frames.shots(self.film, self.out / "part", start=1.2, end=2.5)
        self.assertEqual([round(when) for _, (when, _) in times], [1, 2])
        with self.assertRaisesRegex(ValueError, "nothing between"):
            frames.shots(self.film, self.out / "after", start=9, end=12)
        with mock.patch.object(frames, "MOST", 20), self.assertRaisesRegex(ValueError, "shorter stretch"):
            frames.shots(self.steps, self.out / "many", each=True)

    def test_a_check_that_stops_halfway_leaves_nothing(self):
        real, calls = frames.Sheet.save, []

        def save(sheet, path):
            calls.append(path)
            if len(calls) > 1:
                raise ValueError("disk full")
            return real(sheet, path)
        with mock.patch.object(frames.Sheet, "save", save), self.assertRaises(ValueError):
            frames.shots(self.steps, self.out / "half", each=True)
        self.assertEqual(len(calls), 2)
        self.assertFalse(list((self.out / "half").glob("*")))

    def test_one_clean_frame(self):
        target = frames.still(f"{self.film}@1.5", self.out / "Checks/face.png")
        self.assertEqual(frames.look(target)[:2], (320, 180))
        colour = middle(frames.grab(target, 320, 180)[0], 320, 3, 3)  # No number in the corner.
        self.assertEqual(colour.index(max(colour)), 1)
        for moment, name in ((f"{self.film}@1.5", "Checks/face.png"), (str(self.wide), "one.png"), (f"{self.film}@1.5", "one.txt")):
            with self.assertRaises(ValueError):
                frames.still(moment, self.out / name)

    def test_rough_reel(self):
        folder = self.out / "scene"
        (folder / "Boards").mkdir(parents=True)
        shutil.copyfile(self.wide, folder / "Boards" / "1A.png")
        sheet = folder / "beats.csv"
        sheet.write_text("start,end,shot,kind,key,who,text,note\n10,11.5,1a,action,,,,She waits\n11.5,12.5,1a,line,y,Mina,Go home.,\n12.5,14,2,reaction,,,,He nods\n", encoding="utf-8")
        voice = self.out / "voice.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=d=2", "-y", str(voice)], check=True)
        target, made = frames.reel(sheet, folder / "Boards", folder / "Checks/reel.mp4", voice=voice, music=voice)
        self.assertEqual([(number, name, start, length, bool(picture)) for number, name, start, length, picture in made],
                         [(1, "1a", 0, 2.5, True), (2, "2", 2.5, 1.5, False)])
        done = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration", "-of", "json", str(target)], capture_output=True, text=True)
        found = json.loads(done.stdout)
        self.assertEqual(sorted(item["codec_type"] for item in found["streams"]), ["audio", "subtitle", "video"])
        self.assertAlmostEqual(float(found["format"]["duration"]), 4.0, delta=.1)
        words = target.with_suffix(".srt").read_text(encoding="utf-8")
        self.assertIn("00:00:01,500 --> 00:00:02,500\nMina: Go home.", words)
        self.assertIn("(He nods)", words)
        last = frames.grab(target, 1280, 720, 3.9)[0]
        for part, wanted in zip(middle(last, 1280, 900, 400), frames.GREY):
            self.assertAlmostEqual(part, wanted, delta=6)
        with self.assertRaisesRegex(ValueError, "already exists"):
            frames.reel(sheet, folder / "Boards", target)
        with self.assertRaisesRegex(ValueError, "outside"):
            frames.reel(sheet, folder / "Boards", studio.ROOT / "reel.mp4")
        broken = self.out / "broken.wav"
        broken.write_text("not a sound", encoding="utf-8")
        with self.assertRaises(ValueError):
            frames.reel(sheet, folder / "Boards", folder / "Checks/second.mp4", voice=broken)
        self.assertEqual([path.name for path in (folder / "Checks").glob("second*")], [])  # The next try can use the name.


if __name__ == "__main__":
    unittest.main()
