"""把同一张剪辑单变为 OpenTimelineIO、Blender 原生剪辑和三维工程。"""
from __future__ import annotations
from pathlib import Path
import csv
import json
import os
import shutil
import subprocess as sp
import sys
import tempfile
from urllib.parse import quote
from .project import ROOT, FPS, RATE, ADJUST, require, read, write, digest
from . import world


def blender():
    cmd = os.environ.get("BLENDER") or shutil.which("blender") or "/Applications/Blender.app/Contents/MacOS/Blender"
    require(Path(cmd).is_file(), "请在 BLENDER 环境变量中指定 Blender 可执行文件")
    return cmd


def invoke(project, script, *args, source=None):
    base = ["--background", "--factory-startup", "--disable-autoexec"]
    if source:
        base.append(str(source))
    sp.run([blender(), *base, "-t", "4", "--python-exit-code", "1", "-P", str(project.root/"src"/script),
            "--", *map(str, args)], cwd=project.root, check=True)


def scene(project, output, verify=False):
    output = output.resolve()
    require(output.suffix == ".blend", "请指定 .blend 文件")
    output.parent.mkdir(exist_ok=True, parents=True)
    folder = world.build_world(project)
    shots = [project.get(k) for k in project.ids]
    from . import paint
    separate = [s.key for s in shots if paint.layers(project.root, s)]
    if separate:
        print("Blender 母场景只载入共享彩样。请用 proof 检查下列单镜彩样", " ".join(separate))
    require(all(s.frames % FPS == 0 for s in shots), "三维母版按整秒划分原始镜位，非整秒修剪请用剪辑单")
    rows = [r for s in shots for r in s.rows()]
    (folder/"cameras.json").write_text(json.dumps(rows), encoding="utf-8")
    write(folder/"edits.json", {s.key:s.scene["parts"] for s in shots if s.scene["parts"]})
    sp.run([sys.executable, "src/retime.py"], cwd=project.root, check=True)
    (project.root/"qa").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent, prefix=".scene-") as d:
        result = Path(d)/"scene.blend"
        invoke(project, "blender_scene.py", result)
        if verify:
            invoke(project, "verify_scene.py", source=result)
        os.replace(result, output)
    print(output)


def import_camera(doc, key, filename, apply=False):
    """导入本地调机记录，只覆盖相机通道，保留灯光、工序时钟与旧版回执。"""
    s = doc.get(key)
    data = read(filename)
    require(data["shot"] == doc.ids[s.n-1] and data["fps"] == FPS, "镜位或帧率不符")
    curves = data["camera"]
    require(len(curves) == s.frames and [r["frame"] for r in curves] == list(range(s.frames)), "机位长度不符")
    fields = {"frame", "x", "y", "z", "aim_x", "aim_y", "aim_z", "up_x", "up_y", "up_z", "lens", "focus"}
    require(all(set(row) == fields for row in curves), "通道不符")
    from dataclasses import replace
    existing = {t["frame"]:t for t in s.scene["camera"]}
    from .optics import camera_values
    original = s.rows()
    full = [dict(existing.get(j, {}), **camera_values(original[j], r)) for j, r in enumerate(curves)]
    updated = replace(s, scene=dict(s.scene, camera=full))
    from .adjust import review
    review(doc, s, updated, apply)


def exchange(project, clips, entries, out, width, labels):
    import opentimelineio as otio
    schema, opentime = otio.schema, otio.opentime
    timeline = schema.Timeline(name=project.data["title"], global_start_time=opentime.RationalTime(0, FPS))
    timeline.metadata["tiantan"] = dict(fps=FPS, width=width, height=width*9//16)
    for layer, label in enumerate(labels):
        track_kind = schema.TrackKind.Video if layer == 0 else schema.TrackKind.Audio
        track = schema.Track(name=label, kind=track_kind)
        timeline.tracks.append(track)
        for c in clips:
            s = project.get(c.shot)
            path = entries[c.shot][layer]
            url = quote(Path(os.path.relpath(path, out.parent)).as_posix(), safe="/.-_")
            ref = schema.ExternalReference(target_url=url, available_range=opentime.TimeRange(
                opentime.RationalTime(0, FPS), opentime.RationalTime(s.frames, FPS)))
            span = opentime.TimeRange(opentime.RationalTime(c.start, FPS), opentime.RationalTime(c.frames, FPS))
            cl = schema.Clip(name=f"{s.n:02} · {s.title}", media_reference=ref, source_range=span)
            cl.metadata["tiantan"] = dict(shot=s.key, chapter=c.chapter, anchor=s.anchor,
                                          sources=s.meta["sources"], narration=s.meta["narration"])
            if layer == 0:
                for cue in s.cues:
                    l, r = max(c.start,cue["start"]), min(c.end,cue["end"])
                    if l < r:
                        mark = opentime.TimeRange(opentime.RationalTime(l, FPS), opentime.RationalTime(r-l, FPS))
                        cl.markers.append(schema.Marker(name=cue["text"], marked_range=mark, color=schema.MarkerColor.YELLOW))
            track.append(cl)
    with tempfile.TemporaryDirectory(dir=out.parent) as td:
        dst = Path(td)/"sequence.otio"
        otio.adapters.write_to_file(timeline, str(dst))
        check = otio.adapters.read_from_file(str(dst))
        require(len(check.tracks)==len(labels) and check.duration().to_frames(FPS)==clips[-1].until, "OTIO 回读时长错误")
        for i, track in enumerate(check.tracks):
            require(track.name == labels[i], "OTIO 轨道错位")
            require(len(track)==len(clips), "OTIO 片段数不符")
            for clip, ref in zip(track, clips):
                expected = entries[ref.shot][i]
                url = quote(Path(os.path.relpath(expected, out.parent)).as_posix(), safe="/.-_")
                require(clip.media_reference.target_url == url and expected.is_file(), "OTIO 素材引用错误")
                require(clip.trimmed_range().start_time.to_frames(FPS)==ref.start and
                        clip.duration().to_frames(FPS)==ref.frames, "OTIO 剪接位置错误")
        dst.replace(out)


def edit(project, clips, store, output, kind, split=False):
    if split:
        from .stems import tracks
        labels = ("画面", "旁白", "环境与拟音", "配乐")
        files = tracks(project, clips, store)
    else:
        labels = ("画面", "分镜混音")
        files = store.files(clips)
    dest = output.resolve()
    dest.parent.mkdir(parents=True, exist_ok=True)
    if kind == "timeline":
        require(dest.suffix == ".otio", "请指定 .otio 文件")
        exchange(project, clips, files, dest, store.width, labels)
    else:
        require(dest.suffix == ".blend", "请指定 .blend 文件")
        data = []
        for c in clips:
            shot = project.get(c.shot)
            paths = [str(p) for p in files[c.shot]]
            data.append(dict(c.__dict__, name=shot.title, slot=shot.n, media=paths,
                             title=project.chapter(c.chapter)["title"] if c.chapter else shot.title,
                             frames=shot.frames, sources=" ".join(shot.meta["sources"])))
        with tempfile.TemporaryDirectory(dir=project.root/"cache") as d:
            spec = Path(d)/"edit.json"
            write(spec, dict(clips=data, labels=labels, width=store.width, title=project.data["title"], output=str(dest)))
            # 临时文件与目标同一层，相对媒体路径在改名后仍正确。
            stage = dest.parent/("."+dest.stem+"-"+Path(d).name+".blend")
            try:
                invoke(project, "edit_scene.py", spec, stage)
                invoke(project, "edit_scene.py", spec, "--verify", source=stage)
                stage.replace(dest)
            finally:
                stage.unlink(missing_ok=True)
    print(dest)
