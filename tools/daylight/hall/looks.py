"""按材质分开建着色器，颜色纹理、罩漆、金箔与物理表面。"""
from convert import *
from finish import polish


def rgba(rgb):
    if isinstance(rgb, str):
        rgb = [int(rgb[k : k + 2], 16) / 255 for k in [0, 2, 4]]
    return tuple(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb) + (1.0,)


def imread(path):
    return bpy.data.images.load(str(path), check_existing=True)


def setup(m):
    i = m["index"]
    key = m["pattern"]
    sp = m["sp"]
    color = m["srgb"]
    rough = m["rough"]
    metal = m["metal"]
    tex = AS / "textures" / (key + ".png")
    if (D / "paint" / (key + ".png")).is_file():
        tex = D / "paint" / (key + ".png")
    if not m.node_tree:
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()

    def node(kind, x, y):
        n = nt.nodes.new("ShaderNode" + kind)
        n.location = (x, y)
        return n

    link = nt.links.new
    out = node("OutputMaterial", 840, 80)
    sd = node("BsdfPrincipled", 535, 100)
    link(sd.outputs[0], out.inputs["Surface"])
    metalgold = key == "gilt" or i in (32, 33, 80, 82, 83, 84, 199)
    stone = key == "stone" and i not in (34, 95)
    ceramic = key == "glaze"
    lacquer = key == "lacquer"
    paint = (
        (110 <= i <= 119)
        or sp in (10, 13)
        or key
        in (
            "dragonpost",
            "cloudpost",
            "cliff",
            "rimwood",
            "deepflower",
            "cscroll",
            "gong",
            "beam",
            "panel",
            "coffer",
        )
    )
    # Map airbrushed white highlights from legacy textures only through the luma branch.
    if i in (0, 1, 2, 4, 6, 7, 21, 22, 23, 35, 36, 40, 41, 42, 80, 81, 140):
        color = {
            0: "dad6cd",
            1: "d3cec1",
            2: "aaa496",
            4: "7a7469",
            6: "787776",
            7: "a39d91",
            21: "a4311e",
            22: "821d14",
            23: "b9361e",
            35: "124576",
            36: "196360",
            40: "2b3c62",
            41: "33496b",
            42: "253250",
            80: "c7923d",
            81: "103d96",
            140: "ffca66",
        }[i]
    if ceramic:
        metal = 0.012
        rough = 0.313
    if metalgold:
        metal = max(0.66, metal)
        rough = max(0.246, rough * 0.90)
    if i == 80:
        metal = 0.9
        rough = 0.321
        color = "ddba67"
    if i == 32:
        metal = 0.9
        rough = 0.344
        color = "e4ab51"
    if i == 209:
        metal = 0.89
        rough = 0.395
        color = "d39a3b"
    if stone:
        metal = 0
        rough = 0.691
        color = {0: "e2dbcc", 1: "dcd4c4", 2: "b6ab98", 207: "e1d9c6"}.get(i, color)
    if i == 86:
        color = "2b221e"
    if i == 34:
        color = "443e33"
        rough = 0.522
        metal = 0.683
    if i in (21, 22, 23):
        rough = 0.431
    sd.inputs["Metallic"].default_value = metal
    sd.inputs["Roughness"].default_value = rough
    sd.inputs["IOR"].default_value = 1.51 if not stone else 1.45
    sd.inputs["Coat Weight"].default_value = (
        0.28 if ceramic else (0.15 if lacquer else 0.05 if paint else 0.0)
    )
    sd.inputs["Coat Roughness"].default_value = 0.215 if ceramic else 0.3
    if i in (213, 214):
        sd.inputs["Specular IOR Level"].default_value = 0.29
        sd.inputs["Coat Weight"].default_value = 0.072
        sd.inputs["Coat Roughness"].default_value = 0.363
    uv = node("TexCoord", -1520, 360)
    im = node("TexImage", -1050, 530)
    if tex.is_file():
        im.image = imread(tex)
    else:
        raise FileNotFoundError(str(tex))
    im.interpolation = "Linear"
    if stone or lacquer or ceramic or metalgold or key == "wood":
        im.projection = "BOX"
        im.projection_blend = 0.17
        size = node("VectorMath", -1295, 545)
        size.operation = "SCALE"
        size.inputs["Scale"].default_value = 0.58 if stone else 1.84
        link(uv.outputs["Object"], size.inputs[0])
        link(size.outputs[0], im.inputs[0])

    def mult(a, v, x, y, f=1):
        n = node("MixRGB", x, y)
        n.blend_type = "MULTIPLY"
        n.inputs[0].default_value = f
        link(a, n.inputs[1])
        if isinstance(v, tuple):
            n.inputs[2].default_value = v
        else:
            link(v, n.inputs[2])
        return n.outputs[0]

    def remap(a, lo, hi, outlo, outhi, x, y):
        n = node("MapRange", x, y)
        n.interpolation_type = "SMOOTHSTEP"
        for j, v in enumerate((lo, hi, outlo, outhi), 1):
            n.inputs[j].default_value = v
        link(a, n.inputs[0])
        return n.outputs[0]

    base = mult(im.outputs["Color"], rgba(color), -691, 551)
    if i in (32, 209):
        mg = node("MixRGB", -583, 884)
        mg.inputs[0].default_value = 0.72
        link(base, mg.inputs[1])
        mg.inputs[2].default_value = rgba(color)
        base = mg.outputs[0]
    attr = node("Attribute", -705, 165)
    attr.attribute_name = "Tone"
    obj = node("ObjectInfo", -481, 205)
    # 资产另用时，一般网格没有 Tone 属性。缺省值为一，避免默认发黑。
    pos = node("Math", -657, 306)
    pos.operation = "LESS_THAN"
    pos.inputs[1].default_value = 0.0001
    link(attr.outputs["Fac"], pos.inputs[0])
    fallback = node("Math", -476, 266)
    fallback.operation = "ADD"
    link(pos.outputs[0], fallback.inputs[0])
    link(attr.outputs["Fac"], fallback.inputs[1])
    base = mult(base, fallback.outputs[0], -452, 515, 0.93 if stone else 0.53)
    base = mult(base, obj.outputs["Color"], -210, 492, 0.70)
    if stone or metalgold or ceramic or paint or lacquer or key in ("pave", "wall", "wood"):
        detail = node("TexNoise", -1026, -370)
        link(uv.outputs["Object"], detail.inputs["Vector"])
        detail.inputs["Scale"].default_value = (
            22 if stone else 44 if ceramic else 72 if metalgold else 39
        )
        detail.inputs["Detail"].default_value = 3.5
        n = detail.outputs[0]
        dull = remap(
            n,
            0.20,
            0.83,
            0.82 if stone else 0.97 if i in (32, 209) else 0.90,
            1.031 if i in (32, 209) else 1.09,
            -433,
            -635,
        )
        base = mult(base, dull, 14, 521)
        if stone or ceramic or lacquer or i in (32, 209):
            raw = node("TexNoise", -1039, -707)
            raw.inputs["Scale"].default_value = 1.56 if stone else 3.82 if metalgold else 2.97
            raw.inputs["Detail"].default_value = 5.1
            link(uv.outputs["Object"], raw.inputs[0])
            variation = remap(raw.outputs[0], 0.27, 0.74, 0.73 if stone else 0.81, 1.115, -717, -745)
            base = mult(base, variation, 225, 520)
        height = n
        if paint:
            sep = node("SeparateColor", -680, -63)
            link(im.outputs["Color"], sep.inputs[0])
            gild = remap(
                sep.outputs[1 if (i in (51, 101) or key == "cliff") else 0],
                0.24,
                0.74,
                0.014,
                0.74,
                -431,
                -79,
            )
            gold_column = i in (51, 101) or key == "cliff"
            if gold_column:
                # 项目原稿是 sRGB 朱砂和金箔，节点接收线性值。按 G 通道分开两者，保留金线细脉高低。
                gild = remap(sep.outputs[1], 0.043, 0.308, 0.014, 0.871, -433, -119)
            link(gild, sd.inputs["Metallic"])
            roughness = remap(
                gild,
                0,
                0.84 if gold_column else 0.75,
                0.467 if gold_column else 0.543,
                0.321 if gold_column else 0.306,
                -206,
                -64,
            )
            if i == 114:
                sd.inputs["Specular IOR Level"].default_value = 0.208
                sd.inputs["Coat Weight"].default_value = 0.0067
                sd.inputs["Coat Roughness"].default_value = 0.46
            height = gild
            # 箔面局部颗粒的变化不进入彩画底色，低反照色仍保留木胎。
            leaf = node("TexNoise", -1148, -2071)
            leaf.inputs["Scale"].default_value = 568.0 if (i in (51, 101) or key == "cliff") else 313.0
            leaf.inputs["Detail"].default_value = 3.25
            link(uv.outputs["Object"], leaf.inputs[0])
            mixed = node("MixRGB", -325, -351)
            mixed.inputs[0].default_value = 0.128
            hgt = remap(sep.outputs[1], 0.073, 0.692, 0.08, 1.0, -709, -146) if gold_column else gild
            link(hgt, mixed.inputs[1])
            link(leaf.outputs["Fac"], mixed.inputs[2])
            height = mixed.outputs[0]
            if gold_column:
                ripple = node("TexNoise", -1120, -2360)
                ripple.inputs["Scale"].default_value = 37.5
                ripple.inputs["Detail"].default_value = 5.46
                link(uv.outputs["Object"], ripple.inputs[0])
                uneven = remap(ripple.outputs[0], 0.26, 0.64, 0.791, 1.124, -813, -2301)
                roughness = mult(roughness, uneven, -288, -287, 0.713)
                base = mult(base, uneven, 373, 1067, 0.445)
            gran = remap(leaf.outputs["Fac"], 0.25, 0.71, 0.867, 1.069, -611, -1740)
            base = mult(base, gran, 447, 997, 0.56)
        else:
            w = 0.032 if i in (32, 209) else 0.095
            roughness = remap(n, 0.23, 0.72, max(0.08, rough - w), min(0.98, rough + w), -250, -320)
        link(roughness, sd.inputs["Roughness"])
        bump = node("Bump", 201, -77)
        bump.inputs["Strength"].default_value = 0.40 if paint else 0.245
        bump.inputs["Distance"].default_value = (
            0.00165
            if paint
            else 0.0038
            if stone
            else 0.000205
            if i in (32, 209)
            else 0.00049
            if metalgold
            else 0.00083
        )
        link(height, bump.inputs["Height"])
        if stone:
            # 以米为单位。用低频云斑、细晶点及阴角积垢三层分开控制石面。
            grit = node("TexNoise", -1024, -1132)
            grit.inputs["Scale"].default_value = 447.0
            grit.inputs["Detail"].default_value = 2.67
            grit.inputs["Roughness"].default_value = 0.715
            link(uv.outputs["Object"], grit.inputs["Vector"])
            grain = remap(grit.outputs[0], 0.28, 0.675, 0.56, 1.102, -730, -1084)
            base = mult(base, grain, 116, 823, 0.419)
            patina = node("MixRGB", -310, 880)
            patina.inputs[1].default_value = rgba("a49170")
            patina.inputs[2].default_value = rgba("fffefc")
            f = remap(raw.outputs[0], 0.29, 0.492, 0.0, 1.0, -497, 1120)
            link(f, patina.inputs[0])
            base = mult(base, patina.outputs[0], 343, 812, 0.42)
            ao = node("AmbientOcclusion", -482, -1367)
            ao.samples = 3
            ao.inputs["Distance"].default_value = 0.042
            ao.only_local = True
            wear = remap(ao.outputs["AO"], 0.21, 1.0, 0.47, 1.016, -203, -1203)
            base = mult(base, wear, 560, 750, 0.79)
            pore = node("Bump", 61, -712)
            pore.inputs["Strength"].default_value = 0.36
            pore.inputs["Distance"].default_value = 0.00072
            link(grit.outputs[0], pore.inputs["Height"])
            link(pore.outputs[0], bump.inputs["Normal"])
        base = polish(
            m,
            uv,
            sd,
            bump,
            node,
            link,
            base,
            roughness,
            remap,
            mult,
            metalgold,
            stone,
            ceramic,
            lacquer,
            paint,
        )
        link(bump.outputs[0], sd.inputs["Normal"])
    if sp == 2:
        v = node("Math", 26, -400)
        v.operation = "GREATER_THAN"
        v.inputs[1].default_value = 0.163
        link(im.outputs[0], v.inputs[0])
        link(v.outputs[0], sd.inputs["Alpha"])
    link(base, sd.inputs["Base Color"])
    if sp == 6:
        sd.inputs["Base Color"].default_value = rgba("473b32")
    if m["shine"] > 0 and sp != 6:
        link(base, sd.inputs["Emission Color"])
        sd.inputs["Emission Strength"].default_value = min(0.014, m["shine"] * 0.235)


def light(name, kind, loc, aim, energy, size, color=(1, 0.96, 0.87)):
    d = bpy.data.lights.new(name, kind)
    d.energy = energy
    d.color = color
    if kind == "AREA":
        d.shape = "DISK"
        d.size = size
    if kind == "SUN":
        d.angle = math.radians(size)
    o = bpy.data.objects.new(name, d)
    bucket("摄影 · 布光").objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def sky(
    s, name="clear", angle=0.0, power=1.0, visible=1.0, sat=1.06, tilt=0.0, cloud=0.0, environment=None,
    *, level_horizon=False,
):
    # 统一四套 HDR 天空的环境能量。保留日光灯的独立物理强度。
    # 全天二次采样的限幅均值，作为曝光校准，不做入射辐照度实测。
    factor = {"clear": 1.0, "morning": 0.458, "dusk": 0.412, "noon": 1.661}[name]
    power *= factor
    visible *= factor
    w = s.world
    if not w:
        w = s.world = bpy.data.worlds.new("日光 · 环境")
    if not w.node_tree:
        w.use_nodes = True
    t = w.node_tree
    t.nodes.clear()

    def n(k, x, y):
        a = t.nodes.new("ShaderNode" + k)
        a.location = x, y
        return a

    l = t.links.new
    out = n("OutputWorld", 990, 220)
    bg = n("Background", 754, 220)
    im = n("TexEnvironment", -610, 219)
    src = environment or AS / "skies" / (name + ".hdr")
    im.image = imread(src)
    x, y = im.image.size
    if not y or x != 2 * y:
        raise ValueError("Expected a 2:1 environment map")
    coord = n("TexCoord", -1190, 234)
    rot = n("VectorRotate", -927, 235)
    rot.rotation_type = "Z_AXIS"
    rot.inputs["Angle"].default_value = math.radians(angle)
    l(coord.outputs["Generated"], rot.inputs[0])
    level = level_horizon and environment is None and abs(tilt) > 0.02
    ray = n("LightPath", -1190 if level else -352, 810)
    direction = rot.outputs[0]
    if abs(tilt) > 0.02:
        az = math.radians({"clear": 124.19, "morning": 79.19, "noon": 126.04, "dusk": 127.35}[name])
        b = n("VectorRotate", -778, 562)
        b.rotation_type = "AXIS_ANGLE"
        b.inputs["Axis"].default_value = (math.cos(az), -math.sin(az), 0)
        tilt_rad = math.radians(tilt)
        if level:
            # The generated dome has a sharp sky/ground boundary at its equator.
            # Level only the visible background. Keep the tilt for light and reflections.
            ray_tilt = n("Math", -982, 754)
            ray_tilt.operation = "MULTIPLY_ADD"
            l(ray.outputs["Is Camera Ray"], ray_tilt.inputs[0])
            ray_tilt.inputs[1].default_value = -tilt_rad
            ray_tilt.inputs[2].default_value = tilt_rad
            l(ray_tilt.outputs[0], b.inputs["Angle"])
        else:
            b.inputs["Angle"].default_value = tilt_rad
        l(direction, b.inputs[0])
        direction = b.outputs[0]
    l(direction, im.inputs[0])
    # Clamp the sun disc only on illumination rays; its direction is handled by the solar lamp.
    lim = n("VectorMath", -287, 213)
    lim.operation = "MINIMUM"
    lim.inputs[1].default_value = (3.6, 3.65, 3.72)
    l(im.outputs[0], lim.inputs[0])
    hue = n("HueSaturation", -119, 512)
    hue.inputs["Saturation"].default_value = sat
    hue.inputs["Value"].default_value = visible / power
    l(im.outputs[0], hue.inputs["Color"])
    lit = lim.outputs[0]
    see = hue.outputs[0]
    if cloud > 0.0:
        z = n("SeparateXYZ", -696, -308)
        l(coord.outputs["Generated"], z.inputs[0])
        gain = n("MapRange", -403, -251)
        gain.clamp = True
        l(z.outputs["Z"], gain.inputs[0])
        for j, v in enumerate([-0.041, 1.0, 0.0, 1.0], 1):
            gain.inputs[j].default_value = v
        cover = n("MixRGB", -51, -139)
        cover.inputs[1].default_value = (0.266, 0.276, 0.287, 1.0)
        cover.inputs[2].default_value = (1.22, 1.312, 1.425, 1.0)
        l(gain.outputs[0], cover.inputs[0])
        blend = n("MixRGB", 162, -142)
        l(lit, blend.inputs[1])
        l(cover.outputs[0], blend.inputs[2])
        blend.inputs[0].default_value = cloud
        lit = blend.outputs[0]
        over = n("MixRGB", 131, 581)
        over.inputs[0].default_value = cloud
        over.inputs[2].default_value = (visible / power, visible / power, visible / power, 1.0)
        l(see, over.inputs[1])
        see = over.outputs[0]
    mix = n("MixRGB", 371, 366)
    l(ray.outputs["Is Camera Ray"], mix.inputs[0])
    l(lit, mix.inputs[1])
    l(see, mix.inputs[2])
    l(mix.outputs[0], bg.inputs["Color"])
    bg.inputs[1].default_value = power
    l(bg.outputs[0], out.inputs["Surface"])
