"""把录音、现场声和配乐交给剪辑师。按源文件和电平分开存档，旧版的媒体链接仍然有效。"""
from __future__ import annotations
from pathlib import Path
import os
import subprocess as sp
import tempfile
import wave

from . import media
from .project import FPS, RATE, read, write, require, sha, digest


def prepare(project, shot, lane):
    require(lane in media.ENCODE_LAYERS, "未知声部")
    src = media.source_audio(project, shot, lane)
    gain = shot.mix[lane+"_db"]
    samples = shot.frames * (RATE//FPS)
    inputs = {"source": sha(src) if src else None, "gain": gain, "samples": samples,
              "script": sha(Path(__file__))}
    folder = project.root/"cache"/"stems"/shot.key
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder/(lane+"-"+digest(inputs)[:20]+".wav")
    stamp = dest.with_suffix(".json")
    if dest.exists() and stamp.exists():
        try:
            row = read(stamp)
            if row["input"] == inputs and row["sha256"] == sha(dest):
                return dest
        except (OSError, ValueError, KeyError, TypeError):
            pass
    with tempfile.TemporaryDirectory(dir=folder) as td:
        f = Path(td)/dest.name
        if src:
            info = next(x for x in media.probe(src)["streams"] if x["codec_type"] == "audio")
            require(info.get("channels") in (1,2) and float(info["duration"]) <= (samples+1)/RATE,
                    f"{src.name} 需要单声道或立体声，且不超过本镜时长")
            pan = "pan=stereo|c0=c0|c1=c0," if info["channels"] == 1 else ""
            graph = (f"aresample={RATE},{pan}volume={gain}dB,apad=whole_len={samples},"
                     f"atrim=end_sample={samples}")
            args = [*media.FF, "-i", str(src), "-map", "0:a:0", "-af", graph, "-ar", str(RATE),
                    "-ac", "2", "-c:a", "pcm_s24le", "-f", "s24le", "pipe:1"]
            raw = sp.check_output(args)
            require(len(raw) == 6*samples and sha(src) == inputs["source"], "分轨长度或源文件变化")
        else:
            raw = bytes(6*samples)
        with wave.open(str(f), "wb") as out:
            out.setparams((2,3,RATE,samples,"NONE","PCM"))
            out.writeframes(raw)
        with wave.open(str(f), "rb") as check:
            require((check.getnframes(), check.getframerate(), check.getnchannels(), check.getsampwidth())
                    == (samples, RATE, 2, 3), "分轨校验失败")
        signature = sha(f)
        os.replace(f, dest)
        write(stamp, {"input": inputs, "sha256": signature})
    return dest


def tracks(project, clips, store):
    entries = {}
    for key in dict.fromkeys(c.shot for c in clips):
        picture = store.plan(key)[1]
        require(picture.valid, f"{key} 缺少已完成的画面，请先 render")
        s = project.get(key)
        entries[key] = (picture.path, *(prepare(project, s, lane) for lane in media.ENCODE_LAYERS))
    return entries
