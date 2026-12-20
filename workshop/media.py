"""单镜的无声画面、整帧检查和 PCM 音轨，不做跨镜的隐式变速。"""
from __future__ import annotations
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile
import wave

from .project import ROOT, FPS, RATE, read, require

CODE = ROOT / "src"
if str(CODE) not in sys.path:
    sys.path.insert(0, str(CODE))

FF = ["ffmpeg", "-hide_banner", "-v", "error", "-xerror", "-nostdin", "-y"]
ENCODE_LAYERS = ("voice", "ambience", "music")


def probe(path, count=False):
    flags = ["-count_packets"] if count else []
    return json.loads(sp.check_output(["ffprobe", "-v", "error", *flags, "-show_streams", "-show_format",
                                       "-show_chapters", "-of", "json", str(path)]))


def verify(path, width, frames, kind, decode=True):
    info = probe(path, count=True)
    tracks = info["streams"]
    v = next(x for x in tracks if x["codec_type"] == "video")
    items = [v["width"], v["height"], v["avg_frame_rate"], int(v["nb_read_packets"])]
    require(items == [width, width * 9 // 16, "24/1", frames], f"{path.name} 视频参数异常 {items}")
    if kind != "plate":
        require(v["pix_fmt"] == "yuv420p" and v["codec_name"] == "h264" and
                v.get("color_space") == v.get("color_transfer") == v.get("color_primaries") == "bt709",
                f"{path.name} 缺少 H.264 / BT.709 标志")
        require(abs(float(v["duration"]) - frames/FPS) < .0001, f"{path.name} 视频时长有误")
    if kind == "edit":
        a = next(x for x in tracks if x["codec_type"] == "audio")
        require(a["sample_rate"] == str(RATE) and a["channels"] == 2 and
                abs(float(a["duration"])-frames/FPS) < .002, f"{path.name} 音画不同步")
    if decode:
        sp.run([*FF, "-threads", "3", "-i", str(path), "-map", "0:v:0", "-map", "0:a?", "-f", "null", "-"],
               check=True)
    return info


def video_args(width, quality=None):
    draft = width < 3840
    crf = quality if quality is not None else (15 if draft else 14.65)
    caps = [] if draft else ["-maxrate", "88M", "-bufsize", "144M"]
    return ["-an", "-sn", "-c:v", "libx264", "-crf", str(crf), "-preset", "veryfast" if draft else "medium",
            "-tune", "film", *caps, "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709",
            "-color_trc", "bt709", "-color_primaries", "bt709", "-video_track_timescale", "24000", "-movie_timescale", "24000",
            "-profile:v", "high", "-level:v", ("4.1" if width <= 1920 else "5.1"), "-g", "48", "-threads", "4",
            "-x264-params", "bframes=3:ref=4:aq-mode=3:aq-strength=0.86:deblock=-1,-1:transfer=bt709:colorprim=bt709:colormatrix=bt709",
            "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0"]


def table(grade, width):
    if grade == "off":
        return "format=rgb24"
    if width<=960 and (ROOT/"examples"/"looks"/(grade+".cube")).is_file():
        return "lut3d=examples/looks/"+grade+".cube:interp=tetrahedral,format=rgb24"
    if not (ROOT/"build"/(grade+".cube")).exists():
        from grade import build
        (ROOT/"build").mkdir(exist_ok=True)
        build()
    return "lut3d=build/" + grade + ".cube:interp=tetrahedral,format=rgb24"


CONVERT = ("scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,"
           "format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709")


def make_picture(shot, src, out, width, bare):
    """裸画只走调色。印字时叠在原始 RGB 上，不将旧字幕和图例压进新版本。"""
    h = width * 9 // 16
    lut = table(shot.scene["grade"], width)
    base = [*FF, "-threads", "3", "-filter_threads", "2", "-i", str(src), "-an"]
    if bare:
        sp.run([*base, "-vf", lut + "," + CONVERT, *video_args(width), str(out)], check=True, cwd=ROOT)
        return
    import numpy as np
    from captions import Screen, overlay, activate
    from story import SHOTS
    from dataclasses import replace
    s = replace(SHOTS[shot.n-1], name=shot.title, age=shot.meta["era"], line=shot.meta["narration"])
    activate(s, shot.text)
    rows = shot.rows()
    canvas = Screen(width)
    array = np.empty((h, width, 3), dtype=np.uint8)
    with sp.Popen([*base, "-vf", lut, "-threads", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1"],
                  stdout=sp.PIPE, bufsize=1024*1024, cwd=ROOT) as dec:
        try:
            with sp.Popen([*FF, "-filter_threads", "2", "-f", "rawvideo", "-pixel_format", "rgb24",
                           "-video_size", f"{width}x{h}", "-framerate", str(FPS), "-i", "pipe:0",
                           "-vf", CONVERT, *video_args(width), str(out)], stdin=sp.PIPE) as enc:
                for j, r in enumerate(rows):
                    require(dec.stdout.readinto(array) == array.nbytes, f"{shot.key} 在第 {j} 帧中断")
                    canvas.start(array)
                    overlay(canvas, s, (shot.anchor+j)/FPS, r, shot.text["graphics"])
                    enc.stdin.write(array)
                enc.stdin.close()
                require(enc.wait() == 0, "画面编码失败")
            require(not dec.stdout.read(1) and dec.wait() == 0, f"{shot.key} 底片多帧或解码失败")
        finally:
            if dec.poll() is None:
                dec.terminate()


def source_audio(project, shot, lane):
    for key in dict.fromkeys([shot.key, project.ids[shot.n-1]]):
        p = project.root / "local" / "audio" / key
        for ext in ("wav", "flac"):
            file = p / (lane+"."+ext)
            if file.is_file():
                return file
    return None


def make_sound(project, shot, path):
    """每帧 2000 样点。片段短缺补零，超出时拒绝不知情的裁尾。"""
    n = shot.frames * (RATE//FPS)
    args, rules, labels = [], [], []
    for lane in ENCODE_LAYERS:
        file = source_audio(project, shot, lane)
        if not file:
            continue
        slot = len(labels)
        stream = next(x for x in probe(file)["streams"] if x["codec_type"] == "audio")
        require(stream.get("channels") in (1, 2), f"{file} 应为单声道或立体声")
        length = float(stream["duration"])
        require(length <= (n+1)/RATE, f"{file} 过长，不能覆盖后镜")
        args.extend(["-i", str(file)])
        pan = "pan=stereo|c0=c0|c1=c0," if stream["channels"] == 1 else ""
        gain = shot.mix[lane+"_db"]
        rules.append(f"[{slot}:a:0]aresample={RATE},{pan}volume={gain}dB,apad=whole_len={n},atrim=end_sample={n}[s{slot}]")
        labels.append(f"[s{slot}]")
    if not labels:
        with wave.open(str(path), "wb") as f:
            f.setparams((2, 2, RATE, n, "NONE", "PCM"))
            f.writeframes(bytes(n*4))
        return
    graph = ";".join(rules + ["".join(labels)+f"amix=inputs={len(labels)}:normalize=0,"
                              f"alimiter=limit=0.92:attack=5:release=45:level=false:latency=1,"
                              f"apad=whole_len={n},atrim=end_sample={n}[mixed]"])
    sp.run([*FF, *args, "-filter_complex", graph, "-map", "[mixed]", "-ar", str(RATE), "-ac", "2",
            "-map_metadata", "-1", "-c:a", "pcm_s16le", str(path)], check=True)
    validate_sound(path, shot.frames)


def validate_sound(path, frames):
    with wave.open(str(path), "rb") as f:
        require((f.getframerate(), f.getnchannels(), f.getsampwidth(), f.getnframes()) ==
                (RATE, 2, 2, frames*(RATE//FPS)), f"{path.name} 音轨时长或格式错误")


def slice_video(source, target, clip, width, whole):
    if whole:
        try:
            os.link(source, target)
        except OSError:
            shutil.copyfile(source, target)
        return
    vf = f"trim=start_frame={clip.start}:end_frame={clip.end},setpts=PTS-STARTPTS"
    sp.run([*FF, "-threads", "3", "-i", str(source), "-vf", vf, *video_args(width), str(target)], check=True)
    verify(target, width, clip.frames, "cut", False)


def meta_text(s):
    return "".join("\\"+c if c in "\\=;#" else c for c in s)


def srt_time(frame):
    t = round(1000*frame/FPS)
    return f"{t//3600000:02}:{t//60000%60:02}:{t//1000%60:02},{t%1000:03}"


def srt(project, clips):
    blocks = []
    for i, (l, r, text) in enumerate(project.subtitles(clips), 1):
        blocks.append(f"{i}\n{srt_time(l)} --> {srt_time(r)}\n{text}\n")
    return "\n".join(blocks)


def join(project, clips, files, width, out, title, bare=False):
    """整镜直接复制码流。非整镜只重编被裁的片段，同时在样点边界裁 PCM。"""
    out = Path(out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    require(out.suffix.lower() == ".mp4", "输出文件应为 .mp4")
    with tempfile.TemporaryDirectory(dir=out.parent, prefix=".join-") as temp:
        d = Path(temp)
        manifest = ["ffconcat version 1.0"]
        markers = []
        with wave.open(str(d/"mix.wav"), "wb") as audio:
            audio.setparams((2, 2, RATE, 0, "NONE", "PCM"))
            for i, clip in enumerate(clips):
                s = project.get(clip.shot)
                picture, sound = files[clip.shot]
                part = d / f"v{i:05}.mp4"
                slice_video(picture, part, clip, width, clip.frames == s.frames)
                manifest.extend(["file "+part.name, f"duration {clip.frames/FPS:.12f}"])
                if i == 0 or not clip.chapter or clip.chapter != clips[i-1].chapter:
                    label = project.chapter(clip.chapter)["title"] if clip.chapter else s.title
                    markers.append((clip.at, label))
                with wave.open(str(sound), "rb") as w:
                    w.setpos(clip.start * (RATE//FPS))
                    block = w.readframes(clip.frames*(RATE//FPS))
                    require(len(block) == clip.frames*(RATE//FPS)*4, f"{clip.shot} 音轨不足")
                    audio.writeframesraw(block)
        total = clips[-1].until
        validate_sound(d/"mix.wav", total)
        meta = [";FFMETADATA1", "title="+meta_text(title)]
        for (start, label), (end, _) in zip(markers, markers[1:]+[(total, "")]):
            meta.extend(["[CHAPTER]", f"TIMEBASE=1/{FPS}", f"START={start}", f"END={end}", "title="+meta_text(label)])
        (d/"marks.txt").write_text("\n".join(meta)+"\n", encoding="utf-8")
        (d/"list.txt").write_text("\n".join(manifest)+"\n", encoding="utf-8")
        sp.run([*FF, "-f", "concat", "-safe", "1", "-i", "list.txt", "-i", "mix.wav", "-i", "marks.txt",
                "-map", "0:v:0", "-map", "1:a:0", "-map_chapters", "2", "-map_metadata", "2", "-c:v", "copy",
                # 遇到 1、2 帧短切也保持连续 DTS，显式保留 B 帧的展示时间。
                "-bsf:v", "setts=pts=PTS:dts=(N-2)*1000:duration=1000",
                "-c:a", "aac", "-b:a", "256k", "-video_track_timescale", "24000", "-movie_timescale", "24000", "-movflags", "+faststart",
                "output.mp4"], cwd=d, check=True)
        check = verify(d/"output.mp4", width, total, "edit")
        require(len(check["chapters"]) == len(markers), "封装后章节数不符")
        require(all(abs(float(m["start_time"])-l/FPS)<.0011 for m,(l,_) in zip(check["chapters"],markers)),
                "封装后章节入点有误")
        stamp = json.loads(sp.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                    "-show_entries", "packet=pts,dts", "-of", "json", str(d/"output.mp4")]))["packets"]
        require(sorted(int(x["pts"]) for x in stamp)==list(range(0,total*1000,1000)),
                "封装后视频有遗漏或重复的展示时刻")
        require(all(int(x["dts"])==(i-2)*1000 for i,x in enumerate(stamp)), "封装后视频的解码时刻不连续")
        os.replace(d/"output.mp4", out)
        if bare:
            out.with_suffix(".srt").write_text(srt(project, clips), encoding="utf-8")
    return out
