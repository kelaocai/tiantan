"""Assembly and mesh checks for gate_door."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import parts_gate_door as part
from geom import MATS, Mesh


class TestGateDoor(unittest.TestCase):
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

    def test_leaf_and_frame(self):
        self.check_mesh()
        for w, h in [(4.4, 4.55), (3.86, 4.23)]:
            left, right, frame = part.pieces(width=w, height=h)
            a = part.anchors(width=w, height=h)
            self.assertAlmostEqual(a["lintel"][2], h + part.DECK)
            self.assertGreater(len(frame.f), 0)
            x, y = [np.asarray(q.v).reshape(-1, 10) for q in (left, right)]
            self.assertAlmostEqual(y[:, 0].min(), part.JOINT / 2, places=5)
            self.assertAlmostEqual(x[:, 0].min() - a["left"][0], part.JOINT / 2, places=5)
            self.assertAlmostEqual(a["right"][0] - y[:, 0].max(), part.JOINT / 2, places=5)
            for leaf in (x, y):
                for z in (
                    np.linspace(0.067, 0.933, 9) * (h - part.BOTTOM - part.HEAD_GAP)
                    + part.DECK
                    + part.BOTTOM
                ):
                    ring = leaf[(leaf[:, 8] == part.BRONZE) & (np.abs(leaf[:, 2] - z) < 1.0e-5)]
                    self.assertGreaterEqual(len(ring), 9)
        self.check_mesh(width=3.86, height=4.23)

    def test_sweep(self):
        for width in (3.7, 4.4, 4.6):
            c = part.clearances(width=width)
            self.assertGreater(min(c.values()), 0)
            for angle in (0, 4, 45, 90):
                left, right, _ = part.pieces(width=width, angle=angle)
                for mesh, sign in [(left, -1), (right, 1)]:
                    v = np.asarray(mesh.v).reshape(-1, 10)
                    x = sign * v[:, 0]
                    self.assertGreaterEqual(x.min() * 2 + 1e-6, c["leaves"])
                    self.assertGreaterEqual(width / 2 - x.max() + 1e-6, c["jamb"])
                    self.assertAlmostEqual(v[:, 2].min(), part.DECK + 0.120, places=5)
                    self.assertAlmostEqual(v[:, 2].max(), part.DECK + 4.55 - 0.012, places=5)

    def test_axis_and_threshold(self):
        a = part.anchors()
        np.testing.assert_allclose(a["threshold"], [0, -5.44, 0.7025])
        for side in ["left", "right"]:
            np.testing.assert_allclose(a[side + "_top"][:2], a[side + "_bottom"][:2])
            self.assertAlmostEqual(a[side + "_top"][2], 5.1405)
        for angle in (30, 90):
            self.assertEqual(a, part.anchors(angle=angle))
            self.check_mesh(angle=angle)

    invalid = [
        dict(angle=-1),
        dict(angle=91),
        dict(angle=True),
        dict(width=5.4),
        dict(width=3),
        dict(height=0),
        dict(width=float("nan")),
    ]

    def test_invalid(self):
        for spec in self.invalid:
            for fn in [part.anchors, part.build]:
                with self.subTest(spec=spec, fn=fn.__name__), self.assertRaises(ValueError):
                    fn(**spec)


if __name__ == "__main__":
    unittest.main()
