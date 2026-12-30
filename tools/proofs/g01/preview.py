"""G01 · Blender 5.3 proof plates from the same geom.Mesh as the film part."""

import argparse
import json
from math import radians
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))
from geom import MATS, Mesh
from palette import RED, ST, ST2
from parts_g01 import PLATFORM, _Run, anchors, build


VIEWS = ("material", "clay", "wire", "side-original", "side-flush", "overview")
SITE = ("gate", "gate-flush", "shot79", "approach", "approach-fit")
parser = argparse.ArgumentParser()
parser.add_argument("--draft", action="store_true")
parser.add_argument("--views", nargs="+", choices=VIEWS+SITE, default=VIEWS)
parser.add_argument("--wear", type=float, default=.75, help="visual wear, 0 to 1")
parser.add_argument("--site", type=Path, help="tt.py world build directory or tt.py blender export")
parser.add_argument("--blend", action="store_true", help="save the material proof locally")
args = parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
if not 0 <= args.wear <= 1:
    parser.error("--wear must be in [0, 1]")
OUT = ROOT / "renders" / "g01" / ("draft" if args.draft else "final")
OUT.mkdir(parents=True, exist_ok=True)
if not bpy.app.background:
    raise RuntimeError("Use Blender in background mode")


def node(mat, kind, **values):
    n = mat.node_tree.nodes.new("ShaderNode" + kind)
    for name, value in values.items():
        if isinstance(value, bpy.types.NodeSocket):
            mat.node_tree.links.new(value, n.inputs[name])
        else:
            n.inputs[name].default_value = value
    return n


def emission(name, color):
    mat = bpy.data.materials.new(name)
    mat.node_tree.nodes.clear()
    source = node(mat, "Emission", Color=(*color, 1))
    node(mat, "OutputMaterial", Surface=source.outputs[0])
    return mat


def finish(index, mode):
    name, rgb, rough, metal, _, bump, *_ = MATS[index]
    mat = bpy.data.materials.new(name + " | " + mode)
    mat.node_tree.nodes.clear()
    if mode == "wire":
        wire = node(mat, "Wireframe", Size=1.12)
        wire.use_pixel_size = True
        mix = node(mat, "MixRGB", Fac=wire.outputs[0],
                   Color1=(.53, .67, .73, 1), Color2=(.003, .013, .026, 1))
        color = mix.outputs[0]
    elif mode == "material":
        xyz = node(mat, "TexCoord").outputs["Object"]
        light = node(mat, "Attribute")
        light.attribute_name = "stone_light"
        # Use the existing per-block value to move the grain across each joint.
        offset = node(mat, "Math")
        offset.operation = "MULTIPLY"
        offset.inputs[1].default_value = 43.
        mat.node_tree.links.new(light.outputs["Fac"], offset.inputs[0])
        coords = node(mat, "VectorMath")
        coords.operation = "ADD"
        mat.node_tree.links.new(xyz, coords.inputs[0])
        mat.node_tree.links.new(offset.outputs[0], coords.inputs[1])
        coarse = node(mat, "TexNoise", Vector=coords.outputs[0], Scale=4.2, Detail=6., Roughness=.64)
        fine = node(mat, "TexNoise", Vector=coords.outputs[0], Scale=205., Detail=2.4)
        body = node(mat, "ValToRGB", Fac=coarse.outputs["Fac"])
        ramp = body.color_ramp
        ramp.elements[0].position, ramp.elements[1].position = .24, .74
        for e, value in zip(ramp.elements, (.60, 1.17)):
            e.color = (*[value*((c+.055)/1.055)**2.4 for c in rgb], 1)
        vein = ramp.elements.new(.455)
        vein.color = (*[.86*((c+.055)/1.055)**2.4 for c in rgb], 1)
        # A second, fine mineral grain breaks up the broad variation.
        speckle = node(mat, "ValToRGB", Fac=fine.outputs["Fac"])
        speckle.color_ramp.elements[0].position = .25
        speckle.color_ramp.elements[0].color = (.28, .3, .32, 1.)
        speckle.color_ramp.elements[1].position = .60
        stone = node(mat, "MixRGB", Fac=.52, Color1=body.outputs[0], Color2=speckle.outputs[0])
        stone.blend_type = "MULTIPLY"
        mix = node(mat, "MixRGB", Fac=1., Color1=stone.outputs[0], Color2=light.outputs["Fac"])
        mix.blend_type = "MULTIPLY"
        color = mix.outputs[0]
    else:
        color = (*{"clay": (.72, .72, .72), "step": (.69, .62, .48),
                   "old": (.19, .27, .32), "floor": (.08, .10, .12),
                   "context": (.32, .35, .36)}[mode], 1)
    bsdf = node(mat, "BsdfPrincipled", **{"Base Color": color, "Roughness": rough, "Metallic": metal})
    if mode == "material":
        relief = node(mat, "Bump", Height=fine.outputs["Fac"], Strength=bump, Distance=.00145)
        mat.node_tree.links.new(relief.outputs[0], bsdf.inputs["Normal"])
    output = node(mat, "OutputMaterial", Surface=bsdf.outputs[0])
    # Keep all editable material nodes accessible in the saved Blender proof.
    bsdf.location = (0, 0)
    output.location = (320, 0)
    if mode == "material":
        for item, x, y in ((xyz.node, -1780, 150), (light, -1780, -200),
                           (offset, -1550, -200), (coords, -1320, 150),
                           (coarse, -1100, 150), (fine, -1100, -340),
                           (body, -850, 150), (speckle, -850, -340),
                           (stone, -480, 150), (mix, -250, 150), (relief, -480, -390)):
            item.location = (x, y)
    return mat


def place(q, mode):
    # Keep split vertices, winding, stored normal, UV, material index and brightness.
    v, f = q.v, q.f
    points = [v[i:i+3] for i in range(0, len(v), 10)]
    faces = [f[i:i+3] for i in range(0, len(f), 3)]
    data = bpy.data.meshes.new(q.name)
    data.from_pydata(points, [], faces)
    if data.validate():
        raise ValueError("Invalid mesh: " + q.name)
    data.update()
    uv = data.uv_layers.new()
    uv.data.foreach_set("uv", [v[10*j+k] for j in f for k in (6, 7)])
    light = data.attributes.new("stone_light", "FLOAT", "POINT")
    light.data.foreach_set("value", v[9::10])
    slots = {}
    for face, j in zip(data.polygons, f[::3]):
        key = int(v[10*j+8])
        if key not in slots:
            slots[key] = len(slots)
            data.materials.append(finish(key, mode))
        face.material_index = slots[key]
        face.use_smooth = True
    data.normals_split_custom_set_from_vertices([v[i+3:i+6] for i in range(0, len(v), 10)])
    obj = bpy.data.objects.new(q.name, data)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def wear_stone(obj, run, strength):
    """Art direction only. Unfold the tread and riser along Y + Z in local metres."""
    if not strength:
        return
    data = obj.data
    mat = data.materials[0]
    tree = mat.node_tree
    link = tree.links.new
    bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    old_color = bsdf.inputs["Base Color"].links[0].from_socket
    span = run.seat()[-1][0] - run.front + run.height
    uv = data.uv_layers.new(name="Wear | distance")
    uv.data.foreach_set("uv", [u for loop in data.loops
                              for x, y, z in [data.vertices[loop.vertex_index].co]
                              for u in (x/run.width+.5, (y-run.front+z)/span)])
    # A seeded, low-frequency field breaks up the edges of the assumed walking paths.
    nx, ny = 3072, 448
    x = np.linspace(-run.width/2, run.width/2, nx)[None, :]
    s = np.linspace(0, span, ny)[:, None]
    rng = np.random.default_rng(20)
    def field(w, h):
        values = rng.standard_normal((h, w))
        rows = [np.interp(x[0], np.linspace(x.min(), x.max(), w), row) for row in values]
        return np.stack([np.interp(s[:, 0], np.linspace(0, span, h), col)
                         for col in np.asarray(rows).T], axis=1)
    mottling = field(60, 12)*.63 + field(263, 47)*.32 + field(917, 155)*.20
    pace = run.rise + run.depth
    r = np.minimum(np.floor(s/pace), run.steps-1)
    z = s - r*pace
    y = z - run.rise
    lanes = sum(np.exp(-((x-c-.065*mottling)/width)**2) * weight
                for c, width, weight in ((-5.55,.83,.66),(-.31,.93,1.),(.58,.51,.49),(5.69,.78,.7)))
    polish = lanes * np.exp(-((y-.115)/.145)**2) * np.clip(1+.25*mottling, 0, 1.45)
    edge = np.exp(-((y+.004)/.014)**2)*np.clip(.56+.47*mottling, 0, 1)
    course = np.clip(((x/run.width+.5)*run.blocks).astype(int), 0, run.blocks-1)
    tint = rng.uniform(-.105, .145, (run.steps, run.blocks))[r.astype(int), course]
    recess = np.exp(-(np.minimum(z, abs(pace-z))/.034)**2)
    joint = abs((x*run.blocks/run.width+.5*run.blocks+.5) % 1 - .5)*run.width/run.blocks
    pits = np.clip(field(1527, 218)-1.1, 0, 1)*edge
    stain = (.15 + .26*recess + .15*np.exp(-joint/.028) + .18*np.exp(-s/.082)
             + .074*mottling + tint - .14*polish + .48*pits)
    # R = sheltered areas, G = polished stone, B = roughness. No source photos.
    pixels = np.ones((ny, nx, 4), dtype=np.float32)
    pixels[:,:,0] = np.clip(strength*stain, 0, .58)
    pixels[:,:,1] = np.clip(strength*(.21*polish+.41*edge-.44*pits), 0, .45)
    pixels[:,:,2] = np.clip(.61+strength*(.07*mottling-.30*polish-.11*edge), .29, .82)
    mask = bpy.data.images.new("G01 | wear mask", nx, ny, alpha=False)
    mask.colorspace_settings.name = "Non-Color"
    mask.pixels.foreach_set(pixels.ravel())
    mask.pack()
    coords = node(mat, "UVMap")
    coords.uv_map = uv.name
    tex = node(mat, "TexImage", Vector=coords.outputs[0])
    tex.image, tex.extension = mask, "EXTEND"
    channels = node(mat, "SeparateColor", Color=tex.outputs["Color"])
    stain_node = node(mat, "MixRGB", Fac=channels.outputs[0], Color1=old_color,
                      Color2=(.26,.205,.15,1))
    stain_node.blend_type = "MULTIPLY"
    worn = node(mat, "MixRGB", Fac=channels.outputs[1], Color1=stain_node.outputs[0],
                Color2=(.90,.85,.73,1))
    link(worn.outputs[0], bsdf.inputs["Base Color"])
    link(channels.outputs[2], bsdf.inputs["Roughness"])
    # Shading radius only, so the contact with the platform stays exact.
    bevel = node(mat, "Bevel", Radius=min(.0032, run.bevel/2)*strength)
    bevel.samples = 4
    bump = bsdf.inputs["Normal"].links[0].from_node
    erosion = node(mat, "Bump", Height=channels.outputs[0], Strength=.53, Distance=.0034)
    erosion.invert = True
    link(bevel.outputs["Normal"], erosion.inputs["Normal"])
    link(erosion.outputs["Normal"], bump.inputs["Normal"])
    for n, xx, yy in ((coords,-1340,-890), (tex,-1090,-890), (channels,-710,-890),
                      (stain_node,0,200), (worn,240,200), (bevel,-730,-670), (erosion,-485,-815),
                      (bsdf,500,150), (next(n for n in tree.nodes if n.type=="OUTPUT_MATERIAL"),830,150)):
        n.location = (xx, yy)
    obj["G01 visual wear"] = strength


def references(side, mode):
    # Only the neighbouring pieces from siteplan.simple_hall. Never edit that cache.
    deck = Mesh("Existing | platform")
    deck.box((0, 0, .235), (33.2, 13.98, .49), ST2, .041)
    deck.box((0, 0, .51), (33.36, 14.07, .161), ST, .021)
    place(deck, "old" if side else mode)
    if not side:
        cols = Mesh("Existing | south column bases")
        for i in range(6):
            x = (i-2.5)*5.9
            cols.cyl((x, -5.44, .572), .253, 7.22-.551, RED, 14)
            cols.cyl((x, -5.44, .582), .39, .26, ST, 12)
        place(cols, mode)
        place(Mesh("Studio | grade").box((0, 0, -.05), (100, 100, .10), ST2), "floor")


def orient(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z", "Y").to_euler()


def lighting(scene):
    scene.world = bpy.data.worlds.new("Sky")
    scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (.27, .36, .50, 1.)
    for kind, xyz, energy, color in (
        ("SUN", (-4, -3.7, 5.1), 4.2, (1, .84, .66)),
        ("AREA", (6, -11, 5), 155, (.82, .90, 1.)),
    ):
        data = bpy.data.lights.new(kind, kind)
        light = bpy.data.objects.new(kind, data)
        scene.collection.objects.link(light)
        data.energy, data.color = energy, color
        if kind == "SUN":
            data.angle = radians(5)
        else:
            data.size = 5.
        light.location = xyz
        orient(light, (4, -7, 0))


def diagram(scene, cam, height):
    # East elevation. Camera X and Y map directly to world Y and Z respectively.
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 2.46
    cam.location = (24, -7.09, .435)
    orient(cam, (0, -7.09, .435))
    rot = cam.rotation_euler.copy()
    back = emission("Paper", (.012, .025, .046))
    ink = emission("Labels", (.87, .92, .97))
    muted = emission("Secondary", (.42, .56, .69))
    amber = emission("Tread", (1., .49, .105))
    cyan = emission("Deck", (.07, .84, .91))

    def rule(y, z, y1, z1, pen, weight=.0026, x=20):
        dy, dz = y1-y, z1-z
        s = weight / (2*(dy*dy+dz*dz)**.5)
        points = [(x, a-k*dz*s, b+k*dy*s) for a,b,k in
                  ((y,z,-1), (y1,z1,-1), (y1,z1,1), (y,z,1))]
        data = bpy.data.meshes.new("Datum")
        data.from_pydata(points, [], [(0,1,2,3)])
        data.materials.append(pen)
        scene.collection.objects.link(bpy.data.objects.new("Datum", data))

    def text(y, z, body, size, pen, align="LEFT"):
        data = bpy.data.curves.new(body, "FONT")
        data.body, data.size, data.align_x = body, size, align
        data.materials.append(pen)
        obj = bpy.data.objects.new(body, data)
        scene.collection.objects.link(obj)
        obj.location, obj.rotation_euler = (21, y, z), rot
        obj.visible_shadow = False

    rule(-9, .4, -5, .4, back, 2., -21)
    delta = (height-PLATFORM)*1000
    text(-8.23, 1.024, "G01   /   SOUTH STEPS     +     EAST ELEVATION", .041, muted)
    text(-8.23, .911, "Original rise" if delta else "Flush fit   /   study only", .087, ink)
    text(-5.95, .911, f"{delta:+.1f} mm" if delta else "0.0 mm", .089, amber, "RIGHT")
    rule(-8.23, .87, -5.95, .87, muted, .001)
    text(-8.23, .767, f"TOP STEP    +{height:.4f} m", .055, amber)
    text(-5.95, .767, f"PLATFORM    +{PLATFORM:.4f} m", .055, cyan, "RIGHT")
    rule(-8.23, .732, -7.30, .732, amber)
    rule(-7.30, .732, -7.19, height, amber)
    rule(-7.19, height, -6.665 if delta else -7.014, height, amber, .005)
    rule(-6.68, .732, -5.95, .732, cyan)
    rule(-6.68, .732, -6.54, PLATFORM, cyan)
    rule(-6.649 if delta else -7.014, PLATFORM, -5.95, PLATFORM, cyan, .005)
    if delta:
        rule(-6.649, height, -6.649, PLATFORM, amber, .003)
    rule(-8.23, 0, -5.95, 0, muted)
    text(-8.23, -.062, "SOUTH    /    Y -8.122 m", .042, muted)
    text(-5.95, -.062, "LOCAL GRADE    0.000 m     /    NORTH", .042, muted, "RIGHT")
    text(-8.23, -.171, f"4  x  {height*250:.3f} mm     /     353 mm pitch", .053, ink)
    text(-5.95, -.171, "MODEL DIMENSIONS", .040, muted, "RIGHT")
    for obj in scene.objects:
        if obj.name.startswith("Datum"):
            obj.visible_shadow = False
            obj.visible_diffuse = False
            obj.visible_glossy = False


def render(view):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    side = view.startswith("side-")
    params = {"rise": PLATFORM/4} if view == "side-flush" else {}
    q = build(**params)
    marks = anchors(**params)
    mode = "material" if view == "overview" else view
    part = place(q, "step" if side else mode)
    if mode == "material":
        wear_stone(part, _Run(**params), args.wear)
    part["anchors_m"] = json.dumps(marks)
    references(side, "context" if mode == "wire" else mode)
    cam = bpy.data.objects.new("G01", bpy.data.cameras.new(view))
    scene.collection.objects.link(cam)
    scene.camera = cam
    lighting(scene)
    if side:
        diagram(scene, cam, marks["top"][2])
    elif view == "overview":
        cam.location = (2.4, -23.5, 5.6)
        orient(cam, (0, -7.5, .56))
        cam.data.lens = 35
    else:
        cam.location = (8.6, -10.6, 1.99)
        orient(cam, (6.02, -7.50, .255))
        cam.data.lens = 38
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 5 if args.draft else (28 if side else 24)
    scene.cycles.max_bounces = 2
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.render.resolution_percentage = 50 if args.draft else 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(OUT / (view + ".png"))
    scene.view_settings.view_transform = "Standard" if side else "AgX"
    if not side:
        scene.view_settings.look = "AgX - Medium High Contrast"
    if args.blend and view == "material":
        part.select_set(True)
        bpy.context.view_layer.objects.active = part
        for area in bpy.context.screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
                area.spaces.active.overlay.show_overlays = False
        scene.render.filepath = "//material.png"
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "g01.blend"), relative_remap=False)
    print(view, len(q.f)//3, "triangles", marks, flush=True)
    bpy.ops.render.render(write_still=True)


def install_on_gate(scene):
    """Work on a private copy of the complete film gate, not its shared prototype."""
    import bmesh

    gate = scene.objects["祈年门"]
    if (gate.matrix_world.translation-Vector((0, -85.66, .036))).length > 1e-4:
        raise ValueError("Unexpected transform for 祈年门")
    gate.data = gate.data.copy()
    bm = bmesh.new()
    bm.from_mesh(gate.data)
    try:
        old = [v for v in bm.verts if abs(abs(v.co.x)-7.2275) < 1e-5
               and -8.123 < v.co.y < -6.648 and -.0001 < v.co.z < .649]
        faces = {f for v in old for f in v.link_faces}
        if len(old) != 96 or len(faces) != 48 or len(bm.faces) != 21296:
            raise ValueError("Expected exactly the four original south stair boxes")
        bmesh.ops.delete(bm, geom=old, context="VERTS")
        if len(bm.faces) != 21248:
            raise ValueError("Another part of the gate would be affected")
        bm.to_mesh(gate.data)
    finally:
        bm.free()
    gate.data.update()
    parts = []
    for label, params in (("original", {}), ("flush", {"rise": PLATFORM/4})):
        obj = place(build(**params), "material")
        obj.name = "G01 | " + label
        obj.matrix_world = gate.matrix_world.copy()
        obj["anchors_m"] = json.dumps(anchors(**params))
        wear_stone(obj, _Run(**params), args.wear)
        parts.append(obj)
    return parts


def grade_trial(main):
    """Separate visual test of a recessed footing, using the siteplan walkway levels."""
    q = Mesh("G01 | grade trial only")
    run = _Run()
    y, rear = run.front + .012, run.seat()[0][0]
    half = run.width/2 - .012
    for side in (-1, 1):
        for inner, outer, level in ((1.121, 4.73, .033), (4.99, half, -.013)):
            a, b = sorted((side*inner, side*outer))
            low = level - main.matrix_world.translation.z
            # Exposed front and returns only. No second top against the tread underside.
            q.face([(a,y,low), (b,y,low), (b,y,0), (a,y,0)], ST2, light=.73)
            q.face([(b,y,low), (b,rear,low), (b,rear,0), (b,y,0)], ST2, light=.73)
            q.face([(a,rear,low), (a,y,low), (a,y,0), (a,rear,0)], ST2, light=.73)
    obj = place(q, "material")
    obj.matrix_world = main.matrix_world.copy()
    return obj


def still_frame(folder):
    """Assemble the whole site at the chosen instant without building 10 minutes of animation."""
    import blender_scene as film
    from retime import sample

    bpy.ops.wm.read_factory_settings(use_empty=True)
    film.scene = bpy.context.scene
    film.BUILD = folder.resolve()
    def read(name):
        return json.loads((film.BUILD / name).read_text(encoding="utf-8"))
    if read("edits.json"):
        parser.error("Use the tt.py blender export for a scene with part edits")
    film.geo, film.tl, film.cams = map(read, ("scene.json", "timeline.json", "cameras.json"))
    film.pics, film.groups = {}, {}
    film.settings()
    film.rig = bpy.data.collections.new("Cameras")
    film.scene.collection.children.link(film.rig)
    film.mats = [film.material(m) for m in film.geo["materials"]]
    meshes = film.mesh_table()
    end = film.tl["cuts"][79]*film.FPS
    time = np.array([film.cams[end-1][0]], dtype=np.float32)
    print("Frame", end, "at", time[0], flush=True)
    # Link collections only after populating them. Keep every visible object, including trees.
    groups = {}
    for i, (idx, name, group, matrix, life, keys, soft, light, _) in enumerate(film.geo["items"]):
        if not film.visibility(time, life)[0]:
            continue
        if len(keys) > 1:
            matrix = sample(np.asarray(keys, dtype=np.float32), time, soft)[0]
        elif keys:
            matrix = keys[0][1:]
        if group not in groups:
            groups[group] = bpy.data.collections.new(group)
        obj = bpy.data.objects.new(name if name == "祈年门" else f"{i:05d} {name}", meshes[idx])
        obj.matrix_world = film.v3(matrix)
        obj.color = (light, light, light, 1.)
        groups[group].objects.link(obj)
    for group in groups.values():
        film.scene.collection.children.link(group)
    film.environment()
    film.shot_cameras()
    film.scene.frame_start = film.scene.frame_end = end
    film.scene.name = "G01 | frame " + str(end)


def render_site(views):
    if args.site and args.site.is_dir():
        still_frame(args.site)
    elif args.site and args.site.is_file() and args.site.suffix == ".blend":
        bpy.ops.wm.open_mainfile(filepath=str(args.site.resolve()), load_ui=False, use_scripts=False)
    else:
        parser.error("Pass --site build or --site path/to/scene.blend")
    scene = bpy.context.scene
    original = next(o for o in scene.objects if o.get("镜头号") == 79)
    scene.frame_set(original["末帧"])
    bpy.context.view_layer.update()
    print("Shot 79:", scene.frame_current, tuple(original.location), original.data.lens, flush=True)
    # Fix the time of day for all comparisons. The extra cameras are inspection views.
    scene.timeline_markers.clear()
    main, flush = install_on_gate(scene)
    footing = grade_trial(main)
    graph = bpy.context.evaluated_depsgraph_get()
    # Sample just south of the nosing so the steps themselves do not intercept the ray.
    for x in (0, 2, 4.86, -6, 6):
        hit, point, _, _, ground, _ = scene.ray_cast(graph, (x,-93.792,.25), (0,0,-1), distance=.5)
        if hit:
            print("Grade", x, ground.name, round(point.z, 5), "gap mm",
                  round(1000*(main.matrix_world.translation.z-point.z), 2), flush=True)
    cam = bpy.data.objects.new("G01 | inspection", bpy.data.cameras.new("G01 | inspection"))
    scene.collection.objects.link(cam)
    cam.data.clip_end = 4300
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 3 if args.draft else 12
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = True
    scene.render.use_persistent_data = True
    scene.render.use_motion_blur = False
    scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
    scene.render.resolution_percentage = 50 if args.draft else 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.use_file_extension = True
    scene.render.image_settings.color_mode = "RGB"
    for view in views:
        main.hide_render = view == "gate-flush"
        flush.hide_render = not main.hide_render
        footing.hide_render = view != "approach-fit"
        for obj in (main, flush, footing):
            obj.hide_viewport = obj.hide_render
        scene.camera = original if view == "shot79" else cam
        if view.startswith("approach"):
            cam.location = (9.2, -97.4, 1.32)
            orient(cam, (5.28, -93.1, .46))
            cam.data.lens, cam.data.shift_y = 40, 0.
        else:
            cam.location = (0, -112.7, 2.40)
            orient(cam, (0, -85.66, 2.40))
            cam.data.lens, cam.data.shift_y = 18.5, .065
        scene.render.filepath = str(OUT / (view + ".png"))
        if args.blend and view == "gate":
            target = OUT / "g01-assembled.blend"
            if target.resolve() == args.site.resolve():
                raise ValueError("Cannot overwrite the input scene")
            for area in bpy.context.screen.areas:
                if area.type == "VIEW_3D":
                    area.spaces.active.region_3d.view_perspective = "CAMERA"
                    area.spaces.active.overlay.show_overlays = False
                    area.spaces.active.clip_end = 4300
                    area.spaces.active.shading.color_type = "MATERIAL"
            bpy.context.view_layer.update()
            bpy.context.view_layer.objects.active = main
            main.select_set(True)
            bpy.ops.wm.save_as_mainfile(filepath=str(target), copy=True, compress=True)
        print("Site proof", view, scene.camera.name, len(scene.objects), flush=True)
        bpy.ops.render.render(write_still=True)


for view in args.views:
    if view in VIEWS:
        render(view)
site_views = [v for v in args.views if v in SITE]
if site_views:
    render_site(site_views)
