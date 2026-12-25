"""Check that individual roof courses produce reusable nonempty tile meshes."""
import unittest
import sys
from unittest.mock import patch
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import tiantan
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

    def test_completed_southern_rafters_and_boards_stay_separate(self):
        calls = []
        with patch.object(tiantan, 'obj', side_effect=lambda mesh, *args, **kw: calls.append((mesh, kw))):
            tiantan.roof_set(0, ROOFS[0])
        for kind, expected in (('椽', 48 * ROOFS[0][6]), ('望板', 48 * 20)):
            selected = [kw for _, kw in calls if kw.get('group', '').endswith(' · ' + kind)]
            whole = [kw for kw in selected if not kw.get('name')]
            parts = [kw for kw in selected if kw.get('name')]
            self.assertEqual(len(parts), expected)
            self.assertEqual(len(whole), 48)
            self.assertTrue(all(not (start <= 120 < end) for kw in whole for start, end in [kw['life']]))
            self.assertTrue(all(start <= 120 < end for kw in parts for start, end in [kw['life']]))
        backing = next(mesh for mesh, kw in calls if kw.get('group', '').endswith(' · 瓦胎'))
        vertices = np.frombuffer(backing.v, dtype=np.float32).reshape(-1, 10)
        ro, ri = ROOFS[0][:2]
        for x, y, z in vertices[:, :3]:
            u = (ro - np.hypot(x, y)) / (ro - ri)
            if .02 < u < .98:
                self.assertLess(z - roof_pt(ROOFS[0], u)[2], -.065)
