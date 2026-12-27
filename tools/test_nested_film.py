from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import make_image


class NestedFilmTest(unittest.TestCase):
    def test_nearest_project_owns_its_own_results(self):
        with tempfile.TemporaryDirectory() as d:
            outer = Path(d).resolve()
            (outer / "Learning").mkdir()
            inner = outer / "pilot"
            art = inner / "art"
            art.mkdir(parents=True)
            with patch.object(make_image.film, "current", return_value=inner):
                self.assertEqual(make_image.film_of(art), inner)
                self.assertEqual(make_image.film_of(outer / "other"), outer)
            (inner / "Learning").mkdir()
            with patch.object(make_image.film, "current", return_value=outer):
                self.assertEqual(make_image.film_of(art), inner)
