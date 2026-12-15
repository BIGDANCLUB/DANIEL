"""卓上の小道具とマクロ撮影用の材質。長さは cm、机は z=0。"""

import random
from math import pi, sin

import kit as K
import stage as S
from kit import bpy, empty
from mathutils import Vector
from stage import Shader, ball, box, cyl, rgb, ring

colors = {
    "nickel": "d5dfeb",
    "tin": "9aa5b2",
    "copper": "eb7933",
    "graphite": "313b49",
    "brass": "ffbd57",
    "oxide": "1a7464",
    "petrol": "075057",
    "mask": "073e3c",
    "gold": "e8a249",
    "abs": "131921",
    "rubber": "202733",
    "onyx": "0c1017",
    "cream": "fff3cb",
    "orange": "ff7528",
    "cord": "c32f21",
    "cobalt": "1466a1",
    "walnut": "a76740",
    "cotton": "eeeee8",
    "silk": "10264b",
    "lining": "192f54",
    "thread": "47628b",
    "piping": "c2cfe0",
}


def material(key):
    name = "bench." + key
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    c = rgb(colors[key])
    shiny = key in ("nickel", "tin", "copper", "brass", "graphite", "gold")
    textile = key in ("cotton", "silk", "lining")
    m = K.mat(name, c, 0.28 if shiny else 0.57 if textile else 0.4)
    s = Shader(m)
    b = s.bs
    if shiny:
        b.inputs["Metallic"].default_value = 0.82
    p = s.node("TexCoord").outputs["Object"]
    if key == "walnut":
        fine = s.noise(s.scale(p, (0.65, 18, 3)), 1, 3)
        wide = s.noise(s.scale(p, (0.12, 1.7, 1)), 1, 4)
        g = s.mix(wide, fine, 0.46, "MIX")
        s.link(
            s.ramp(
                g,
                [(0.25, rgb("39190f")), (0.46, rgb("905031")), (0.64, rgb("c68954")), (0.79, rgb("edbc84"))],
            ),
            b.inputs[0],
        )
        s.link(s.node("Bump", 0.29, 0.012, fine).outputs[0], b.inputs["Normal"])
    elif textile:
        b.inputs["Sheen Weight"].default_value = 0.25 if key == "cotton" else 0.13
        b.inputs["Sheen Tint"].default_value = (*rgb("cedae9" if key == "cotton" else "7d9bc6"), 1)
        # 布の型紙上の座標。斜めの二本縞をひだに沿わせる。
        uv = s.node("TexCoord").outputs["UV"] if key == "silk" else p

        def band(vec):
            phase = s.node("VectorMath", uv, vec, operation="DOT_PRODUCT").outputs[1]
            return s.node("Math", phase, operation="FRACT").outputs[0]

        if key == "silk":
            stripe = band((0.93, -0.42, 0))
            base = s.ramp(
                stripe,
                [
                    (v, rgb(code))
                    for v, code in [
                        (0, "102655"),
                        (0.54, "102655"),
                        (0.55, "89b4d5"),
                        (0.584, "89b4d5"),
                        (0.595, "0b1a36"),
                        (0.665, "0b1a36"),
                        (0.675, "edc075"),
                        (0.735, "edc075"),
                        (0.745, "132b55"),
                        (1, "102655"),
                    ]
                ],
            )
        else:
            base = (*c, 1)
        weave = s.mix(band((26, 7, 0)), band((-7, 26, 0)), 0.5, "MIX")
        s.link(s.mix(base, s.ramp(weave, [(0, (0.48,) * 3), (1, (1.45,) * 3)])), b.inputs[0])
        s.link(s.node("Bump", 0.3, 0.008, weave).outputs[0], b.inputs["Normal"])
    elif shiny or key in ("rubber", "abs", "oxide", "mask", "petrol"):
        grain = s.noise(s.scale(p, (3, 92, 12) if shiny else (38, 38, 38)), 1, 2)
        s.link(s.node("Bump", 0.19, 0.003, grain).outputs[0], b.inputs["Normal"])
        if shiny:
            s.link(s.ramp(grain, [(0.2, (0.19,) * 3), (0.8, (0.38,) * 3)]), b.inputs["Roughness"])
    return m


def palette():
    for key in colors:
        material(key).name = "ep4." + key


def wire(p, pts, w, m, loop=False):
    o = S.line(p, pts, w, m, loop)
    o.visible_shadow = True
    return o


def text(p, pos, body, size, m="cream", angle=0):
    font = bpy.data.curves.new("print", "FONT")
    font.body, font.size = body, size
    font.align_x, font.align_y = "CENTER", "CENTER"
    o = bpy.data.objects.new("mark", font)
    bpy.context.collection.objects.link(o)
    o.parent, o.location, o.rotation_euler.z = p, pos, angle
    font.materials.append(S.mat(m))
    return o


def light(pos, aim, size, power, tint, kind="AREA"):
    data = bpy.data.lights.new("soft", kind)
    obj = bpy.data.objects.new("light", data)
    bpy.context.collection.objects.link(obj)
    obj.location = pos
    obj.rotation_euler = (Vector(aim) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    data.energy, data.color = power, tint
    if kind == "AREA":
        data.shape, data.size, data.size_y = "RECTANGLE", size, size * 0.55
    else:
        data.shadow_soft_size = size
    return obj


def studio():
    palette()
    world = bpy.data.worlds.new("studio")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.38, 0.44, 0.55, 1)
    bpy.context.scene.world = world
    light((-8, -6, 15), (0, 0, 0), 10, 3300, (1, 0.85, 0.68))
    light((7, 10, 9), (0, 0, 1), 7, 2700, (0.68, 0.84, 1))


def screw(p, x, y, z, r=0.13):
    cyl(p, (x, y, z), r, 0.048, "tin")
    ring(p, (x, y, z + 0.048), r * 0.85, 0.014, "nickel")
    for a in (0, pi / 2):
        box(p, (x, y, z + 0.05), (r * 1.22, r * 0.27, 0.008), "abs", 0, (0, 0, a + x + y))


def desk():
    studio()
    rand = random.Random(8)
    table = empty()
    table.rotation_euler.z = 0.15
    for i in range(-4, 7):
        box(table, (rand.uniform(-3, 3), i * 8.5, -0.65), (85, 8.49, 1.3), "walnut", 0.026)
    # アルミトレーと抵抗器
    tray = empty((4.5, 9, 0.04))
    tray.rotation_euler.z = -0.26
    box(tray, (0, 0, 0.12), (9, 4, 0.24), "graphite", 0.11)
    for i in [-1, 1]:
        box(tray, (0, 1.94 * i, 0.5), (9, 0.12, 0.88), "tin", 0.05)
    for x in [-4.42, -1.5, 1.5, 4.42]:
        box(tray, (x, 0, 0.5), (0.14, 4, 0.88), "tin", 0.05)
    for i in range(16):
        x, y = rand.uniform(-0.7, 0.7), rand.uniform(-1.24, 1.24)
        p = empty((x - 3, y, 0.46 + i * 0.023), tray)
        p.rotation_euler = (pi / 2, 0, rand.uniform(-1, 1))
        cyl(p, (0, 0, -1), 0.025, 2, "tin")
        cyl(p, (0, 0, -0.39), 0.14, 0.78, "cobalt" if i % 2 else "cream")
        for j, m in enumerate(["cord", "brass", "abs"]):
            cyl(p, (0, 0, j * 0.19 - 0.26), 0.144, 0.07, m)
        screw(tray, x, y, 0.25 + i * 0.032, 0.25)
        box(tray, (x + 3, y, 0.39 + i * 0.045), (0.94, 0.6, 0.3), "abs", 0.06, (0, 0, x * 4))
    # コイル、ルーペ、はんだごて
    for x, y in [(-6, 7), (6, -10)]:
        cyl(None, (x, y, 0), 1.52, 3, "graphite")
        for i in range(29):
            ring(None, (x, y, 0.24 + 0.087 * i), 1.53, 0.06, "copper")
        for z in (0, 2.84):
            cyl(None, (x, y, z), 1.85, 0.17, "abs")
        cyl(None, (x, y, 3), 0.76, 0.04, "graphite")
        cyl(None, (x, y, 3.04), 0.55, 0.02, "onyx")
    lens = empty((-4.3, -7, 0.35))
    lens.rotation_euler.z = -0.71
    for r, m in [(2.14, "graphite"), (2, "brass")]:
        ring(lens, (0, 0, 0), r, 0.12, m)
    glass = K.mat("lens", (0.24, 0.46, 0.51), 0.15, alpha=0.26)
    ball(lens, (0, 0, 0), (2, 2, 0.2), glass, n=48)
    cyl(lens, (-2, 0, 0), 0.24, 1, "brass", r=(0, -pi / 2, 0))
    cyl(lens, (-3, 0, 0), 0.37, 6, "abs", r=(0, -pi / 2, 0))
    iron = empty((2, -5.2, 0.22))
    iron.rotation_euler = (0, 1.49, -0.39)
    for z, r, h, m, top in [
        (0, 0.02, 1.48, "tin", 0.19),
        (1.48, 0.27, 3.9, "graphite", 0.27),
        (4.9, 0.4, 0.65, "nickel", 0.4),
        (5.55, 0.68, 0.34, "orange", 0.68),
        (5.89, 0.59, 6, "cobalt", 0.75),
    ]:
        cyl(iron, (0, 0, z), r, h, m, top)
    for i in range(12):
        cyl(iron, (0, 0, 6 + i * 0.24), 0.65, 0.14, "rubber")
    for i in range(14):
        x = rand.uniform(-3, 3)
        y = rand.choice([-1, 1]) * rand.uniform(4.5, 6.3)
        screw(None, x, y, 0, 0.18)
    for i, m in enumerate(("cord", "abs", "orange")):
        wire(
            None,
            [(8.9 + i * 0.3 + 1.45 * sin(t * 0.1), 5 - t * 0.15, 0.09 + i * 0.06) for t in range(100)],
            0.08,
            m,
        )
    # 机の奥にアームライト、工具立て
    cyl(None, (-3, 16, 0), 5, 0.59, "graphite")
    cyl(None, (-3, 16, 0), 0.34, 16, "brass")
    cyl(None, (-3, 15, 8), 4.9, 4.6, "petrol", 2)
    cyl(None, (-3, 15, 7.92), 4.73, 0.09, "lamp")
    ring(None, (-3, 15, 8), 4.83, 0.12, "brass")
    cyl(None, (7, 17, 0), 3, 6, "petrol")
    for i in range(9):
        p = empty((7 + rand.uniform(-1.6, 1.6), 17 + rand.uniform(-1, 1), 4))
        p.rotation_euler = (rand.uniform(-0.26, 0.26), rand.uniform(-0.43, 0.43), 0)
        cyl(p, (0, 0, 0), 0.19, 5, "nickel")
        cyl(p, (0, 0, 4), 0.48, rand.uniform(3, 6), rand.choice(("orange", "cord", "abs")))
