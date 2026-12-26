"""New explanatory pictures for the second cut of DIT-005: scans, the seat map, the cold."""

from scenes import *
from xray import *
from mathutils.bvhtree import BVHTree


def arrow3(h, k=1.6, par=None, w=0.05, L=0.3):
    """Flat glowing arrow pointing along +Z, seen from -Y."""
    o = obj(None, (0, 0, 0), par)
    m = glow(h, k)
    box((0, 0, L * 0.3), (w, 0.02, L * 0.6), m, 0, o)
    mesh((0, 0, 0), [(-w * 1.5, -0.01, L * 0.58), (w * 1.5, -0.01, L * 0.58), (0, -0.01, L)], [(0, 1, 2)], m, o)
    return o


def ghost_vest(v, h="ffc400", rim=1.0):
    g = ghost(h, rim, 0.1)
    for o in v.chest.children_recursive:
        if o.type in ("MESH", "CURVE"):
            for s in o.material_slots:
                s.link = "OBJECT"
                s.material = g


def under(n):
    """Side scan: the vest holds him on the ceiling; the exit glows below."""
    scan()
    r, lids, v = traveller()
    x = XRay(r)
    ghost_vest(v)
    lamp((-1.4, -2.4, 2.6), 90, "bfe8ff", 1.2, (0, 0, 1.2))
    edge = glow("bfe6f2", 0.9)
    box((0, 0.3, 2.2), (3.4, 0.8, 0.07), edge)
    box((0, 0.3, 0.0), (3.4, 0.8, 0.05), glow("3a7f9c", 0.8))
    door = glow("35e06a", 1.3)
    for z, d in ((0.93, (0.05, 0.06, 1.8)),):
        for y in (0,):
            box((0.42, y, z), d, door)
            box((0.98, y, z), d, door)
    box((0.7, 0, 1.83), (0.61, 0.06, 0.05), door)
    box((0.7, 0.1, 0.93), (0.52, 0.02, 1.76), glow("0f5a35", 0.9))
    exit_sign((0.7, -0.06, 1.98), None, 0, 0.8)
    ups = [arrow3("ffc400", 1.5) for _ in range(3)]
    dots = [ball((0, 0, 0), (0.05,) * 3, door) for _ in range(12)]
    bub = bubbles(40, seed=9, box_=((-0.95, 0.95), (-0.2, 0.4), (0.1, 2.1)))
    path = curve([(-0.2, -0.3, 1.0), (-0.12, -0.35, 0.62), (0.2, -0.35, 0.52), (0.66, -0.3, 0.6)], 60)

    def go(t, u, n):
        bub(t)
        v.fill(1)
        afloat(r, (-0.4 + 0.012 * sin(t * 6), 0, 1.7 + 0.01 * sin(t * 9)), 20, 58, 0, t, 1.0)
        look(r, -10, 6 * sin(t * 9), 10 * sin(t * 7))
        for s, i in sides:
            point(r, s + "Arm", (i * 0.5, -0.45, 0.8 + 0.2 * sin(t * 11 + i)))
            point(r, s + "ForeArm", (i * 0.1, -0.6, 0.75))
        update()
        x.beat(t, 150, 0.28)
        for k, o in enumerate(ups):
            q = (t * 1.5 + k / 3) % 1
            o.location = ((-0.74, -0.62, 0.05)[k], -0.3, 1.0 + 0.62 * q)
            s = sin(pi * q) + 1e-3
            o.scale = (s, 1, s)
        on = smooth(t, SHOTS[n][0], SHOTS[n][0] + 0.25)
        for k, o in enumerate(dots):
            q = ((t * 0.55 + k / 12) % 1) * on
            o.location = V(path[int(q * 59)])
            o.scale = (1.0 * on + 1e-3,) * 3
        cam((0.1 - 0.05 * u, -4.05 + 0.3 * u, 1.2), (0.0, 0, 1.12), 40, 0, 0.0015)

    return go


def air(n):
    """The lungs empty and the heart slows."""
    scan()
    r, lids, v = traveller(False)
    x = XRay(r)
    lamp((-1.4, -2.4, 2.6), 90, "bfe8ff", 1.2, (0, 0, 1.2))
    m = glow("ff8fc0", 1.2)
    c = r.data.bones["Spine2"].head_local
    top = r.data.bones["Neck"].head_local.z
    lungs = []
    for i in (-1, 1):
        o = obj(None, V((i * 0.072, c.y - 0.02, top - 0.07)), x.mount("Spine2"))
        a = smooth_(ball((0, 0, -0.1), (0.1, 0.09, 0.22), m, o))
        smooth_(ball((i * 0.008, 0, -0.16), (0.115, 0.095, 0.14), m, o))
        lungs.append(o)
    rng = random.Random(4)
    bm = clear("d9f4ff", 0.6, 0.1, 0.7)
    bubs = [(ball((0, 0, 0), (1, 1, 1), bm), rng.random(), rng.uniform(-1, 1), rng.uniform(0.012, 0.04)) for _ in range(46)]

    def go(t, u, n):
        k = smooth(u, 0.05, 0.85)
        afloat(r, (0.0, 0, 1.32 + 0.02 * sin(t * 3)), 12, 14 * sin(t * 1.2), 5 * sin(t * 2), t, 0.8 * (1 - k))
        look(r, -14 + 22 * k, 10 * k, 0)
        for s, i in sides:
            point(r, s + "Arm", (i * 0.75, -0.25, 0.3 * (1 - k) - 0.1))
            point(r, s + "ForeArm", (i * 0.4, -0.35, 0.7 * (1 - k) + 0.1))
        update()
        x.beat(t, mix(150, 60, k), 0.25, 1 - 0.75 * k)
        for o in lungs:
            o.scale = (1.08 - 0.5 * k, 1.05 - 0.4 * k, 1.05 - 0.38 * k)
        set_glow(m, tuple(np.array(col("ff8fc0")) * (1 - k) + np.array(col("3a2450")) * k), 1.2 - 0.6 * k)
        lip = mouth(r, (0, -0.03, 0))
        for o, a, d, s in bubs:
            q = (t * 1.1 + a) % 1
            o.location = lip + V((0.12 * d * q, -0.05, 0.1 * d + 1.0 * q))
            g = s * (0.4 + q) * (1 if a > k * 0.95 else 0)
            o.scale = (g + 1e-4,) * 3
        cam((0.2 - 0.2 * u, -2.35 + 0.35 * u, 1.45), (0, 0, 1.36), 38, 4 - 6 * u, 0.0025)

    return go


def ahead(n):
    """Seat map from above. Rows light up toward the front door, then the back one."""
    studio("16283a", "1f3a52")
    rows, step, base = 11, 0.31, 1.62
    mine = 6
    hull = [(0.86 * cos(a), 2.0 + 0.8 * sin(a)) for a in np.linspace(0, pi, 25)] + [(0.86 * cos(a), -2.15 + 0.5 * sin(a)) for a in np.linspace(pi, 2 * pi, 25)]
    mesh((0, 0, 0.004), [(x, y, 0) for x, y in hull], [tuple(range(50))], mat("22384c", 0.5))
    off, gold = mat("6f9cc8", 0.5), mat("ffa200", 0.4, light=1.0)
    seats = {}
    for j in range(rows):
        y = base - j * step
        for x in (-0.62, -0.42, -0.22, 0.22, 0.42, 0.62):
            me = j == mine and x == 0.22
            m = gold if me else off
            box((x, y, 0.06), (0.17, 0.17, 0.1), m, 0.03)
            box((x, y - 0.09, 0.12), (0.17, 0.05, 0.2), m, 0.02)
    doors = []
    g = glow("35e06a", 1.2)
    for y in (base + 0.42, base - rows * step - 0.1):
        for i in (-1, 1):
            box((i * 0.86, y, 0.09), (0.07, 0.24, 0.16), g, 0.02)
        q = label("EXIT", (0, y, 0.02), 0.2, g)
        q.rotation_euler = (0, 0, 0)
        doors.append(q)
    nums = []
    Y_ = glow("ffd020", 1.1)
    for k in range(1, 7):
        nums.append((label(str(k), (0.0, base - (mine - k) * step - 0.03, 0.2), 0.34, Y_), 0, k))
    for k in range(1, 5):
        nums.append((label(str(k), (0.0, base - (mine + k) * step - 0.03, 0.2), 0.34, Y_), 1, k))
    for o, _, _ in nums:
        o.rotation_euler = (rad(25), 0, 0)

    def go(t, u, n):
        a, b = when(7, "front") - 0.25, when(7, "behind") - 0.05
        for o, back, k in nums:
            s = smooth(t, (b if back else a) + 0.085 * k, (b if back else a) + 0.085 * k + 0.12)
            o.scale = (s * (1 + 0.6 * sin(pi * s)) + 1e-4,) * 3
        cam((0.12 - 0.12 * u, -2.9, 4.5 - 0.15 * u), (0, -0.55, 0), 39, 0, 0.0006)

    return go


def hips(n):
    """The belt sits on the pelvis, not on the belly."""
    scan()
    m, v = hero(False)
    x = XRay(m, h="5fe0b0")
    pel = glow("d7ecf5", 0.5)
    for o in x.pelvis:
        for s in o.material_slots:
            s.link = "OBJECT"
            s.material = pel
    root, strap, buckle, flap = lap_belt(0, 0, 1.12)
    web = glow("ffb400", 1.0)
    strap.data.materials.clear()
    strap.data.materials.append(web)
    lamp((-1.2, -2.0, 1.8), 80, "d8f4ff", 1.0, (0, 0, 0.7))
    box((0, 0.14, 0.24), (0.7, 0.6, 0.46), glow("14506a", 0.9), 0.05)

    def go(t, u, n):
        sit(m, (0, 0, 0), 0, 0.47, 2 + 8 * smooth(t, when(8, "take"), when(8, "hit") + 0.1), fwd=0.4)
        look(m, 6)
        update()
        for s, i in sides:
            k = knee(m, s).lerp(joint(m, s + "UpLeg"), 0.05) + V((0, 0, 0.115))
            contact(m, s, k, at(m, (i * 0.62, 0, 0.88)), to(m, (-i * 0.12, -1, -0.02)), (0, 0, -1), 10)
        update()
        x.beat(t, 80)
        g = smooth(t, when(8, "bone") - 0.1, when(8, "bone") + 0.12)
        a, b = np.array(col("d7ecf5")), np.array(col("2cf07a"))
        set_glow(pel, tuple(a + (b - a) * g), 0.5 + 0.7 * g + 0.35 * g * sin(t * 16))
        e = smooth(t, when(8, "take") - 0.05, when(8, "take") + 0.2)
        cam((0.35 - 0.2 * u, -2.0 + 0.1 * u, 1.06), (0, 0, 0.78), 41, 0, 0.001 + 0.008 * e * (1 - u))

    return go


def swim(n):
    """Out of the plane, afloat, breath showing."""
    sea_sky("day", 0.7)
    sea = ocean("0d4258", chop=0.06, foam=False)
    m, v = hero()
    rf = obj(None, (2.1, 6.8, 0.0))
    raft(rf)
    lamp((-0.8, -1.8, 1.5), 34, "ffe8cc", 0.8, (0, 0, 0.35))
    ring = [disc(0.965, 1.0, "bfe6f2", 0.35, 0.0) for _ in range(3)]
    flat = [[tuple(p.co) for p in o.data.vertices] for o in ring]

    def go(t, u, n):
        sea(t, (0.12 * t, 0))
        z = sea.height(0.12 * t, 0, t)
        bob = z + 0.02 * sin(t * 2.6)
        v.fill(1)
        afloat(m, (0, 0, bob - 0.02), 4, 10 - 8 * u, 3 * sin(t * 2), t, 0.5)
        look(m, -6, 0, 26 * sin((t - SHOTS[n][0]) * 2.0))
        face(m, t, Focus=0.6, Pain=0.25, OpenMouth=0.14)
        update()
        for s, i in sides:
            w = sin(t * 4 + i)
            contact(m, s, V((i * (0.52 + 0.05 * w), -0.3 - 0.08 * cos(t * 4 + i), bob + 0.06)), V((i * 0.75, 0.15, bob - 0.1)), V((i * 0.5, -0.85, 0.05)), V((0, 0, -1)), 8)
        top = BVHTree.FromPolygons([p.co for p in sea.obj.data.vertices], [tuple(f.vertices) for f in sea.obj.data.polygons])
        for k, o in enumerate(ring):
            # Drape each ripple over the waves, or the swell cuts it in half.
            q = (t * 0.7 + k / 3) % 1
            w = 0.35 + 0.55 * q
            for p, (x, y, _) in zip(o.data.vertices, flat[k]):
                hit = top.ray_cast(V((x * w, y * w, 5)), V((0, 0, -1)))[0]
                p.co = (x * w, y * w, hit.z + 0.012)
            o.data.update()
            o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.4 * (1 - q)
        rf.location.z = sea.height(2.1 + 0.12 * t, 6.8, t) + 0.02
        cam((0.4 - 0.25 * u, -2.7 + 0.25 * u, 0.62), (0.05, 0, 0.34), 35, 3 * sin(t * 1.8), 0.004)

    return go


def cold(n):
    """Warm blood pulls back from arms and legs; they stop working first."""
    scan("071a35", "15406a")
    m, v = hero()
    x = XRay(m, h="7fb8ff")
    ghost_vest(v, rim=0.6)
    v.fill(1)
    v.hide()
    lamp((-1.4, -2.4, 2.6), 90, "bfe8ff", 1.2, (0, 0, 1.2))
    warm = [Flow("ff2a10", 0.011, 9, 0.028, vein="24406e", k=1.0) for _ in range(4)]
    ice = glow("d7ecf5", 0.45)
    x.tint([s + p for s in ("Left", "Right") for p in ("Arm", "ForeArm", "Hand", "UpLeg", "Leg")], ice)
    box((0, -0.02, 1.72), (6, 0.02, 0.012), glow("9fe0ff", 1.2))
    rng = random.Random(2)
    flakes = [(box((0, 0, 0), (0.035, 0.012, 0.035), glow("dff2ff", 1.2), 0.004), rng.uniform(-0.75, 0.75), rng.uniform(0.1, 1.7), rng.random()) for _ in range(34)]

    def go(t, u, n):
        k = smooth(t, SHOTS[n][0] + 0.25, when(11, "minutes") + 0.1)
        afloat(m, (0, 0, 1.4 + 0.012 * sin(t * 2.4)), 0, 10, 0, t, 0.7 * (1 - k))
        look(m, 4 * k + 1.2 * k * sin(t * 40), 0, 0)
        for s, i in sides:
            point(m, s + "Arm", (i * (0.8 - 0.3 * k), -0.3, -0.35 - 0.5 * k))
            point(m, s + "ForeArm", (i * 0.5 * (1 - k), -0.5, 0.35 * (1 - k) - 0.6 * k))
            curl(m, s, 10 + 45 * k)
        update()
        x.beat(t, mix(120, 66, k), 0.2)
        c = x.chest()
        hip = joint(m, "Hips")
        for f, p in zip(warm, [[c, joint(m, s + "Arm"), joint(m, s + "ForeArm"), joint(m, s + "Hand")] for s, _ in sides] + [[c, hip + V((0, 0, 0.1)), joint(m, s + "UpLeg"), joint(m, s + "Leg"), joint(m, s + "Foot")] for s, _ in sides]):
            f.go(t, p, mix(1.0, 0.2, k), 0.9 - 0.5 * k)
        a, b = np.array(col("d7ecf5")), np.array(col("2f7dff"))
        set_glow(ice, tuple(a + (b - a) * k), 0.45 + 0.5 * k)
        for o, fx, fz, q in flakes:
            o.location = (fx + 0.03 * sin(t * 2 + 9 * q), -0.5 - 0.3 * q, fz + 0.02 * sin(t * 3 + 5 * q))
            o.rotation_euler = (0, pi / 4 + t * (q - 0.5), 0)
            s = smooth(k, q * 0.8, q * 0.8 + 0.2)
            o.scale = (s + 1e-4,) * 3
        cam((0.3 - 0.25 * u, -2.9 + 0.35 * u, 1.2), (0, 0, 1.06), 38, 0, 0.0012)

    return go


NEW = {"under": under, "air": air, "ahead": ahead, "hips": hips, "swim": swim, "cold": cold}
SCANS = {"under", "air", "hips", "cold"}
