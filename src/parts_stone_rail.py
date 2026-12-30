"""G05 · South balustrade at the east edge of the central stair."""

from dataclasses import dataclass
from math import cos, isfinite, pi, sin, tau

import numpy as np

from geom import I, Mesh, Ry, Rz, T
from palette import ST, ST2, ST3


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


DECK = 0.5905
EDGE_Y = -7.014
OPENING = 4.36
FOOT = 0.148
JAMB = OPENING / 2 + 0.17
HALF_POST = 0.1175
Y = EDGE_Y + 0.17


@dataclass(frozen=True)
class _Bay:
    span: float = 1.86
    rise: float = 0.0

    def __post_init__(self):
        if not all(type(t) in (int, float) and isfinite(t) for t in (self.span, self.rise)):
            raise ValueError("Use finite dimensions")
        if not 1.4 <= self.span <= 2.8 or abs(self.rise) > 0.65 * self.span:
            raise ValueError("Bay too short, too long or too steep")


def _lift(slope):
    # On a rake the uphill foot is higher than the extrapolated bearing.
    return abs(slope) * FOOT


def anchors(**params):
    p = _Bay(**params)

    def point(dx, h=0):
        return (JAMB + dx, Y, DECK + p.rise * dx / p.span + h)

    lift = _lift(p.rise / p.span)
    panel_height = 0.39 + lift * (1 - 0.39 / 0.986)
    return {
        "left": point(0),
        "right": point(p.span),
        "left_top": point(0, 1.35),
        "right_top": point(p.span, 1.35),
        "panel_left": point(HALF_POST, panel_height),
        "panel_right": point(p.span - HALF_POST, panel_height),
        "bed_left": point(FOOT),
        "bed_right": point(p.span - FOOT),
        "opening": (OPENING / 2, EDGE_Y, DECK),
    }


def post(blocked=()):
    q = Mesh("望柱")
    q.box((0, 0, 0.086), (0.296, 0.296, 0.172), ST3, 0.014)
    q.box((0, 0, 0.61925), (0.235, 0.235, 0.8945), ST2, 0.009)
    q.box((0, 0, 1.093), (0.246, 0.246, 0.053), ST, 0.006)
    q.lathe(
        (0, 0, 1.119),
        [
            (0, 0),
            (0.127, 0),
            (0.134, 0.021),
            (0.113, 0.047),
            (0.127, 0.065),
            (0.143, 0.154),
            (0.122, 0.202),
            (0.065, 0.231),
            (0, 0.231),
        ],
        ST,
        32,
    )
    q.torus((0, 0, 1.164), 0.122, 0.008, ST3, 26)
    q.torus((0, 0, 1.189), 0.13, 0.007, ST2, 48, 8)
    for i in range(12):
        q.add(
            Mesh().ball((0, 0, 0), (0.021, 0.036, 0.045), ST, 12, 7),
            Rz(i * tau / 12) @ T(0.117, 0, 1.283) @ Ry(-0.42),
        )
    # Curled relief running around the upper part of the head.
    for k in range(4):
        for s in (-1, 1):
            pts = []
            for t in np.linspace(0, 1, 25):
                ang = k * pi / 2 + s * (0.29 + 0.325 * (1 - t) * cos(7.4 * t))
                z = 1.23 + 0.05 * (1 - t) * sin(7.4 * t)
                pts.append((0.139 * cos(ang), 0.139 * sin(ang), z))
            _moulding(q, pts, 0.011, ST2, 6, axis=(cos(k * pi / 2), sin(k * pi / 2), 0))
    q.torus((0, 0, 1.318), 0.117, 0.009, ST, 32)
    for j in range(4):
        if j in blocked:
            continue

        def rect(x, z, w, h, m):
            q.add(Mesh().box((x, -0.12, z), (w, 0.011, h), m, 0.003), Rz(j * pi / 2))

        for s in (-1, 1):
            rect(0.078 * s, 0.616, 0.012, 0.763, ST)
            rect(0, 0.616 + 0.377 * s, 0.151, 0.012, ST)
    return q


def panel(q, center, a, side):
    """Shallow twin cloud scrolls rising from the lower field of a stone baluster."""
    nx, nz = 61, 25
    x = np.linspace(-1, 1, nx, dtype="f")
    z = np.linspace(-1, 1, nz, dtype="f")
    X, Z = np.meshgrid(x, z)
    depth = np.zeros_like(X)
    for s in (-1, 1):
        t = np.linspace(0.0, 1.0, 49)
        a2 = 2.48 * pi * t - pi * 0.50
        w = 1.0 - 0.92 * t
        xs = s * (0.46 + 0.27 * w * np.cos(a2))
        zs = 0.20 + 0.61 * w * np.sin(a2)
        for u, v in zip(xs, zs):
            depth = np.maximum(
                depth, 0.015 * np.exp(-((X - u) ** 2 / 0.006 + (Z - v) ** 2 / 0.037))
            )
        for u in np.linspace(0, 0.46, 18):
            v = -0.41 + 0.86 * (1 - u / 0.46) ** 1.55
            depth = np.maximum(
                depth, 0.014 * np.exp(-((X - s * u) ** 2 / 0.006 + (Z - v) ** 2 / 0.037))
            )
    depth += 0.009 * np.exp(-((X / 0.10) ** 2 + ((Z + 0.28) / 0.37) ** 2))
    depth *= np.clip((1.0 - np.maximum(np.abs(X), np.abs(Z))) * 6.0, 0.0, 1.0)
    zz = 0.093 * Z + 0.381
    xx = a * X + center
    gz, gx = np.gradient(depth, 0.186 / (nz - 1), 2 * a / (nx - 1))
    ns = np.stack([-gx, side * np.ones_like(X), -gz], axis=2)
    ns /= np.linalg.norm(ns, axis=2, keepdims=True)
    vs = np.stack(
        [
            xx,
            side * (0.0525 + depth + 0.0004 * np.minimum(1, 6 * (1 - np.maximum(abs(X), abs(Z))))),
            zz,
            *np.moveaxis(ns, 2, 0),
            xx,
            zz,
            np.full_like(X, ST2),
            0.926 + depth * 14.0,
        ],
        axis=-1,
    )
    start = len(q.v) // 10
    ids = np.arange(nx * nz, dtype="i").reshape(nz, nx)[:-1, :-1].ravel() + start
    faces = ids[:, None] + np.array([0, 1, 1 + nx, 0, 1 + nx, nx], dtype="i")
    if side > 0:
        faces = faces[:, ::-1]
    q.v.frombytes(vs.astype("f").tobytes())
    q.f.frombytes(faces.astype("i").tobytes())


def rail(span=1.86, slope=0):
    """Bay from the first post axis to the next. Uprights are separate."""
    q = Mesh("石栏板")
    slope_tf = I.copy()
    slope_tf[2, 0] = slope
    lift = _lift(slope)
    slope_tf[2, 2] = 1 - lift / 0.986
    slope_tf[2, 3] = lift
    bed = I.copy()
    bed[2, 0] = slope
    cap = 0.177 * slope_tf[2, 2] + lift
    q.add(Mesh().box((span / 2, 0, cap / 2), (span - 2 * FOOT, 0.235, cap), ST3, 0.005), bed)
    p = Mesh("栏心")
    w = span - 0.235
    for z, dep, h, m in (
        (0.196, 0.19, 0.038, ST),
        (0.3765, 0.105, 0.323, ST2),
        (0.564, 0.153, 0.052, ST),
        (0.693, 0.132, 0.206, ST2),
        (0.826, 0.168, 0.060, ST),
    ):
        p.box((span / 2, 0, z), (w, dep, h), m, 0.005)
    p.rod((0.1175, 0, 0.90), (span - 0.1175, 0, 0.90), 0.086, ST, 48)
    for x in (0.172, span / 2, span - 0.172):
        p.box((x, 0, 0.507), (0.085, 0.175, 0.597), ST, 0.007)
    for s in (-1, 1):
        for x in (0.25 * span + 0.04, 0.75 * span - 0.04):
            a = (span / 2 - 0.32) * 0.43
            outline = [
                (-a + 0.045, 0.265),
                (a - 0.045, 0.265),
                (a, 0.305),
                (a, 0.457),
                (a - 0.045, 0.497),
                (-a + 0.045, 0.497),
                (-a, 0.457),
                (-a, 0.305),
                (-a + 0.045, 0.265),
            ]
            _moulding(p, [(x + xx, 0.053 * s, z) for xx, z in outline], 0.010, ST, 6)
            # Reduce the airy line on the upper register to a low rounded fillet.
            for sign in (-1, 1):
                us = np.linspace(0, 1, 32)
                curve = [
                    (
                        x + sign * (0.711 * a + 0.185 * a * (1 - v) * cos(pi * 0.45 - 6.8 * v)),
                        0.0645 * s,
                        0.68 + 0.053 * (1 - v) * sin(pi * 0.45 - 6.8 * v),
                    )
                    for v in us
                ]
                lead = [
                    (
                        x + sign * (0.711 * a + 0.185 * a * cos(pi * 0.45)) * u,
                        0.0645 * s,
                        0.68 + 0.053 * sin(0.45 * pi) * cos((1 - u) * pi * 2),
                    )
                    for u in us[:-1]
                ]
                _moulding(p, lead + curve, 0.0075, ST, 8)
            for z in (0.247, 0.517):
                p.rod((x - a, 0.052 * s, z), (x + a, 0.052 * s, z), 0.005, ST3, 8)
        p.ball((span / 2, 0.091 * s, 0.66), (0.044, 0.025, 0.062), ST, 10, 5)
    _moulding(p, [(0.136, 0, 0.805), (span - 0.136, 0, 0.805)], 0.064, ST3, 8)
    for x in (0.25 * span + 0.04, 0.75 * span - 0.04):
        for s in (-1, 1):
            panel(p, x, (span / 2 - 0.32) * 0.392, s)
    q.add(p, slope_tf)
    vs = np.frombuffer(q.v, "f").reshape(-1, 10)
    vs[:, 3:6] /= np.linalg.norm(vs[:, 3:6], axis=1, keepdims=True)
    return q


def between_openings(spacing=7.915, side_width=3.84):
    """Two bays between central and east approaches. One shared middle post."""
    end = spacing - side_width / 2 - 0.17
    span = (end - JAMB) / 2
    _Bay(span=span)
    q = Mesh("两出陛间的平栏")
    panel = rail(span)
    for i in range(3):
        x = JAMB + i * span
        q.add(post(blocked=(1, 3) if i == 1 else ((1,) if i == 0 else (3,))), T(x, Y, DECK))
        if i < 2:
            q.add(panel, T(x, Y, DECK))
    return q


def build(**params):
    p = _Bay(**params)

    q = (
        Mesh("石栏")
        .add(post(blocked=(1,)))
        .add(rail(p.span, p.rise / p.span))
        .add(post(blocked=(3,)), T(p.span, 0, p.rise))
    )
    normals = np.frombuffer(q.v, dtype="f").reshape(-1, 10)[:, 3:6]
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    return Mesh("G05 · 南侧栏杆").add(q, T(JAMB, Y, DECK))
