"""将每次文字绘制还原到原始 4K 坐标，逐帧检查。无需重新摄影或读取影片。"""
from __future__ import annotations
from functools import lru_cache
from importlib.util import find_spec
from itertools import combinations
from pathlib import Path
from unittest.mock import patch
import os
import unittest

from workshop.cache import WEIGHTS
from workshop.project import Project, FPS

FONTS = Path(os.environ.get("MISANS_DIR", Path.home()/"Library"/"Fonts"))
READY = all(find_spec(x) is not None for x in ("PIL", "cv2", "scipy", "numpy"))
TYPES = all((FONTS/("MiSans-"+w+".ttf")).is_file() for w in WEIGHTS)


@lru_cache(None)
def ink(text, size, weight, spacing):
    from lettering import setting, length
    mask, _ = setting(text, size, weight, spacing)
    return mask.size, mask.getbbox(), length(text, size, weight, spacing)


class Page:
    """只收集墨迹，不把字外的投影、背景和引线算成文字。"""
    w, h, k = 3840, 2160, 1

    def __init__(self):
        self.rects = []
        self.underlay = 0.

    def corner(self, w, h, side, shape, mul, x, y, op=1.):
        # 左上角在 upper 径向衬底的实色区。按绘制顺序叠加实际透明度。
        if (side, shape, x, y) == ("left", "upper", 0, 0) and op > .001:
            self.underlay += (1. - self.underlay) * (mul / 255.) * op

    def word(self, x, y, txt, size=54, weight="Medium", color=None, op=1.,
             space=0, align="center", kind="letter"):
        if op < .004:
            return
        (w, h), box, advance = ink(txt, size, weight, space)
        if not box:
            return
        x += {"left": .5, "center": 0., "right": -.5}[align] * advance
        u, v = round(x-w/2), round(y-h/2)
        a, b, c, d = box
        self.rects.append((a+u, b+v, c+u, d+v, txt))

    def im(self, image, x, y, op, *args, **kwargs):
        if op >= .004 and isinstance(image, tuple):
            self.rects.extend((a+x,b+y,c+x,d+y,text) for a,b,c,d,text in image)

    def ignore(self, *args, **kwargs):
        pass

    darken = glow = ring = line = done = ignore

    def problems(self):
        for a,b,c,d,text in self.rects:
            if min(a,b,self.w-c,self.h-d) < 80:
                yield "文字距片边不足 80 像素", text
        for x,y in combinations(self.rects, 2):
            if min(x[2],y[2]) > max(x[0],y[0]) and min(x[3],y[3]) > max(x[1],y[1]):
                yield "文字相交", x[4], y[4]


@unittest.skipUnless(READY and TYPES, "逐帧排字检查需要图文依赖和四个 MiSans 字重")
class LetteringTest(unittest.TestCase):
    def test_full_frame_lettering(self):
        import captions as cp
        from story import SHOTS
        doc = Project()
        generate = cp.strip.__wrapped__

        @lru_cache(None)
        def footnote(n):
            # 使用影片原有的排字参数，连同右下角的三行出处一起检查。
            page = Page()

            def line(canvas, x, y, text, size, weight, color, spacing, align):
                page.word(x, y, text, size, weight, color, 1., spacing, align)

            with patch.object(cp, "paint", line):
                generate(n)
            self.assertEqual(len(page.rects), 3)
            return tuple(page.rects)

        # 同一处题注换字时，衬底不能随上一行退出，露出一闪而过的亮斑。
        windows = {27: (2.12, 5.36), 29: (3.15, 4.82), 49: (2.76, 4.90),
                   57: (1.65, 4.52), 73: (3.10, 4.35)}
        samples = {n: [] for n in windows}
        errors = {}
        frames = 0
        with patch.object(cp, "archive", lambda *args: None), patch.object(cp, "strip", footnote):
            for s in SHOTS:
                unit = doc.get(s.key)
                cp.activate(s, unit.text)
                for j, row in enumerate(unit.rows()):
                    page = Page()
                    cp.overlay(page, s, (unit.anchor+j)/FPS, row, unit.text["graphics"])
                    frames += 1
                    if s.n in windows:
                        start, end = windows[s.n]
                        if start <= j / FPS <= end:
                            samples[s.n].append(page.underlay)
                    for issue in page.problems():
                        errors.setdefault((s.key, *issue), j)
        cp.strip.cache_clear()
        self.assertEqual(frames, 14400)
        self.assertFalse(errors, "镜号、文字与首次出现的镜内帧 " + str(errors))
        for n, values in samples.items():
            with self.subTest(shot=n):
                self.assertGreater(len(values), FPS)
                self.assertGreater(min(values), .37)
                self.assertLess(max(abs(a-b) for a, b in zip(values, values[1:])), .045)


if __name__ == "__main__":
    unittest.main()
