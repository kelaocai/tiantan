"""Gate of Prayer · south steps. Check contact in the local frame, before T()."""

from collections import Counter
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from geom import Mesh
from palette import ST2
from parts_g01 import anchors, build


def arrays(q):
    return np.asarray(q.v).reshape(-1, 10), np.asarray(q.f).reshape(-1, 3)


class GateSteps(unittest.TestCase):
    def check_mesh(self, q):
        self.assertIsInstance(q, Mesh)
        v, f = arrays(q)
        self.assertTrue(np.isfinite(v).all())
        self.assertLess(f.max(), len(v))
        self.assertTrue((v[:, 8] == ST2).all())
        self.assertTrue((v[:, 9] > 0).all())
        p = v[f, :3].astype(float)
        n = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
        lengths = np.linalg.norm(n, axis=1)
        self.assertTrue((lengths > 1e-10).all())
        np.testing.assert_allclose(np.linalg.norm(v[:, 3:6], axis=1), 1, atol=1e-6)
        np.testing.assert_allclose(n / lengths[:, None], v[f[:, 0], 3:6], atol=2e-4)
        # Weld by position only. Opposite edges must cancel except on the seat.
        edges = Counter()
        triangles = set()
        for tri in p:
            a, b, c = map(tuple, tri)
            key = tuple(sorted((a,b,c)))
            self.assertNotIn(key, triangles)
            triangles.add(key)
            edges.update(((a,b), (b,c), (c,a)))
        self.assertEqual(max(edges.values()), 1)
        return [(a,b) for a,b in edges if (b,a) not in edges]

    def test_original(self):
        q = build()
        boundary = self.check_mesh(q)
        v, f = arrays(q)
        np.testing.assert_allclose(v[:, :3].min(0), [-7.2275, -8.122, 0], atol=1e-6)
        np.testing.assert_allclose(v[:, :3].max(0), [7.2275, -6.649, .648], atol=1e-6)
        a = anchors()
        np.testing.assert_allclose(a["bottom"], [0, -8.122, 0])
        np.testing.assert_allclose(a["top"], [0, -6.856, .648])
        np.testing.assert_allclose(a["centerline"], [0, -6.856, 0])
        self.assertAlmostEqual(a["top"][2] - (.51+.161/2), .0575)
        for i in range(4):
            face = v[(abs(v[:, 2]-(i+1)*.162)<1e-6) & (v[:, 5] > .999)]
            self.assertAlmostEqual(face[:, 1].min(), -8.122+i*.353+.009, places=5)
        self.check_contact(boundary, raised=True)

    def check_contact(self, boundary, raised):
        # Derive the actual contact boundary independently from the two chamfered boxes.
        seat = [(-6.959, 0), (-6.99, .031), (-6.99, .4295), (-7.014, .4295),
                (-7.035, .4505), (-7.035, .5695), (-7.014, .5905)]
        if raised:
            seat.append((-6.649, .5905))
        def on_seat(y, z):
            return any(abs(a-y)<1e-6 and abs(b-z)<1e-6 for a,b in seat)
        self.assertTrue(boundary)
        for a,b in boundary:
            self.assertTrue(on_seat(*a[1:]) and on_seat(*b[1:]))
            if a[0] == b[0]:
                self.assertAlmostEqual(abs(a[0]), 7.2275, places=5)
            else:
                self.assertIn(round(a[2], 4), [0, .5905])
        for side in (-1, 1):
            pts = [p[1:] for ab in boundary for p in ab if abs(p[0]-side*7.2275)<1e-6]
            for p in seat:
                self.assertTrue(any(np.allclose(s, p, atol=1e-6, rtol=0) for s in pts))

    def test_flush(self):
        kw = dict(rise=.5905/4)
        q = build(**kw)
        self.check_contact(self.check_mesh(q), raised=False)
        v, f = arrays(q)
        self.assertAlmostEqual(v[:, 2].max(), .5905, places=6)
        top = v[np.isclose(v[:, 2], .5905, rtol=0, atol=1e-6)]
        self.assertAlmostEqual(top[:, 1].max(), -7.014, places=6)
        self.assertAlmostEqual(v[v[:, 2] == 0, 1].max(), -6.959, places=6)
        self.assertAlmostEqual(anchors(**kw)["top"][2], .5905)
        np.testing.assert_allclose(anchors(**kw)["centerline"], anchors()["centerline"])

    def test_resize_and_reseat(self):
        kw = dict(width=12, steps=5, rise=.15, depth=.32, blocks=9, bevel=.006)
        q = build(**kw)
        self.check_mesh(q)
        v, _ = arrays(q)
        np.testing.assert_allclose(v[:, :3].min(0), [-6, -7.063-4*.32, 0], atol=1e-6)
        np.testing.assert_allclose(v[:, :3].max(0), [6, -6.649, .75], atol=1e-6)
        np.testing.assert_allclose(anchors(**kw)["top"], [0, -6.856, .75])
        np.testing.assert_allclose(anchors(**kw)["bottom"], [0, -8.343, 0])
        self.assertGreater(len(q.f), len(build(**dict(kw, blocks=3)).f))
        for n in (1, 2, 3, 4):
            self.check_mesh(build(steps=n, blocks=1, joint=0, bevel=0))

    def test_no_material_inside_either_platform_box(self):
        # Cross-sections of bevelbox away from the two X ends. Sample edges
        # and face centres too, since vertices alone can miss a penetration.
        for rise in (.162, .5905/4, .148):
            q = build(rise=rise)
            self.check_mesh(q)
            v, f = arrays(q)
            tri = v[f, 1:3].astype(float)
            samples = np.concatenate((tri.reshape(-1, 2), tri.mean(1),
                                      ((tri+np.roll(tri, 1, axis=1))/2).reshape(-1, 2)))
            for y0, z0, height, bevel in ((-6.99, .235, .49, .041), (-7.035, .51, .161, .021)):
                y, z = samples.T
                dz = height / 2 - abs(z-z0)
                inside = (dz > 1e-6) & (y > y0 + np.maximum(0, bevel-dz) + 1e-6)
                self.assertFalse(inside.any())

    def test_end_triangulation_and_attribute_budget(self):
        # Keep the 9 mm nosing without long fans from the toe of the entire stair.
        for rise in (.162, .5905/4):
            v, f = arrays(build(rise=rise))
            points = v[f, :3].astype(float)
            sides = points[np.ptp(points[:, :, 0], axis=1) == 0]
            self.assertGreater(len(sides), 0)
            left = np.roll(sides, 1, axis=1) - sides
            right = np.roll(sides, -1, axis=1) - sides
            sine = np.linalg.norm(np.cross(left, right), axis=2)
            cosine = (left * right).sum(axis=2)
            angles = np.degrees(np.arctan2(sine, cosine)).min(axis=1)
            self.assertGreater(angles.min(), .25)
            self.assertLessEqual(np.count_nonzero(angles < 1), 4)
            # Different normals and UVs still require separate vertices.
            self.assertLessEqual(len(v), 2 * len(f))

    def test_invalid(self):
        for kw in (dict(steps=0), dict(steps=3.5), dict(blocks=True), dict(blocks=-1),
                   dict(width=float("nan")), dict(width=34), dict(rise=0), dict(depth=-1),
                   dict(joint=-.01), dict(bevel=.1), dict(block_depth=.31),
                   dict(depth=float("inf")), dict(width=.06, blocks=9)):
            for fn in (anchors, build):
                with self.subTest(kw=kw, fn=fn.__name__), self.assertRaises(ValueError):
                    fn(**kw)


if __name__ == "__main__":
    unittest.main()
