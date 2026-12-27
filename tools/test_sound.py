from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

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

    def test_file_without_sound(self):
        path = self.folder / "mute.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=s=64x64:d=1", str(path)], check=True)
        with self.assertRaisesRegex(ValueError, "No sound"):
            sound.check(path)


if __name__ == "__main__":
    unittest.main()
