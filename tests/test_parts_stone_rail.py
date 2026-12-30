"""Assembly and mesh checks for stone_rail."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import parts_stone_rail as part
from geom import MATS, Mesh


class TestStoneRail(unittest.TestCase):
    def check_mesh(self, **params):
        q = part.build(**params)
        self.assertIsInstance(q, Mesh)
        v = np.asarray(q.v).reshape(-1, 10)
        f = np.asarray(q.f).reshape(-1, 3)
        self.assertTrue(np.isfinite(v).all())
        self.assertTrue(0 <= f.min() <= f.max() < len(v))
        self.assertTrue(((v[:, 8] >= 0) & (v[:, 8] < len(MATS))).all())
        np.testing.assert_allclose(np.linalg.norm(v[:, 3:6], axis=1), 1.0, atol=1.0e-5)
        p = v[f, :3]
        normals = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        self.assertTrue((np.linalg.norm(normals, axis=1) > 1.0e-10).all())
        alignment = np.sum(normals * v[f, 3:6].mean(axis=1), axis=1)
        self.assertTrue((alignment > 0).all(), f"{(alignment <= 0).sum()} flipped faces")
        return v

    def test_bearings(self):
        for span, rise in [(1.86, 0.0), (1.95, 0.63), (1.6, -0.35)]:
            v = self.check_mesh(span=span, rise=rise)
            a = part.anchors(span=span, rise=rise)
            np.testing.assert_allclose(np.subtract(a["right"], a["left"]), (span, 0, rise))
            for k in ["left", "right"]:
                x, _, z = a[k]
                foot = v[
                    (np.abs(v[:, 0] - x) < 0.15)
                    & ((np.abs(v[:, 1] - part.Y) > 0.13) | (v[:, 2] > z + 1.1))
                ]
                self.assertAlmostEqual(foot[:, 2].min(), z, places=5)
                self.assertAlmostEqual(foot[:, 2].max(), a[k + "_top"][2], places=5)
            panel = np.asarray(part.rail(span, rise / span).v).reshape(-1, 10)
            self.assertAlmostEqual(panel[:, 0].min(), 0.1175, places=5)
            self.assertAlmostEqual(panel[:, 0].max(), span - 0.1175, places=5)

    def test_opening(self):
        for span in (1.4, 1.86, 2.3):
            a = part.anchors(span=span)
            self.assertAlmostEqual(a["panel_right"][0] - a["panel_left"][0], span - 0.235)
            self.assertAlmostEqual(a["left"][0] - part.FOOT - a["opening"][0], 0.022)
            self.assertAlmostEqual(a["left"][1] - part.FOOT - a["opening"][1], 0.022)
            self.assertAlmostEqual(a["left"][2], 0.5905)
            rail = np.asarray(part.rail(span).v).reshape(-1, 10)
            bed = rail[rail[:, 2] < 0.01, 0]
            np.testing.assert_allclose([bed.min(), bed.max()], [0.148, span - 0.148], atol=1e-6)

    def test_two_bays(self):
        for distance in [7.915, 8.15]:
            v = np.asarray(part.between_openings(spacing=distance).v).reshape(-1, 10)
            feet = v[np.abs(v[:, 2] - part.DECK) < 1e-6, :3]
            end = distance - 3.84 / 2 - 0.17
            for x in (2.35, (2.35 + end) / 2, end):
                self.assertTrue((abs(feet[:, 0] - x) < 0.145).any())
            self.assertGreaterEqual(v[:, 0].min(), 2.18)
            self.assertLessEqual(v[:, 0].max(), distance - 3.84 / 2)

    invalid = [dict(span=0.3), dict(rise=2.0), dict(span=float("nan"))]

    def test_invalid(self):
        for spec in self.invalid:
            for fn in [part.anchors, part.build]:
                with self.subTest(spec=spec, fn=fn.__name__), self.assertRaises(ValueError):
                    fn(**spec)


if __name__ == "__main__":
    unittest.main()
