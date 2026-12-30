"""G03 · 东端边间南面的一扇格扇，门心局部米制。"""

import math
from dataclasses import dataclass
from math import cos, hypot, isfinite, pi, sin

import numpy as np

from geom import Mesh, Rx, Ry, S, T
from palette import (
    BRASS,
    DEEP,
    GOLD,
    RED,
)

BAY = 5.9
CENTER = 11.8
FRONT = -5.44 + 0.468 - 0.139 / 2
BACK = -5.44 + 0.632 - 0.281 / 2
Y = (FRONT + BACK) / 2
BOTTOM = 0.5905
OLD_BOTTOM = 7.22 * (0.34 - 0.657 / 2) + 0.557


@dataclass(frozen=True)
class _Panel:
    index: int = 0
    width: float = BAY * 0.243
    height: float = 7.22 * 0.657 + OLD_BOTTOM - BOTTOM

    def __post_init__(self):
        if type(self.index) is not int or not 0 <= self.index < 4:
            raise ValueError("Use a slot from 0 to 3 in the east bay")
        if not all(type(t) in (int, float) and isfinite(t) for t in (self.width, self.height)):
            raise ValueError("Use finite metric dimensions")
        if not 0.85 <= self.width < BAY / 4 or not 1.65 <= self.height <= 5.6:
            raise ValueError("Frame or latch clearances violated")

    @property
    def x(self):
        return CENTER + (self.index - 1.5) * BAY / 4


def anchors(**params):
    p = _Panel(**params)
    return {
        "left": (p.x - p.width / 2, Y, BOTTOM + p.height / 2),
        "right": (p.x + p.width / 2, Y, BOTTOM + p.height / 2),
        "bottom": (p.x, Y, BOTTOM),
        "top": (p.x, Y, BOTTOM + p.height),
    }


def clearances(width=BAY * 0.243):
    """Four equal slots. Return the in-plane joint and plan distances to the round shafts."""
    p = _Panel(width=width)
    gap = BAY / 4 - p.width
    radius = hypot(gap / 2, FRONT + 5.44)
    return {"joint": gap, "edge": gap / 2, "shaft": radius - 0.253, "base": radius - 0.39}


def face_disk(q, x, y, z, radius, thickness, material, segments=24):
    q.add(
        Mesh().cyl((0, 0, 0), radius, thickness, material, segments, bevel=thickness * 0.14),
        T(x, y, z) @ Rx(pi / 2),
    )


def _clip(poly, axis, bound, sign):
    """Clip a convex cell to one inside edge of the wooden frame."""
    result = []
    for start, end in zip(poly[-1:] + poly[:-1], poly):
        a, b = start[axis] - bound, end[axis] - bound
        if a * b < 0:
            result.append(tuple(x + (y - x) * a / (a - b) for x, y in zip(start, end)))
        if b * sign >= 0:
            result.append(end)
    return result


PITCH = 0.225
LATTICE_FRONT = -0.0085


def _lattice(a, z0, z1):
    # In u=z+x, v=z-x a diagonal strip becomes an axis-aligned interval.
    # Each crossing belongs to one solid cell. Only exposed edges get walls.
    q = Mesh("斜棂")
    h = z1 - z0
    half = 0.010 * math.sqrt(2)
    cuts = [
        i * PITCH + d
        for i in range(math.floor(-a / PITCH) - 1, math.ceil((h + a) / PITCH) + 2)
        for d in (-half, half)
    ]
    spans = list(zip(cuts, cuts[1:]))
    edges = {}
    for i, (u, U) in enumerate(spans):
        for j, (v, V) in enumerate(spans):
            if i % 2 and j % 2:
                continue
            poly = [((s - t) / 2, (s + t) / 2) for s, t in ((u, v), (U, v), (U, V), (u, V))]
            for axis, bound, sign in [(0, -a, 1), (0, a, -1), (1, 0, 1), (1, h, -1)]:
                poly = _clip(poly, axis, bound, sign)
            poly = list(dict.fromkeys((round(x, 7), round(z + z0, 7)) for x, z in poly))
            if len(poly) < 3:
                continue
            front = [(x, LATTICE_FRONT, z) for x, z in poly]
            back = [(x, LATTICE_FRONT + 0.023, z) for x, z in poly]
            q.face(front, RED)
            q.face(back[::-1], RED)
            for k, p in enumerate(poly):
                prev = poly[k - 1]
                if (p, prev) in edges:
                    del edges[p, prev]
                else:
                    edges[prev, p] = [front[k], front[k - 1], back[k - 1], back[k]]
    for wall in edges.values():
        q.face(wall, RED)
    return q


def _panel(width, height):
    q = Mesh("格扇窗")
    w = width
    # Keep the old upper datum. Extend only the stiles and bottom rail to the deck.
    drop = OLD_BOTTOM - BOTTOM
    height -= drop
    for s in (-1, 1):
        q.box(
            (s * (w / 2 - 0.043), 0, (height - drop) / 2),
            (0.086, 0.112, height + drop),
            DEEP,
            0.006,
        )
    q.box((0, 0, (0.107 - drop) / 2), (w - 0.172, 0.10, 0.107 + drop), RED, 0.004)
    for z, thickness in [(0.675, 0.104), (height - 0.0535, 0.107)]:
        q.box((0, 0, z), (w - 0.172, 0.10, thickness), RED, 0.004)
    q.box((0, 0, 0.365), (w - 0.172, 0.06, 0.516), RED, 0.006)
    # Clip both families of diagonal muntins at the frame.
    a = w / 2 - 0.086
    z0, z1 = 0.727, height - 0.107
    q.add(_lattice(a, z0, z1))
    step = PITCH / 2
    # Stud backs meet the lattice. Keep the lozenges clear of the frame.
    for i in range(-int(a / step), int(a / step) + 1):
        for j in range(1, math.ceil((z1 - z0) / step)):
            x, z = i * step, z0 + j * step
            if (i + j) % 2 or abs(x) > a - 0.035 or z > z1 - 0.035:
                continue
            q.add(
                Mesh().box((0, 0, 0), (0.049, 0.023, 0.049), DEEP, 0.003),
                T(x, LATTICE_FRONT - 0.0115, z) @ Ry(pi / 4),
            )
            face_disk(q, x, LATTICE_FRONT - 0.0265, z, 0.009, 0.007, GOLD, 8)
    for z in (0.086, 0.675, height - 0.0535):
        q.box((0, -0.053, z), (w - 0.19, 0.006, 0.010), BRASS, 0.002)
    # Low relief on the lower panel. Keep each piece inside its support.
    for sign in (-1, 1):
        q.box((sign * (a - 0.044), -0.034, 0.365), (0.018, 0.008, 0.39), DEEP, 0.002)
        q.box((0, -0.034, 0.365 + sign * 0.204), (2 * a - 0.07, 0.008, 0.018), DEEP, 0.002)
    for x, radius in [(0, 0.145), (-0.223, 0.055), (0.223, 0.055)]:
        side = radius * math.sqrt(2)
        q.add(
            Mesh().box((0, 0, 0), (side, 0.012, side), DEEP, 0.003),
            T(x, -0.036, 0.365) @ Ry(pi / 4),
        )
        face_disk(q, x, -0.046, 0.365, radius * 0.19, 0.008, BRASS, 16)
        for j in range(4):
            t = j * pi / 2
            q.add(
                Mesh().box((0, 0, 0), (0.53 * radius, 0.006, 0.13 * radius), BRASS, 0.001),
                T(x + 0.53 * radius * cos(t), -0.045, 0.365 + 0.53 * radius * sin(t)) @ Ry(-t),
            )
    return q


def build(**params):
    p = _Panel(**params)
    panel = _panel(p.width, p.height)
    # The 112 mm frame is deepest. Fit that fixed datum to the wall, so a
    # change to an ornament cannot silently rescale the rest of the joinery.
    k = (BACK - FRONT) / 0.112
    q = Mesh("G03 · 东边间格扇").add(panel, T(p.x, Y, OLD_BOTTOM) @ S(1, k, 1))
    a = np.frombuffer(q.v, dtype="f").reshape(-1, 10)
    a[:, 3:6] /= np.linalg.norm(a[:, 3:6], axis=1, keepdims=True)
    return q
