"""从命令行复开母场景后实测预览边界和侧栏注册。只读检查，退出时不保存。"""
import json
import sys
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"tools"))
import blender_shot as tools


def check():
    if not bpy.app.background:
        raise RuntimeError("请用 Blender 后台模式复查，避免改变当前工作区")
    sc = bpy.context.scene
    keys = json.loads((ROOT/"project.json").read_text(encoding="utf-8"))["shots"]
    tools.register()
    cameras = {c.get("镜头ID"): c for c in sc.objects if c.type == "CAMERA"}
    assert all(k in cameras for k in keys)
    # 远近跳转，覆盖首次启用范围、首帧逆行、末端收短和再次打开预览。
    order = keys[::2] + keys[1::2][::-1]
    for j, key in enumerate(order):
        c = cameras[key]
        expected = json.loads((ROOT/"shots"/key/"shot.json").read_text(encoding="utf-8"))
        first = expected["anchor"] + 1
        last = expected["anchor"] + expected["frames"]
        if j % 5 == 0:
            sc.use_preview_range = False
        tools.region(sc, c)
        assert sc.use_preview_range and sc.camera == c and sc.frame_current == first, key
        assert (sc.frame_preview_start, sc.frame_preview_end) == (first, last), key
    print("单镜预览首末帧、活动相机和定位均正确", len(order))
    for cls in (tools.TT_PT_shot, tools.TT_OT_export, tools.TT_OT_range):
        bpy.utils.unregister_class(cls)


if __name__ == "__main__":
    check()
