"""三出陛与御路石试样。G07，门心地面为原点，南台沿向南延伸。"""

import math
from dataclasses import dataclass
from math import cos, isfinite, pi, sin, sqrt

import numpy as np

from geom import Mesh, T
from palette import (
    ST,
    ST2,
    ST3,
    ST4,
)


def _moulding(q, points, radius, material, sides=8, axis=(1, 0, 0)):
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


EDGE = -7.035
DECK = 0.5905
# Front profile of the existing two platform boxes, including their bevels.
SEAT = [
    (-6.959, 0.0),
    (-6.99, 0.031),
    (-6.99, 0.4295),
    (-7.014, 0.4295),
    (EDGE, 0.4505),
    (EDGE, 0.5695),
    (-7.014, DECK),
]


@dataclass(frozen=True)
class Dimensions:
    deck: float = 1.920
    width: float = 37.0
    slab: float = 1.35
    length: float = 4.20
    n: int = 11
    center: float = 4.36
    side: float = 3.84
    spacing: float = 7.915
    mode: str = "study"

    def __post_init__(self):
        if self.mode not in ("study", "original", "flush"):
            raise ValueError("Choose study, original or flush")
        if type(self.n) is not int or not all(
            type(t) in (float, int) and isfinite(t) and t > 0
            for t in (
                self.deck,
                self.width,
                self.slab,
                self.length,
                self.center,
                self.side,
                self.spacing,
            )
        ):
            raise ValueError("Expected positive finite dimensions and an integer step count")
        if not (
            8 <= self.n <= 14
            and 1.55 <= self.deck <= 2.2
            and 4.0 <= self.length <= 4.5
            and 1.28 <= self.slab <= 1.5
            and 3.6 <= self.center <= 5.2
            and 3.2 <= self.side <= 4.8
            and 30 <= self.width <= 42
            and 7 <= self.spacing <= 9
        ):
            raise ValueError("Outside the range of this carving and stair study")
        if self.mode != "study":
            if (self.deck, self.length, self.n, self.width) != (1.92, 4.2, 11, 37.0):
                raise ValueError("Gate trial fixes the rise, width, run and step count")
            for key, value in [
                ("width", 33.36),
                ("n", 4),
                ("deck", 0.648 if self.mode == "original" else DECK),
            ]:
                object.__setattr__(self, key, value)
            object.__setattr__(self, "length", math.hypot(8.122 + EDGE, self.deck))
        if (
            self.spacing <= (self.center + self.side) / 2 + 0.8
            or self.spacing + self.side / 2 + 0.6 >= self.width / 2
        ):
            raise ValueError("Clear widths incompatible with platform")

    @property
    def run(self):
        return sqrt(self.length**2 - self.deck**2)

    @property
    def rise(self):
        return self.deck / self.n

    @property
    def pitch(self):
        return self.run / self.n

    @property
    def groups(self):
        return [(-self.spacing, self.side), (0.0, self.center), (self.spacing, self.side)]


def anchors(**params):
    d = Dimensions(**params)
    platform = d.deck if d.mode == "study" else DECK
    pts = {
        "bottom": (0.0, EDGE - d.run, 0.0),
        "top": (0.0, EDGE, d.deck),
        "landing": (0.0, -7.014, platform),
    }
    for name, (mid, width) in zip(("west", "center", "east"), d.groups):
        pts[name] = (mid, EDGE, d.deck)
        for side, sign in [("left", -1), ("right", 1)]:
            x = mid + sign * (width / 2 + 0.17)
            pts[f"{name}_{side}"] = (mid + sign * width / 2, EDGE, d.deck)
            pts[f"{name}_{side}_post"] = (x, -6.844, platform)
            for i in range(3):
                y = -d.run + 0.16 + (d.run - 0.32) * i / 2
                pts[f"{name}_{side}_{i}"] = (x, EDGE + y, 0.1 + d.deck * i / 2)
    return pts


def carve(q, d, fine=True):
    # Slab-local XY. Relief is made of real triangles with gradient normals.
    w, L = d.slab / 2 - 0.128, d.length - 0.046
    nx, ny = (211, 785) if fine else (121, 457)
    x = np.linspace(-w, w, nx, dtype="f")
    y = np.linspace(0.024, 0.024 + L, ny, dtype="f")
    X, Y = np.meshgrid(x, y)
    z = np.full_like(X, 0.001)
    tone = np.full_like(z, 0.795)

    def stroke(points, height, width):
        for u, v in zip(points, points[1:]):
            a, b = u
            dx, dy = v[0] - a, v[1] - b
            pad = width * 1.8
            i, j = x.searchsorted([min(a, v[0]) - pad, max(a, v[0]) + pad])
            k, stop = y.searchsorted([min(b, v[1]) - pad, max(b, v[1]) + pad])
            if i >= j or k >= stop:
                continue
            sub = np.s_[k:stop, i:j]
            xp, yp = X[sub] - a, Y[sub] - b
            t = np.clip((xp * dx + yp * dy) / (dx * dx + dy * dy + 1e-14), 0, 1)
            dist = ((xp - dx * t) ** 2 + (yp - dy * t) ** 2) / width**2
            z[sub] = np.maximum(z[sub], 0.001 + height * np.exp(-dist))
            tone[sub] = np.maximum(tone[sub], 0.79 + 0.30 * np.exp(-dist))

    def spiral(cx, cy, size, sign):
        a = np.linspace(0, 1, 50)
        radius = (1 - a * 0.92) * size
        theta = a * 2.92 * pi - 0.58 * pi
        stroke(
            list(zip(cx + sign * radius * np.cos(theta), cy + radius * np.sin(theta))), 0.028, 0.025
        )

    # Shifting, overlapping banks of curled clouds.
    for j in range(6):
        s = (-1) ** j
        cx = s * (0.09 + 0.064 * sin(j * 3.4))
        cy = 1.04 + j * 0.534
        a = np.linspace(-1, 1, 55)
        for k in range(2):
            stroke(
                list(
                    zip(
                        cx + s * 0.37 * a,
                        cy - 0.094 - k * 0.06 + 0.044 * np.sin(5 * a + 0.8) + 0.125 * a,
                    )
                ),
                0.022 - k * 0.007,
                0.025 - k * 0.006,
            )
        for u, v, rad, side in [
            (-0.162, 0.0, 0.114, -1),
            (-0.016, 0.123, 0.144, 1),
            (0.157, 0.086, 0.092, -1),
        ]:
            spiral(cx + s * u, cy + v, rad, s * side)
        spiral(-s * 0.36, cy + 0.272, 0.094, -s)
        stroke(
            [(-s * 0.42, cy + 0.209), (-s * 0.30, cy + 0.161), (-s * 0.14, cy + 0.211)],
            0.014,
            0.018,
        )
    for i in range(6):
        a = np.linspace(-w, w, 84)
        stroke(list(zip(a, 0.065 + i * 0.066 + 0.025 * np.sin(a * 21 + 1.26 * i))), 0.022, 0.016)
    for i in (-1, 0, 1):
        a = i * 0.242
        for dx in (-0.059, 0, 0.059):
            h = 0.84 - 0.18 * abs(i) - 1.23 * abs(dx)
            stroke(
                [
                    (a - 0.18 + dx, 0.34),
                    (a - 0.104 + dx, h * 0.78),
                    (a + dx, h),
                    (a + 0.118 + dx, 0.41),
                ],
                0.034,
                0.028,
            )
    for sign in (-1, 1):
        for j in range(22):
            y0 = 0.022 + j * (L / 22)
            pts = [
                (0, 0),
                (0.065, 0),
                (0.065, 0.138),
                (0.018, 0.138),
                (0.018, 0.051),
                (0.041, 0.051),
                (0.041, 0.103),
            ]
            stroke([(sign * (w - 0.079 + a), y0 + b) for a, b in pts], 0.018, 0.009)
    # A lower bed of mist, cut arrises and individual scales of breaking water.
    # No two rows share the same scale. Do not extend ornament over the edge.
    field = 1.0 - np.clip((np.abs(X) - 0.396) / 0.045, 0.0, 1.0)
    for k in range(6):
        x0 = (0.076 + 0.064 * sin(3.4 * k)) * (-1) ** k
        y0 = 1.09 + k * 0.534
        dx = X - x0
        dy = Y - y0 + 0.047 * np.sin(14 * dx + 0.23 * k)
        z += field * 0.008 * np.exp(-((dx / 0.294) ** 2 + (dy / 0.148) ** 2))
        pts = []
        for a in np.linspace(-1, 1, 50):
            pts.append(
                (a * 0.401, y0 + 0.245 + 0.035 * sin(6 * a + 1.7 * k) + 0.065 * a * (-1) ** k)
            )
        stroke(pts, 0.009, 0.011)
        for s in (-1, 1):
            t = np.linspace(0, 1, 36)
            a = t * 2.4 * pi
            h = 0.058 * (1 - t)
            stroke(
                list(
                    zip(
                        s * (0.34 + h * np.cos(a)),
                        y0 - 0.038 - 0.105 * s * (-1) ** k + h * np.sin(a),
                    )
                ),
                0.013,
                0.012,
            )
    for j in range(3):
        for a in np.linspace(-0.36, 0.36, 5):
            phase = np.linspace(0.05, pi - 0.05, 28)
            stroke(
                list(zip(a + 0.082 * np.cos(phase), 0.47 + j * 0.068 + 0.044 * np.sin(phase))),
                0.014,
                0.011,
            )
    for sign in (-1, 1):
        xx = sign * (w - 0.092)
        stroke([(xx, 0.053), (xx, L - 0.01)], 0.009, 0.007)
    # Let the carving meet the slab in a narrow bevel all along its perimeter.
    envelope = np.minimum(np.minimum(w - np.abs(X), Y - y[0]), y[-1] - Y)
    z *= np.clip(envelope / 0.012, 0, 1)
    z += 0.001 * np.sin(31 * Y + 6 * X) * np.sin(14 * X + 3 * Y)
    z = np.maximum(0.0005, z)
    z[[0, -1], :] = 0.0
    z[:, [0, -1]] = 0.0
    tone = np.clip(0.65 + z * 11.8, 0.62, 1.105)
    gy, gx = np.gradient(z, y, x)
    normal = np.stack([-gx, -gy, np.ones_like(z)], axis=-1)
    normal /= np.linalg.norm(normal, axis=2, keepdims=True)
    vs = np.stack([X, Y, z, *np.moveaxis(normal, 2, 0), X, Y, np.full_like(z, ST4), tone], axis=-1)
    start = len(q.v) // 10
    ids = np.arange(nx * ny, dtype="i").reshape(ny, nx)[:-1, :-1].ravel() + start
    faces = ids[:, None] + np.array([0, 1, 1 + nx, 0, 1 + nx, nx], dtype="i")
    q.v.frombytes(vs.astype("f").tobytes())
    q.f.frombytes(faces.astype("i").tobytes())


def _prism(q, x0, x1, profile, mat, skip=()):
    """Extrude a convex counterclockwise YZ section along X."""
    left = [(x0, y, z) for y, z in profile]
    right = [(x1, y, z) for y, z in profile]
    q.face(left[::-1], mat)
    q.face(right, mat)
    for i in range(len(profile)):
        if i in skip:
            continue
        q.face([left[i - 1], left[i], right[i], right[i - 1]], mat)


def ramp(d):
    q = Mesh("御路石")
    _prism(q, -d.slab / 2, d.slab / 2, [(-d.run, 0), (0, 0), (0, d.deck)], ST)
    relief = Mesh("御路石边饰")
    for s in (-1, 1):
        for margin, w, h, m in [(0.045, 0.090, 0.028, ST2), (0.109, 0.026, 0.012, ST3)]:
            relief.box((s * (d.slab / 2 - margin), d.length / 2, h / 2), (w, d.length, h), m, 0.003)
    # Leave the short compatibility trial plain instead of squeezing an
    # unverified four-metre carving into one metre.
    if d.mode == "study":
        carve(relief, d)
    tf = T(0, -d.run, 0)
    tf[1, 1] = d.run / d.length
    tf[2, 1] = d.deck / d.length
    return q.add(relief, tf)


def tread(w, d, index, phase):
    """Block in local space. y=0 at front edge, z=0 at nominal top.
    The back bearing and ends stay at design height. Shape is fully deterministic.
    """
    q = Mesh("踏面")
    strips = []
    uvals = np.linspace(-1, 1, 39)
    for u in uvals:
        x = u * (w * 0.5 - 0.00115)
        wear = math.exp(-(((u - 0.128 * sin(phase)) / 0.47) ** 2))
        knock = math.exp(-(((u - 0.68 * cos(phase * 1.474)) / 0.057) ** 2))
        r = 0.009 + 0.013 * wear + 0.008 * knock + 0.0013 * sin(u * 21 + phase)
        # Both bearings untouched. Wear blends out before the back riser.
        sag = (1 - u**8) * (0.0042 * wear + 0.00055 * (1 + sin(u * 15 + phase)) + 0.0026 * knock)
        bed = -d.rise
        curve = [(0.004, bed), (0, bed + 0.005), (0, -r - sag)]
        for a in np.linspace(0.0, pi / 2, 7)[1:]:
            curve.append((r * (1.0 - cos(a)), -r * (1.0 - sin(a)) - sag))
        for v in (0.18, 0.32, 0.51, 0.70, 0.88, 1.0):
            fraction = min(1.0, v / 0.85)
            curve.append((v * d.pitch, -sag * (1 - fraction * fraction * (3 - 2 * fraction))))
        curve.append((d.pitch, bed))
        strips.append([(x, y, z) for y, z in curve])
    for i, (a, b) in enumerate(zip(strips, strips[1:])):
        for k in range(len(a)):
            quad = [a[k - 1], b[k - 1], b[k], a[k]]
            j = len(q.v) // 10
            q.face(quad, ST2)
            for corner, (x, y, z) in enumerate(quad):
                # Bounce occlusion at the foot, exposed stone on the main path.
                band = math.exp(-(((2 * x / w - 0.128 * sin(phase)) / 0.52) ** 2))
                q.v[10 * (j + corner) + 9] = (
                    0.926
                    + 0.098 * band
                    + 0.16 * z / d.rise
                    - 0.08 * (y / d.pitch) ** 6
                    + 0.01 * cos(13 * x + index)
                )
    for k, sign in [(0, -1), (-1, 1)]:
        p = strips[k]
        anchor = (p[0][0], 0.49 * d.pitch, -0.5 * d.rise)
        for i in range(len(p)):
            side = [anchor, p[i - 1], p[i]]
            q.face(side if sign == -1 else side[::-1], ST3)
    return q


def stairs(d):
    """Origin on axis at the south edge of the landing, ground Z=0."""
    q = Mesh("南三出陛")
    for mid, width in d.groups:
        spans = (
            [(-width / 2, width / 2)]
            if mid
            else [(-width / 2, -d.slab / 2), (d.slab / 2, width / 2)]
        )
        for a, b in spans:
            for i in range(d.n):
                h = (i + 1) * d.rise
                y = -d.run + (i + 0.5) * d.pitch
                num = max(1, round((b - a) / 1.31))
                w = (b - a) / num
                for j in range(num):
                    x = mid + a + w * (j + 0.5)
                    sheen = 0.91 + 0.027 * ((i * 3 + j * 7) % 6)
                    block = tread(w, d, i, 1.67 * i + 2.178 * j + 0.32 * mid + 0.71 * a)
                    q.add(block, T(x, y - 0.5 * d.pitch, h), light=sheen)
                if i > 0:
                    q.box(
                        (mid + (a + b) / 2, y, (h - d.rise) / 2), (b - a, d.pitch, h - d.rise), ST3
                    )
        for s in (-1, 1):
            x = mid + s * (width / 2 + 0.17)
            # Three flat 296 mm seats at the named anchors. Narrow ramps
            # between them keep the coping entirely outside the stair width.
            stops = []
            for i in range(3):
                y = -d.run + 0.16 + (d.run - 0.32) * i / 2
                z = 0.1 + d.deck * i / 2
                stops.extend([(y - 0.148, z), (y + 0.148, z)])
            stops = [(-d.run, 0.1)] + stops[1:-1] + [(0.0, d.deck + 0.1)]
            for (ya, za), (yb, zb) in zip(stops, stops[1:]):
                _prism(
                    q,
                    x - 0.17,
                    x + 0.17,
                    [(ya, 0), (yb, 0), (yb, zb), (ya, za)],
                    ST,
                    skip=([0] if ya > -d.run else []) + ([2] if yb < 0 else []),
                )
            # Curled low terminals remain entirely south of the first seat.
            q.box((x, -d.run - 0.23, 0.052), (0.295, 0.46, 0.104), ST2, 0.009)
            for yy, rad in [(0.121, 0.118), (0.322, 0.081)]:
                zz = 0.104 + rad
                q.rod((x - 0.111, -d.run - yy, zz), (x + 0.111, -d.run - yy, zz), rad, ST, 32)
                for side in (-1, 1):
                    _moulding(
                        q,
                        [
                            (
                                x + side * 0.111,
                                -d.run - yy + cos(t) * rad * t / 10,
                                zz + sin(t) * rad * t / 10,
                            )
                            for t in np.linspace(0.2, 8.5, 30)
                        ],
                        0.007,
                        ST2,
                        7,
                    )
        if d.mode != "study":
            # Fill only the negative space left by the platform chamfers.
            x0, x1 = mid - width / 2 - 0.34, mid + width / 2 + 0.34
            for (ya, za), (yb, zb) in zip(SEAT, SEAT[1:]):
                if za == zb or ya == yb == EDGE:
                    continue
                path = [(0, za), (ya - EDGE, za), (yb - EDGE, zb), (0, zb)]
                _prism(q, x0, x1, list(dict.fromkeys(path)), ST3)
            if d.deck > DECK:
                q.box((mid, 0.0105, (d.deck + DECK) / 2), (width, 0.021, d.deck - DECK), ST2)
    return q


def build(**params):
    d = Dimensions(**params)
    q = Mesh("G07 · 三出陛").add(stairs(d).add(ramp(d)), T(0, EDGE, 0))
    normals = np.frombuffer(q.v, dtype="f").reshape(-1, 10)[:, 3:6]
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    return q
