"""单帧校样。直接使用已核验的 RGB 底片，或单独拍一帧，不污染连续镜头。"""
import subprocess as sp
import tempfile
from pathlib import Path
from . import media, world, external
from .project import FPS, require, read, sha


def example(project, key, task, width):
    if width == 960:
        folder = project.root/"examples"/"plates"
        entry = read(folder/"manifest.json").get(key)
        if entry and entry["input"] == task.want:
            src = folder/(key+".mkv")
            require(sha(src) == entry["sha256"], "示例文件损坏")
            return src


def proof(project, shot, store, frame, dest=None, fresh=False):
    require(0 <= frame < shot.frames, f"{shot.key} 镜内帧应在 0 到 {shot.frames-1} 之间")
    task = store.plan(shot.key)[0]
    dest = Path(dest or f"renders/{shot.key}-{frame:04d}.png").resolve()
    require(dest.suffix.lower() == ".png", "请选择 PNG 图片")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if not store.bare:
        store.check_fonts()
    width, height = store.width, store.width*9//16
    with tempfile.TemporaryDirectory(dir=dest.parent, prefix=".proof-") as folder:
        tmp = Path(folder)
        src = task.path if task.valid else example(project, shot.key, task, width)
        external_file = external.find(project, shot, width)
        require(not (external_file and fresh), "当前使用外部底片，先移开 local/plates 下对应的文件再打开 --fresh")
        if not src:
            src = external_file
        if fresh or src is None:
            world.build_world(project, metal=True)
            world.stage(project.root, shot, tmp)
            cmd = [str(project.root/"build"/"render"), str(width), str(height), str(world.spp(shot,width)),
                   "-1" if width == 3840 else "1", "camera.json", "1", str(frame), "1"]
            raw = tmp/"frame.bgra"
            with raw.open("wb") as destfile:
                sp.run(cmd, cwd=tmp, stdout=destfile, check=True)
            require(raw.stat().st_size == width*height*4, "单帧传输失败")
            cmd = ["-f", "rawvideo", "-pixel_format", "bgra", "-video_size", f"{width}x{height}",
                   "-framerate", str(FPS), "-i", str(raw)]
        else:
            cmd = ["-i", str(src)]
        lut = media.table(shot.scene["grade"], width)
        if not fresh and src is not None:
            lut = f"select=eq(n\\,{frame})," + lut
        result = tmp/"frame.png"
        capture = [*media.FF, "-threads", "2", *cmd, "-vf", lut, "-frames:v", "1", "-an", "-map_metadata", "-1"]
        if store.bare:
            sp.run([*capture, "-update", "1", str(result)], check=True, cwd=project.root)
        else:
            import numpy as np
            from PIL import Image
            from dataclasses import replace
            from captions import activate, Screen, overlay
            from story import SHOTS
            data = sp.check_output([*capture, "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"], cwd=project.root)
            a = np.frombuffer(data, np.uint8).reshape((height,width,3)).copy()
            s = replace(SHOTS[shot.n-1], name=shot.title, age=shot.meta["era"], line=shot.meta["narration"])
            activate(s, shot.text)
            c = Screen(width)
            c.start(a)
            overlay(c, s, (shot.anchor+frame)/FPS, shot.rows()[frame], shot.text["graphics"])
            Image.fromarray(a).save(result)
        require(result.is_file() and result.stat().st_size > 60, "输出为空")
        result.replace(dest)
        print(shot.key, frame, dest)
