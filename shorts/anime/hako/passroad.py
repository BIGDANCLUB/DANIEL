"""峠の山道。遠くの稜線と雲は空気の色、手前は岩・下草・樹木を立体で作る。"""

from math import cos, sin, tau, radians
import random
import kit as K
from kit import bpy, fr
from stage import Shader, rgb, ball, light, grid, mesh, fill
from joinery import surface, move, size


def sky(mode):
    world = bpy.data.worlds.new("峠")
    bpy.context.scene.world = world
    world.use_nodes = True
    world.cycles.sampling_method = "NONE"
    s = Shader(world)
    bg = s.tree.nodes["Background"]
    p = s.node("TexCoord").outputs["Generated"]
    z = s.node("SeparateXYZ", p).outputs[2]
    horizon, mid, high, gloss, power = {
        "dusk": ("ffbf71", "c86351", "503755", "ffcc65", 2.4),
        "rain": ("acc6cc", "617986", "354c62", "bbd6e5", 1.3),
        "night": ("53769c", "213659", "0c142a", "c7e8ff", 1.4),
    }[mode]
    color = s.ramp(z, [(0, rgb(horizon)), (0.128, rgb(mid)), (0.36, rgb(high))])
    clouds = s.noise(s.scale(p, (3, 3, 16)), 3.8, 5)
    mask = s.node("MapRange", clouds, 0.4, 0.76, 0.0, 0.31).outputs[0]
    color = s.mix(color, (*rgb(mid), 1), mask, "MIX")
    if mode != "rain":
        az, elev = map(radians, (29, 8.7) if mode == "dusk" else (28, 8.1))
        pos = (-sin(az) * cos(elev), cos(az) * cos(elev), sin(elev))
        dist = s.node("VectorMath", p, pos, operation="DISTANCE").outputs[1]
        disk = s.ramp(dist, [(0.021, rgb("ffffff")), (0.022, rgb("000000"))])
        halo = s.ramp(dist, [(0, rgb(gloss)), (0.045, rgb(mid)), (0.136, rgb("000000"))])
        color = s.mix(s.mix(color, halo, 0.64, "ADD"), disk, 1.0, "ADD")
    s.link(color, bg.inputs[0])
    bg.inputs[1].default_value = power


def mountain(mode):
    sky(mode)
    rng = random.Random(111)
    palette = {
        "rain": ("80989f", "506b72", "2f4746", "132623"),
        "dusk": ("da865d", "ac5c46", "603f3e", "291e27"),
        "night": ("374f74", "24385a", "152439", "0a111d"),
    }[mode]
    for j, y in enumerate([71, 42, 22, 9]):
        m = K.glow("峰" + str(j), rgb(palette[j]), 1)
        vs = []
        for i in range(721):
            x = (i - 480) / 300
            z = (
                0.065
                - j * 0.042
                + sum(sin(x * 12 * 2**k + 3 * j + k) * 0.029 / (1.86**k) for k in range(7))
            )
            z += rng.uniform(-0.004, 0.004) + 0.11 * abs(x + 0.38)
            vs.extend([(x * y, y, -18), (x * y, y, y * z)])
        mesh(None, vs, [(i, i + 1, i + 3, i + 2) for i in range(0, len(vs) - 2, 2)], m, False)
    # 針葉樹の枝は奥ほど空気色に溶かす。
    for depth in range(2):
        verts, faces = [], []

        def tri(a, b, c):
            n = len(verts)
            faces.append((n, n + 1, n + 2))
            verts.extend((a, b, c))

        for i in range(39):
            x = rng.uniform(-7, 4)
            y = rng.uniform(3.1, 6.4) + depth * 3
            h = rng.uniform(0.78, 2.67) * min(1, 0.18 + abs(x / y + 0.38) * 3.14)
            base = -0.73
            tri((x - 0.04, y, base), (x + 0.04, y, base), (x + 0.03, y, base + h))
            for k in range(23):
                z = base + h * (0.29 + 0.03 * k)
                for side in (-1, 1):
                    dx = side * h * (24 - k) * rng.uniform(0.003, 0.0073)
                    tri(
                        (x, y, z + h * 0.09),
                        (x + dx, y, z - h * rng.uniform(0.01, 0.068)),
                        (x, y, z - 0.044 * h),
                    )
        mesh(None, verts, faces, K.glow("杉" + str(depth), rgb(palette[-1 - depth]), 0.8), False)
    if mode == "night":
        stars = K.glow("stars", rgb("b3ddff"), 3)
        for i in range(140):
            r = rng.uniform(0.002, 0.019)
            ball(None, (rng.uniform(-15, 1), 18, rng.uniform(1.4, 5)), (r, r, r), stars, n=6)


def rock(x, y, z, a, b, h, m, seed):
    rng = random.Random(seed)
    profile = [(-1, 0.71), (-0.68, 1), (-0.19, 0.95), (-0.043, 0.78), (0, 0.67), (0, 0.01)]
    pts = [rng.uniform(0.86, 1.15) for _ in range(16)]
    rows = []
    for i, (dz, q) in enumerate(profile):
        row = []
        for k, v in enumerate(pts):
            t = tau * k / 16
            r = q * v * rng.uniform(0.94, 1.06)
            row.append(
                (
                    x + a * r * cos(t),
                    y + b * r * sin(t),
                    z + h * (dz + (rng.uniform(-0.085, 0.032) if i < 4 else 0)),
                )
            )
        rows.append(row)
    grid(None, rows, m, True, 1)


def path():
    rng = random.Random(191)
    rock(0, 0, 0.0008, 0.673, 0.596, 0.505, surface("rock"), 3)
    S = surface("moss")
    for i in range(68):
        a = rng.uniform(0, tau)
        r = rng.uniform(0.426, 0.59)
        x, y = cos(a) * r, sin(a) * r * 0.88
        rock(x, y, 0.022 - max(0, r - 0.42) * 0.82, rng.uniform(0.018, 0.087), 0.048, 0.068, S, i + 52)
    rows = []
    for i in range(68):
        row = []
        y = -2 + i * 0.141
        for j in range(80):
            x = (j - 49) * 0.142
            trail = abs(x + 0.66 + 0.42 * y - 0.39 * sin(1.7 * y))
            z = -0.438 + 0.08 * sin(x * 3 + y) * min(1, trail) + 0.088 * y + rng.random() * 0.036
            row.append((x, y, z))
        rows.append(row)
    grid(None, rows, "mud")
    leaves = [([], []) for _ in range(4)]
    for i in range(680):
        y = rng.uniform(-0.93, 4.91)
        x = rng.uniform(-4.4, 1.47)
        if abs(x + 0.66 + 0.42 * y - 0.39 * sin(1.7 * y)) < 0.45:
            continue
        z = -0.45 + 0.08 * sin(x * 3 + y) + 0.088 * y
        for j in range(17):
            vs, fs = rng.choice(leaves)
            a = rng.random() * tau
            h = rng.uniform(0.1, 0.38)
            u, v = 0.013 * sin(a), -0.013 * cos(a)
            px, py = x + cos(a) * 0.08, y + sin(a) * 0.08
            dx, dy = h * 0.6 * cos(a), h * 0.6 * sin(a)
            n = len(vs)
            vs.extend(
                [
                    (px + u, py + v, z),
                    (px - u, py - v, z),
                    (px + 0.26 * dx - u, py + 0.26 * dy - v, z + 0.67 * h),
                    (px + dx, py + dy, z + h),
                    (px + 0.26 * dx + u, py + 0.26 * dy + v, z + 0.67 * h),
                ]
            )
            fs.extend([(n, n + 1, n + 2, n + 4), (n + 4, n + 2, n + 3)])
    for (vs, fs), c in zip(leaves, ["a58836", "556227", "7f8129", "2c411d"]):
        mesh(None, vs, fs, c, False)
    for i in range(42):
        y = rng.uniform(0.57, 3)
        x = rng.uniform(-2.5, 0.68)
        r = rng.uniform(0.03, 0.18)
        rock(x, y, -0.387 + 0.088 * y, r, r * 0.82, r * 1.12, surface("rock"), i)


def pass_light(mode):
    mountain(mode)
    path()
    if mode == "rain":
        light((-1.2, -0.86, 2), (0, 0, 0.28), 51, "b9dfff", 1.7)
        light((0.52, 0.96, 1.42), (0, 0, 0.47), 78, "b0d7ff", 0.85)
        light((1.34, -1.12, 0.49), (0, 0, 0.23), 22, "c4d6ed", 1.28)
        fill(0.23)
    if mode == "dusk":
        light((-3, 5, 2.15), (0, 0, 0), 5.4, "ffa54e", 4, "SUN")
        light((-1.32, -0.87, 1.18), (0, 0, 0.27), 56, "ffce96", 1.22)
        light((0.83, -0.43, 0.98), (0, 0, 0.25), 22, "cddefc", 1.08)
        light((0.69, 0.87, 0.62), (0, 0, 0.24), 12, "ffad45", 0.69).data.specular_factor = 0.15
        fill(0.22, dusk=True)
    if mode == "night":
        light((-2, 4, 3), (0, 0, 0), 3.7, "93cbff", 6, "SUN")
        light((0.81, -0.31, 1.28), (0, 0, 0.33), 27, "86bdff", 0.46)
        light((-0.61, -0.91, 0.42), (0, 0, 0.27), 6, "9fb6e2", 0.79)
        fill(0.077)


def rain(c, t):
    # 3D の飛沫を軒の上で放物運動させる。カメラ手前の雨脚は仕上げで加える。
    rng = random.Random(38)
    drop = K.mat("雫", rgb("526981"), 0.12, emit=rgb("a6d9ee"), emit_strength=0.16)
    gleam = K.glow("点光", rgb("dcfaff"), 2)
    for i in range(76):
        a = rng.uniform(0.04, t + 0.53)
        z = rng.uniform(0.18, 0.55)
        x = rng.uniform(-0.132, 0.128)
        bead = K.empty((x, -0.159, z), c.root)
        r = rng.uniform(0.0012, 0.0036)
        ball(bead, (0, 0, 0), (r, 0.66 * r, r * 1.45), drop, n=10)
        ball(bead, (0, -0.53 * r, 0.81 * r), (0.39 * r, 0.26 * r, 0.34 * r), gleam, n=8)
        size(bead, (a, 0), (a + 0.21, 1))
        move(
            bead,
            (a, (x, -0.159, z)),
            (a + 0.47, (x, -0.159, z - 0.003)),
            (a + 1.4, (x, -0.159, z - 0.009 - 0.001 * i)),
        )
    for i in range(106):
        a = rng.uniform(0.02, 3.53)
        x, y = rng.uniform(-0.19, 0.19), rng.uniform(-0.151, 0.15)
        z = 0.58 if a < t + 0.66 else 0.656 - 0.265 * abs(x)
        for j in range(3):
            r = rng.uniform(0.0009, 0.0027)
            o = ball(None, (x, y, z), (r, r, r * 1.43), gleam, n=8)
            u, v, w = rng.uniform(-0.45, 0.45), rng.uniform(-0.41, 0.41), rng.uniform(0.51, 1.12)
            for k in range(7):
                dt = (w / 4.905) * k / 6
                K.key_loc(o, fr(a + dt), (x + u * dt, y + v * dt, z + w * dt - 4.905 * dt**2))
            K.show(o, fr(a), fr(a + w / 4.905))
