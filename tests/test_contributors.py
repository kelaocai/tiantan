"""Verify the shared contributor cards stay included in both published viewers."""
import pathlib
import unittest
from tools import atlas
from tools.daylight import gallery

ROOT = pathlib.Path(__file__).resolve().parents[1]


class ContributorsTests(unittest.TestCase):
    def test_shared_credit_assets_are_equal_and_packaged(self):
        for name in ("contributors.js", "contributors.css"):
            self.assertIn(name, atlas.STATIC)
            self.assertIn(name, gallery.STATIC)
            self.assertEqual((ROOT / "docs/atlas" / name).read_bytes(),
                             (ROOT / "docs/daylight" / name).read_bytes())
        for directory in ("atlas", "daylight"):
            page = (ROOT / "docs" / directory / "index.html").read_text()
            self.assertIn('id="contributors"', page)
            self.assertIn('href="contributors.css"', page)
            self.assertIn('src="contributors.js"', page)
        page = (ROOT / "docs/atlas/index.html").read_text()
        self.assertIn("img-src 'self' https://avatars.githubusercontent.com;", page)
        self.assertIn("connect-src 'none';", page)
