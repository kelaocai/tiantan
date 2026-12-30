"""Blender 5.3 background proof. Run in a fresh process with --factory-startup."""

import argparse
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
import parts_g03 as part
from geom import MATS, Mesh, Rx
from palette import DEEP, RED, ST

parser = argparse.ArgumentParser()
parser.add_argument("--views", nargs="+")
parser.add_argument("--out", type=Path, default=ROOT / "renders" / "g03")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else [])
OUT = (ROOT / args.out).resolve()
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 10
scene.cycles.max_bounces = 2
scene.cycles.use_denoising = True
scene.render.resolution_x = 1280
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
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
pose = ((9.5875, -4.995, 3.012), (0.4, -1, 0.18), 7.12)
view("material", *pose)
view("detail", (9.5875, -4.995, 1.45), (0.44, -1, 0.24), 2.08)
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
    if name == "wire":
        view("joint", (9.5875, -4.995, 1.817), (0.44, -1, 0.24), 0.51)
for i, mat in enumerate(original):
    model.data.materials[i] = mat


def label(text, where, size):
    font = bpy.data.curves.new("Dimensions", "FONT")
    font.body = text
    font.align_x = "CENTER"
    font.size = size
    ink = (1, 0.93, 0.72) if text in ("PANEL", "WALL", "POST  R253") else (0.007, 0.012, 0.024)
    font.materials.append(shader("Ink", ink))
    obj = bpy.data.objects.new("Dimensions", font)
    scene.collection.objects.link(obj)
    obj.location = where
    obj.visible_shadow = False
    obj.rotation_euler.x = np.pi / 2
    return obj


g = part.clearances()
note = label(
    f"JOINT {g['joint'] * 1000:.1f} mm   EDGE {g['edge'] * 1000:.2f} mm   SHAFT {g['shaft'] * 1000:.1f} mm   BASE {g['base'] * 1000:.1f} mm",
    (9.5875, -5.35, 0.29),
    0.166,
)
view("front", (9.5875, -4.995, 2.90), (0, -1, 0), 7.46)
note.hide_render = True
back = Mesh("原墙与台面参照")
back.box((11.8, -4.808, 0.5 + 7.22 * 0.394), (5.9 * 0.991, 0.281, 7.22 * 0.734), DEEP)
back.box((0, 0, 0.51), (33.36, 14.07, 0.161), ST, 0.021)
context = put(back)
view("side", (9.5875, -4.99, 3.0), (1, 0, 0), 7.23)
view("sill", (9.5875, -4.9, 0.715), (1, 0, 0), 0.92)
for i in range(1, 4):
    copy = model.copy()
    scene.collection.objects.link(copy)
    copy.location.x = part.anchors(index=i)["bottom"][0] - part.anchors()["bottom"][0]
posts = Mesh("原柱与础参照")
for x in (8.85, 14.75):
    posts.cyl((x, -5.44, 0.572), 0.253, 6.669, RED, 14)
    posts.cyl((x, -5.44, 0.582), 0.39, 0.26, ST, 12)
put(posts)
label(note.data.body, (11.8, -5.94, 0.19), 0.174)
view("row", (11.8, -5, 2.91), (0, -1, 0), 7.95)


# Rebuild a narrower leaf, then check each installation datum against the mesh.
for obj in scene.objects:
    if obj.type in ("FONT", "MESH"):
        obj.hide_render = True
params = dict(index=2, width=1.32, height=4.0)
sample = part.build(**params)
put(sample)
a = part.anchors(**params)
v = np.asarray(sample.v).reshape(-1, 10)
np.testing.assert_allclose(
    v[:, :3].min(0), [a["left"][0], part.FRONT, a["bottom"][2]], atol=2e-6, rtol=0
)
np.testing.assert_allclose(
    v[:, :3].max(0), [a["right"][0], part.BACK, a["top"][2]], atol=2e-6, rtol=0
)
x, y, z = a["left"]
cx = a["bottom"][0]
label(
    f"X {x:.4f} / {a['right'][0]:.4f} m   Z {a['bottom'][2]:.4f} / {a['top'][2]:.4f} m   JOINT {part.clearances(params['width'])['joint'] * 1000:.1f} mm",
    (cx, -5.35, 0.33),
    0.136,
)
view("resize", (cx, y, z - 0.13), (0, -1, 0), 6.38)

# Horizontal section at the west end of the east bay. Use circumcircles
# and panel bounds, so the marked gaps are conservative even with bevels.
for obj in scene.objects:
    if obj.type in ("FONT", "MESH"):
        obj.hide_render = True
plan = Mesh("柱础及扇框的平面包络")
for depth, radius, material in [(0, 0.39, ST), (0.012, 0.253, RED)]:
    plan.add(Mesh().cyl((0, 0, depth), radius, 0.01, material, 96), Rx(np.pi / 2))
left = part.anchors()["left"][0] - 8.85
plan.box(
    (part.anchors()["bottom"][0] - 8.85, 0, part.Y + 5.44),
    (part.anchors()["right"][0] - 8.85 - left, 0.01, part.BACK - part.FRONT),
    DEEP,
)
plan.box((part.BAY / 2, 0, part.BACK + 5.44 + 0.1405), (part.BAY * 0.991, 0.01, 0.281), DEEP)
put(plan)
label("BASE  R390", (0, -0.03, 0.306), 0.033)
label("POST  R253", (0, -0.03, 0.045), 0.036)
label(f"MIN  {g['base'] * 1000:.2f} mm", (-0.158, -0.03, 0.432), 0.031)
label("PANEL", (0.2, -0.03, 0.433), 0.032)
label("WALL", (0.2, -0.03, 0.57), 0.032)
view("plan", (0.025, 0, 0.322), (0, -1, 0), 0.94)
