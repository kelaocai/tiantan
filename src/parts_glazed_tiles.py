"""G04 · South eave courses, in gate coordinates. All dimensions in metres."""

from dataclasses import dataclass
from math import atan, cos, isfinite, pi, sin, tau

import numpy as np

from geom import Mesh, Rx, Ry, T
from palette import BLITE, BLUE, BSH


def _moulding(q, points, radius, material, sides=8, axis=(0, 1, 0)):
    """Keep a fixed reference across bends. Taper the bead at tight scroll tips."""
    path = np.asarray(points, dtype=float)
    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    right = np.cross(tangent, axis)
    right /= np.linalg.norm(right, axis=1, keepdims=True)
    up = np.cross(tangent, right)
    # Limit the cross section by the local turning radius on either side.
    ds = np.linalg.norm(np.diff(path, axis=0), axis=1)
    turn = np.linalg.norm(np.diff(tangent, axis=0), axis=1)
    limit = np.minimum(radius, 0.52 * ds / np.maximum(turn, 1.0e-9))
    radii = np.minimum(np.r_[radius, limit], np.r_[limit, radius])
    theta = np.arange(sides) * np.pi * 2 / sides
    n = right[:, None, :] * np.cos(theta)[:, None] + up[:, None, :] * np.sin(theta)[:, None]
    rings = path[:, None, :] + n * radii[:, None, None]
    for i in range(len(path) - 1):
        for j in range(sides):
            rows = [i, i, i + 1, i + 1]
            cols = [j - 1, j, j, j - 1]
            q.face(rings[rows, cols], material, n=n[rows, cols])
    q.face(rings[0, ::-1], material)
    q.face(rings[-1], material)


# Lower central strip of the south roof, siteplan.simple_hall and rect.hip_point.
DEPTH = 10.88 / 2 + 1.63
HEIGHT = 7.22 * 0.419
EAVE = 7.22 + 0.946
ANGLE = atan(0.47 * HEIGHT / DEPTH)
PITCH_X = 0.32
LENGTH = 0.4
PAN = 0.318
CAP = 0.180


@dataclass(frozen=True)
class _Roof:
    cols: int = 5
    rows: int = 4
    pitch: float = 0.35
    angle: float | None = None

    def __post_init__(self):
        if not all(type(n) is int and 1 <= n <= 16 for n in (self.cols, self.rows)):
            raise ValueError("Use 1 to 16 bays and courses")
        if not all(type(t) in (int, float) and isfinite(t) for t in (self.pitch, self.inclination)):
            raise ValueError("Expected finite pitch and slope")
        if not 0.30 <= self.pitch <= 0.38 or not 0 <= self.inclination <= 1.0:
            raise ValueError("Check overlap and roof inclination")

    @property
    def inclination(self):
        return ANGLE if self.angle is None else self.angle

    def bed(self, s):
        # s measures distance on the initial tangent. Follow rect.hip_point
        # on the centre line, or a straight coupon for an explicit test angle.
        y = s * cos(self.inclination)
        z = s * sin(self.inclination)
        if self.angle is None:
            z += 0.53 * HEIGHT * max(0, y / DEPTH) ** 1.71
        return (y - DEPTH, EAVE + z)


def anchors(**params):
    p = _Roof(**params)
    end = (p.rows - 1) * p.pitch + LENGTH
    points = {
        "eave": (0.0, *p.bed(0)),
        "left": (-p.cols * 0.16, *p.bed(0)),
        "right": (p.cols * 0.16, *p.bed(0)),
        "ridge": (0.0, *p.bed(end)),
    }
    for j in range(p.rows):
        points[f"row_{j}"] = (0.0, *p.bed(j * p.pitch))
    return points


def face_disk(q, x, y, z, radius, thickness, material, segments=24):
    q.add(
        Mesh().cyl((0, 0, 0), radius, thickness, material, segments, bevel=thickness * 0.14),
        T(x, y, z) @ Rx(pi / 2),
    )


def pan_z(x):
    return 0.214 - (0.214**2 - x * x) ** 0.5


def support_stations(pitch):
    lap = LENGTH - pitch
    return [
        0.0,
        0.005,
        lap,
        lap + 0.0004,
        *np.linspace(lap + 0.0004, pitch - 0.0004, 8)[1:],
        pitch,
        pitch + 0.005,
        LENGTH,
    ]


def tile(cover=True, pitch=0.35, *, roof=None, row=0):
    """Transverse sweep of a rebated section. Thin noses lap over thin tails."""
    q = Mesh("筒瓦" if cover else "板瓦")
    material = BLITE if cover else BLUE
    half = (CAP if cover else PAN) / 2
    thick = 0.021 if cover else 0.023
    # Each overlap has a 0.4 mm bedding allowance and no coincident faces.
    lap = LENGTH - pitch
    low, high = thick / 2 - 0.0002, thick / 2 + 0.0002
    # Coordinates (along course, height above underside), clockwise from nose.
    # Identical support stations on both sides of every lap. Caps are
    # closed with one trapezoid per interval, including the recessed shoulders.
    roof = roof or _Roof(pitch=pitch, angle=0)
    start = row * pitch
    y0, z0 = roof.bed(start)
    stations = support_stations(pitch)

    def profile(x, s, thickness):
        if cover:
            base = pan_z(0.16 - half) + 0.023 + 0.128 * max(0, 1 - (x / half) ** 2) ** 0.5
        else:
            base = pan_z(x)
        y, z = roof.bed(start + s)
        return (x, y - y0, base + z - z0 + thickness)

    xs = half * np.sin(np.linspace(-pi / 2, pi / 2, 49))
    if not cover:
        xs = np.sort(np.r_[xs, -0.07, 0.07])
    for a, b in zip(stations, stations[1:]):
        lo = high if a < lap + 0.0004 else 0.0
        hi = low if b > pitch - 0.0004 else thick

        def rect(x):
            return [
                profile(x, a, lo),
                profile(x, a, hi - (0.004 if a == 0 else 0)),
                profile(x, b, hi),
                profile(x, b, lo),
            ]

        rings = [rect(x) for x in xs]
        # Split side edges at the shoulders as well. No T-junctions.
        for end, ring in [(-1, rings[0]), (1, rings[-1])]:
            if a == lap + 0.0004 or b == pitch - 0.0004:
                boundary = list(ring)
                if a == lap + 0.0004:
                    boundary.insert(1, profile(ring[0][0], a, high))
                if b == pitch - 0.0004:
                    boundary.insert(-1, profile(ring[0][0], b, low))
                center = tuple(np.mean(ring, axis=0))
                for j, pt in enumerate(boundary):
                    tri = [center, boundary[j - 1], pt]
                    q.face(tri if end < 0 else tri[::-1], material)
            else:
                q.face(ring if end < 0 else ring[::-1], material)
        for f, g in zip(rings, rings[1:]):
            q.face([f[1], g[1], g[2], f[2]], material)
            q.face([f[3], g[3], g[0], f[0]], material)
            if a == 0:
                q.face([f[0], g[0], g[1], f[1]], material)
            if b == LENGTH:
                q.face([f[2], g[2], g[3], f[3]], material)
            if a == lap + 0.0004:
                q.face([f[0], g[0], profile(g[0][0], a, high), profile(f[0][0], a, high)], material)
            if b == pitch - 0.0004:
                q.face([f[2], g[2], profile(g[2][0], b, low), profile(f[2][0], b, low)], material)
    return q


def eave():
    q = Mesh("瓦当、滴水")
    face_disk(q, 0, 0.012, 0.04, 0.108, 0.063, BLITE, 72)
    q.add(Mesh().torus((0, 0, 0), 0.091, 0.010, BLITE, 64), T(0, -0.052, 0.04) @ Rx(pi / 2))
    face_disk(q, 0, -0.048, 0.04, 0.077, 0.007, BSH)
    face_disk(q, 0, -0.055, 0.04, 0.025, 0.012, BLITE)
    for j in range(8):
        a = j * tau / 8
        q.add(
            Mesh().ball((0, 0, 0), (0.025, 0.007, 0.011), BLITE, 10, 6),
            T(0.051 * cos(a), -0.056, 0.04 + 0.051 * sin(a)) @ Ry(-a - 0.35),
        )
    face_disk(q, 0, -0.066, 0.04, 0.013, 0.005, BLUE, 20)
    for j in range(24):
        a = j * tau / 24
        q.ball((0.08 * cos(a), -0.052, 0.04 + 0.08 * sin(a)), 0.0046, BLITE, 8, 5)
    q.add(Mesh().torus((0, 0, 0), 0.017, 0.003, BLITE, 32), T(0, -0.068, 0.04) @ Rx(pi / 2))
    return q


def drip():
    q = Mesh("滴水")
    outline = [(-0.143, 0.042), (-0.112, -0.067), (0, -0.143), (0.112, -0.067), (0.143, 0.042)]
    f = [(x, 0, z) for x, z in outline]
    g = [(x, 0.036, z) for x, z in outline]
    q.face(f, BLUE)
    q.face(g[::-1], BLUE)
    for i in range(len(f)):
        q.face([f[i - 1], g[i - 1], g[i], f[i]], BLUE)
    _moulding(q, [(x, 0, z) for x, z in outline], 0.009, BLITE)
    for s in (-1, 1):
        t = np.linspace(0.0, 1.0, 36)
        _moulding(
            q,
            [
                (
                    s * (0.058 + 0.045 * (1 - u * 0.9) * cos(2.4 * pi * u - 2.47)),
                    -0.004,
                    -0.019 + 0.042 * (1 - u * 0.9) * sin(2.4 * pi * u - 2.47),
                )
                for u in t
            ],
            0.006,
            BLITE,
            8,
        )
    q.ball((0, 0, -0.067), (0.016, 0.008, 0.032), BLITE, 16, 7)
    for j in (-1, 1):
        _moulding(
            q,
            [(j * 0.097 * t, -0.002, -0.117 + 0.063 * t) for t in np.linspace(0, 1, 7)],
            0.004,
            BLITE,
            7,
        )
    # Fit between the two 216 mm round tile heads.
    v = np.frombuffer(q.v, dtype="f").reshape(-1, 10)
    v[:, 0] *= 0.34
    v[:, 3] /= 0.34
    v[:, 3:6] /= np.linalg.norm(v[:, 3:6], axis=1, keepdims=True)
    return q


def pieces(**params):
    p = _Roof(**params)
    head, tail = eave(), drip()
    courses = [
        (tile(pitch=p.pitch, roof=p, row=j), tile(False, p.pitch, roof=p, row=j))
        for j in range(p.rows)
    ]
    for i in range(p.cols + 1):
        x = (i - p.cols / 2) * PITCH_X
        yield head, T(x, -DEPTH - 0.012, EAVE + 0.036)
        if i < p.cols:
            yield tail, T(x + 0.16, -DEPTH - 0.036, EAVE)
        for j, (cap, pan) in enumerate(courses):
            y, z = p.bed(j * p.pitch)
            yield cap, T(x, y, z)
            if i < p.cols:
                yield pan, T(x + 0.16, y, z)


def build(**params):
    q = Mesh("琉璃瓦垄")
    for tile_mesh, tf in pieces(**params):
        q.add(tile_mesh, tf, light=0.94 + 0.06 * cos(13 * tf[0, 3] + 19 * tf[1, 3]) ** 2)
    normals = np.frombuffer(q.v, dtype="f").reshape(-1, 10)[:, 3:6]
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    return q
