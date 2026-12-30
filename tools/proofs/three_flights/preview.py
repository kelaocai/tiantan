"""Blender 5.3 background proof. Run in a fresh process with --factory-startup."""

import argparse
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
import parts_three_flights as part
from geom import MATS, Mesh
from palette import DEEP, RED, ST, ST2

parser = argparse.ArgumentParser()
parser.add_argument("--views", nargs="+")
parser.add_argument("--out", type=Path, default=ROOT / "renders" / "three_flights")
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


prototype = part.build()
model = put(prototype)
pose = ((0, -8.81, 1.05), (0.16, -1, 0.52), 23.6)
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


view("ramp", (0, -8.88, 0.97), (0.18, -1, 0.59), 6.55)
view("side", (8, -8.88, 1.01), (1, 0, 0), 6.25)

clear()


def landing(mode):
    a = part.anchors(mode=mode)
    z = a["landing"][2]
    q = Mesh("独立台面与六个栏杆收头包络")
    if mode == "study":
        q.box((0, part.EDGE + 3.5, z / 2), (37, 7, z), ST2)
    else:
        q.box((0, 0, 0.51), (33.36, 14.07, 0.161), ST, 0.021)
        q.box((0, 0, 0.235), (33.2, 13.98, 0.49), ST2, 0.041)
    for key, (x, y, h) in a.items():
        if key.endswith("_post"):
            q.box((x, y, h + 0.086), (0.296, 0.296, 0.172), ST2, 0.012)
            q.box((x, y, h + 0.62), (0.235, 0.235, 0.896), ST, 0.009)
            q.box((x, y, h + 1.13), (0.276, 0.276, 0.124), ST2, 0.012)
            q.ball((x, y, h + 1.27), (0.13, 0.13, 0.08), ST, 16, 8)
    put(q)


for mode in ("study", "original", "flush"):
    if mode == "study":
        model.hide_render = False
    else:
        put(part.build(mode=mode))
    landing(mode)
    if mode == "study":
        view("assembly", (0, -8.82, 1.4), (0.23, -1, 0.56), 25.0)
    else:
        spec = part.Dimensions(mode=mode)
        label(
            f"{mode.upper()}    /    TOP {spec.deck:.4f} m    /    DECK {part.DECK:.4f} m",
            (0, -8.9, -0.37),
            0.141,
        )
        view(mode, (0, -7.66, 0.47), (0.35, -1, 0.55), 6.4)
    clear()

# Mark the clear widths separately from the widths including the cheeks.
d = part.Dimensions()
a = part.anchors()
for plan in (True, False):
    model.hide_render = False
    landing("study")
    marks = Mesh("三出陛定位")
    for name, (x, width) in zip(("west", "center", "east"), d.groups):
        if plan:
            for h in np.arange(a["bottom"][1] - 0.4, part.EDGE + 0.48, 0.26):
                marks.box((x, h, 4), (0.016, 0.135, 0.009), RED)
            marks.box((x, -11.67, 4), (width, 0.022, 0.01), DEEP)
            for k in ("left", "right"):
                marks.box((a[f"{name}_{k}"][0], -11.67, 4), (0.023, 0.34, 0.01), DEEP)
            label(f"X {x:+.3f}", (x, -6.04, 4), 0.425, True)
            label(f"{width:.3f} m", (x, -12.24, 4), 0.425, True)
        else:
            marks.box((x, -12, -0.46), (width, 0.026, 0.022), DEEP)
            for k in ("left", "right"):
                marks.box((a[f"{name}_{k}"][0], -12, -0.46), (0.022, 0.026, 0.34), DEEP)
            label(f"{width:.3f} m", (x, -12, -1.08), 0.425)
            label(f"X {x:+.3f}", (x, -12, 3.93), 0.425)
    guides(marks)
    if plan:
        label(f"PLAN   /   RAMP  {d.slab:.3f} m    RUN  {d.run:.4f} m", (0, -4.45, 4), 0.446, True)
        view("plan", (0, -8.72, 0), (0, 0, 1), 23.0)
    else:
        label(f"SOUTH    /    {d.n} RISERS    Z  0.000  TO  +{d.deck:.3f} m", (0, -12, 5.18), 0.446)
        view("front", (0, -9, 1.54), (0, -1, 0), 23.0)
    clear()


def cut(mode, offset, scale):
    """Intersect real tread and ramp triangles with two longitudinal planes."""
    sample = prototype if mode == "study" else part.build(mode=mode)
    d = part.Dimensions(mode=mode)
    v = np.asarray(sample.v).reshape(-1, 10)
    f = np.asarray(sample.f).reshape(-1, 3)
    lines = Mesh("踏面与御路石纵剖")
    for plane, mat in [(1.084, DEEP), (0.0123, RED)]:
        xx = v[f, 0]
        indices = f[(xx.min(1) < plane) & (xx.max(1) > plane)]
        for tri in indices:
            xyz = v[tri, :3]
            if plane < 0.1 and v[tri[0], 8] != ST:
                continue
            if plane > 0.1 and (v[tri[0], 8] != ST2 or v[tri[0], 5] < -0.01 or v[tri[0], 4] > 0.01):
                continue
            pts = []
            for s, e in zip(xyz, xyz[[1, 2, 0]]):
                if (s[0] < plane) != (e[0] < plane):
                    _, y, z = s + (e - s) * (plane - s[0]) / (e[0] - s[0])
                    pts.append((y - part.EDGE, -0.03 if plane < 0.1 else 0, z + offset))
            if len(pts) == 2:
                lines.rod(*pts, scale * 0.0016, mat, 8)
    deck = part.anchors(mode=mode)["landing"][2]
    lines.box((0.23, 0, offset + deck - 0.003 * scale), (0.46, 0.012, 0.006 * scale), ST2)
    if mode == "original":
        lines.rod((0.021, 0, offset + deck), (0.021, 0, offset + d.deck), 0.003, DEEP, 8)
    guides(lines)
    return d


cut("study", 0, 5.5)
label(
    f"SECTION   /   RAMP {d.length:.2f} m    STEPS {d.n} x {1000 * d.rise:.2f} mm",
    (-1.58, -0.3, 2.48),
    0.127,
)
label("Z 0.000", (-3.61, -0.3, -0.26), 0.107)
label(f"Z +{d.deck:.3f}", (0.19, -0.3, 2.09), 0.11)
view("section", (-1.57, 0, 1.1), (0, -1, 0), 5.68)
clear()
for mode, offset in [("original", 1.12), ("flush", 0)]:
    spec = cut(mode, 3 * offset / 4, 2.0)
    label(
        f"{mode.upper()}    Z {spec.deck:.4f}    /    DECK {part.DECK:.4f}    /    {(spec.deck - part.DECK) * 1000:+.1f} mm",
        (-0.335, -0.2, offset * 0.75 + 0.712),
        0.056,
    )
view("compare", (-0.345, 0, 0.773), (0, -1, 0), 2.54)
clear()
put(part.build(deck=1.67, n=10, length=4.1))
label("TRIAL    /    10 RISERS     Z +1.670 m     RAMP 4.10 m", (0, -12, -0.5), 0.179)
view("resize", (0, -8.85, 0.75), (0.12, -1, 0.39), 7.63)
