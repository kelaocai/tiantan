"""Keep the same perspective, sun vector, focus and view transform across the study."""
import math
import json

import bpy
from mathutils import Vector
from convert import bucket
from looks import light, sky


def camera(k, views):
    eye, aim, width, size, sy, sx = views[k][:6]
    name = "镜位 · " + k
    obj = bpy.data.objects.get(name)
    if not obj:
        cam = bpy.data.cameras.new(name)
        obj = bpy.data.objects.new(name, cam)
        bucket("摄影 · 机位").objects.link(obj)
    cam = obj.data
    obj.location = eye
    v = Vector(aim) - Vector(eye)
    obj.rotation_euler = (
        v.to_track_quat("-Z", "Y").to_euler()
        if not (v.x == 0 and v.y == 0 and v.z > 0)
        else (math.pi, 0, 0)
    )
    cam.sensor_fit = "HORIZONTAL"
    cam.sensor_width = 36
    cam.lens = 36 * v.length / width
    cam.shift_y = sy
    cam.shift_x = sx
    cam.clip_start = 0.02
    cam.clip_end = 1200
    obj["画幅"] = size
    obj["基准宽度"] = float(width)
    preset = views[k][6] if len(views[k]) > 6 else {}
    if preset.get("roll", 0):
        from mathutils import Quaternion

        obj.rotation_euler = (
            obj.rotation_euler.to_quaternion()
            @ Quaternion((0.0, 0.0, 1.0), math.radians(preset["roll"]))
        ).to_euler()
    cam.dof.use_dof = bool(preset.get("fstop", 0))
    if cam.dof.use_dof:
        cam.dof.focus_distance = max(0.075, v.length + preset.get("focus", 0.0))
        cam.dof.aperture_fstop = preset["fstop"]
        cam.dof.aperture_blades = 9
    cam["镜位设定"] = json.dumps(views[k], ensure_ascii=False)
    return obj


def rig(s, k, views, side, environment=None):
    for o in list(bucket("摄影 · 布光").objects):
        if o.type != "LIGHT":
            continue
        prev = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        if not prev.users:
            bpy.data.lights.remove(prev)
    preset = views[k][6] if len(views[k]) > 6 else {}
    exposure = preset.get("ev", 0.1)
    sky(
        s,
        preset.get("sky", "clear"),
        preset.get("rotate", 100),
        preset.get("dome", 1.06),
        preset.get("sky_ev", 0.78),
        preset.get("sat", 1.13),
        preset.get("tilt", 0.0),
        preset.get("cloud", 0.0),
        environment,
        level_horizon=k == "wide",
    )
    sun = preset.get("sun", (-5.2, -7.6, 4.8))
    light(
        "日照",
        "SUN",
        sun,
        (0, 0, 0),
        preset.get("power", 3.45),
        preset.get("angle", 0.82),
        preset.get("sun_color", (1, 0.837, 0.659)),
    )
    for pane in bpy.data.materials:
        if pane.get("sp") != 6 or not pane.node_tree:
            continue
        surf = next((x for x in pane.node_tree.nodes if x.type == "BSDF_PRINCIPLED"), None)
        if surf:
            surf.inputs["Emission Color"].default_value = (0.759, 0.869, 1.0, 1.0)
            surf.inputs["Emission Strength"].default_value = preset.get(
                "glass", 1.63 if preset.get("interior") else 0.0
            )
    if preset.get("interior"):
        exposure = preset.get("ev", 1.34)
        light("门窗透光 · 北", "AREA", (0, 10.3, 8.4), (0, 0, 15), 760, 5.3, (0.72, 0.85, 1))
        light("漫射 · 地面", "AREA", (-2, -1, 6.7), (0, 0, 21), 930, 7.5, (1, 0.81, 0.65))
        light("门窗透光 · 南", "AREA", (0, -10, 8.85), (0, 0, 13), 935, 5.2, (1, 0.92, 0.82))
        highfill = light(
            "漫射 · 梁架", "AREA", (4.55, 1.87, 14.4), (0, 0, 22.33), 362, 4.3, (0.89, 0.95, 1)
        )
        if preset.get("matte_far", False):
            highfill.visible_glossy = False
        light("反射 · 井口", "AREA", (-2.1, -1.60, 22.22), (0, 0, 27.93), 122, 3.1)
        ringref = light(
            "反射 · 明镜", "AREA", (-0.83, 0.426, 27.59), (0, 0, 28.25), 6.3, 0.36, (1, 0.92, 0.767)
        )
        if preset.get("matte_rim", False):
            ringref.visible_glossy = False
        nearwell = light(
            "漫射 · 明镜", "AREA", (0.37, -0.47, 27.13), (0, 0, 28.25), 1.05, 0.49, (0.86, 0.919, 1)
        )
        if preset.get("matte_light", False):
            nearwell.visible_glossy = False
    for j, entry in enumerate(preset.get("fill", [])):
        loc, tgt, pwr, sz, col = entry
        bounce = light("反弹光 %02d" % j, "AREA", loc, tgt, pwr, sz, col)
        if preset.get("softbounce", False):
            bounce.visible_glossy = False
            bounce.visible_transmission = False
            if hasattr(bounce.data, "specular_factor"):
                bounce.data.specular_factor = 0.0
    if bpy.data.objects.get("祈年门"):
        bpy.data.objects["祈年门"].hide_render = k == "far" or preset.get("hidegate", False)
    s.view_settings.look = preset.get("contrast", "AgX - Medium High Contrast")
    s.view_settings.exposure = exposure
    s.camera = camera(k, views)
    width, height = views[k][3]
    scale = side / max(width, height) if side else 1.0
    s.render.resolution_x = round(width * scale)
    s.render.resolution_y = round(height * scale)
    bpy.context.view_layer.update()
