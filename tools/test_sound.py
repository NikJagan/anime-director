import contextlib
import io
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import frames
import sound


@unittest.skipUnless(shutil.which("ffmpeg"), "needs FFmpeg")
class SoundTests(unittest.TestCase):
    """Every fault here is planted."""
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.folder = Path(cls.temp.name)

    def make(self, name, chain, length=4):
        path = self.folder / (name + ".wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", chain, "-t", str(length), str(path)], check=True)
        return path

    def text(self, *args, **more):
        return " / ".join(item for _, item in sound.check(*args, **more)[2])

    def test_hole_in_the_sound(self):
        path = self.make("hole", "anoisesrc=a=0.1:c=pink:s=1,volume=0:enable='between(t,2,2.1)'")
        flags = sound.check(path)[2]
        self.assertTrue(any("Total silence" in item and abs(when - 2) < 0.05 for when, item in flags), flags)

    def test_background_jump_at_a_cut(self):
        path = self.make("jump", "anoisesrc=a=0.3:c=pink:s=1,volume=0.1:enable='gte(t,2)'")
        self.assertIn("Background jumps -", self.text(path, cuts=[2]))
        self.assertNotIn("Background jumps", self.text(path, cuts=[1]))

    def test_a_pause_in_the_talk_is_not_a_jump(self):
        # Speech stops half a second before the cut, so the quietest tenth changes and the cut itself doesn't.
        path = self.make("pause", "anoisesrc=a=0.3:c=pink:s=1,volume=0.05:enable='between(t,1.5,2.5)+gte(t,3)'")
        self.assertNotIn("Background jumps", self.text(path, cuts=[2]))

    def test_click(self):
        path = self.make("click", "aevalsrc='0.005*sin(3000*t)+if(between(t,1.5,1.503),0.6*random(0)-0.3,0)':s=48000")
        self.assertEqual([round(when, 1) for when in sound.clicks(path)], [1.5])
        self.assertEqual(len(sound.check(path)[0]["clicks"]), 1)
        self.assertEqual(sound.clicks(self.make("tone", "sine=f=5000:r=48000,volume=0:enable='lt(t,1)'")), [])  # A sound that stays isn't a click.

    def test_a_line_that_is_heard_twice(self):
        """A voice that stayed in the music, moved with it. This happened in Trishul, about 22 dB down."""
        line = "anoisesrc=a=0.5:s=1:r=48000,atrim=0:1.4,volume='0.2+0.8*abs(sin(9*t))':eval=frame"
        music = "sine=f=220:r=48000,volume=0.6[c];anoisesrc=a=0.004:s=7:r=48000[d];"
        path = self.make("twice", f"{line},asplit[one][two];[one]adelay=3000[a];[two]volume=-20dB,adelay=4300[b];{music}[a][b][c][d]amix=inputs=4:normalize=0:duration=longest", 8)
        whole, _, flags = sound.check(path)
        self.assertEqual(len(whole["faint"]), 1, whole["faint"])
        copy, end, loud, far = whole["faint"][0]
        self.assertAlmostEqual(copy - loud, 1.3, places=2)
        self.assertTrue(4.2 < copy < 4.8 and 5 < end < 6 and 15 < far < 25, whole["faint"])
        self.assertEqual(whole["again"], [])
        self.assertTrue(any("second time" in text and abs(when - copy) < .01 for when, text in flags), flags)
        once = self.make("once", f"{line},adelay=3000[a];{music}[a][c][d]amix=inputs=3:normalize=0:duration=longest", 8)
        self.assertEqual(sound.twice(once), [])
        loop = self.make("loop", f"{line},asplit[one][two];[one]adelay=1000[a];[two]adelay=3500[b];{music}[a][b][c][d]amix=inputs=4:normalize=0:duration=longest", 8)
        whole = sound.check(loop)[0]
        self.assertEqual((whole["faint"], len(whole["again"])), ([], 1))
        self.assertAlmostEqual(whole["again"][0][1] - whole["again"][0][0], 2.5, places=2)

    def test_the_long_numbers_never_run_over(self):
        """One sample in a lot of silence, and noise at full strength: the two worst cases for the 16 bits."""
        click = self.make("lone click", "aevalsrc='if(between(mod(t,0.41),0.2,0.2002),0.9,0)':s=48000", 4)
        self.assertEqual({round(later / .41, 2) % 1 for _, _, later, _, _ in sound.twice(click)} - {0.0, 1.0}, set())
        self.assertEqual(sound.twice(self.make("full noise", "anoisesrc=a=1:s=3:r=48000", 5)), [])
        self.assertEqual(sound.twice(self.make("nothing", "anullsrc=r=48000", 5)), [])
        self.assertEqual(sound.twice(self.make("very short", "anoisesrc=a=0.5:s=3:r=48000", .3)), [])

    def test_where_a_phone_loses_most(self):
        path = self.make("giant", "sine=f=1000:r=48000,volume=0:enable='gte(t,4)'[a];sine=f=60:r=48000,volume=0:enable='lt(t,4)'[b];[a][b]amix=normalize=0", 8)
        whole = sound.check(path)[0]
        far, when = whole["weakest"]
        self.assertTrue(far > 9 and when > 3.5, whole["weakest"])

    def test_how_much_voice_was_compared(self):
        voice = self.make("short voice", "sine=f=300,volume=-20dB:eval=frame,volume=0:enable='gte(t,1)'")
        rest = self.make("quiet rest", "sine=f=500,volume=-40dB")
        self.assertAlmostEqual(sound.check(voice, voice=voice, rest=rest)[0]["speech"], 1, delta=.1)

    def test_picture_of_the_sound(self):
        path = self.make("long", "sine=f=3000:r=48000", 25)
        target = sound.draw_sound(self.folder / "sound.png", path, [1.0], 25)
        wide, high, _ = frames.look(target)
        self.assertEqual((wide, high), (1600, 2 * 334))  # 20 seconds to a row.
        pixels = frames.grab(target, wide, high)[0]

        def bright(x, y):
            return sum(pixels[(y * wide + x) * 3:(y * wide + x) * 3 + 3])
        self.assertAlmostEqual(max(range(300), key=lambda y: bright(800, y)), 225, delta=20)  # 3 kHz of 12 is a quarter up.
        self.assertEqual(max(bright(1000, y) for y in range(334, 634)), sum(frames.INK))  # The second row stops at 0:25.

    def test_loud_and_clipping(self):
        text = self.text(self.make("loud", "sine=f=440:r=48000,volume=20dB"))
        self.assertIn("Loudness", text)
        self.assertIn("Highest peak", text)

    def test_voice_buried_by_music(self):
        voice, rest = self.make("voice", "sine=f=300,volume=-20dB"), self.make("music", "sine=f=500,volume=-18dB")
        self.assertIn("Voice is only", self.text(voice, voice=voice, rest=rest))
        soft = self.make("soft", "sine=f=500,volume=-40dB")
        self.assertNotIn("Voice is only", self.text(voice, voice=voice, rest=soft))

    def test_empty_voice_track(self):
        self.assertEqual(sound.under([-120] * 200, [-30] * 200, 4), [])

    def test_bass_lost_on_a_phone(self):
        self.assertIn("phone speaker", self.text(self.make("bass", "sine=f=60")))

    def test_music_that_falls_away_and_stops(self):
        path = self.make("song", "sine=f=440:r=48000,volume=0.05:enable='between(t,6,8)',volume=0:enable='gte(t,12)'", 15)
        heard = sound.levels(path)
        [(start, end)] = sound.played(heard)
        self.assertEqual((start, round(end)), (0, 12))
        [(when, lasts, far)] = sound.dips(heard)
        self.assertTrue(5 < when <= 6 and 2 <= lasts <= 4 and far > 20, (when, lasts, far))

    def test_the_plan_against_the_track(self):
        plan = [(2, 10, "Flute", ""), (10, 20, "Drums", ""), (30, 40, "Bells", "")]
        self.assertEqual(sound.against(plan, [(22, 28)], [(2.3, 20.6), (30, 40.5)]), [])  # A song that fades into the next counts as one, and a tail may ring.
        for spans, when, says in (([(5, 20), (30, 40)], 2, "starts 3.0 s late, at 0:05.00"), ([(1, 20), (30, 40)], 2, "starts 1.0 s early"),
                                  ([(2, 17), (30, 40)], 20, "stops 3.0 s early, at 0:17.00"), ([(2, 12), (13, 20), (30, 40)], 12, "comes back at 0:13.00"),
                                  ([(2, 20)], 30, "planned to 0:40.00 and none plays"), ([(2, 20), (30, 40), (50, 60)], 50, "nobody planned it")):
            [(at, text)] = sound.against(plan, [], spans)
            self.assertEqual(at, when, text)
            self.assertIn(says, text)
        self.assertIn("Music plays for 2.0 s of the silence you planned to 0:28.00", str(sound.against(plan, [(22, 28)], [(2, 24), (30, 40)])))

    def test_the_plan_against_a_real_file(self):
        self.make("rough", "sine=f=220:r=48000", 15)
        song = self.make("late song", "sine=f=440:r=48000,volume=0:enable='lt(t,4)'", 15)
        (self.folder / "rough.mp4").write_bytes(Path(self.folder / "rough.wav").read_bytes())
        cues = self.folder / "cues.csv"
        cues.write_text("start,end,sound,kind,job,file,source and licence,note\n0:01,0:15,Flute,music,,,,\n0:00,0:01,Nothing,silence,,,,\n", encoding="utf-8")
        text = self.film("--music", str(song), "--cues", str(cues)).stdout
        self.assertIn("The plan and the track differ:\n  0:01.00  Music starts 3.0 s late, at 0:04.00", text)
        cues.write_text("start,end,sound,kind,job,file,source and licence,note\n0:04,0:15,Flute,music,,,,\n", encoding="utf-8")
        self.assertIn("where you planned it", self.film("--music", str(song), "--cues", str(cues)).stdout)

    def test_where_a_hit_starts(self):
        path = self.make("hits", "anoisesrc=a=0.003:s=2,volume=40:enable='between(t,1.5,1.7)+between(t,3,3.1)'")
        heard = sound.levels(path)
        for when, starts in ((1.4, 1.5), (1.8, 1.5), (3.2, 3)):
            place, loud, rise = sound.begins(heard, when)
            self.assertAlmostEqual(place, starts, delta=.03)
            self.assertAlmostEqual(loud, starts, delta=.03)
            self.assertGreater(rise, 20)
        self.assertIsNone(sound.begins(heard, 2.4))
        grows = [-35.0] * 100 + [-30.0, -26.0, -22.0, -19.0, -16.0, -14.0] + [-14.0] * 50  # A whoosh over music starts at 2.0, not where it is steepest.
        self.assertAlmostEqual(sound.begins(grows, 2.1)[0], 2, delta=.021)
        swing = [-60.0] * 100 + [-50.0 + step for step in range(15)] + [-8.0] * 5 + [-20.0] * 50  # The blow lands at 2.3, after a swing.
        self.assertEqual(sound.begins(swing, 2.2)[:2], (2, 2.3))
        with mock.patch.object(sound, "levels", return_value=swing), mock.patch.object(sys, "argv", ["sound.py", str(path), "--hits", "2.2"]), \
                contextlib.redirect_stdout(io.StringIO()) as text:
            sound.main()
        self.assertIn("starts at 0:02.00 and gets loud at 0:02.30", text.getvalue())
        self.assertIn("--cuts 0:02.30\n", text.getvalue())
        done = subprocess.run([sys.executable, str(Path(sound.__file__)), str(path), "--hits", "0:01.6,0:02.4"], capture_output=True, text=True, encoding="utf-8")
        self.assertIn("0:01.60  A sound starts at 0:01.50", done.stdout, done.stderr)
        self.assertIn("0:02.40  No sound starts suddenly", done.stdout)
        self.assertRegex(done.stdout, r"frames\.py joins .* --cuts 0:01\.50\n")

    def test_an_ending_that_is_cut_off_and_a_planned_silence(self):
        self.assertIn("still loud when it ends", self.text(self.make("cut off", "anoisesrc=a=0.3:s=3")))
        self.assertNotIn("still loud", self.text(self.make("room tone", "anoisesrc=a=0.003:s=3")))
        path = self.make("quiet end", "anoisesrc=a=0.3:s=3,volume=0:enable='gte(t,3)'")
        self.assertNotIn("still loud", self.text(path))
        self.assertIn("Total silence", self.text(path))
        self.assertNotIn("Total silence", self.text(path, silences=[(3, 4, "Nothing", "")]))
        self.assertIn("Total silence", self.text(path, silences=[(3, 3.5, "Nothing", "")]))

    def film(self, *more):
        return subprocess.run([sys.executable, str(Path(sound.__file__)), str(self.folder / "rough.mp4"), *more], capture_output=True, text=True, encoding="utf-8")

    def test_the_weakest_moment_is_a_loud_one(self):
        whole, phone = {"threes": [(3, -20), (6, -21), (9, -50)]}, {"threes": [(3, -21), (6, -26), (9, -90)]}
        self.assertEqual(sound.weakest(whole, phone), (5, 3))  # A phone loses 40 dB of the quiet part, and nobody misses it.

    def test_a_song_with_a_cover(self):
        song = self.folder / "song.m4a"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=a=0.1:d=4", "-f", "lavfi", "-i", "testsrc=s=64x64:r=25:d=0.04", "-map", "0", "-map", "1",
                        "-c:a", "aac", "-c:v", "mjpeg", "-pix_fmt", "yuvj420p", "-disposition:v:0", "attached_pic", str(song)], check=True)
        done = subprocess.run([sys.executable, str(Path(sound.__file__)), str(song)], capture_output=True, text=True, encoding="utf-8")
        self.assertIn("Loudness", done.stdout, done.stderr)
        self.assertNotIn("The picture ends", done.stdout)

    def test_a_sound_that_stops_before_the_picture(self):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=64x36:r=12:d=4", "-f", "lavfi", "-i", "anoisesrc=a=0.3:s=3:d=2",
                        str(self.folder / "rough.mp4")], check=True)
        text = self.film("--no-cuts").stdout
        self.assertNotIn("The picture ends", text)
        text = self.film().stdout
        self.assertIn("The picture ends at 0:04.00 and the sound at 0:02.00", text)
        self.assertIn("Only repeats after 0.4 to 6 seconds are found", text)

    def test_map_of_music_that_is_only_planned(self):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=64x36:r=12:d=70", str(self.folder / "rough.mp4")], check=True)
        cues = self.folder / "cues.csv"
        head = "start,end,sound,kind,job,file,source and licence,note\n"
        cues.write_text(head + "0:02,0:03,Door,hit,,,,\n0:55,1:05,Soft flute,music,She decides,,,\n", encoding="utf-8")
        done = self.film("--map", str(self.folder / "music.png"), "--cues", str(cues))
        self.assertIn("Planned 1: 0:55.00 to 1:05.00  Soft flute. She decides", done.stdout, done.stderr)
        self.assertIn("no sound yet", done.stdout)
        self.assertEqual(frames.look(self.folder / "music.png")[:2], (1920, 2 * (90 + 120 + 58)))  # A minute to a row.
        cues.write_text(head + "1:20,1:25,Late song,music,,,,\n", encoding="utf-8")
        self.assertIn("starts after the film ends", self.film("--map", str(self.folder / "late.png"), "--cues", str(cues)).stdout)
        self.assertIn("already exists", self.film("--map", str(self.folder / "music.png"), "--cues", str(cues)).stderr)
        self.assertIn("--map", self.film("--cues", str(cues)).stderr)
        for rows, says in (("0:02,0:03,Door,hit,,,,\n", "has the kind music"), ("0:02,,Flute,music,,,,\n", "needs a start and an end"),
                           ("0:09,0:03,Flute,music,,,,\n", "ends before it starts")):
            cues.write_text(head + rows, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, says):
                sound.planned(cues)

    def test_file_without_sound(self):
        path = self.folder / "mute.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=s=64x64:d=1", str(path)], check=True)
        with self.assertRaisesRegex(ValueError, "has no sound"):
            sound.check(path)
        broken = self.folder / "broken.mp4"
        broken.write_text("half a download", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "damaged"):
            sound.check(broken)

    def test_cuts_the_director_named(self):
        path = self.folder / "soft.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=s=64x64:d=4", "-f", "lavfi", "-i",
                        "anoisesrc=a=0.3:c=pink:s=1:d=4,volume=0.1:enable='gte(t,2)'", str(path)], check=True)
        done = subprocess.run([sys.executable, str(Path(sound.__file__)), str(path), "--cuts", "0:02"], capture_output=True, text=True, encoding="utf-8")
        self.assertIn("1 cuts checked", done.stdout, done.stderr)
        self.assertIn("0:02.00  Background jumps -", done.stdout)
        self.assertIn("Does music or an effect cover a line?", done.stdout)  # It says what it could not check.


if __name__ == "__main__":
    unittest.main()
