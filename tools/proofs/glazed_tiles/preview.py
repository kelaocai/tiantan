"""Blender 5.3 background proof. Run in a fresh process with --factory-startup."""

import argparse
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
import parts_glazed_tiles as part
from geom import MATS, Mesh
from palette import BLUE, DEEP, RED

parser = argparse.ArgumentParser()
parser.add_argument("--views", nargs="+")
parser.add_argument("--out", type=Path, default=ROOT / "renders" / "glazed_tiles")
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
pose = ((0, -6.46, 8.34), (0.48, -1, 0.79), 2.62)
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


view("eave", (0, -7.065, 8.195), (0.14, -1, 0.25), 1.32)
view("adjacent", (0, -6.60, 8.32), (0.27, -0.57, 1), 1.03)
view("side", (0, -6.4, 8.32), (1, 0, 0), 1.95)

clear()


# A landing surface under the pans and three eave bands, with no second tile skin.
def assembly(name, **params):
    p = part._Roof(**params)
    course = part.build(**params)
    a = part.anchors(**params)
    width = a["right"][0] - a["left"][0]
    put(course)
    support = Mesh("檐枋与瓦底参照")
    end = (p.rows - 1) * p.pitch + part.LENGTH
    for z, d, h, m in [
        (-0.24, 0.19, 0.2, DEEP),
        (-0.124, 0.15, 0.032, RED),
        (-0.077, 0.115, 0.056, BLUE),
    ]:
        support.box((0, -part.DEPTH + 0.10, part.EAVE + z), (width + 0.19, d, h), m, 0.004)
    for i in range(p.rows):
        steps = part.support_stations(p.pitch)
        if i + 1 < p.rows:
            steps = [s for s in steps if s <= p.pitch]
        for s, t in zip(steps, steps[1:]):
            y, z = p.bed(i * p.pitch + s)
            v, w = p.bed(i * p.pitch + t)
            x = width / 2
            support.face([(-x, y, z), (x, y, z), (x, v, w), (-x, v, w)], DEEP)
    put(support)
    view(
        name,
        (0, -part.DEPTH + end * 0.45, part.EAVE + end * 0.115),
        (0.32, -1, 0.67),
        max(1.5 * width, 1.55 * end) + 0.48,
    )
    clear()


assembly("slope", rows=9)
assembly("resize", pitch=0.32, cols=4, rows=6)

# Cross section through the actual centre of a pan, at true scale.
p = part._Roof(cols=1, rows=2)
for j in range(2):
    tile = part.tile(False, p.pitch, roof=p, row=j)
    verts = np.asarray(tile.v).reshape(-1, 10)[:, :3]
    faces = np.asarray(tile.f).reshape(-1, 3)
    cut = Mesh("板瓦搭接剖线")
    edges = set()
    for face in faces:
        line = [tuple(v) for v in verts[face] if abs(v[0]) < 1e-7]
        if len(line) == 2:
            edges.add(tuple(sorted(line)))
    y0, z0 = p.bed(j * p.pitch)
    yc, zc = p.bed(p.pitch)
    for pair in edges:
        ends = [(y + y0 - yc, 0, z + z0 - zc) for _, y, z in pair]
        cut.rod(*ends, 0.00035, BLUE if j == 0 else RED, 8)
    guides(cut)
label(f"LAP  {(part.LENGTH - p.pitch) * 1000:.0f} mm", (0.025, -0.03, 0.059), 0.009)
label("LOWER   /   UPPER", (0.025, -0.03, -0.027), 0.007)
view("lap", (0.025, 0, 0.018), (0, -1, 0), 0.170)
