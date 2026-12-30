"""Assembly and mesh checks for three_flights."""

import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import parts_three_flights as part
from geom import MATS, Mesh


class TestThreeFlights(unittest.TestCase):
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

    def test_runs(self):
        for options in [{}, dict(deck=1.67, n=10, length=4.1)]:
            d = part.Dimensions(**options)
            a = part.anchors(**options)
            self.assertAlmostEqual(math.dist(a["bottom"], a["top"]), d.length)
            self.assertEqual(len(a), 36)
            self.assertAlmostEqual(a["east_left_2"][2], d.deck + 0.1)
            v = self.check_mesh(**options)
            relief = v[v[:, 8] == part.ST4]
            self.assertEqual(len(relief), 211 * 785)
            self.assertAlmostEqual(np.ptp(relief[:, 0]), d.slab - 0.256, places=5)
            for step in range(d.n):
                sel = (v[:, 0] > 0.8) & (v[:, 0] < 2.0) & (v[:, 5] > 0.99)
                sel &= (
                    np.abs(v[:, 1] - part.EDGE + d.run - (step + 0.5) * d.pitch)
                    < d.pitch / 2 - 0.002
                )
                self.assertAlmostEqual(v[sel, 2].max(), (step + 1) * d.rise, delta=2.0e-6)

    def test_gate_fit(self):
        for mode, dz in [("original", 0.0575), ("flush", 0)]:
            a = part.anchors(mode=mode)
            v = self.check_mesh(mode=mode)
            self.assertAlmostEqual(a["top"][2] - a["landing"][2], dz)
            self.assertAlmostEqual(a["bottom"][1], -8.122)
            self.assertAlmostEqual(a["center_right_post"][0], 2.35)
            self.assertAlmostEqual(v[:, 2].min(), 0, places=5)
            for name in ("west", "center", "east"):
                self.assertGreater(a[name + "_right"][0], a[name + "_left"][0])
                for side in ("left", "right"):
                    for i in range(3):
                        x, y, z = a[f"{name}_{side}_{i}"]
                        seat = v[
                            (np.abs(np.abs(v[:, 0] - x) - 0.17) < 2e-6)
                            & (abs(v[:, 1] - y) < 0.161)
                            & (v[:, 8] == part.ST)
                            & (v[:, 5] > 0.9999)
                        ]
                        self.assertGreaterEqual(len(seat), 4)
                        self.assertAlmostEqual(seat[:, 2].max(), z, places=5)

    def test_platform_clearance(self):
        # Lower and upper platform corners are bevelled. Check the outer
        # profile at each height including the ledge under the top slab.
        for mode in ("original", "flush"):
            xyz = np.asarray(part.build(mode=mode).v).reshape(-1, 10)[:, :3]
            for (ya, za), (yb, zb) in zip(part.SEAT, part.SEAT[1:]):
                if za == zb:
                    continue
                points = xyz[(xyz[:, 2] > za + 1e-6) & (xyz[:, 2] < zb - 1e-6)]
                limit = ya + (yb - ya) * (points[:, 2] - za) / (zb - za)
                self.assertTrue((points[:, 1] <= limit + 1e-6).all())
            a = part.anchors(mode=mode)
            for name in ("west", "center", "east"):
                for side in ("left", "right"):
                    x, y, z = a[f"{name}_{side}_post"]
                    self.assertAlmostEqual(abs(x - a[f"{name}_{side}"][0]) - 0.148, 0.022)
                    self.assertAlmostEqual(y - 0.148 + 7.014, 0.022)
                    self.assertAlmostEqual(z, part.DECK)

    invalid = [
        dict(mode="bad"),
        dict(mode="flush", n=10),
        dict(deck=4.5),
        dict(n=1),
        dict(n=True),
        dict(slab=4),
        dict(length=float("inf")),
    ]

    def test_invalid(self):
        for spec in self.invalid:
            for fn in [part.anchors, part.build]:
                with self.subTest(spec=spec, fn=fn.__name__), self.assertRaises(ValueError):
                    fn(**spec)


if __name__ == "__main__":
    unittest.main()
