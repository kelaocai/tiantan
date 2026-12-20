"""材质、母场景和摄影的依赖边界。构件修订只写入本镜的临时场景表。"""
from __future__ import annotations
import json
import os
import platform
import shutil
import subprocess as sp
import sys
import tempfile
from pathlib import Path
from .project import ROOT, FPS, require, sha, digest, read, write
from .media import FF, probe, verify
from . import paint

GEOM = ("build carpentry carvingmesh chisel dome gallery geom hipframe interior joinery longfeng "
        "measures palette panlong raised_line rect rigging siteplan stone stonework tiantan waist works world").split()
TEX = "textures add_sprays ornaments frieze xuanzi evergreen geom palette chisel".split()
LIB = ["scene.bin", "scene.json", "tex.bin", "tex.json"] + [f"sky{i}.bin" for i in range(4)]
FILM = ["frame.mm", "temple.metal", "illumination.metal", "daylight.metal"]


def names(modules):
    return [v+".py" for v in modules]


def blocks(rows):
    # 曝光积分会取用后一帧的机位。恰在分界处改机位时，要连同前一秒一起更新。
    return [digest(rows[i:i+FPS+1]) for i in range(0, len(rows), FPS)]


def spp(s, w):
    if w <= 960:
        return 5
    if w < 3840:
        return 16
    if s.n in (1, 3, 41, 42, 52, 55, 58, 59, 61, 62, 63, 64, 65, 66, 67, 71, 72, 81, 83, 84, 87):
        return 80
    return 48 if s.n in (6, 7, 34, 38, 39, 40, 73, 75, 78, 85, 86, 90, 91) else 64


def version(root, modules, paths=()):
    entries = [root/"src"/p for p in sorted(modules)]
    entries.extend(paths)
    return digest([(p.relative_to(root).as_posix(), sha(p)) for p in entries])


def signatures(root):
    def local(group, suffix):
        return sorted((root/"local"/group).glob("*."+suffix))
    samples = paint.layers(root)
    colors = version(root, names(TEX))
    if samples:
        colors = digest([colors, paint.signature(samples)])
    return {
        "geometry": version(root, names(GEOM), local("letters", "png")),
        "textures": colors,
        "skies": version(root, ["sky.py"], local("skies", "hdr")),
        "binary": version(root, ["frame.mm", "make-renderer.sh"]),
    }


def engine(root):
    """记录实际会改变底片的共享素材和着色器。"""
    state = signatures(root)
    state["light"] = version(root, FILM)
    state["weather"] = version(root, ["weather.metal"])
    return state


def stage_key(shot, engine_info, width):
    e = dict(engine_info)
    if shot.n not in (1, 2, 38, 39, 40, 41):
        e.pop("weather", None)
    return digest([e, width, spp(shot, width), shot.scene["parts"]])


def build_world(project, *, metal=False, force=False):
    root = project.root
    if metal:
        require(platform.system() == "Darwin" and shutil.which("xcrun"),
                "原生三维摄影需要 macOS、Metal 和 Xcode 命令行工具。其他平台可用 demo、blender 或 import-plate。")
    folder = root/"build"
    folder.mkdir(exist_ok=True)
    stamp = folder/"assets.json"
    old = read(stamp) if stamp.exists() and not force else {}
    now = signatures(root)

    def dirty(key, *files):
        return old.get(key) != now[key] or not all((folder/f).is_file() for f in files)

    def run(*cmd):
        print(" ".join(cmd[1:]), flush=True)
        sp.run(cmd, cwd=root, check=True)

    # 贴金近景的立体轮廓从自绘的西番莲彩样取得，须在装配几何之前生成。
    texture_changed = dirty("textures", "tex.json", "tex.bin", "textures/dragonpost.png")
    if not texture_changed:
        texture_changed = dirty("textures", *("textures/"+k+".png" for k in read(folder/"tex.json")))
    if texture_changed:
        # 如彩样有误或生成中断，旧回执不能为生产中的文件担保。
        stamp.unlink(missing_ok=True)
        run(sys.executable, "src/textures.py", "no-sky")
        paint.replace(folder, folder/"tex.bin", paint.layers(root), shared=True)
    if texture_changed or dirty("geometry", "scene.json", "scene.bin"):
        run(sys.executable, "src/longfeng.py")
        run(sys.executable, "src/build.py")
    if dirty("skies", *LIB[4:], *("skies/"+k+".hdr" for k in ("morning","clear","dusk","noon"))):
        run(sys.executable, "src/sky.py")
    if not all((folder/(k+".cube")).exists() for k in ("day","inside","storm")) or old.get("grade") != sha(root/"src"/"grade.py"):
        run(sys.executable, "src/grade.py")
    now["grade"] = sha(root/"src"/"grade.py")
    if metal:
        if dirty("binary", "render"):
            run("sh", "src/make-renderer.sh")
    else:
        now["binary"] = old.get("binary")
    write(stamp, now)
    return folder


def alter(scene, edits):
    from components import addresses
    from part_edits import apply
    items = scene["items"]
    ids = {uid:i for i,uid in enumerate(addresses(items))}
    for change in edits:
        uid = change["id"]
        require(uid in ids, f"构件 {uid} 不在当前场景中，请用 parts 重新定位")
        i = ids[uid]
        items[i] = apply(items[i], change)
    return scene


def stage(root, shot, folder):
    (folder/"src").symlink_to(root/"src", target_is_directory=True)
    (folder/"build").mkdir(exist_ok=True)
    samples = paint.layers(root, shot)
    for filename in LIB:
        p = root/"build"/filename
        dest = folder/"build"/filename
        if filename == "scene.json" and shot.scene["parts"]:
            dest.write_text(json.dumps(alter(read(p), shot.scene["parts"]), ensure_ascii=False), encoding="utf-8")
        elif filename == "tex.bin" and samples:
            paint.replace(root/"build", dest, samples)
        else:
            dest.symlink_to(p)
    (folder/"build"/"camera.json").write_text(json.dumps(shot.rows()), encoding="utf-8")


def preset_of(source):
    # 分发样例、紧凑母版和普通预览各有一个编码档，补片要保持参考帧结构。
    with open(source, "rb") as f:
        meta = f.read(16384)
    if b" ref=5 " in meta:
        return "slow", "19.25", "3"
    if b" ref=3 " in meta:
        return "medium", "16.5", "4"
    return "fast", "11", "4"


def config_hash(p):
    return sp.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=extradata_hash", "-show_data_hash", "sha256", "-of", "csv=p=0", str(p)]).strip()


def expose(root, folder, shot, start, end, width, dst, preset=("fast","11","4")):
    """从本镜第 start 帧起取样，保留下一帧供快门积分。"""
    n = end-start
    h = width*9//16
    cmd = [str(root/"build"/"render"), str(width), str(h), str(spp(shot, width)),
           "-1" if width == 3840 else "1", "camera.json", str(n), str(start), "1"]
    with sp.Popen(cmd, stdout=sp.PIPE, cwd=folder) as ren:
        try:
            enc = sp.run([*FF, "-f", "rawvideo", "-pixel_format", "bgra", "-video_size", f"{width}x{h}",
                          "-framerate", str(FPS), "-i", "pipe:0", "-an", "-c:v", "libx264rgb",
                          "-pix_fmt", "bgr24", "-preset", preset[0], "-crf", preset[1], "-threads", preset[2],
                          "-g", str(FPS), "-x264-params", "min-keyint=24:scenecut=0:open-gop=0",
                          str(dst)], stdin=ren.stdout)
        finally:
            ren.stdout.close()
        require(ren.wait() == enc.returncode == 0, f"{shot.key} 渲染失败")
    verify(dst, width, n, "plate", False)


def packets(path):
    """保留区的每一包按显示顺序核验。"""
    cmd = ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_packets", "-show_data_hash", "sha256",
           "-show_entries", "packet=pts_time,flags,data_hash", "-of", "json", str(path)]
    items = json.loads(sp.check_output(cmd))["packets"]
    items.sort(key=lambda q: float(q["pts_time"]))
    for j, item in enumerate(items):
        require(abs(float(item["pts_time"])-j/FPS) < .0011, f"底片 {path.name} 时码不连续")
        if j % FPS == 0:
            require("K" in item["flags"], f"{path.name} 第 {j} 帧非独立关键帧，请整镜更新")
    return [i["data_hash"] for i in items]


def render(project, shot, dst, width, old=None, changed=()):
    """变更部分按每秒一个闭合 GOP 切换，视觉层余下片段直接保留。"""
    root = project.root
    build_world(project, metal=True)
    with tempfile.TemporaryDirectory(dir=dst.parent, prefix=".scene-") as td:
        folder = Path(td)
        stage(root, shot, folder)
        count = (shot.frames+FPS-1)//FPS
        if not old or not changed or len(changed) == count:
            expose(root, folder, shot, 0, shot.frames, width, dst)
            return
        original = packets(old)
        old_header = config_hash(old)
        profile = preset_of(old)
        require(len(original) == shot.frames, "旧片长度不匹配")
        sp.run([*FF, "-i", str(old), "-an", "-c:v", "copy", "-f", "segment", "-segment_time", "1",
                "-reset_timestamps", "1", "prev%04d.mkv"], cwd=folder, check=True)
        manifest = ["ffconcat version 1.0"]
        for g in range(count):
            file = folder / f"prev{g:04}.mkv"
            n = min(shot.frames-g*FPS, FPS)
            if g in changed:
                file = folder / f"take{g:04}.mkv"
                expose(root, folder, shot, g*FPS, g*FPS+n, width, file, profile)
                require(config_hash(file) == old_header, "底片编码参数与本机编码器不一致，请用 render --force 仅重渲这一镜")
            manifest.extend(["file "+file.name, f"duration {n/FPS:.10f}"])
        (folder/"list.txt").write_text("\n".join(manifest)+"\n")
        sp.run([*FF, "-f", "concat", "-safe", "1", "-auto_convert", "0", "-i", "list.txt",
                "-c:v", "copy", "-an", str(dst)], cwd=folder, check=True)
        refreshed = packets(dst)
        require(len(refreshed) == len(original), "镜内替换后帧数改变")
        for j, item in enumerate(original):
            if j//FPS not in changed:
                require(item == refreshed[j], f"{shot.key} 未修改区第 {j} 帧发生变化")
        print("已保留并核对", sum(j//FPS not in changed for j in range(len(original))), "个视频包")
