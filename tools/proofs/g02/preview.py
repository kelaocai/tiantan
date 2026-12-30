"""Blender 5.3 background proof. Run in a fresh process with --factory-startup."""

import argparse
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
import parts_g02 as part
from geom import MATS, Mesh
from palette import RED, ST, ST2

parser = argparse.ArgumentParser()
parser.add_argument("--views", nargs="+")
parser.add_argument("--out", type=Path, default=ROOT / "renders" / "g02")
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
pose = ((2.95, -5.44, 0.91), (0.65, -1, 0.48), 1.73)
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


def label(text, where, size):
    font = bpy.data.curves.new("Dimensions", "FONT")
    font.body = text
    font.align_x = "CENTER"
    font.size = size
    ink = (0.98, 0.86, 0.57) if "SHAFT" in text else (0.008, 0.018, 0.028)
    font.materials.append(shader("Ink", ink))
    obj = bpy.data.objects.new("Dimensions", font)
    scene.collection.objects.link(obj)
    obj.location = where
    obj.visible_shadow = False
    obj.rotation_euler.x = np.pi / 2
    return obj


# Adjacent landing and existing shaft continued above the joint.
ref = Mesh("台面、柱身接续参照")
ref.box((0, 0, 0.51), (33.36, 14.07, 0.161), ST, 0.021)
splice = part.anchors()["splice"]
ref.lathe(splice, [(0.253, 0.0), (0.253, 7.241 - splice[2])], RED, 14)
old = put(ref)
view("side", (2.95, -5.44, 1.22), (1, 0, 0), 2.20)
# Same face normals and vertex phase across the hand-off, shown without a cap.
ref_materials = list(old.data.materials)
for obj in (model, old):
    for i in range(len(obj.data.materials)):
        obj.data.materials[i] = wire
view("splice", splice, (0.4, -1, 0.12), 0.85)
for obj, materials in [(model, original), (old, ref_materials)]:
    for i, mat in enumerate(materials):
        obj.data.materials[i] = mat
# Linked geometry, never a second independent prototype.
twin = model.copy()
scene.collection.objects.link(twin)
west = part.anchors(x=-2.95)
east = part.anchors()
twin.location.x = west["platform"][0] - east["platform"][0]
upper = Mesh("西柱接续参照")
upper.lathe(west["splice"], [(0.253, 0.0), (0.253, 7.241 - west["splice"][2])], RED, 14)
other = put(upper)
tags = [label(f"X {x:+.3f} m", (x, -7.2, 0.12), 0.19) for x in (-2.95, 2.95)]
tags.append(
    label(
        f"AXES  {east['center'][0] - west['center'][0]:.3f} m   /   Y {west['center'][1]:.3f} m",
        (0, -7.2, 1.84),
        0.196,
    )
)
view("pair", (0, -5.44, 1.14), (0, -1, 0), 8.0)
for obj in [model, twin, old, other, *tags]:
    obj.hide_render = True


def section(name, **params):
    a = part.anchors(**params)
    deck = a["platform"][2]
    seat = a["center"][2] - deck
    top = a["splice"][2] - deck
    vertices = np.asarray(part.build(**params).v).reshape(-1, 10)
    stone = vertices[vertices[:, 8] == ST, 2]
    wood = vertices[vertices[:, 8] == RED, 2]
    gap = float(wood.min() - stone.max())
    np.testing.assert_allclose(
        [stone.min(), stone.max(), wood.min(), wood.max()],
        [deck, deck + seat, deck + seat, deck + top],
        rtol=0,
        atol=1e-6,
    )
    cut = Mesh("过柱心剖面")
    line = part.section(**params)
    for (r, h), (s, k) in zip(line, line[1:]):
        if k > h:
            cut.face([(-r, 0, h), (r, 0, h), (s, 0, k), (-s, 0, k)], ST)
    cut.box((0, 0, (seat + top) / 2), (2 * line[-1][0], 0.002, top - seat), RED)
    cut.box((0, 0, -0.0805), (1.46, 0.002, 0.161), ST2)
    objects = [
        put(cut),
        label(f"SHAFT SPLICE   Z +{deck + top:.4f} m", (0, -0.02, seat + 0.118), 0.032),
        label(f"Z +{deck + seat:.4f} m    /    SHAFT SEAT", (0, -0.02, seat + 0.045), 0.035),
        label(f"Z +{deck:.4f} m    /    DECK", (0, -0.02, -0.07), 0.041),
        label(
            f"GAP {gap * 1000:.1f} mm    /    R {line[-1][0] * 1000:.0f} mm",
            (0, -0.02, seat * 0.43),
            0.035,
        ),
    ]
    view(name, (0, 0, 0.13), (0, -1, 0), 1.32)
    for obj in objects:
        obj.hide_render = True


section("section")

section("resize", height=0.28)
