import tempfile
from pathlib import Path
import unittest

import sound_review as sr


class Listening(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.sheet = Path(folder.name)/'cues.csv'
        self.source = self.sheet.with_name('steel.wav')
        self.source.touch()
        self.cue = '0,1,seat,effects,lock,steel.wav,recorded by crew 2026-01-02,one use\n'
        self.write(self.cue)
        self.binding = dict(action=True, frames=24, fps='24', cues_sha256=sr.fingerprint(self.sheet))
        self.data = sr.blank(self.binding)
        self.data.update(dict.fromkeys(sr.FIELDS, 'specific test finding'))
        self.data.update(strongest_frame=12, exclusive_detail='deep crack', independent_full_listen=True)
        self.row = self.data['events'][0]
        self.row.update(dict.fromkeys(sr.DETAILS, 'guard strikes steel'))
        self.row.update(kind='hit', before=6, frame=12, end=20, sound_frame=13, contact=True, cue_rows=[1])

    def write(self, body):
        self.sheet.write_text(','.join(sr.HEADER)+'\n'+body, encoding='utf8')

    def errors(self):
        return sr.issues(self.data, self.binding, self.sheet)

    def test_full(self):
        self.assertEqual(self.errors(), [])

    def test_missing(self):
        self.assertTrue(sr.issues(sr.blank(self.binding), self.binding, self.sheet))
        self.data['independent_full_listen'] = False
        self.assertTrue(self.errors())
        self.data.update(independent_full_listen=True, mono_small_speaker='TBD')
        self.assertTrue(self.errors())

    def test_changes(self):
        for key, value in [('cut_sha256', 'different'), ('action', False), ('fps', '25'), ('cues_sha256', '')]:
            self.assertTrue(sr.issues(self.data, dict(self.binding, **{key: value}), self.sheet))

    def test_offset(self):
        self.row.update(sound_frame=14)
        self.assertTrue(self.errors())
        self.row.update(delay_reason='distant viewpoint, two frames late')
        self.assertFalse(self.errors())

    def test_miss(self):
        self.row.update(kind='miss')
        self.assertTrue(self.errors())
        self.row.update(contact=False)
        self.assertFalse(self.errors())

    def test_strongest(self):
        self.data.update(strongest_frame=20)
        self.assertTrue(self.errors())

    def test_range_and_link(self):
        for kw in [dict(before=-1), dict(end=24), dict(frame=3), dict(sound_frame=False),
                   dict(cue_rows=[0]), dict(cue_rows=[])]:
            old = self.row.copy()
            self.row.update(kw)
            self.assertTrue(self.errors())
            self.row.update(old)
        self.write(self.cue.replace('0,1,', '0,0.4,'))
        self.assertTrue(self.errors())

    def test_quiet(self):
        self.row.update(kind='quiet', contact=False, sound_frame=None)
        self.assertTrue(self.errors())
        self.binding.update(action=False)
        self.write('0,0:01.000,room,silence,pause,,,hold\n')
        self.assertFalse(self.errors())
        self.row.update(sound_frame=12)
        self.assertTrue(self.errors())

    def test_repeat(self):
        self.write(self.cue*2)
        self.assertTrue(self.errors())
        self.write(''.join(self.cue.replace('one use', 'Signature: guard. Variation: '+s)
                           for s in ['near', 'far']))
        self.assertFalse(self.errors())

    def test_provenance(self):
        self.write(self.cue.replace('2026-01-02', ''))
        self.assertTrue(self.errors())
        self.write(self.cue)
        self.source.unlink()
        self.assertTrue(self.errors())

    def test_unresolved(self):
        self.data.update(open_issues=['double hit'])
        self.assertTrue(self.errors())
