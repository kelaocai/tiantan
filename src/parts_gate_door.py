"""G06 · Paired inward-opening leaves in the central south bay."""

from dataclasses import dataclass
from math import cos, isfinite, pi, sin, tau

import numpy as np

from geom import Mesh, Rx, Ry, Rz, T
from palette import BRASS, BRONZE, DARK, DEEP, RED

DECK = 0.5905
Y = -5.44
SILL = 0.112
BOTTOM = SILL + 0.008
HEAD_GAP = 0.012
HINGE_Y = 0.084
INSET = 0.080
JOINT = 0.020


@dataclass(frozen=True)
class _Opening:
    width: float = 4.4
    height: float = 4.55
    angle: float = 0.0

    def __post_init__(self):
        if not all(
            type(t) in (int, float) and isfinite(t) for t in (self.width, self.height, self.angle)
        ):
            raise ValueError("Use finite dimensions")
        if (
            not 3.7 <= self.width <= 4.6
            or not 4.1 <= self.height <= 5.2
            or not 0 <= self.angle <= 90
        ):
            raise ValueError("Opening outside the range of the fixed brass hardware")


def anchors(**params):
    p = _Opening(**params)
    a = p.width / 2
    points = {
        "sill": (0.0, Y, DECK),
        "threshold": (0.0, Y, DECK + SILL),
        "lintel": (0.0, Y, DECK + p.height),
    }
    for sign, name in [(-1, "left"), (1, "right")]:
        points[name] = (sign * a, Y, DECK)
        for end, z in [("bottom", SILL), ("top", p.height)]:
            points[f"{name}_{end}"] = (sign * (a - INSET), Y + HINGE_Y, DECK + z)
    return points


def _pose(p, s):
    x = s * (p.width / 2 - INSET)
    return T(x, Y + HINGE_Y, DECK + BOTTOM) @ Rz(-s * p.angle * pi / 180) @ T(-x, -HINGE_Y, 0)


def face_disk(q, x, y, z, radius, thickness, material, segments=24):
    q.add(
        Mesh().cyl((0, 0, 0), radius, thickness, material, segments, bevel=thickness * 0.14),
        T(x, y, z) @ Rx(pi / 2),
    )


def door(width=4.4, height=4.55, left=True):
    q = Mesh("左扇" if left else "右扇")
    a = width / 2
    s = -1 if left else 1
    q.box((s * a / 2, 0, height / 2), (a - JOINT, 0.168, height), RED, 0.011)
    for i in range(9):
        for j in range(9):
            x = s * a * (0.07 + 0.86 * i / 8)
            z = height * (0.067 + 0.866 * j / 8)
            face_disk(q, x, -0.083, z, 0.057, 0.010, BRONZE, 32)
            q.ball((x, -0.087, z), (0.048, 0.034, 0.048), BRASS, 24, 10)
    x = a * 0.132 * s
    z = height * 0.445
    face_disk(q, x, -0.084, z, 0.132, 0.021, BRONZE)
    face_disk(q, x, -0.104, z, 0.112, 0.038, BRASS)
    # Two interlocking rings. The top arc passes through the small eye in YZ.
    face_disk(q, x, -0.142, z, 0.055, 0.014, BRONZE, 48)
    q.ball((x, -0.152, z), (0.044, 0.021, 0.044), BRASS, 32, 12)
    q.add(
        Mesh().torus((0, 0, 0), 0.032, 0.0105, BRASS, 40, 12), T(x, -0.198, z + 0.005) @ Ry(pi / 2)
    )
    q.add(
        Mesh().torus((0, 0, 0), 0.114, 0.016, BRASS, 64, 14), T(x, -0.198, z - 0.1135) @ Rx(pi / 2)
    )
    for j in range(16):
        a2 = j * tau / 16
        q.add(
            Mesh().ball((0, 0, 0), (0.042, 0.014, 0.022), BRASS, 16, 8),
            T(x + 0.099 * cos(a2), -0.126, z + 0.099 * sin(a2)) @ Ry(-a2 - 0.21),
        )
    for rad, yy, c in [(0.106, -0.141, BRONZE), (0.092, -0.144, BRASS), (0.067, -0.147, BRONZE)]:
        q.add(Mesh().torus((0, 0, 0), rad, 0.005, c, 48), T(x, yy, z) @ Rx(pi / 2))
    # Split rear battens stay on their own leaf throughout the swing.
    q.box((s * 0.046, 0.096, height / 2), (0.068, 0.024, height), DEEP, 0.004)
    # Heel blocks carry the two pivots on the back edge of each leaf.
    for z in (0.043, height - 0.043):
        q.box((s * (a - INSET), 0.099, z), (0.088, 0.030, 0.086), BRONZE, 0.004)
    for zpos in (0.085, height - 0.085):
        for k in (-1, 1):
            face_disk(q, s * (a - 0.078), -0.094, zpos + k * 0.036, 0.012, 0.009, BRASS, 10)
        q.box((s * (a - 0.078), -0.085, zpos), (0.125, 0.018, 0.133), BRONZE, 0.006)
    for j in range(1, 6):
        q.box((s * a * j / 6, -0.084, height / 2), (0.004, 0.0018, height - 0.038), DEEP, 0.0006)
        q.box((s * a * j / 6, 0.085, height / 2), (0.006, 0.01, height - 0.06), DARK, 0.002)
    q.box((s * (a - 0.034), -0.092, height / 2), (0.016, 0.02, height - 0.245), DEEP, 0.003)
    return q


def casing(w=4.4, h=4.55, *, header=True):
    q = Mesh("门框及门簪")
    for side in (-1, 1):
        q.box(((w / 2 + 0.12) * side, 0, (h + 0.26) / 2), (0.24, 0.39, h + 0.26), DARK, 0.012)
    q.box((0, 0, SILL / 2), (w, 0.39, SILL), DARK, 0.009)
    if not header:
        return q
    q.box((0, 0, h + 0.13), (w, 0.38, 0.26), DEEP, 0.013)
    for i in (-3, -1, 1, 3):
        face_disk(q, w * i / 8, -0.19, h + 0.13, 0.095, 0.118, RED, 8)
    q.box((0, -0.19, h + 0.2935), (w + 0.64, 0.20, 0.067), DARK, 0.007)
    q.box((0, -0.29, h + 0.277), (w + 0.6, 0.02, 0.011), BRASS, 0.003)
    for i in (-3, -1, 1, 3):
        face_disk(q, w * i / 8, -0.308, h + 0.13, 0.058, 0.012, BRASS, 8)
    return q


def clearances(**params):
    """Distances to separating planes. Sweep all angles from closed to 90 deg.

    For the right leaf each vertex has x = axis + dx*cos(t) + dy*sin(t).
    Its extrema occur at an endpoint or at a stationary point in the quadrant.
    Reflection gives the left leaf. Positive margins cover asynchronous opening.
    """
    p = _Opening(**params)
    a = p.width / 2
    h = p.height - BOTTOM - HEAD_GAP
    coords = np.asarray(door(p.width, h, False).v).reshape(-1, 10)
    dx = coords[:, 0].astype(float) - (a - INSET)
    dy = coords[:, 1].astype(float) - HINGE_Y

    def peak(x, y):
        return float(np.where((x > 0) & (y > 0), np.hypot(x, y), np.maximum(x, y)).max())

    near = a - INSET - peak(-dx, -dy)
    far = a - INSET + peak(dx, dy)
    return {
        "leaves": 2 * near,
        "jamb": a - far,
        "shaft": 2.95 - 0.253 - far,
        "base": 2.95 - 0.39 - far,
        "frame_base": 2.95 - 0.39 - a - 0.24,
        "head_shaft": 2.95 - 0.253 - a - 0.32,
        "sill": BOTTOM - SILL,
        "head": HEAD_GAP,
    }


def pieces(**params):
    p = _Opening(**params)
    h = p.height - BOTTOM - HEAD_GAP
    frame = casing(p.width, p.height)
    leaves = []
    for s in (-1, 1):
        x = s * (p.width / 2 - INSET)
        for z, depth in [(SILL, BOTTOM - SILL), (p.height - HEAD_GAP, HEAD_GAP)]:
            frame.cyl((x, HINGE_Y, z), 0.021, depth, BRONZE, 24)
        leaves.append(Mesh("门扇").add(door(p.width, h, s < 0), _pose(p, s)))
    return (*leaves, Mesh("门框").add(frame, T(0, Y, DECK)))


def build(**params):
    q = Mesh("双扇朱门")
    for piece in pieces(**params):
        q.add(piece)
    normals = np.frombuffer(q.v, dtype="f").reshape(-1, 10)[:, 3:6]
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    return q
