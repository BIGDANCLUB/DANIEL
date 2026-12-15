"""第7話の共通部品。単位 m、+X が船首、Z=0 が水面。"""

import itertools
import os
from math import cos, radians, sin, tau

import kit as K
import numpy as np
import stage
from kabe2.landscape import PH, Batch, Shader, instance
from kit import bpy
from mathutils import Vector

updates = []


def animate(func):
    updates.append(func)
    return func


def ease(t, start, duration):
    return K.smooth((t - start) / duration)


def show(obj, amount):
    obj.hide_render = amount <= 0
    obj.scale = (max(0.0001, amount),) * 3


palette = {
    "oak": "95542b",
    "sap": "c1834e",
    "pine": "d5a167",
    "plank": "ad6837",
    "chestnut": "834321",
    "walnut": "582d1a",
    "dark": "381e16",
    "mast": "ae7040",
    "stave": "975125",
    "ebony": "241712",
    "iron": "37404a",
    "gold": "e0a74e",
    "bronze": "996432",
    "verdigris": "26716e",
    "tar": "181516",
    "rope": "77502d",
    "hemp": "b5864e",
    "canvas": "f4e5c5",
    "seam": "cfb88d",
    "stripe": "8b3425",
    "navy": "183642",
    "white": "fff9e7",
    "shadow": "0d1015",
    "foam": "d3f3ef",
    "mist": "8da4b1",
    "fog": "647782",
    "moon": "ffda86",
}
planks = ["oak", "plank", "chestnut", "oak", "sap", "plank", "oak"]


def mat(k):
    if not isinstance(k, str):
        return k
    if "sea." + k in bpy.data.materials:
        return bpy.data.materials["sea." + k]
    c = stage.rgb(palette[k])
    metal = k in ("iron", "bronze", "gold", "verdigris")
    m = K.mat("sea." + k, c, 0.31 if metal or k == "tar" else 0.68)
    s = Shader(m)
    b = s.bs
    if metal:
        b.inputs["Metallic"].default_value = 0.56
    if k in ("shadow", "foam", "mist", "fog"):
        return m
    p = s.node("TexCoord").outputs["Object"]
    if k in (*planks, "dark", "walnut", "pine", "ebony", "mast", "stave"):
        vec = (14, 14, 0.95) if k in ("mast", "stave") else (0.87, 12, 15)
        g = s.noise(s.scale(p, vec), 1, 4)
        grain = s.ramp(
            g, [(0.24, (0.24, 0.19, 0.15)), (0.49, (0.87, 0.8, 0.75)), (0.68, (1.48, 1.42, 1.35))]
        )
        color = s.mix((*c, 1), grain)
    else:
        g = s.noise(p, 19 if metal else 4, 3)
        color = s.mix((*c, 1), s.ramp(g, [(0.28, (0.56, 0.51, 0.46)), (0.74, (1.18, 1.15, 1.1))]))
    s.link(color, b.inputs[0])
    s.link(s.node("Bump", 0.32, 0.024, g).outputs[0], b.inputs["Normal"])
    return m


class Parts(Batch):
    def add(self, vs, fs, m):
        super().add(vs, fs, mat(m))

    def loft(self, rows, m, caps=True):
        n = len(rows[0])
        fs = [
            (j + i, j + (i + 1) % n, j + n + (i + 1) % n, j + n + i)
            for j in range(0, (len(rows) - 1) * n, n)
            for i in range(n)
        ]
        if caps:
            fs.extend([tuple(reversed(range(n))), tuple(range((len(rows) - 1) * n, len(rows) * n))])
        self.add([p for row in rows for p in row], fs, m)

    def rod(self, a, b, r, m="rope", end=None, n=8):
        a, b = Vector(a), Vector(b)
        axis = (b - a).normalized()
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        circ = [u * cos(tau * i / n) + v * sin(tau * i / n) for i in range(n)]
        self.loft([[p + d * q for d in circ] for p, q in ((a, r), (b, r if end is None else end))], m)

    def line(self, pts, r, m="rope", n=6):
        for a, b in itertools.pairwise(pts):
            self.rod(a, b, r, m, n=n)

    def hoop(self, c, r, w, m="iron", axis="z", n=36):
        x, y, z = c

        def pt(a):
            i, j = r * cos(a), r * sin(a)
            return (
                (x + i, y + j, z)
                if axis == "z"
                else ((x + i, y, z + j) if axis == "y" else (x, y + i, z + j))
            )

        self.line([pt(i * tau / n) for i in range(n + 1)], w, m)

    def put(self, name, parent=None, pos=(0, 0, 0), bev=0, angle=0):
        obj = self.build(name, parent, pos, angle)
        if bev:
            mod = obj.modifiers.new("面取り", "BEVEL")
            mod.width = bev
            mod.segments = 1
            mod.limit_method = "ANGLE"
        return obj


def surface(parent, name, nx, ny, m, coords, deform=True):
    # 座標は時刻から直接復元。間引き・再開で位相が変わらない。
    me = bpy.data.meshes.new(name)
    me.from_pydata(
        coords(0).reshape(-1, 3).tolist(),
        [],
        [(i, i + 1, i + 1 + nx, i + nx) for j in range(ny - 1) for i in range(j * nx, j * nx + nx - 1)],
    )
    me.materials.append(mat(m))
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    ob = instance(me, (0, 0, 0), root=parent)
    if not deform:
        return ob

    @animate
    def update_surface(t):
        me.vertices.foreach_set("co", np.ascontiguousarray(coords(t), dtype="f").ravel())
        me.update()

    return ob


def light(pos, power, color, radius, parent=None):
    data = bpy.data.lights.new("灯り", "POINT")
    data.energy = power
    data.color = color
    data.shadow_soft_size = radius
    o = bpy.data.objects.new("灯り", data)
    bpy.context.collection.objects.link(o)
    o.location = pos
    o.parent = parent
    return data


def sky(mode="day", az=148):
    night = mode == "night"
    late = mode == "dusk"
    sun = K.daylight(
        24 if night else 14 if late else 38,
        az,
        0.94 if night else 5.8 if late else 4.3,
        col=(0.34, 0.55, 1) if night else (1, 0.52, 0.22) if late else (1, 0.857, 0.675),
        cam_sky=None,
    )
    sun.data.angle = radians(3)
    world = bpy.context.scene.world
    world.cycles.sampling_method = "NONE"
    s = Shader(world)
    bg = s.tree.nodes["Background"]
    p = s.node("TexCoord").outputs["Generated"]
    tex = s.node("TexEnvironment", p)
    tex.image = bpy.data.images.load(os.path.join(PH, "sky.hdr"), check_existing=True)
    z = s.node("SeparateXYZ", p).outputs[2]
    c = tex.outputs[0]
    if mode == "day":
        c = s.node("HueSaturation", 0.5, 1.48, 1.0, 1.0, c).outputs[0]
    if late:
        ramp = s.ramp(
            z,
            [
                (0, (2.8, 0.72, 0.24)),
                (0.13, (1.55, 0.65, 0.44)),
                (0.36, (0.53, 0.45, 0.65)),
                (0.68, (0.24, 0.37, 0.64)),
            ],
        )
        c = s.mix(s.node("HueSaturation", 0.5, 0.61, 1.0, 1.0, c).outputs[0], ramp)
    if night:
        c = s.mix(c, (0.019, 0.054, 0.135, 1))
    haze = s.node("MapRange", z, 0.0, 0.122, 0.65, 0.0).outputs[0]
    horizon = (0.045, 0.09, 0.18) if night else (1.55, 0.45, 0.18) if late else (0.58, 0.83, 1.16)
    c = s.mix(c, (*horizon, 1), haze, "MIX")
    if late:
        a = radians(-53)
        direction = (sin(a) * cos(0.082), cos(a) * cos(0.082), sin(0.082))
        dist = s.node("VectorMath", p, direction, operation="DISTANCE").outputs["Value"]
        halo = s.node("MapRange", dist, 0.0, 0.116, 1.0, 0.0).outputs[0]
        disk = s.node("MapRange", dist, 0.022, 0.023, 1.0, 0.0).outputs[0]
        c = s.mix(s.mix(c, (1.55, 0.41, 0.071, 1), halo, "ADD"), (12.0, 7.0, 3.0, 1), disk, "MIX")
    s.link(c, bg.inputs[0])
    bg.inputs[1].default_value = 1.05 if night else 2.05 if late else 1.84


def fill(mode):
    # 第4話と同じ短距離の遮蔽で天空光を補う。間接バウンスなし。
    for m in bpy.data.materials:
        m.cycles.emission_sampling = "NONE"
        s = Shader(m)
        b = s.bs
        if not b or m.name in ("water", "lamp"):
            continue
        base = b.inputs[0]
        c = base.links[0].from_socket if base.links else tuple(base.default_value)
        z = s.node("SeparateXYZ", s.node("NewGeometry").outputs["Normal"]).outputs[2]
        fac = s.node("MapRange", z, -1.0, 1.0, 0.32, 0.79).outputs[0]
        ao = s.node("AmbientOcclusion", samples=1)
        ao.inputs["Distance"].default_value = 1.16
        occ = s.node("MapRange", ao.outputs["AO"], 0.0, 1.0, 0.26, 1.0).outputs[0]
        tint = {"night": (0.139, 0.263, 0.55), "dusk": (1.05, 0.73, 0.64), "hold": (0.5, 0.34, 0.24)}.get(
            mode, (0.84, 0.98, 1.21)
        )
        a = s.mix(s.mix(c, (*tint, 1)), s.node("Math", fac, occ, operation="MULTIPLY").outputs[0])
        d = s.node("CameraData").outputs["View Distance"]
        f = s.node("MapRange", d, 76.0, 360.0, 0.0, 0.86).outputs[0]
        fog = (0.024, 0.055, 0.113, 1) if mode == "night" else (0.97, 1.22, 1.49, 1)
        s.link(s.mix(a, fog, f, "MIX"), b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 1.0
        s.link(s.mix(c, (0, 0, 0, 1), f, "MIX"), base)


def sea(mode="day", speed=1, small=False, breaker=False, wake=False, splash=None):
    night = mode == "night"
    late = mode == "dusk"
    m = K.mat("water", (0.009, 0.084, 0.104), 0.16)
    s = Shader(m)
    b = s.bs
    p = s.node("TexCoord").outputs["Object"]
    drift = s.node("VectorMath", p, (0, 0, 0), operation="ADD")
    n = s.noise(s.scale(drift.outputs[0], (1, 1.65, 1)), 2.6 if not small else 7.0, 3)
    micro = s.noise(s.scale(drift.outputs[0], (1, 2.2, 1)), 12.0 if not small else 28.0, 2)
    distance = s.node("CameraData").outputs["View Distance"]
    detail = s.node(
        "MapRange", distance, 27.0 if small else 68.0, 72.0 if small else 147.0, 0.52, 0.0
    ).outputs[0]
    normal = s.node("Bump", detail, 0.115 if not small else 0.049, s.mix(n, micro, 0.23, "MIX")).outputs[0]
    s.link(normal, b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.72
    f = s.node("Fresnel", 1.34, normal).outputs[0]
    deep = (0.002, 0.012, 0.032) if night else (0.019, 0.047, 0.073) if late else (0.003, 0.083, 0.127)
    refl = (0.051, 0.12, 0.26) if night else (2.3, 0.78, 0.345) if late else (0.36, 0.69, 1.14)
    base = s.mix((*deep, 1), (*refl, 1), f, "MIX")
    foam = s.node("Attribute", attribute_name="foam").outputs["Fac"]
    v = s.node("Math", n, foam, operation="ADD").outputs[0]
    v = s.node("MapRange", v, 0.85, 1.12, 0.0, 1.0).outputs[0]
    if not late and not night:
        fade = s.node(
            "MapRange", distance, 48.0 if small else 75.0, 98.0 if small else 150.0, 0.0, 0.82
        ).outputs[0]
        ripples = s.noise(s.scale(p, (0.12, 1.4, 0.1)), 0.72, 2)
        far = s.ramp(ripples, [(0.29, (0.074, 0.221, 0.329)), (0.69, (0.127, 0.363, 0.51))])
        base = s.mix(base, far, fade, "MIX")
    if late:
        inc = s.node("NewGeometry").outputs["Incoming"]
        reflect = s.node("VectorMath", inc, normal, operation="REFLECT").outputs[0]
        dist = s.node("VectorMath", reflect, (0.806, -0.586, -0.082), operation="DISTANCE").outputs["Value"]
        glint = s.node("MapRange", dist, 0.043, 0.18, 1.0, 0.0).outputs[0]
        base = s.mix(base, (6.0, 2.1, 0.54, 1), glint, "ADD")
    s.link(s.mix(base, (0.67, 0.86, 0.9, 1), v, "MIX"), b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.86
    scale = 0.32 if small else 1.0
    a = np.linspace(-1, 1, 201, dtype="f")
    g = (a * 13 + a**5 * 56) * scale
    g = np.r_[-2400.0, -600.0, -200.0, g, 200.0, 600.0, 2400.0].astype("f")
    x, y = np.meshgrid(g, g)
    edge = np.maximum(abs(x), abs(y))
    data = np.stack([x, y, x * 0], axis=-1)
    water = surface(None, "うねり", len(g), len(g), m, lambda t: data, deform=False)
    attr = water.data.attributes.new("foam", "FLOAT", "POINT")

    @animate
    def waves(t):
        drift.inputs[1].default_value = (t * speed, 0, 0.22 * t)
        u = (x + speed * t) / scale
        v = y / scale
        z = 0.105 * np.sin(1.04 * u + 0.63 * v + t + 0.53 * np.sin(v * 0.92)) + 0.069 * np.sin(
            1.42 * v - 0.83 * u - 1.3 * t + 0.6 * np.sin(u * 0.73)
        )
        z += 0.045 * np.sin(3.12 * u - 1.21 * v + 2 * t) + 0.028 * np.cos(4.5 * v + 2.1 * u + t)
        z += 0.02 * np.sin(6.82 * u + 2.58 * v + 4 * t) + 0.016 * np.cos(6.5 * v - 3 * u + 3 * t)
        froth = np.maximum(0, z - 0.165) * 2.1
        if breaker:
            d = y - (4.32 - 2.32 * t + 0.18 * np.sin(2 * x))
            ridge = np.exp(-d * d * 0.92)
            z += ridge * 6.7
            froth += ridge**5 * 0.76
            data[:, :, 1] = y - 0.51 * ridge**3
        if splash is not None and t > splash:
            age = t - splash
            d = np.hypot(x - 7, y + 3.38) + z * 0.48 - 3.4 * age
            ripple = np.exp(-d * d * 1.35) * ease(age, 0, 0.09)
            z += ripple * np.cos(9 * d) * 0.135
            froth += ripple * (0.45 + 0.16 * np.cos(9 * d))
        if wake:
            w = abs(y) - np.maximum(0, 10 - x) * 0.245 - 1.1
            froth += (
                np.exp(-w * w * 0.91)
                * np.clip((10.4 - x) * 0.44, 0, 1)
                * np.clip((x + 31) / 17, 0, 1)
                * (0.49 + 0.17 * np.sin(3 * u + v))
            )
        # 遠景では疎な格子を補間した筋が出ないよう変位を減衰。
        data[:, :, 2] = z * scale * np.clip((48 - edge / scale) / 26, 0, 1)
        froth *= np.clip((48 - edge / scale) / 26, 0, 1)
        water.data.vertices.foreach_set("co", data.ravel())
        attr.data.foreach_set("value", froth.astype("f").ravel())
        water.data.update()

    return water
