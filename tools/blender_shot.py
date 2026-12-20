"""Blender 5.3 单镜机位工具。在脚本工作区打开并运行，本次会话的 N 侧栏会出现「营造」。
命令行可用 blender -b 场景.blend --python-exit-code 1 -P tools/blender_shot.py -- dragon out.json
"""
import json
import os
import sys
import tempfile
from pathlib import Path

import bpy
from mathutils import Vector


def lookup(scene, key):
    found = [o for o in scene.objects if o.type == "CAMERA" and o.get("镜头ID") == key]
    if len(found) != 1:
        raise ValueError(f"应有唯一机位 {key}，当前有 {len(found)} 台")
    return found[0]


def region(scene, cam):
    # Blender 首次打开预览会把结束帧恢复到全片末尾。启用后再指定单镜范围。
    scene.use_preview_range = True
    scene.frame_preview_start = 1
    scene.frame_preview_end = cam["末帧"]
    scene.frame_preview_start = cam["首帧"]
    scene.camera = cam
    scene.frame_set(cam["首帧"])


def sample(scene, cam):
    """在约束求值后读取相机。机位轴采用右手系，向前为负 Z，正上为 Y。"""
    if scene.render.fps != 24 or abs(scene.render.fps_base - 1) > 1e-7:
        raise ValueError("机位交换仅限 24 fps")
    old = (scene.frame_current, scene.frame_subframe, scene.camera)
    rows = []
    try:
        for j, t in enumerate(range(cam["首帧"], cam["末帧"] + 1)):
            scene.frame_set(t)
            obj = cam.evaluated_get(bpy.context.evaluated_depsgraph_get())
            data, matrix = obj.data, obj.matrix_world
            if (data.type != "PERSP" or data.sensor_fit != "HORIZONTAL" or
                abs(data.sensor_width - 36) > 1e-5 or data.shift_x or data.shift_y or
                data.dof.focus_object):
                raise ValueError("仅支持 36 mm 横向透视相机，请使用数值对焦并取消镜头移轴")
            pos, rotation = matrix.translation, matrix.to_quaternion()
            direction = rotation @ Vector((0, 0, -1))
            up = rotation @ Vector((0, 1, 0))
            d = data.dof.focus_distance
            # 普通双精度相加，避免在长焦远景中用两个单精度的大数相减。
            aim = [x + max(1.0, d) * k for x, k in zip(pos, direction)]
            rows.append(dict(frame=j, x=pos.x, y=pos.y, z=pos.z,
                             aim_x=aim[0], aim_y=aim[1], aim_z=aim[2],
                             up_x=up.x, up_y=up.y, up_z=up.z,
                             lens=data.lens, focus=d))
    finally:
        scene.frame_set(old[0], subframe=old[1])
        scene.camera = old[2]
    return dict(shot=cam["镜头ID"], fps=24, camera=rows)


def save(doc, out):
    path = Path(out).expanduser().resolve()
    if path.suffix.lower() != ".json":
        raise ValueError("请保存为 .json")
    path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(doc, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        handle.write(content.encode())
        stage = Path(handle.name)
    try:
        os.replace(stage, path)
    finally:
        stage.unlink(missing_ok=True)
    print("机位记录", doc["shot"], len(doc["camera"]), "帧", path)


def selected(context):
    o = context.active_object
    if o and o.type == "CAMERA" and o.get("镜头ID"):
        return o
    return context.scene.camera


class TT_OT_range(bpy.types.Operator):
    bl_idname = "tiantan.only_one_shot"
    bl_label = "仅预览此镜"
    bl_options = {"UNDO"}

    def execute(self, context):
        region(context.scene, selected(context))
        return {"FINISHED"}


class TT_OT_export(bpy.types.Operator):
    bl_idname = "tiantan.export_camera"
    bl_label = "导出本镜机位"
    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    check_existing: bpy.props.BoolProperty(default=True, options={"HIDDEN"})
    key: bpy.props.StringProperty(options={"HIDDEN"})

    def invoke(self, context, event):
        self.key = selected(context)["镜头ID"]
        self.filepath = bpy.path.abspath("//" + self.key + "-camera.json")
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        try:
            save(sample(context.scene, lookup(context.scene, self.key)), self.filepath)
        except (ValueError, OSError, KeyError) as exc:
            self.report({"ERROR"}, str(exc))
            return {"CANCELLED"}
        return {"FINISHED"}


class TT_PT_shot(bpy.types.Panel):
    bl_label = "天坛营造记"
    bl_idname = "TT_PT_shot"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "营造"

    def draw(self, context):
        ui = self.layout
        obj = selected(context)
        if obj and obj.get("镜头ID"):
            ui.label(text="机位  " + obj["镜头ID"])
            ui.label(text=f"第 {obj['首帧']} 至 {obj['末帧']} 帧")
            ui.operator("tiantan.only_one_shot")
            ui.prop(context.scene, "use_preview_range", text="使用预览范围")
            ui.operator("tiantan.export_camera")
        item = context.active_object
        if item and item.get("构件ID"):
            ui.label(text="当前构件")
            ui.label(text=item["构件ID"])


def register():
    for cls in (TT_OT_range, TT_OT_export, TT_PT_shot):
        old = getattr(bpy.types, cls.__name__, None)
        if old:
            bpy.utils.unregister_class(old)
        bpy.utils.register_class(cls)


if __name__ == "__main__":
    if bpy.app.background and "--" in sys.argv:
        target, name = sys.argv[sys.argv.index("--") + 1:]
        sc = bpy.context.scene
        save(sample(sc, lookup(sc, target)), name)
    else:
        register()
