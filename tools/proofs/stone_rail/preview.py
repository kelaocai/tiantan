"""Blender 5.3 background proof. Run in a fresh process with --factory-startup."""

import argparse
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
import parts_stone_rail as part
from geom import MATS, Mesh
from palette import DEEP, ST, ST2

parser = argparse.ArgumentParser()
parser.add_argument("--views", nargs="+")
parser.add_argument("--out", type=Path, default=ROOT / "renders" / "stone_rail")
parser.add_argument("--draft", action="store_true")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
OUT = (ROOT / args.out).resolve()
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 4 if args.draft else 8
scene.cycles.max_bounces = 2
scene.cycles.use_denoising = True
scene.render.resolution_x = 1280
scene.render.resolution_y = 960
scene.render.resolution_percentage = 60 if args.draft else 100
scene.world = bpy.data.worlds.new("Sky")
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.22, 0.30, 0.39, 1)
camera = bpy.data.objects.new("Review", bpy.data.cameras.new("Review"))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.type = "ORTHO"
for direction, energy in [((-0.6, -1, 1.35), 3.2), ((0.8, -0.48, 0.34), 1.1)]:
    lamp = bpy.data.lights.new("Softbox", "SUN")
    lamp.energy = energy
    lamp.angle = 0.20
    sun = bpy.data.objects.new(lamp.name, lamp)
    scene.collection.objects.link(sun)
    sun.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()


def shader(name, color, rough=0.72, metal=0):
    mat = bpy.data.materials.new(name)
    bs = mat.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    return mat


def put(q):
    v = np.asarray(q.v).reshape(-1, 10)
    faces = np.asarray(q.f).reshape(-1, 3)
    data = bpy.data.meshes.new(q.name)
    data.from_pydata(v[:, :3].tolist(), [], faces.tolist())
    data.update()
    data.polygons.foreach_set("use_smooth", np.ones(len(faces), dtype=bool))
    data.normals_split_custom_set_from_vertices(v[:, 3:6].tolist())
    data.uv_layers.new(name="UV").uv.foreach_set("vector", v[faces.ravel(), 6:8].copy().ravel())
    ids, index = np.unique(v[faces[:, 0], 8].astype(int), return_inverse=True)
    data.attributes.new("tone", "FLOAT", "POINT").data.foreach_set("value", v[:, 9].copy())
    for i in ids:
        name, color, rough, metal, *_ = MATS[i]
        mat = shader(name, [c**2.2 for c in color], rough, metal)
        t = mat.node_tree
        attr = t.nodes.new("ShaderNodeAttribute")
        attr.attribute_name = "tone"
        mix = t.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 1
        base = t.nodes["Principled BSDF"].inputs["Base Color"]
        mix.inputs[1].default_value = base.default_value
        t.links.new(attr.outputs["Fac"], mix.inputs[2])
        t.links.new(mix.outputs[0], base)
        data.materials.append(mat)
    data.polygons.foreach_set("material_index", index.astype("i"))
    obj = bpy.data.objects.new(q.name, data)
    scene.collection.objects.link(obj)
    return obj


def view(name, target, direction, scale):
    if args.views and name not in args.views:
        return
    camera.location = Vector(target) + Vector(direction).normalized() * 36
    camera.rotation_euler = (-Vector(direction)).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = scale
    scene.cycles.use_denoising = name != "wire"
    scene.render.filepath = str(OUT / (name + ".png"))
    bpy.ops.render.render(write_still=True)


model = put(part.build())
pose = ((3.28, -6.844, 1.26), (0.46, -1, 0.28), 2.64)
view("material", *pose)
clay = shader("Clay", (0.76, 0.73, 0.66))
wire = shader("Wire", (0.70, 0.84, 0.9))
tree = wire.node_tree
line = tree.nodes.new("ShaderNodeWireframe")
line.use_pixel_size = True
line.inputs[0].default_value = 0.78
mix = tree.nodes.new("ShaderNodeMixRGB")
mix.inputs[1].default_value = (0.72, 0.79, 0.82, 1)
mix.inputs[2].default_value = (0.009, 0.025, 0.04, 1)
tree.links.new(line.outputs[0], mix.inputs[0])
tree.links.new(mix.outputs[0], tree.nodes["Principled BSDF"].inputs["Base Color"])
original = list(model.data.materials)
for name, material in [("clay", clay), ("wire", wire)]:
    for i in range(len(original)):
        model.data.materials[i] = material
    view(name, *pose)
for i, mat in enumerate(original):
    model.data.materials[i] = mat


def label(text, where, size, plan=False):
    font = bpy.data.curves.new("Dimensions", "FONT")
    font.body = text
    font.align_x = "CENTER"
    font.size = size
    ink = (0.009, 0.018, 0.028)
    font.materials.append(shader("Ink", ink))
    obj = bpy.data.objects.new("Dimensions", font)
    scene.collection.objects.link(obj)
    obj.location = where
    obj.visible_shadow = False
    obj.rotation_euler.x = 0 if plan else np.pi / 2
    return obj


def guides(mesh):
    obj = put(mesh)
    obj.visible_shadow = False
    return obj


def clear():
    for obj in scene.objects:
        if obj.type in ("FONT", "MESH"):
            obj.hide_render = True


a = part.anchors()
x0, y, z = a["left"]
x1 = a["right"][0]
bars = Mesh("柱心与栏板端点")
for key, key2, h, caption in [
    ("left", "right", 0.392, "AXES"),
    ("panel_left", "panel_right", 2.02, "PANEL"),
]:
    start, end = a[key][0], a[key2][0]
    bars.box(((start + end) / 2, y - 0.25, h), (end - start, 0.006, 0.006), DEEP)
    for x in (start, end):
        bars.box((x, y - 0.25, h), (0.006, 0.006, 0.089), DEEP)
    label(f"{caption}   {end - start:.3f} m", ((x0 + x1) / 2, y - 0.28, h + 0.044), 0.067)
guides(bars)
label(f"Z +{z:.4f} m", ((x0 + x1) / 2, y - 0.28, 0.26), 0.061)
view("front", (3.28, -6.844, 1.19), (0, -1, 0), 2.80)

clear()
put(part.build(span=1.95, rise=0.63))
label("SPAN 1.950 m    RISE 0.630 m", (3.325, -7.22, 0.37), 0.09)
view("raked", (3.325, -6.844, 1.57), (0.23, -1, 0.16), 3.45)
clear()
put(part.between_openings())
deck = Mesh("台面与两个踏跺开口参照")
deck.box((0, 0, 0.51), (33.36, 14.07, 0.161), ST, 0.021)
deck.box((0, 0, 0.235), (33.2, 13.98, 0.49), ST2, 0.041)
for x, w in [(0, 4.36), (7.915, 3.84)]:
    for i in range(4):
        h = part.DECK * (4 - i) / 4
        depth = (8.122 - 7.035) / 4
        deck.box((x, -7.035 - depth * (i + 0.5), h / 2), (w, depth, h), ST2, 0.004)
put(deck)
label("2 BAYS  /  1.7375 m EACH", (4.0875, -7.35, 2.51), 0.155)
view("opening", (4.05, -7.05, 0.96), (0.15, -1, 0.68), 6.52)
view("foot", (2.35, -6.996, 0.64), (-0.69, -1, 0.81), 0.98)

clear()
p = part.anchors(span=2.24)
put(part.build(span=2.24))
center = (p["left"][0] + p["right"][0]) / 2
label(
    f"AXES  2.240 m     PANEL  {p['panel_right'][0] - p['panel_left'][0]:.3f} m",
    (center, -7.2, 0.40),
    0.074,
)
view("resize", (center, part.Y, 1.17), (0, -1, 0), 3.08)
