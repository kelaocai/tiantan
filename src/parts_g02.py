"""G02 · 南面柱础和柱身下段。门心局部米制，放置后不含世界平移。"""

from dataclasses import dataclass
from math import cos, isfinite, pi, sin

import numpy as np

from geom import Mesh
from palette import RED, ST

SHAFT_SIDES = 14  # Same phase and chords as simple_hall's upper shaft.
RIM_RATIO = 7
STONE_SIDES = RIM_RATIO * SHAFT_SIDES


@dataclass(frozen=True)
class _Seat:
    x: float = 2.95
    y: float = -5.44
    deck: float = 0.5905
    radius: float = 0.39
    shaft: float = 0.253
    height: float = 0.2515
    lower: float = 0.95

    def __post_init__(self):
        if not all(type(t) in (int, float) and isfinite(t) for t in vars(self).values()):
            raise ValueError("Use finite metric dimensions")
        if not (
            0.15 <= self.radius <= 0.75
            and 0.08 <= self.shaft <= 0.78 * self.radius
            and 0.08 <= self.height <= 0.6
            and 0.1 <= self.lower <= 6.0
        ):
            raise ValueError("Shaft must fit within the flat seat")
        if abs(self.x) + self.radius > 16.659 or abs(self.y) + self.radius > 7.014:
            raise ValueError("Foot overhangs the flat platform")

    @property
    def seat(self):
        return self.deck + self.height


def anchors(**params):
    p = _Seat(**params)
    return {
        "platform": (p.x, p.y, p.deck),
        "center": (p.x, p.y, p.seat),
        "splice": (p.x, p.y, p.seat + p.lower),
    }


def section(**params):
    """Meridian (radius, height above platform) for the stone cut and the lathe."""
    p = _Seat(**params)
    edge = [
        (0.0, 0.0),
        (0.965, 0.0),
        (1.0, 0.035),
        (1.0, 0.115),
        (0.967, 0.159),
        (0.933, 0.17),
        (0.933, 0.20),
        (0.967, 0.226),
        (0.965, 0.257),
        (0.90, 0.29),
    ]
    for angle in np.linspace(0.0, pi, 41):
        edge.append((0.882 + 0.106 * sin(angle), 0.31 + 0.255 * (1 - cos(angle))))
    edge.extend(
        [(0.854, 0.839), (0.854, 0.885), (0.887, 0.9), (0.887, 0.932), (0.84, 0.95), (0.815, 1.0)]
    )
    return [(r * p.radius, z * p.height) for r, z in edge] + [(p.shaft, p.height)]


def build(**params):
    p = _Seat(**params)
    q = Mesh("G02 · 柱脚")
    profile = section(**params)
    # Only the drum is smooth. The platform supplies the bottom face.
    for line, smooth in [(profile[1:11], False), (profile[10:51], True), (profile[50:-1], False)]:
        q.lathe((p.x, p.y, p.deck), line, ST, STONE_SIDES, smoothp=smooth)

    # Triangulate the annular seat between a fine outer rim and the original
    # 14-sided shaft. Both sides of each seam use exactly the same vertices.
    def ring(radius, count):
        return [
            (p.x + radius * cos(t), p.y + radius * sin(t), p.seat)
            for t in np.linspace(-pi / 2, 1.5 * pi, count + 1)
        ]

    outer = ring(profile[-2][0], STONE_SIDES)
    inner = ring(p.shaft, SHAFT_SIDES)
    for i in range(SHAFT_SIDES):
        start = i * RIM_RATIO
        mid = start + (RIM_RATIO + 1) // 2
        for j in range(start, start + RIM_RATIO):
            k = i if j < mid else i + 1
            q.face([inner[k], outer[j], outer[j + 1]], ST)
        q.face([inner[i], outer[mid], inner[i + 1]], ST)
    q.lathe((p.x, p.y, p.seat), [(p.shaft, 0.0), (p.shaft, p.lower)], RED, SHAFT_SIDES)
    return q
