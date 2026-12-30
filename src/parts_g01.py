"""G01 · 祈年门南踏跺，门心局部米制。仅在南侧替换旧盒子。"""

from dataclasses import dataclass
from math import dist, isfinite

from geom import Mesh
from palette import ST2


PLATFORM = 0.5905
INNER_Y = -6.856

# simple_hall 两个带倒角台基的南侧并集轮廓，沿高度自下而上。
# 下座 41 mm、上沿 21 mm 倒角。0.4295 处上沿开始外挑。
_SEAT = ((-6.959, 0.), (-6.990, .031), (-6.990, .4295),
         (-7.014, .4295), (-7.035, .4505), (-7.035, .5695), (-7.014, PLATFORM))


@dataclass(frozen=True)
class _Run:
    width: float = 14.455
    steps: int = 4
    rise: float = .162
    depth: float = .353       # 两级前缘的 Y 向节距
    blocks: int = 11
    bevel: float = .009
    joint: float = .008       # V 缝口全宽
    block_depth: float = .414  # 旧盒子进深，仅用于内、外端定位

    def __post_init__(self):
        for n in (self.steps, self.blocks):
            if type(n) is not int or not 1 <= n <= 128:
                raise ValueError("steps and blocks must be integers in [1, 128]")
        for key in ("width", "rise", "depth", "block_depth", "joint", "bevel"):
            v = getattr(self, key)
            if type(v) not in (int, float) or not isfinite(v) or v < 0:
                raise ValueError(f"Invalid {key}")
        if self.width > 33.2 - 2*.041:
            raise ValueError("Stair extends past the straight part of the plinth")
        if (min(self.width/self.blocks, self.rise, self.depth) <= max(.0001, self.joint, 2*self.bevel)
                or self.rise <= 2*self.bevel + self.joint/2):
            raise ValueError("No room for a flat stone face")
        if self.inner_front + self.bevel + self.joint/2 >= -7.035:
            raise ValueError("Inner nosing must clear the platform")
        if not 0 < self.block_depth <= 1.2:
            raise ValueError("Invalid block_depth")
        if 0 < abs(self.height - PLATFORM) < .00001:
            raise ValueError("Use an exact flush rise or a resolvable height difference")

    @property
    def height(self):
        return self.steps * self.rise

    @property
    def inner_front(self):
        return INNER_Y - self.block_depth/2

    @property
    def front(self):
        return self.inner_front - (self.steps-1)*self.depth

    def seat(self):
        # 顶面低于台面时截在实际相交处。齐平时沿原件顶面收口。
        line = [_SEAT[0]]
        for (y, z), (y1, z1) in zip(_SEAT, _SEAT[1:]):
            if z1 > self.height:
                if self.height > z:
                    line.append((y + (y1-y)*(self.height-z)/(z1-z), self.height))
                break
            line.append((y1, z1))
        if self.height > PLATFORM:
            line.append((INNER_Y + self.block_depth/2, PLATFORM))
        return line


def anchors(**params):
    """底部前缘、最高踏面、最内级原中心线地面投影。坐标均未加世界平移。"""
    r = _Run(**params)
    end = r.seat()[-1][0]
    y = INNER_Y if r.height > PLATFORM else (r.inner_front + r.bevel + end)/2
    return {"bottom": (0., r.front, 0.), "top": (0., y, r.height),
            "centerline": (0., INNER_Y, 0.)}


def _step(r, i, end, cut):
    """单块石的南立面、鼻口和水平踏面。cut 是块边半缝退距。"""
    y = r.front + i*r.depth
    z = (i+1)*r.rise
    nose = y + cut
    foot = 0. if i == 0 else i*r.rise-cut
    # 上沿只高出台面几毫米时，整段缝底都须留在台面以上。
    top_cut = min(cut, (z-PLATFORM)/2) if i+1 == r.steps and z > PLATFORM else cut
    path = [(nose, foot)]
    if i and r.bevel:
        # 缝脚内退。缝底与立面共边，无第二层盖面。
        path.extend([(nose+.42*r.bevel, foot+.38*r.bevel),
                     (nose, foot+.84*r.bevel)])
    if r.bevel:
        path.append((nose, z-top_cut-r.bevel))
    path.append((nose+r.bevel, z-top_cut))
    if i+1 < r.steps:
        path.append((r.front + (i+1)*r.depth + cut, z-cut))
    elif z > PLATFORM:
        path.extend([(end, z-top_cut), (end, PLATFORM)])
    else:
        # V 缝在与原台基接触处归零，避免穿入原件。
        path.append((end, z))
    return path


def _strip(q, x0, x1, left, right, light):
    """只铺外皮，邻块共用缝底。UV 横向按 X，纵向沿截面展开。"""
    v0 = v1 = 0.
    for a, b, c, d in zip(left, right, right[1:], left[1:]):
        t0, t1 = v0 + dist(a, d), v1 + dist(b, c)
        p = [(x0, *a), (x1, *b), (x1, *c), (x0, *d)]
        uv = [(x0, v0), (x1, v1), (x1, t1), (x0, t0)]
        # 两条截面边平行时共用对角线顶点。扭曲的收缝面仍逐三角形定法线。
        if abs((d[0]-a[0])*(c[1]-b[1]) - (d[1]-a[1])*(c[0]-b[0])) < 1e-15:
            q.face(p, ST2, uv, light=light)
        else:
            for tri in ((0, 1, 2), (0, 2, 3)):
                q.face([p[j] for j in tri], ST2, [uv[j] for j in tri], light=light)
        v0, v1 = t0, t1


def _ends(q, half, contour):
    """在 YZ 面上对顺时针凹轮廓剪耳，两端使用相反绕序。"""
    def turn(a, b, c):
        return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])

    # 同一端面法线和展开方式一致，每个轮廓点只需一个顶点。
    base = len(q.v)//10
    for side in (-1, 1):
        for y, z in contour:
            q.v.extend((side*half, y, z, side, 0, 0, y, z, ST2, 1))
    ring = list(range(len(contour)))
    while len(ring) >= 3:
        ears = []
        for i, ib in enumerate(ring):
            ia, ic = ring[i-1], ring[(i+1) % len(ring)]
            a, b, c = contour[ia], contour[ib], contour[ic]
            area2 = -turn(a, b, c)
            if area2 <= 1e-12:
                continue
            # 优先取外接圆小的耳，避免将毫米级倒角直接连到远端台脚。
            diameter = dist(a, b)*dist(b, c)*dist(c, a)/area2
            ears.append((diameter, i, (ia, ib, ic)))
        for _, i, tri in sorted(ears):
            a, b, c = (contour[k] for k in tri)
            if any(max(turn(a, b, p), turn(b, c, p), turn(c, a, p)) <= 1e-12
                   for p in (contour[k] for k in ring if k not in tri)):
                continue
            q.f.extend(base+k for k in tri)
            q.f.extend(base+len(contour)+k for k in reversed(tri))
            ring.pop(i)
            break
        else:
            raise ValueError("Invalid stair end profile")


def build(**params):
    """返回原片 geom.Mesh。装配接触面由旧台基提供，不生成隐藏的内壁。"""
    r = _Run(**params)
    q = Mesh("G01 · 祈年门南踏跺")
    seat = r.seat()
    end = seat[-1][0]
    half = r.width/2
    gap = r.joint/2
    # 平面和缝底两套截面只计算一次，全部横向分块复用。
    faces = [_step(r, i, end, 0.) for i in range(r.steps)]
    seams = [_step(r, i, end, gap) for i in range(r.steps)] if gap else faces
    profile = [seat[0], *faces[0]]
    for face in faces[1:]:
        profile.extend(face[1:])
    _ends(q, half, profile + seat[-2:0:-1])
    for j in range(r.blocks):
        a = r.width*j/r.blocks - half
        b = r.width*(j+1)/r.blocks - half
        cuts = [(a, gap if j else 0.)]
        if gap and j:
            cuts.append((a+gap, 0.))
        if gap and j+1 < r.blocks:
            cuts.append((b-gap, 0.))
        cuts.append((b, gap if j+1 < r.blocks else 0.))
        for (x0, u), (x1, v) in zip(cuts, cuts[1:]):
            left = [seat[0], (r.front+u, 0.)]
            right = [seat[0], (r.front+v, 0.)]
            _strip(q, x0, x1, left, right, 1.)
            for i, (face, seam) in enumerate(zip(faces, seams)):
                shade = .965 + .011*((5*j+3*i) % 7)
                _strip(q, x0, x1, seam if u else face, seam if v else face,
                       shade * (.68 if u or v else 1))
    return q
