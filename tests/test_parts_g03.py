"""Assembly and mesh checks for g03."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import parts_g03 as part
from geom import MATS, Mesh


class TestG03(unittest.TestCase):
    def check_mesh(self, **params):
        q = part.build(**params)
        self.assertIsInstance(q, Mesh)
        v = np.asarray(q.v).reshape(-1, 10)
        f = np.asarray(q.f).reshape(-1, 3)
        self.assertTrue(np.isfinite(v).all())
        self.assertTrue(0 <= f.min() <= f.max() < len(v))
        self.assertTrue(((v[:, 8] >= 0) & (v[:, 8] < len(MATS))).all())
        np.testing.assert_allclose(np.linalg.norm(v[:, 3:6], axis=1), 1.0, atol=1.0e-5)
        _, ids = np.unique(v[:, :3], axis=0, return_inverse=True)
        triangles = np.sort(ids.ravel()[f], axis=1)
        self.assertEqual(len(np.unique(triangles, axis=0)), len(f), "coincident triangles")
        p = v[f, :3]
        normals = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        self.assertTrue((np.linalg.norm(normals, axis=1) > 1.0e-10).all())
        alignment = np.sum(normals * v[f, 3:6].mean(axis=1), axis=1)
        self.assertTrue((alignment > 0).all(), f"{(alignment <= 0).sum()} flipped faces")
        return v

    def test_four_slots_and_fit(self):
        panels = [self.check_mesh(index=i) for i in range(4)]
        for i, v in enumerate(panels):
            a = part.anchors(index=i)
            np.testing.assert_allclose(
                v[:, :3].min(0), [a["left"][0], part.FRONT, a["bottom"][2]], atol=2e-6
            )
            np.testing.assert_allclose(
                v[:, :3].max(0), [a["right"][0], part.BACK, a["top"][2]], atol=2e-6
            )
            self.assertGreater(v[:, 0].min(), 8.85)
            self.assertLess(v[:, 0].max(), 14.75)
        gaps = [b[:, 0].min() - a[:, 0].max() for a, b in zip(panels, panels[1:])]
        np.testing.assert_allclose(gaps, 0.0413, atol=2e-6)
        c = part.clearances()
        self.assertAlmostEqual(c["joint"], 0.0413)
        self.assertGreater(c["base"], 0.008)
        self.assertGreater(c["shaft"], 0.145)

    def test_resize(self):
        v = self.check_mesh(width=1.32, height=4.0)
        np.testing.assert_allclose(np.ptp(v[:, [0, 2]], axis=0), (1.32, 4), atol=2e-6)
        self.assertAlmostEqual(part.clearances(1.32)["joint"], 0.155)

    def test_lattice_boundary(self):
        # Weld by position for this check. Every exposed edge has one reverse.
        from collections import Counter

        for a, h in [(0.63085, 3.91), (0.574, 3.11647)]:
            q = part._lattice(a, 0, h)
            v = np.asarray(q.v).reshape(-1, 10)[:, :3]
            _, idx = np.unique(v, axis=0, return_inverse=True)
            faces = idx.ravel()[np.asarray(q.f).reshape(-1, 3)]
            edges = Counter((x, y) for face in faces for x, y in zip(face, np.roll(face, -1)))
            self.assertTrue(all(n == 1 and edges[y, x] == 1 for (x, y), n in edges.items()))
            np.testing.assert_allclose(v.min(0), [-a, part.LATTICE_FRONT, 0], atol=1e-6)
            np.testing.assert_allclose(v.max(0), [a, part.LATTICE_FRONT + 0.023, h], atol=1e-6)

    def test_wall_and_posts(self):
        for width in (1.4337, 1.32, 1.47):
            c = part.clearances(width)
            for i, x in [(0, 8.85), (3, 14.75)]:
                v = self.check_mesh(index=i, width=width)
                a = part.anchors(index=i, width=width)
                np.testing.assert_allclose(
                    [v[:, 0].min(), v[:, 0].max()], [a["left"][0], a["right"][0]], atol=2e-6, rtol=0
                )
                self.assertAlmostEqual(v[:, 1].max(), -5.44 + 0.632 - 0.281 / 2, places=6)
                self.assertAlmostEqual(v[:, 2].min(), 0.51 + 0.161 / 2, places=6)
                self.assertAlmostEqual(v[:, 2].max(), 5.38357, places=5)
                radius = np.hypot(v[:, 0] - x, v[:, 1] + 5.44)
                self.assertGreaterEqual(radius.min() + 2e-6, 0.39 + c["base"])
                self.assertGreater(c["base"], 0)
                self.assertAlmostEqual(c["shaft"] - c["base"], 0.39 - 0.253)

    invalid = [
        dict(width=1.475),
        dict(index=4),
        dict(index=True),
        dict(height=float("inf")),
        dict(width=0.45),
    ]

    def test_invalid(self):
        for spec in self.invalid:
            for fn in [part.anchors, part.build]:
                with self.subTest(spec=spec, fn=fn.__name__), self.assertRaises(ValueError):
                    fn(**spec)


if __name__ == "__main__":
    unittest.main()
