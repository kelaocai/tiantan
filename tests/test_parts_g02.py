"""Assembly and mesh checks for g02."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import parts_g02 as part
from geom import MATS, Mesh


class TestG02(unittest.TestCase):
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

    def test_two_placements(self):
        east = self.check_mesh()
        west = self.check_mesh(x=-2.95)
        np.testing.assert_allclose(east[:, 0] - west[:, 0], 5.9, atol=1e-6)
        self.assertEqual(part.anchors(x=-2.95)["platform"], (-2.95, -5.44, 0.5905))
        self.assertAlmostEqual(part.anchors()["center"][2], 0.842)
        self.assertAlmostEqual(part.anchors()["splice"][2], east[:, 2].max(), places=5)

    def test_contact(self):
        for shaft, height in [(0.253, 0.2515), (0.27, 0.28)]:
            v = self.check_mesh(shaft=shaft, height=height)
            stone = v[v[:, 8] == part.ST]
            wood = v[v[:, 8] == part.RED]
            self.assertAlmostEqual(stone[:, 2].min(), 0.5905, places=6)
            self.assertAlmostEqual(wood[:, 2].min(), stone[:, 2].max(), places=6)
            self.assertAlmostEqual(wood[:, 2].min(), 0.5905 + height, places=6)
            np.testing.assert_allclose(
                np.hypot(wood[:, 0] - 2.95, wood[:, 1] + 5.44), shaft, atol=1.0e-6
            )

    def test_original_splice_and_seat(self):
        for x in (-2.95, 2.95):
            for height, shaft in [(0.2515, 0.253), (0.28, 0.27)]:
                params = dict(x=x, height=height, shaft=shaft)
                v = self.check_mesh(**params)
                anchors = part.anchors(**params)
                wood = v[v[:, 8] == part.RED, :3]
                ref = Mesh().cyl((x, -5.44, 0.572), shaft, 6.669, part.RED, 14)
                ring = np.asarray(ref.v).reshape(-1, 10)[1:29:2, :2]
                np.testing.assert_allclose(wood[1:28:2, :2], ring, atol=1e-6)
                np.testing.assert_allclose(wood[1::2, 2], anchors["splice"][2], atol=1e-6)
                stone = v[v[:, 8] == part.ST, :3]
                for p in wood[::2]:
                    self.assertLess(np.linalg.norm(stone - p, axis=1).min(), 1e-6)
                np.testing.assert_allclose(wood[::2, 2], anchors["center"][2], atol=1e-6)

    def test_surface_seams(self):
        from collections import Counter

        q = part.build()
        v = np.asarray(q.v).reshape(-1, 10)[:, :3]
        pos, idx = np.unique(v, axis=0, return_inverse=True)
        faces = idx.ravel()[np.asarray(q.f).reshape(-1, 3)]
        edges = Counter((x, y) for face in faces for x, y in zip(face, np.roll(face, -1)))
        # The only open rims mate to the deck and the upper shaft.
        self.assertEqual(max(edges.values()), 1)
        rims = [(x, y) for x, y in edges if (y, x) not in edges]
        self.assertEqual(len(rims), 98 + 14)
        z = pos[np.array(rims), 2]
        np.testing.assert_allclose(z[:, 0], z[:, 1])
        self.assertEqual(np.isclose(z[:, 0], 0.5905).sum(), 98)
        self.assertEqual(np.isclose(z[:, 0], 1.792).sum(), 14)

    invalid = [
        dict(shaft=0.35),
        dict(radius=-1),
        dict(x=17),
        dict(height=float("nan")),
        dict(lower=False),
    ]

    def test_invalid(self):
        for spec in self.invalid:
            for fn in [part.anchors, part.build]:
                with self.subTest(spec=spec, fn=fn.__name__), self.assertRaises(ValueError):
                    fn(**spec)


if __name__ == "__main__":
    unittest.main()
