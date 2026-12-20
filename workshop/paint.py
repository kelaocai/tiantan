"""局部彩样。读入平面 RGB 稿，在这一镜的摄影目录内替换对应材质页。"""
from __future__ import annotations
from pathlib import Path
import os
import shutil
import tempfile

from .project import name, read, require, sha, digest

SIDE = 1024
PAGE = SIDE * SIDE * 4


def layers(root, shot=None):
    """_all 作为共享画稿。单镜先继承本镜的原始版本，再按同名贴图覆盖。"""
    keys = ["_all"] if shot is None else [shot.meta.get("variant_of", shot.key), shot.key]
    result = {}
    for key in dict.fromkeys(keys):
        folder = root/"local"/"paint"/key
        if not folder.exists():
            continue
        require(folder.is_dir() and not folder.is_symlink(), f"彩样目录无效 {key}")
        for path in sorted(folder.glob("*.png")):
            require(path.is_file() and not path.is_symlink(), f"彩样须为独立文件 {path.name}")
            result[name(path.stem)] = path
    return result


def signature(files):
    return digest([sha(Path(__file__)), [(key, sha(p)) for key, p in sorted(files.items())]])


def replace(folder, dest, files, *, shared=False):
    """先完整验证，再写临时材质页。共享彩样同时交给 Blender 和浮雕生成器。"""
    if not files:
        return
    from PIL import Image
    import cv2
    import numpy as np
    keys = read(folder/"tex.json")
    require(len(keys) == len(set(keys)), "材质名有重复")
    src = folder/"tex.bin"
    require(src.stat().st_size == PAGE * len(keys), "材质库长度不符")
    require((src == dest) == shared and not dest.is_symlink(), "不可从单镜反向覆盖共享材质")
    checked = {}
    for key, path in files.items():
        require(key in keys, f"未知彩样 {key}，请参照 build/tex.json")
        with Image.open(path) as im:
            require(im.format == "PNG" and im.mode == "RGB" and im.size == (SIDE, SIDE)
                    and "transparency" not in im.info and not getattr(im, "is_animated", False),
                    f"{path.name} 应为 1024 × 1024 的 RGB 静态 PNG，请先合并底色")
            checked[key] = im.copy()
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".paint-") as temp:
        tmp = Path(temp)/"tex.bin"
        shutil.copyfile(src, tmp)
        with tmp.open("r+b") as stream:
            for key, im in checked.items():
                ar = np.array(im.convert("RGBA"))[::-1].copy()
                ar[:, :, 3] = cv2.cvtColor(ar, cv2.COLOR_RGBA2GRAY)
                stream.seek(PAGE * keys.index(key))
                stream.write(ar.tobytes())
        if shared:
            for key, im in checked.items():
                p = Path(temp)/(key+".png")
                im.save(p, compress_level=3)
                os.replace(p, folder/"textures"/p.name)
        os.replace(tmp, dest)
