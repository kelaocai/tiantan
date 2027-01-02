"""The whole atlas uses the project mark and local-only language selection."""
import pathlib
import unittest
from tools import atlas
from tools.daylight import gallery
ROOT = pathlib.Path(__file__).resolve().parents[1]

class LocaleBrandTests(unittest.TestCase):
    def test_mark_and_locale_are_shared_and_packaged(self):
        self.assertIn('locale.js', atlas.STATIC)
        self.assertIn('locale.js', gallery.STATIC)
        self.assertEqual((ROOT/'docs/atlas/locale.js').read_bytes(),(ROOT/'docs/daylight/locale.js').read_bytes())
        for folder in ('docs/atlas','docs/daylight'):
            self.assertEqual((ROOT/folder/'mark.svg').read_bytes(),(ROOT/'docs/images/cobuild/logo-dark.svg').read_bytes())
        for file,src,entry in [('docs/atlas/index.html','locale.js','atlas.js'),('docs/atlas/motifs/index.html','../locale.js','motifs.js'),('docs/atlas/research/index.html','../locale.js','research.js'),('docs/daylight/index.html','locale.js','study.js')]:
            page=(ROOT/file).read_text()
            self.assertLess(page.index('src="'+src+'"'),page.index('src="'+entry+'"'))
            self.assertIn('mark.svg?v=cobuild',page)
        s=(ROOT/'docs/atlas/locale.js').read_text()
        self.assertNotIn('fetch(',s)
        self.assertNotIn('country.is',s)
