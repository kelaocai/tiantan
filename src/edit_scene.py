"""从剪辑清单制作 Blender 5.3 原生音画条。保存相对链接，移动时拷贝整个工程目录。"""
from pathlib import Path
import json
import os
import sys

import bpy

args = sys.argv[sys.argv.index("--")+1:]
spec = json.loads(Path(args[0]).read_text(encoding="utf-8"))
clips = spec["clips"]
labels = spec["labels"]
count = len(labels)
assert count in (2,4) and all(len(c["media"]) == count for c in clips)
dest = Path(spec["output"])
width = spec["width"]


def relative(src):
    return "//" + Path(os.path.relpath(src, dest.parent)).as_posix()


def make():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    s = bpy.context.scene
    s.name = "剪辑 · " + spec["title"]
    # 剪辑时钟从零起。整秒剪口在 48 kHz 下直达整数采样，避免首样点被舍去。
    s.frame_start, s.frame_end = 0, sum(c["end"]-c["start"] for c in clips)-1
    s.render.ffmpeg.audio_mixrate = 48000
    s.render.ffmpeg.audio_channels = "STEREO"
    s.render.resolution_percentage = 100
    s.render.resolution_x, s.render.resolution_y = width, width*9//16
    s.render.fps, s.render.fps_base = 24, 1
    s.render.use_sequencer = True
    s.view_settings.view_transform = "Standard"
    s.view_settings.look = "None"
    s.view_settings.exposure = 0
    s.render.filepath = "//export/cut_"
    s.render.image_settings.file_format = "PNG"
    s.sync_mode = "AUDIO_SYNC"
    seq = s.sequence_editor_create()
    for i, label in enumerate(labels):
        seq.channels[count-i].name = ("V1" if not i else f"A{i}") + " · " + label
    for i, c in enumerate(clips):
        tag = f"{c['slot']:02}  {c['name']} · {c['shot']}"
        offset = c["at"]-c["start"]
        for layer, path in enumerate(c["media"]):
            if layer:
                a = seq.strips.new_sound(f"A{layer} "+tag, path, count-layer, offset)
                a.sound.filepath = relative(path)
                a.show_waveform = True
            else:
                a = seq.strips.new_movie("V "+tag, path, count, offset)
                a.filepath = relative(path)
            a["声画轨"] = labels[layer]
            a.color_tag = ("COLOR_05", "COLOR_02", "COLOR_04", "COLOR_07")[layer]
            if a.content_duration < c["end"]:
                raise RuntimeError((c["shot"], a.content_duration, c["end"]))
            a.left_handle_offset = c["start"]
            a.right_handle_offset = a.content_duration-c["end"]
            a["镜头ID"] = c["shot"]
            a["章节ID"] = c["chapter"]
            a["资料索引"] = c["sources"]
            a["片内第几段"] = i+1
            a.select = False
            assert a.left_handle == c["at"] and a.right_handle == c["at"]+c["end"]-c["start"]
        if not c["chapter"] or i == 0 or clips[i-1]["chapter"] != c["chapter"]:
            s.timeline_markers.new(c["title"], frame=c["at"])
    s["轨道说明"] = "、".join(labels) + "按镜头分段。按 ID 回到 shots 目录修改，按 clips 保留同一源镜的不同入出点。"
    s["工程索引"] = "project.json"
    s.frame_set(max(0, min(24,s.frame_end//2)))
    # 打开文件便能看见剪辑条和上方的预览。另留时间线供章标跳转。
    for screen in bpy.data.screens:
        if screen.name != "Layout":
            continue
        area = max(screen.areas, key=lambda a:a.width*a.height)
        area.type = "SEQUENCE_EDITOR"
        space = area.spaces.active
        space.view_type = "SEQUENCER_PREVIEW"
        space.show_region_ui = False
        space.show_region_toolbar = False
        for r in area.regions:
            if r.type == "WINDOW":
                with bpy.context.temp_override(area=area, region=r, screen=screen):
                    if bpy.ops.sequencer.view_all.poll():
                        bpy.ops.sequencer.view_all()
                break
    bpy.ops.wm.save_as_mainfile(filepath=args[1], compress=True, relative_remap=False)


def verify():
    s = bpy.context.scene
    seq = s.sequence_editor
    assert s.render.fps == 24 and s.frame_start == 0 and s.render.ffmpeg.audio_mixrate == 48000
    assert s.frame_end+1 == sum(c["end"]-c["start"] for c in clips)
    assert len(seq.strips) == count*len(clips)
    assert s.render.resolution_x == width and s.render.resolution_y == width*9//16
    for layer, label in enumerate(labels):
        kind = "SOUND" if layer else "MOVIE"
        items = sorted((x for x in seq.strips if x.channel == count-layer), key=lambda a:a.left_handle)
        assert len(items) == len(clips)
        for item, c in zip(items, clips):
            path = item.sound.filepath if kind == "SOUND" else item.filepath
            assert path.startswith("//"), path
            target = Path(bpy.path.abspath(path))
            assert target.is_file() and target.samefile(c["media"][layer]), path
            assert item.type == kind and item["声画轨"] == label
            assert item["镜头ID"] == c["shot"] and item.left_handle == c["at"]
            assert item.left_handle_offset == c["start"]
            assert item.duration == c["end"] - c["start"]
    print("剪辑复开通过", len(clips), "镜", len(seq.strips), "条", s.frame_end+1, "帧")


if args[1] == "--verify":
    verify()
else:
    make()
