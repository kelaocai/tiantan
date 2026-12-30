"""Assembly and mesh checks for glazed_tiles."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import parts_glazed_tiles as part
from geom import MATS, Mesh


class TestGlazedTiles(unittest.TestCase):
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

    def test_courses(self):
        self.check_mesh()
        pieces = list(part.pieces())
        self.assertEqual(len(pieces), 55)
        self.assertEqual(len({id(m) for m, _ in pieces}), 2 + 2 * 4)
        self.assertEqual(sum(m.name == "板瓦" for m, _ in pieces), 20)
        self.assertEqual(sum(m.name == "筒瓦" for m, _ in pieces), 24)
        self.assertAlmostEqual(np.ptp(np.asarray(part.tile().v).reshape(-1, 10)[:, 1]), 0.4)
        for cols, rows in [(5, 4), (2, 3)]:
            a = part.anchors(cols=cols, rows=rows, angle=0)
            self.assertAlmostEqual(a["right"][0] - a["left"][0], 0.32 * cols)
            self.assertAlmostEqual(a["ridge"][1] + part.DEPTH, (rows - 1) * 0.35 + 0.4)
            v = self.check_mesh(cols=cols, rows=rows, angle=0)
            self.assertAlmostEqual(v[:, 1].max(), a["ridge"][1], places=5)

    def test_installation(self):
        for pitch in (0.30, 0.35, 0.38):
            for count in (2, 5):
                a = part.anchors(pitch=pitch, rows=count)
                np.testing.assert_allclose(a["eave"], [0, -7.07, 8.166])
                u = (a["ridge"][1] + 7.07) / 7.07
                self.assertAlmostEqual(
                    a["ridge"][2], 8.166 + 7.22 * 0.419 * (0.47 * u + 0.53 * u**1.71)
                )
                self.assertAlmostEqual(
                    a["ridge"][1] + 7.07, ((count - 1) * pitch + 0.40) * np.cos(part.ANGLE)
                )
                self.assertAlmostEqual(a["right"][0] - a["left"][0], 1.6)

    def test_lap_and_coverage(self):
        # Compare actual upper and lower surfaces at each transverse station.
        for pitch in (0.30, 0.35, 0.38):
            roof = part._Roof(cols=2, rows=2, pitch=pitch)
            for cover in (False, True):
                coords = []
                for j in range(2):
                    q = part.tile(cover, pitch, roof=roof, row=j)
                    v = np.asarray(q.v).reshape(-1, 10)[:, :3].astype(float)
                    v[:, 1:] += roof.bed(j * pitch)
                    coords.append(v)
                lower, upper = coords
                lap = lower[:, 1].max() - upper[:, 1].min()
                self.assertAlmostEqual(lap, (0.40 - pitch) * np.cos(part.ANGLE), places=6)
                for s in (pitch, pitch + 0.005, 0.40):
                    y = roof.bed(s)[0]
                    stations = []
                    for data in coords:
                        v = data[abs(data[:, 1] - y) < 1.0e-6]
                        xs = np.unique(v[:, 0])
                        stations.append([v[v[:, 0] == x, 2] for x in xs])
                    separation = np.array([z.min() for z in stations[1]]) - [
                        z.max() for z in stations[0]
                    ]
                    np.testing.assert_allclose(separation, 0.0004, atol=2e-6)
            self.assertGreater((part.PAN + part.CAP - part.PITCH_X) / 2, 0)

    def test_closed_tiles(self):
        for cover in (False, True):
            q = part.tile(cover)
            xyz = np.asarray(q.v).reshape(-1, 10)[:, :3]
            _, idx = np.unique(xyz, axis=0, return_inverse=True)
            faces = idx.ravel()[np.asarray(q.f).reshape(-1, 3)]
            edges = np.stack([faces, np.roll(faces, -1, axis=1)], axis=-1).reshape(-1, 2)
            unique, counts = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
            self.assertTrue((counts == 2).all())
            self.assertEqual(len(np.unique(edges, axis=0)), 2 * len(unique))

    invalid = [dict(cols=0), dict(rows=True), dict(angle=float("nan")), dict(pitch=0.42)]

    def test_invalid(self):
        for spec in self.invalid:
            for fn in [part.anchors, part.build]:
                with self.subTest(spec=spec, fn=fn.__name__), self.assertRaises(ValueError):
                    fn(**spec)


if __name__ == "__main__":
    unittest.main()
