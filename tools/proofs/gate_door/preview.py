"""Blender 5.3 background proof. Run in a fresh process with --factory-startup."""

import argparse
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
import parts_gate_door as part
from geom import MATS, Mesh, T
from palette import GOLD, RED, ST

parser = argparse.ArgumentParser()
parser.add_argument("--views", nargs="+")
parser.add_argument("--out", type=Path, default=ROOT / "renders" / "gate_door")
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
    if direction == (0, 0, 1):
        camera.rotation_euler = (0, 0, 0)
    camera.data.ortho_scale = scale
    scene.cycles.use_denoising = name != "wire"
    scene.render.filepath = str(OUT / (name + ".png"))
    bpy.ops.render.render(write_still=True)


model = put(part.build())
pose = ((0, -5.44, 3.0), (0.37, -1, 0.18), 7.55)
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


view("front", (0, -5.44, 3.01), (0, -1, 0), 7.55)
view("hardware", (0, -5.57, 2.62), (0.34, -1, 0.14), 1.22)

clear()


def context():
    ref = Mesh("南面明间柱列及台面")
    ref.box((0, 0, 0.51), (33.36, 14.07, 0.161), ST, 0.021)
    for x in (-2.95, 2.95):
        ref.cyl((x, part.Y, 0.5905), 0.39, 0.2515, ST, 12)
        ref.cyl((x, part.Y, 0.842), 0.253, 6.399, RED, 14)
    put(ref)


for name, angle in [("closed", 0), ("open", 90)]:
    put(part.build(angle=angle))
    context()
    label(
        f"{angle} deg     SILL +{part.DECK + part.SILL:.4f} m     HEAD +{part.DECK + 4.55:.4f} m",
        (0, part.Y - 0.49, 0.205),
        0.174,
    )
    view(name, (0, part.Y, 2.96), (0, -1, 0), 7.95)
    clear()

# Keep the moving meshes and omit the fixed header in the top view.
a = part.anchors()
margin = part.clearances()
for name, angle in [("plan", 0), ("swing", 55), ("plan_open", 90)]:
    left, right, _ = part.pieces(angle=angle)
    put(left)
    put(right)
    put(Mesh("门框平面").add(part.casing(header=False), T(0, part.Y, part.DECK)))
    context()
    marks = Mesh("门轴中心及闭合基线")
    for key in ("left_bottom", "right_bottom"):
        x, y, _ = a[key]
        marks.cyl((x, y, 7.8), 0.065, 0.01, GOLD, 32)
        for dx, dy in [(0.32, 0.012), (0.012, 0.32)]:
            marks.box((x, y, 7.84), (dx, dy, 0.01), RED)
        label(f"X {x:+.3f}", (x, y - 0.61, 8), 0.128, True)
    guides(marks)
    label(
        f"PLAN   /   {angle} deg     PIVOTS   Y {a['left_bottom'][1]:.3f} m",
        (0, -2.48, 8),
        0.191,
        True,
    )
    label(
        f"FULL SWEEP     LEAVES {1000 * margin['leaves']:.2f} mm    POST {1000 * margin['shaft']:.0f} mm",
        (0, -6.69, 8),
        0.169,
        True,
    )
    view(name, (0, -4.55, 0), (0, 0, 1), 7.78)
    clear()
put(part.build(width=4.1, height=4.32, angle=60))
context()
view("resize", (0, -5.3, 2.96), (0.33, -1, 0.19), 8.11)

clear()
put(part.build(angle=32))
context()
view("sill", (2.097, part.Y, 0.767), (-0.72, -1, 0.52), 0.932)
