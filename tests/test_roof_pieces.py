"""Check that individual roof courses produce reusable nonempty tile meshes."""
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from tiantan import ROOFS, tiles, pantile, roof_pt
from palette import BLUE


class RoofPieceTests(unittest.TestCase):
    def test_three_roofs_have_independent_tile_profiles(self):
        for roof in ROOFS:
            ro, ri, h0, h1, pitch, sectors, ribs = roof
            fine = (ro, ri, h0, h1, pitch, sectors * ribs, 1)
            for course in (0, 7, 13):
                u0, u1 = course / 14, (course + 1) / 14
                with self.subTest(roof=ro, course=course):
                    barrel = tiles(fine, BLUE, u0, u1, cap=True)
                    pan = pantile(fine, u0, u1)
                    self.assertTrue(barrel.v and barrel.f)
                    self.assertTrue(pan.v and pan.f)
                    self.assertIs(barrel, tiles(fine, BLUE, u0, u1, cap=True))
                    self.assertIs(pan, pantile(fine, u0, u1))
                    self.assertLess(roof_pt(fine, u0)[0], ro + .01)
                    self.assertGreater(roof_pt(fine, u1)[0], ri - .01)
