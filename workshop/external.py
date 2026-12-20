"""在没有 Metal 的电脑上也可使用其他三维或合成软件的离线出片。"""
import json
from pathlib import Path
import subprocess as sp
import tempfile
from .project import FPS, require
from . import media, world


def location(project, key, width):
    return project.root/"local"/"plates"/str(width)/(key + ".mkv")


def find(project, shot, width):
    for key in dict.fromkeys((shot.key, project.ids[shot.n-1])):
        candidate = location(project, key, width)
        if candidate.is_file():
            return candidate
    return None


def adopt(project, shot, path, replace=False):
    """导入经授权、无字幕、固定帧率、足长的单镜原片。仅取第一路视频，音频另配。"""
    path = Path(path).resolve()
    require(path.is_file(), "请指定本地视频文件")
    require(path.suffix.lower() in (".mkv", ".mp4", ".mov"), "只接受 MKV、MP4 或 MOV 单镜视频")
    info = media.probe(path, True)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    require(v and v.get("width") in (320,640,960,1280,1920,3840) and v["height"]*16 == v["width"]*9,
            "请选择受支持的 16∶9 横幅画面")
    width = v["width"]
    require(v["avg_frame_rate"] == "24/1" and int(v["nb_read_packets"]) == shot.frames,
            f"需要恒定 24 fps、恰好 {shot.frames} 帧的完整单镜视频")
    require(v.get("color_transfer") not in ("arib-std-b67", "smpte2084"), "请先把 HDR 转为 SDR")
    stamps = json.loads(sp.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "packet=pts_time", "-of", "json", str(path)]))["packets"]
    pts = sorted(float(t["pts_time"]) for t in stamps)
    require(all(abs(t-pts[0]-i/FPS) <= .0011 for i, t in enumerate(pts)), "可变帧率或时码断裂")
    dest = location(project, shot.key, width)
    require(not dest.exists() or replace, f"{dest.name} 已存在，另建镜头或显式使用 --replace")
    require(path != dest.resolve(), "不能把文件导入自身")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp)/"import.mkv"
        sp.run([*media.FF, "-threads","3", "-i",str(path), "-map", "0:v:0", "-map_metadata", "-1",
                "-map_chapters", "-1", "-c:v","libx264rgb", "-pix_fmt", "bgr24", "-crf","11", "-preset","fast",
                "-threads","4", "-g","24","-x264-params","min-keyint=24:scenecut=0:open-gop=0",
                "-fps_mode", "passthrough", str(stage)], check=True)
        media.verify(stage, width, shot.frames, "plate")
        require(len(world.packets(stage)) == shot.frames, "转入时丢帧")
        stage.replace(dest)
    print("外部底片", dest)
    print(f"使用 -w {width}。已有调色时将 scene.json 的 grade 设为 off。")
