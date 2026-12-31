"""Pictures for DIT-005. Each scene function returns animate(t, u, name)."""

from script import *
from jet import *
from natural import Natural

UNDER = (1.42, 0.95)


def traveller(vest=True, mask=False):
    """The window dozer: blue suit, red tie, sandy hair, no glasses."""
    r = cast("npc_man")
    dye(r, ["Outerwear"], "5a6fa8")
    dye(r, ["Lapel"], "42548a")
    dye(r, ["Slacks"], "3a4258")
    dye(r, ["Loose blue silk"], "c23a2c")
    for name in ("Hair roots", "Brows"):
        dye(r, [name], "5a4023")
    dye_hair(r, "8a6536")
    for o in r.children:
        if o.get("part", "").split(".")[0] in ("Glasses", "Bridge", "Temple"):
            o.hide_render = True
    tuck_boots(r)
    v = Vest(r) if vest else None
    return r, squint(r), v


def hero(vest=True):
    m = cast("mike")
    return m, Vest(m) if vest else None


def attendant(vest=True):
    w, lids = companion()
    dye(w, ["Outerwear"], "1f6f78")
    dye(w, ["Lapel"], "144e55")
    tuck_boots(w)
    return w, lids, Vest(w) if vest else None


def afloat(r, chest, pitch=0, yaw=0, roll=0, t=0, kick=1.0):
    """Loose in the water. chest is the world position of Spine2; pitch tips the feet back."""
    rig.pose(r, "rest")
    q = Q((0, 0, 1), rad(yaw)) @ Q((0, 1, 0), rad(roll)) @ Q((1, 0, 0), rad(pitch))
    r.rotation_euler = q.to_euler()
    b = r.data.bones["Spine2"].head_local
    r.location = V(chest) - q @ b
    for s, i in sides:
        w = sin(t * 7 + (1.6 if i > 0 else 0)) * kick
        point(r, s + "UpLeg", (i * 0.14, -0.22 - 0.3 * w, -1))
        point(r, s + "Leg", (i * 0.12, 0.42 + 0.25 * w, -1))
        absolute(r, s + "Foot", xyz(38, 0, i * 8))


def claw(r, t, i, s, k=1.0, z=2.09):
    """Palm slapping along the ceiling."""
    p = joint(r, s + "Arm") + V((i * (0.17 + 0.05 * sin(t * 9 + i)), -0.24 + 0.09 * sin(t * 13 + 2 * i), 0))
    p.z = z - 0.02 - 0.05 * max(0, sin(t * 13 + 2 * i))
    contact(r, s, p, joint(r, s + "Arm") + V((i * 0.5, -0.1, -0.12)), V((i * 0.25, -1, 0.12)), V((0, 0, 1)), 14)


def pull(r, v, s, k, drop=0.11, out=0.0):
    """Hand on the red tab; k draws it down and away."""
    i = {"Left": 1, "Right": -1}[s]
    o = v.tabs[s]
    if "z0" not in o:
        o["z0"] = o.location.z
    o.location.z = o["z0"] - drop * k
    o.location.y -= out * k  # fill() has just reset it
    p = v.tab(s) + to(r, (0, -0.01, 0))
    contact(r, s, p, at(r, (i * 0.62, 0.02, 1.02)), to(r, (-i * 0.75, 0.12, -0.45)), to(r, (0, 1, 0.05)), 62)


# ---------------------------------------------------------------- the man inside


def rising(n):
    """Water, a full vest and the ceiling."""
    cabin(range(0, 6), power=0.55, dark=n != "pop", outside="1d6f8f", bins_open=((1, 1),))
    r, lids, v = traveller()
    bub = bubbles(70 if n != "pop" else 24, seed=5, box_=((-1.1, 1.1), (-0.3, 2.6), (0.1, 2.0)))
    level = surface(a=0.55) if n == "pop" else None
    if n == "pop":
        lamp((0.9, -1.5, 1.7), 30, "ffdcae", 0.7, (0, 0.8, 1.3))
    else:
        blue_room(1.5)
    # Loose things drift about him.
    drift = [box((0, 0, 0), (0.4, 0.2, 0.28), mat("8a3b2a", 0.6), 0.04), box((0, 0, 0), (0.3, 0.02, 0.2), mat("f1efe6", 0.7), 0.004), box((0, 0, 0), (0.22, 0.1, 0.3), mat("c9ccd0", 0.8), 0.045)]

    def go(t, u, n):
        for k, o in enumerate(drift):
            o.location = ((-0.75, 0.72, 0.55)[k] + 0.05 * sin(t * 2 + k), (1.0, 0.5, 1.7)[k], (0.95 if n == "pop" else (0.9, 1.35, 1.7)[k]) + 0.04 * sin(t * 3 + 2 * k))
            o.rotation_euler = (0.4 * sin(t * 1.3 + k), 0.5 + 0.3 * sin(t + k), t * 0.5 + k)
        if n == "pop":
            z = 0.8 + 0.22 * u
            level(z, t, 0.04)
            bub(t, z)
            k = smooth(u, 0.36, 0.62)
            lids.value = -0.8
            body(r, (0, 0.8 - 0.1 * u, 0.06 * k), 2 + 11 * sin(t * 13), 0.05 + 0.05 * abs(sin(t * 8)), 4 + 5 * sin(t * 10), 13 * sin(t * 13 + 0.6))
            look(r, 16 - 24 * k, 9 * sin(t * 16), 26 * sin(t * 14))
            face(r, t, Fear=1, OpenMouth=0.3 + 0.35 * k, Focus=0.2)
            shrug(r, Left=0.3 + 0.5 * k, Right=0.3 + 0.5 * k)
            v.fill(k)
            pull(r, v, "Right", smooth(u, 0.16, 0.36))
            q = smooth(u, 0.1, 0.4)
            contact(r, "Left", at(r, (0.46 + 0.1 * sin(t * 15), -0.3 - 0.1 * sin(t * 15 + 1.2), 1.24 + 0.27 * sin(t * 15 + 2.2))), at(r, (0.7, 0.05, 1.0)), to(r, (0.4, -0.5, 0.75)), to(r, (0, -1, 0)), 12)
            cam((0.12 - 0.16 * u, -1.75 + 0.3 * u, 1.44), (0, 0.8, 1.38), 31, -4 + 8 * u, 0.014)
            return
        v.fill(1)
        bub(t)
        top = 1.66
        if n in ("pinned", "ceiling"):
            rise = smooth(u, 0, 0.42) if n == "ceiling" else smooth(u, -0.3, 0.3)
            z = mix(1.2, top, rise)
            afloat(r, (0.03 * sin(t * 5), 1.05, z), 34 * rise + 4 * sin(t * 5), 4 * sin(t * 6), 5 * sin(t * 4), t, 1.0)
            look(r, -6 + 9 * sin(t * 11), 11 * sin(t * 12), 24 * sin(t * 10))
            lids.value = -0.8
            face(r, t, Fear=1, OpenMouth=0.12, Pain=0.3)
            update()
            for s, i in sides:
                if rise > 0.5:
                    claw(r, t, i, s)
                else:
                    contact(r, s, at(r, (i * 0.55, -0.25, 1.55 + 0.1 * sin(t * 12 + i))), at(r, (i * 0.7, 0.1, 1.2)), to(r, (i * 0.5, -0.3, 0.8)), to(r, (0, -1, 0.1)), 10)
        elif n == "cant":
            # Kicks down toward the door, the vest drags him straight back.
            k = sin(pi * clamp(u / 0.75)) * 0.24
            afloat(r, (0.02 * sin(t * 6), 1.0, top - k), 30 - 70 * k, 10, 4 * sin(t * 5), t, 1.6)
            look(r, 6, 5 * sin(t * 8), 20)
            lids.value = -0.7
            face(r, t, Fear=1, Pain=0.5, OpenMouth=0.1)
            update()
            for s, i in sides:
                contact(r, s, at(r, (i * 0.3 + 0.1, -0.52 - 0.06 * sin(t * 10 + i), 1.1 + 0.12 * sin(t * 10 + 2 * i))), at(r, (i * 0.7, -0.1, 1.2)), to(r, (0.1, -1, -0.4)), to(r, (0, -0.2, -1)), 8)
        else:
            k = smooth(u, 0, 0.35)
            afloat(r, (0.02, 1.05, top + 0.012 * sin(t * 3)), 26, 3 * sin(t * 2), 4 * sin(t * 1.7), t, 0.12 * (1 - k))
            look(r, 8 * k, 14 * k, 5)
            lids.value = mix(-0.4, 1.6, k)
            face(r, t, OpenMouth=0.1, Pain=0.1)
            for s, i in sides:
                point(r, s + "Arm", (i * (0.75 - 0.1 * k), -0.25, -0.35 * k + 0.25 * (1 - k)))
                point(r, s + "ForeArm", (i * 0.45, -0.3, -0.75 * k + 0.5 * (1 - k)))
                curl(r, s, 24)
        if n == "limp":
            cam((0.4 - 0.3 * u, -0.95 + 0.1 * u, 1.62), (0, 0.95, 1.5), 25, 5 - 5 * u, 0.002)
        elif n == "pinned":
            cam((-0.45 + 0.25 * u, -0.95 + 0.1 * u, 1.6), (0, 0.95, 1.52), 25, -8 + 6 * u, 0.006)
        elif n == "cant":
            cam((0.6 - 0.1 * u, -0.95, 1.55), (0, 0.9, 1.45), 25, 3, 0.004)
        else:
            cam((-0.55 + 0.2 * u, -1.1 + 0.15 * u, 1.45 + 0.1 * u), (0, 0.95, 1.46), 25, -5 + 4 * u, 0.003)

    return go


def snooze(n):
    """Row 22, aisle seat, mask on, while the demo goes unwatched. Then the vest."""
    y0, y1 = cabin(range(0, 6), power=0.95 if n == "sleep" else 0.7, bins_open=((1, 0),) if n == "bag" else ())
    r, lids, v = traveller(n != "sleep")
    x = 0.48
    if n == "tab":  # sitting folds the hem away: bring the tabs up where they show
        for o in v.tabs.values():
            o.location += V((0, -0.05, 0.13))
    if n == "bag":
        v.strap.hide_render = True
    if n == "sleep":
        w, wl, wv = attendant()
        q = Fit(r)
        eye = r.data.bones["LeftEye"].head_local
        mount = q.mount("Head")
        pts = []
        for a in np.linspace(-1.15, 1.15, 13):
            d = V((sin(a), -cos(a), 0))
            c = V((0, eye.y + 0.06, eye.z))
            pts.append(c + d * max(q.surface(c + V((0, 0, h)), d, True, 0.2) + 0.014 for h in (-0.02, 0, 0.02)))
        vs = [p + V((0, 0, h * (1 - 0.35 * abs(k - 6) / 6 * (1 if h > 0 else 0.6)))) for k, p in enumerate(pts) for h in (-0.028, 0.03)]
        smooth_(mesh((0, 0, 0), vs, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(12)], mat("5a2f8f", 0.7), mount))
        for i in (-1, 1):
            z = label("z", (i * 0.032, eye.y - 0.054, eye.z), 0.03, mat("f2e9ff", 0.5), mount)
        pillow = pipe([(0.1 * cos(a), 0.1 * sin(a) + 0.005, 0) for a in np.linspace(-0.9, pi + 0.9, 9)], 0.05, mat("8f98a3", 0.9), q.mount("Neck"))
        pillow.location = (0, q.B["Neck"].y, q.B["Neck"].z + 0.035)
    if n == "bag":
        case = box((0, 0, 0), (0.5, 0.24, 0.34), mat("b5432e", 0.4), 0.05)
        box((0, -0.125, 0), (0.4, 0.012, 0.018), mat("7f2c1d", 0.4), 0.004, case)
        rod((-0.09, -0.13, 0.1), (0.09, -0.13, 0.1), 0.012, mat("22282e", 0.5), case)

    def go(t, u, n):
        if n == "sleep":
            sit(r, (x, 0.02, 0), 0, 0.47, 0, fwd=0.42)
            nod = 3 * sin(t * 2.2)
            look(r, 14 + nod, 17, 4)
            lids.value = 1.6
            face(r, t, OpenMouth=0.32 + 0.08 * sin(t * 2.2))
            update()
            for s, i in sides:
                contact(r, s, at(r, (i * 0.05, -0.2 - 0.02 * i, 1.0)), at(r, (i * 0.5, 0.05, 1.0)), to(r, (-i * 0.95, -0.15, -0.1)), to(r, (0, 1, -0.2)), 20)
            body(w, (-0.02, 0.95, 0), 0, 0, 0, 3 * sin(t * 2))
            look(w, 2, 0, 8 * sin(t * 1.5))
            face(w, t, Smile=0.35)
            wl.value = 0
            wv.fill(0)
            for s, i in sides:
                p = at(w, (i * (0.17 + 0.03 * sin(t * 3)), -0.24, 1.2 + 0.02 * sin(t * 3)))
                contact(w, s, p, at(w, (i * 0.6, 0, 1.05)), to(w, (-i * 0.8, 0, 0.4)), to(w, (0, 1, 0)), 40)
            cam((0.02 + 0.1 * u, -1.75 + 0.18 * u, 1.38), (0.23, 0.15, 1.13), 27, 0, 0.001)
        elif n == "tab":
            k = smooth(t, when(5, "blows") - 0.05, when(5, "blows") + 0.3)
            sit(r, (x, 0.02, 0), 0, 0.47, 4, fwd=0.42)
            shake = 1.2 * sin(t * 31)
            look(r, 14 - 20 * k + shake, 4 * k, -4)
            lids.value = mix(-0.4, -0.9, k)
            face(r, t, Fear=0.8, OpenMouth=0.12 + 0.4 * k)
            shrug(r, Left=0.7 * k, Right=0.7 * k)
            v.fill(k + 0.06 * sin(pi * clamp((u - 0.5) * 3)) * k)
            pull(r, v, "Right", smooth(t, when(5, "tab") - 0.15, when(5, "tab") + 0.2), 0.03, 0.1)
            contact(r, "Left", at(r, (0.3 + 0.1 * k, -0.22, 0.98 + 0.16 * k)), at(r, (0.62, 0.05, 0.95)), to(r, (0.1, -0.8, 0.55)), to(r, (0, -0.3, -1)), 14)
            cam((0.3 - 0.08 * u, -1.42 + 0.14 * u, 1.3), (x, 0, 1.12), 32, 1.5 * sin(t * 9), 0.004)
        else:
            k = smooth(u, 0.05, 0.55)
            v.fill(1)
            yaw = 62
            body(r, (0.2, 0.0, 0), yaw, 0.06 * (1 - k), 5, 0, 0.17)
            look(r, -18, 0, 6)
            lids.value = -0.4
            face(r, t, Fear=0.6, Focus=0.6, OpenMouth=0.2)
            shrug(r, Left=0.9 * k, Right=0.9 * k)
            c = V((0.86 - 0.22 * smooth(u, 0.5, 1), -0.0, 1.86 + 0.012 * sin(t * 20)))
            case.location = c
            case.rotation_euler = (0.03 * sin(t * 23), 0.12 * smooth(u, 0.5, 1), pi / 2 + pi)
            update()
            for s, dy in (("Left", 0.21), ("Right", -0.21)):
                i = 1 if s == "Left" else -1
                p = c + V((-0.1, dy if True else 0, -0.12))
                q = joint(r, s + "Arm") + V((0.12, dy * 0.6, 0.1))
                contact(r, s, q.lerp(p, k), joint(r, s + "Arm") + V((-0.1, dy * 2.0, -0.35)), V((0.85, 0, 0.5)), V((0.1, -dy * 4, 0.2)), 26)
            cam((-0.95 + 0.1 * u, -1.55, 1.42), (0.3, 0.02, 1.4), 25, 3 * sin(t * 8), 0.006)

    return go


def flooding(n):
    """The aisle turns into a river."""
    cabin(range(0, 7), power=0.5, outside="3c88a8", bins_open=((-1, 1), (1, 3)))
    level = surface("2f86a6", 0.62, 1.0, 7)
    foam = sprites(230, "dff1f6", 4, 0.72, 0.6)
    drops = []
    white = mat("e6f7fb", 0.15, light=0.25)
    rng = random.Random(8)
    for _ in range(150):
        o = smooth_(ball((0, 0, 0), (1, 1, 1), white))
        drops.append((o, rng.uniform(-1, 1), rng.random(), rng.uniform(0.4, 1.3), rng.uniform(0.004, 0.013)))
    bags = [box((0, 0, 0), d, mat(c, 0.6), 0.04) for d, c in (((0.4, 0.22, 0.3), "8a3b2a"), ((0.34, 0.2, 0.42), "2f5f4a"), ((0.24, 0.12, 0.34), "c9ccd0"), ((0.3, 0.02, 0.2), "f1efe6"))]
    lamp((0.2, -1.2, 1.9), 40, "bfe6ff", 0.8, (0, 1.5, 0.4))
    exit_sign((0, 5.75, 1.85), None, 0, 1.5)

    def go(t, u, n):
        z = 0.15 + 0.75 * u
        level(z, t * 1.6, 0.08)
        front = mix(4.6, -0.8, smooth(u, 0, 0.75))
        for o, d, a in foam:
            # A low, broken crest: tight at the leading edge, thin streaks left behind it.
            back = abs(d.y) * (0.16 if a < 0.7 else 1.1)
            crest = 0.13 * math.exp(-back * 5) * abs(sin(t * 8 + a * 12))
            o.location = (d.x * 0.5, front + back + 0.05 * sin(t * 12 + a * 9), z + 0.01 + crest)
            s = 0.025 + 0.055 * ((a * 7) % 1)
            o.scale = (s, s * 0.7, s)
        for o, x, a, v, r in drops:
            q = (t * 1.9 + a) % 1
            o.location = (x * 0.6 * (1 + 0.3 * q), front + 0.15 - 0.55 * q * v, z + 0.04 + (1.7 * q - 1.9 * q * q) * 0.42 * v)
            o.scale = (r, r * 1.5, r)
        for k, o in enumerate(bags):
            y = 4.4 - 4.6 * smooth(u, 0.05 * k, 0.8 + 0.06 * k) + 0.5 * k
            o.location = ((-0.14, 0.16, -0.05, 0.2)[k], y, z + 0.06 + 0.03 * sin(t * 6 + k))
            o.rotation_euler = (0.5 * sin(t * 4 + k), 0.4 * cos(t * 3 + k), t * 1.6 + k)
        cam((0.05, -1.35, 1.42 + 0.1 * u), (0, 2.2, 0.95), 24, 7 * sin(t * 5), 0.012)
        aim(foam)

    return go


def way_out(n):
    """What he can see: a bright doorway, a room's length below him."""
    cabin(range(-3, 4), dark=True, outside="1d6f8f")
    blue_room(0.9)
    o = obj(None, (0, 3.7, 0))
    box((0, 0.02, 0.92), (0.96, 0.05, 1.86), mat("f0f4f2", 0.5), 0.1, o)
    box((0, -0.012, 0.92), (0.78, 0.03, 1.68), mat("bdf3ff", 0.4, light=4.5), 0.08, o)
    exit_sign((0, -0.05, 1.98), o, 0, 1.25)
    lamp((0, 3.3, 1.0), 60, "b9f2ff", 0.7, (0, 0, 1.0))
    bub = bubbles(60, seed=9, box_=((-0.9, 0.9), (0.2, 3.8), (0.1, 2.0)))
    r, lids, v = traveller()

    def go(t, u, n):
        bub(t)
        v.fill(1)
        k = 1 - abs(2 * u - 1)
        v.hide()
        afloat(r, (-0.05, -2.5, 1.48), -4, 180, 0, t)
        update()
        # Over his shoulder: one hand strains toward the light.
        contact(r, "Right", V((0.17 + 0.02 * sin(t * 6), -1.8 - 0.04 * sin(t * 9), 1.64)), V((0.7, -2.2, 1.4)), V((-0.1, 1, -0.25)), V((0, -0.2, -1)), 6)
        cam((-0.05 + 0.03 * sin(t * 3), -2.08, 1.95), (0, 3.2, 0.98), 25, 3 * sin(t * 3), 0.003)

    return go


def left_mask(n):
    """Still water, his sleep mask, his boarding pass."""
    cabin(range(1, 7), dark=True, outside="16475a")
    level = surface("1f6780", 0.8, 0.5, 4)
    lamp((0.5, -0.6, 2.0), 34, "9fe0ff", 0.6, (0, 0.9, 1.0))
    lamp((-0.9, 0.4, 1.9), 16, "ffd8a0", 0.5, (0, 0.9, 1.0))
    root = obj(None, (0, 0.85, 0))
    vs = []
    for k in range(15):
        a = -1 + 2 * k / 14
        h = 0.052 * (1 - 0.35 * a * a) * (1 - 0.45 * math.exp(-(a * 7) ** 2))
        vs += [(a * 0.125, -h, 0.02 * (1 - a * a)), (a * 0.125, h * 0.92, 0.02 * (1 - a * a))]
    m = mesh((0, 0, 0), vs, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(14)], mat("6a37a6", 0.7, light=0.06), root)
    smooth_(m)
    s = m.modifiers.new("thick", "SOLIDIFY")
    s.thickness = 0.012
    for i in (-1, 1):
        q = label("z", (i * 0.055, -0.004, 0.034), 0.05, mat("f2e9ff", 0.5, light=0.3), root)
        q.rotation_euler = (0, 0, 0)
    pipe([(-0.12, 0.0, 0.0), (-0.19, 0.12, 0.0), (-0.02, 0.2, 0.004), (0.17, 0.13, 0), (0.12, 0, 0)], 0.006, mat("2c1745", 0.7), root)
    p = obj(None, (0, 0, 0))
    box((0, 0, 0), (0.3, 0.125, 0.004), mat("f4f1e6", 0.6, light=0.05), 0.001, p)
    box((0, 0.047, 0.003), (0.3, 0.03, 0.002), mat(TEAL, 0.5), 0, p)
    for a, h, y in (("22C", 0.045, -0.006), ("BOARDING PASS", 0.017, 0.047)):
        q = label(a, (-0.03, y, 0.0045), h, mat("1b2733" if h > 0.02 else "ffffff", 0.5), p)
        q.rotation_euler = (0, 0, 0)

    def go(t, u, n):
        z = 1.0
        level(z, t * 0.35, 0.012)
        root.location = (-0.03, 0.8, z + 0.012 + 0.006 * sin(t * 1.6))
        root.rotation_euler = (0.05 * sin(t * 1.4), 0.05 * cos(t * 1.2), 0.25 + 0.05 * (t - SHOTS[n][0]))
        p.location = (0.16, 1.12 + 0.02 * u, z + 0.016 + 0.005 * sin(t * 1.9))
        p.rotation_euler = (0.04 * cos(t), 0.05 * sin(t * 1.5), -0.35 + 0.03 * sin(t))
        cam((0.04, 0.05 + 0.08 * u, 1.62), (0.03, 0.92, 1.0), 34, 0, 0.0008)

    return go


# ---------------------------------------------------------------- outside the plane


def flight(n):
    """Both engines quit; the sea comes up; the splash."""
    sea_sky("storm" if n != "engines" else "day")
    r, pods = airliner()
    smoke = sprites(60, "6a7078", 6, 1.0, 0.6) if n == "engines" else sprites(150, "eef7fa", 6, 0.95, 0.8) if n == "impact" else []
    if n != "engines":
        sea = ocean(chop=0.1)

    def go(t, u, n):
        if n == "engines":
            r.location = (0, 0, 0)
            r.rotation_euler = (rad(6), rad(3 + 3 * u), 0)
            spin = 40 * (1 - smooth(u, 0.1, 0.9)) ** 2
            for e, fan in pods:
                fan.rotation_euler.x = -6 * (1 - (1 - u) ** 3)
            update()
            for k, (o, d, a) in enumerate(smoke):
                e = pods[0 if k % 4 else 1][0]
                q = ((t * 2.4 + a * 1.0) % 1.0) * smooth(u, 0.05, 0.3)
                p = e.matrix_world @ V((0.42 + 2.6 * q, 0.03 * d.y * (1 + 5 * q), 0.03 * d.z * (1 + 5 * q) + 0.18 * q))
                o.location = p
                s = 0.09 + 0.6 * q
                o.scale = (s, s, s) if q > 0.02 else (0.001,) * 3
            cam((-2.75 + 0.25 * u, -3.3, 0.25), (0.15, -0.7, -0.12), 34, -5 + 4 * u, 0.006)
            aim(smoke)
        elif n == "sea":
            v = t * 9
            sea(t, (-v, 0))
            z = 4.4 - 2.2 * u
            r.location = (0, 0, z)
            r.rotation_euler = (rad(4 * sin(t * 3)), rad(5), 0)
            cam((-7.6 + 0.6 * u, -3.0, z + 1.5), (-0.4, 0.1, z - 0.7), 33, 4 * sin(t * 2.2), 0.01)
        else:
            sea(t, (-t * (6 - 4 * u), 0))
            z = 0.55 - 0.28 * smooth(u, 0, 0.3)
            r.location = (0, 0, z)
            r.rotation_euler = (rad(3 * sin(t * 9)), rad(7 - 8 * smooth(u, 0.1, 0.6)), 0)
            for k, (o, d, a) in enumerate(smoke):
                i = 1 if k % 2 else -1
                q = clamp(u * 1.35 - 0.12 * a)
                f = (k * 0.618) % 1
                x = -1.6 + 3.8 * f + 1.2 * q
                hi = (0.55 + 0.75 * abs(d.z)) * (0.35 + 0.65 * sin(pi * min(1, f + 0.15)))
                o.location = (x, i * (0.42 + 1.7 * q * (0.35 + 0.5 * abs(d.y))), 0.02 + hi * 4 * q * (1 - 0.72 * q) * 0.8)
                s = (0.1 + 0.42 * q) * (0.5 + 0.7 * a)
                o.scale = (s, s, s) if q > 0.01 else (0.001,) * 3
            cam((-7.4 + 0.5 * u, -4.2 + 0.3 * u, 1.7), (-0.2, 0, 0.55), 33, -6 + 8 * u, 0.03 * (1 - u) + 0.004)
            aim(smoke)

    return go


# ---------------------------------------------------------------- diagrams


def doll(par, h="e9e2d2"):
    """Jointless wooden figure, 1.6 tall, facing +X. Limbs trail loosely."""
    m = mat(h, 0.45)
    ball((0, 0, 1.44), (0.24, 0.22, 0.26), m, par)
    ball((0, 0, 1.06), (0.24, 0.32, 0.5), m, par)
    ball((0, 0, 0.8), (0.22, 0.28, 0.22), m, par)
    limbs = []
    for i in (-1, 1):
        for z, L, r in ((1.22, 0.56, 0.05), (0.76, 0.74, 0.066)):
            o = obj(None, (0, i * (0.17 if z > 1 else 0.08), z), par)
            rod((0, 0, 0), (0, 0, -L), r, m, o)
            ball((0, 0, 0), (r * 2.05,) * 3, m, o)
            ball((0.02, 0, -L), (r * 2.6, r * 2.1, r * 2.1), m, o)
            limbs.append((o, z > 1, i))
    return limbs


def cutaway(n):
    """Side section of the cabin: water comes in, the vest goes up, the door stays down."""
    studio("243f58", "2b4a63")
    wall = mat("e3e8ea", 0.5)
    box((0, 0.7, 1.12), (3.0, 0.05, 2.3), mat("b9c6cc", 0.6))
    for x in (-0.95, -0.35, 0.25):
        box((x, 0.665, 1.25), (0.24, 0.03, 0.34), mat("8fd0ea", 0.4, light=0.7), 0.09)
    box((0, 0.1, -0.03), (3.0, 1.25, 0.1), mat("44546b", 0.8))
    box((0, 0.1, 2.27), (3.0, 1.25, 0.1), wall, 0.02)
    for x in (-1.2,):
        s = seat((x, 0.35, 0.02))
        s.rotation_euler.z = pi / 2
    # Doorway in the right-hand end wall: the way out.
    for z, h in ((1.93, 0.62), ):
        box((1.46, 0.1, z), (0.1, 1.25, h), wall, 0.01)
    box((1.46, 0.7, 0.8), (0.1, 0.1, 1.7), wall)
    exit_sign((1.18, 0.0, 1.76), None, 0, 0.85)
    box((1.62, 0.1, 0.8), (0.03, 1.2, 1.6), mat("bdf3ff", 0.4, light=3.2))
    man = obj(None, (-0.1, -0.05, 0))
    limbs = doll(man)
    ring = pipe([(0.17 * cos(a), 0.2 * sin(a), 0) for a in np.linspace(0, 2 * pi, 13)[:-1]], 0.085, mat(YELLOW, 0.35, light=0.15), man)
    ring.data.splines[0].use_cyclic_u = True
    ring.data.bevel_resolution = 4
    ring.location.z = 1.24
    ring.rotation_euler.y = rad(12)
    w = clear("2a8fc0", 0.26, 0.1, 0.12)
    water = box((0, -0.0, 0.5), (2.98, 1.1, 1.0), w)
    skin_ = box((0, -0.555, 0), (2.98, 0.012, 0.02), mat("d8f6ff", 0.3, light=0.7))
    arrow = obj(None, (0.55, -0.45, 0.55))
    hot = mat("35e06a", 0.4, light=1.6)
    box((0, 0, 0), (0.5, 0.05, 0.1), hot, 0.01, arrow)
    mesh((0, 0, 0), [(0.25, -0.025, -0.16), (0.5, -0.025, 0), (0.25, -0.025, 0.16), (0.25, 0.025, -0.16), (0.5, 0.025, 0), (0.25, 0.025, 0.16)], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], hot, arrow)

    def go(t, u, n):
        a, b = when(2, "the water") - 0.1, when(2, "ceiling")
        h = mix(0.06, 2.16, smooth(t, a, b - 0.1))
        water.scale.z = h
        water.location.z = h / 2 + 0.02
        skin_.location.z = h + 0.02
        # Buoyancy: chest rides at the surface until the ceiling stops it.
        lift = clamp((h - 1.0) / 1.0) * 0.5
        k = smooth(h, 0.7, 1.7)
        sway = 0.03 * sin(t * 4) * k
        man.location = (-0.12 + sway, -0.05, 0.02 + lift)
        man.rotation_euler = (0, rad(-16 * k + 5 * sin(t * 3.3) * k), 0)
        ring.scale = (0.35 + 0.65 * smooth(t, SHOTS["notin"][0] + 0.1, SHOTS["notin"][0] + 0.32),) * 3
        for o, arm, i in limbs:
            w_ = sin(t * 7 + i * 1.4 + arm)
            o.rotation_euler.y = rad((-(150 + 14 * w_) * k - 12) if arm else (24 * k + 18 * w_ * k))
        q = 0
        arrow.scale = (q + 0.001,) * 3
        arrow.location.x = 0.62 + 0.07 * sin(t * 9)
        cam((0.05, -7.4 + 0.2 * u, 1.3), (0.05, 0, 1.0), 46, 0, 0.0008)

    return go


def puffer(n):
    """A puffer fish, blown up, finding the exit with a boarding pass."""
    cabin(range(1, 5), dark=True, outside="ff3f9a")
    lamp((0, -0.6, 2.0), 95, "d05cff", 1.6, (0, 1.2, 0.6))
    lamp((-1.3, -1.6, 1.4), 60, "ff4fa8", 1.0, (0, 0.8, 1.2))
    lamp((0.3, -1.6, 1.5), 34, "ffe6bf", 0.9, (0, 0.2, 1.1))
    exit_sign((0.0, 2.6, 1.93), None, 0, 1.2)
    bub = bubbles(46, seed=12, box_=((-1.1, 1.1), (0.1, 2.4), (0.1, 2.0)))
    f = obj(None, (0, 0, 0))
    skin_ = mat("f2b13c", 0.5)
    m = bpy.data.materials.new("Puffer")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.42
    tc, sx, rp = node(m, "TexCoord"), node(m, "SeparateXYZ"), node(m, "ValToRGB")
    wire(m, tc, sx, "Generated")
    m.node_tree.links.new(sx.outputs["Z"], rp.inputs[0])
    e = rp.color_ramp.elements
    e[0].position, e[1].position = 0.36, 0.56
    e[0].color, e[1].color = (*col("fff4dc"), 1), (*col("f0a02a"), 1)
    m.node_tree.links.new(rp.outputs[0], p.inputs["Base Color"])
    b = ball((0, 0, 0), (0.62, 0.62, 0.56), m, f)
    rng = random.Random(4)
    spike = mat("d9791a", 0.5)
    for k in range(120):
        z = 1 - 2 * (k + 0.5) / 120
        a = k * 2.39996
        d = V((cos(a) * math.sqrt(1 - z * z), sin(a) * math.sqrt(1 - z * z), z))
        if d.y < -0.55 and abs(d.x) < 0.62 and -0.5 < d.z < 0.62:
            continue
        q = V((d.x * 0.31, d.y * 0.31, d.z * 0.28))
        o = obj(bpy.data.meshes.get("spike") or None, q, f)
        if not o.data:
            g = bmesh.new()
            bmesh.ops.create_cone(g, segments=6, radius1=0.017, radius2=0.001, depth=0.075, cap_ends=True)
            bmesh.ops.translate(g, verts=g.verts[:], vec=(0, 0, 0.03))
            me = bpy.data.meshes.new("spike")
            g.to_mesh(me)
            me.materials.append(spike)
            bpy.data.objects.remove(o)
            o = obj(me, q, f)
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    white, dark = mat("ffffff", 0.2), mat("161311", 0.12)
    for i in (-1, 1):
        ball((i * 0.135, -0.235, 0.085), (0.17, 0.12, 0.18), white, f)
        ball((i * 0.128, -0.288, 0.08), (0.092, 0.04, 0.105), dark, f)
        ball((i * 0.128 - 0.02, -0.308, 0.108), (0.03, 0.012, 0.03), mat("ffffff", 0.2, light=0.7), f)
    lips = pipe([(0.05 * cos(a), -0.318, -0.075 + 0.028 * sin(a)) for a in np.linspace(0, 2 * pi, 9)[:-1]], 0.016, mat("e88a5a", 0.4), f)
    lips.data.splines[0].use_cyclic_u = True
    fins = []
    for i in (-1, 1):
        o = obj(None, (i * 0.29, -0.06, -0.03), f)
        fan = [(0, 0, 0)] + [(i * 0.2 * cos(a), 0, 0.2 * sin(a)) for a in np.linspace(-0.9, 0.9, 7)]
        q = smooth_(mesh((0, 0, 0), fan, [(0, k, k + 1) for k in range(1, 7)], mat("f7c45e", 0.5, light=0.1), o))
        q.modifiers.new("t", "SOLIDIFY").thickness = 0.014
        fins.append((o, i))
    pass_ = obj(None, (0.44, -0.17, -0.02), f)
    box((0, 0, 0), (0.34, 0.006, 0.17), mat("fbf8ee", 0.6, light=0.18), 0.004, pass_)
    box((0, -0.004, 0.062), (0.34, 0.004, 0.044), mat(TEAL, 0.5), 0, pass_)
    label("BOARDING PASS", (0, -0.0075, 0.062), 0.027, mat("ffffff", 0.5, light=0.4), pass_)
    label("PUFFER / FISH", (0, -0.0055, 0.012), 0.032, mat("1b2733", 0.5), pass_)
    label("SEAT 1A", (0, -0.0055, -0.043), 0.042, mat("c23a2c", 0.5), pass_)

    def go(t, u, n):
        bub(t)
        f.location = (-0.06 + 0.03 * sin(t * 2.3), 0.75 - 0.25 * u, 1.12 + 0.05 * sin(t * 2.9))
        f.rotation_euler = (rad(3 * sin(t * 2.1)), rad(6 * sin(t * 2.6)), rad(10 * sin(t * 1.6)))
        s = 1 + 0.02 * sin(t * 6)
        b.scale = (s, s, s)
        for o, i in fins:
            o.rotation_euler.y = rad(i * 26 * sin(t * 13))
        k = smooth(t, when(3, "boarding") - 0.25, when(3, "boarding") + 0.15)
        pass_.location = V((0.4, -0.12, -0.16)).lerp(V((0.2, -0.45, -0.22)), k)
        pass_.scale = (1 + 0.35 * k,) * 3
        pass_.rotation_euler = (0, rad(-9 + 5 * sin(t * 4)), rad(-14 * (1 - k)))
        cam((0.1 - 0.1 * u, -1.4, 1.16), (0.02, 0.6, 1.13), 33, 0, 0.0015)

    return go


def flight961(n):
    """175 on board. 125 of them turn red. Then the yellow rings appear."""
    studio("22364a", "2c4660")
    rim = [(0.62 * cos(a), 1.72 + 0.6 * sin(a)) for a in np.linspace(0, pi, 25)] + [(0.62 * cos(a), -1.72 + 0.5 * sin(a)) for a in np.linspace(pi, 2 * pi, 25)]
    mesh((0, 0, 0.004), [(x, y, 0) for x, y in rim], [tuple(range(50))], mat("dfe6e8", 0.5))
    rng = random.Random(7)
    lost = sorted(rng.sample(range(175), 125))
    pegs = people_pegs(7, 25, lost, 0.145, 0.134, 1.0, "4f79a8", "d42a1c", gap=0.0)
    order = list(range(125))
    rng.shuffle(order)
    m = mat(YELLOW, 0.35, light=0.35)
    rings = []
    for k in order[:58]:
        o = pipe([(0.036 * cos(a), 0.036 * sin(a), 0.088) for a in np.linspace(0, 2 * pi, 9)[:-1]], 0.017, m, pegs[k])
        o.data.splines[0].use_cyclic_u = True
        rings.append(o)

    def go(t, u, n):
        a, b = when(9, "one hundred"), when(9, "died")
        for j, k in enumerate(order):
            recolour(pegs[k], n == "vests" or t > a + (b - a) * j / 125)
        q = when(9, "inflated") - 0.3
        for j, o in enumerate(rings):
            s = smooth(t, q + 0.9 * j / 58, q + 0.9 * j / 58 + 0.15) if n == "vests" else 0
            o.scale = (s + 0.001,) * 3
        if n == "comoros":
            cam((0.05, -2.95 + 0.2 * u, 3.35 - 0.1 * u), (0, 0.06, 0), 34, 0, 0.0006)
        else:
            cam((0.25 - 0.15 * u, -1.75 + 0.15 * u, 1.35 - 0.1 * u), (0.0, -0.35, 0.03), 35, 0, 0.0006)

    return go


def hudson(n):
    """Everyone out on the wings."""
    sea_sky("winter", 0.6)
    sea = ocean("27485a", chop=0.035, foam=False)
    r, pods = airliner(stripe="2e5f9e")
    r.location = (0, 0, 0.12)
    rng = random.Random(3)
    glass_ = [mat(c, 0.5) for c in ("8fa2b2", "7b8ea0", "a3b2bd", "6d8093")]
    for k in range(64):
        x = -26 + 52 * k / 63 + rng.uniform(-0.4, 0.4)
        h = rng.uniform(1.6, 4.4) * (1.5 if k % 9 == 4 else 1)
        box((x, 24 + rng.uniform(-1, 2.5), h / 2), (rng.uniform(0.6, 1.1), 0.9, h), glass_[k % 4])
    coats = [mat(c, 0.6) for c in ("c23a2c", "2f6fb5", "e0a02a", "3f8a5a", "d8d3c8", "6a4a8a", "20262e")]
    skin_ = mat("d9a27c", 0.6)
    folk = []
    for i in (-1, 1):
        for k in range(26):
            q = (k + 0.5) / 26
            y = i * mix(0.5, 3.3, q)
            x = mix(-0.6, 1.05, q) + rng.uniform(0.1, 0.85 - 0.5 * q)
            z = mix(-0.15, 0.1, q)
            o = obj(None, (x, y, z), r)
            c = coats[rng.randrange(7)]
            cyl((0, 0, 0.075), 0.03, 0.15, c, o)
            ball((0, 0, 0.18), (0.055,) * 3, skin_, o)
            folk.append((o, rng.random()))
    boats = []
    for x, y, s in ((-4.6, 5.0, 1), (4.4, 3.8, -1)):
        b = obj(None, (x, y, 0))
        box((0, 0, 0.16), (1.9, 0.62, 0.34), mat("e9ecec", 0.4), 0.06, b)
        box((0, 0, 0.06), (1.95, 0.66, 0.16), mat("c23a2c", 0.4), 0.06, b)
        box((0.05, 0, 0.45), (1.3, 0.5, 0.26), mat("f4f5f3", 0.4), 0.04, b)
        box((0.05, -0.255, 0.46), (1.2, 0.012, 0.13), mat("1a2836", 0.15), 0.01, b)
        box((0.25, 0, 0.66), (0.4, 0.36, 0.18), mat("e9ecec", 0.4), 0.03, b)
        boats.append((b, x, s))

    def go(t, u, n):
        sea(t * 0.6, (-t * 0.2, 0))
        r.location.z = 0.13 + 0.012 * sin(t * 1.6)
        r.rotation_euler = (rad(0.8 * sin(t * 1.2)), rad(-1.6), rad(24))
        for o, a in folk:
            o.rotation_euler.y = rad(4 * sin(t * 4 + a * 9))
        for b, x, s in boats:
            b.location.x = x + s * 0.5 * (t - SHOTS[n][0])
            b.location.z = 0.02 * sin(t * 2 + x)
        cam((-1.9 + 0.4 * u, -9.6 + 0.4 * u, 4.0), (0.1, 0.3, 0.55), 36, 0, 0.0015)

    return go


def only_ten(n):
    """155 people, ten yellow vests."""
    studio("22364a", "2c4660")
    pick = [7, 22, 34, 51, 68, 79, 93, 108, 126, 141]
    pegs = people_pegs(11, 15, pick, 0.13, 0.15, 1.15, "dcd6c8", "dcd6c8", total=155)
    m = mat(YELLOW, 0.35, light=0.5)
    rings = []
    for p in pegs:
        o = pipe([(0.045 * cos(a), 0.045 * sin(a), 0.1) for a in np.linspace(0, 2 * pi, 9)[:-1]], 0.022, m, p)
        o.data.splines[0].use_cyclic_u = True
        rings.append(o)

    def go(t, u, n):
        a = when(11, "about") - 0.05
        for k, (p, o) in enumerate(zip(pegs, rings)):
            s = smooth(t, a + 0.05 * k, a + 0.05 * k + 0.2)
            recolour(p, False)
            o.scale = (s + 0.001,) * 3
            p.scale = (1 + 0.55 * s,) * 3
        cam((0.1 - 0.1 * u, -2.25 + 0.15 * u, 2.1), (0, 0.06, 0.0), 34, 0, 0.0006)

    return go


# ---------------------------------------------------------------- Mike


def lap_belt(x, y=0.0, big=1.0):
    """Closed lap strap with a lift buckle. Returns (root, buckle)."""
    r = obj(None, (x, y, 0))
    s = pipe([(-0.215, 0.13, 0.5), (-0.2 * big, -0.03, 0.6), (-0.11, -0.165 * big, 0.655), (0.0, -0.205 * big, 0.665), (0.11, -0.165 * big, 0.655), (0.2 * big, -0.03, 0.6), (0.215, 0.13, 0.5)], 0.003, mat("2f3c52", 0.7), r)
    s.data.extrude = 0.024
    b = obj(None, (0, -0.212 * big, 0.668), r)
    box((0, 0, 0), (0.075, 0.02, 0.058), mat("c4ccd1", 0.22, 0.75), 0.006, b)
    f = box((0, -0.013, 0), (0.05, 0.01, 0.045), mat("e4e9ec", 0.18, 0.75), 0.004, b)
    return r, s, b, f


def cabin_hero(n):
    """Red light, tilting cabin, and one calm passenger."""
    cabin(range(0, 6), power=0.42, outside="5f7f94")
    m, v = hero()
    v.hide()
    lap_belt(0.48, 0, 1.1)
    key = lamp((-0.5, -1.7, 1.7), 40, "ffd2a0", 0.7, (0.48, 0, 1.1))
    red = lamp((1.3, -0.7, 1.9), 26, "ff4a32", 0.5, (0.48, 0, 1.1))
    r, lids, _ = traveller(False)
    dye(r, ["Outerwear"], "7d8a5f")
    w, wl = companion()

    def go(t, u, n):
        red.data.energy = 22 + 55 * max(0, sin(t * 7))
        sit(m, (0.48, 0.0, 0), 0, 0.47, 1, fwd=0.42)
        k = smooth(t, when(6, "mike") - 0.2, when(6, "mike") + 0.3)
        look(m, 2 - 3 * k, 0, mix(18, -13, k))
        face(m, t, Focus=0.55, Smile=0.28 * k, OpenMouth=0.01)
        update()
        for s, i in sides:
            contact(m, s, V((0.48 + i * 0.235, -0.09, 0.625)), at(m, (i * 0.62, 0.1, 0.95)), V((0, -1, -0.06)), V((0, 0, -1)), 34)
        for q, l, x, y in ((r, lids, -0.48, 0.86), (w, wl, 0.48, 1.72)):
            sit(q, (x, y, 0), 0, 0.47, 14, fwd=0.4)
            look(q, 12 + 3 * sin(t * 9 + x), 0, 14 * sin(t * 3 + y))
            l.value = -0.6
            face(q, t, Fear=0.9, OpenMouth=0.25)
        cam((0.12 + 0.12 * u, -1.72 + 0.3 * u, 1.24), (0.42, 0, 1.06), 28, 5 * sin(t * 2.4), 0.008)

    return go


def rests(m, y):
    """Each palm rides from one headrest to the next as he walks toward -Y."""
    for s, i, lim in (("Left", 1, 0.26), ("Right", -1, 0.04)):
        k = math.floor((y + lim - 0.27) / ROW)
        rel = k * ROW + 0.27 - y
        hop = smooth(rel, lim - 0.2, lim)
        top = lambda j: V((i * 0.4, j * ROW + 0.27, 1.165))
        p = top(k).lerp(top(k - 1), hop) + V((-i * 0.05 * sin(pi * hop), 0, 0.09 * sin(pi * hop)))
        contact(m, s, p, V((i * 0.66, y + 0.2, 1.0)), V((i * 0.22, -1, -0.05)), V((0, 0.0, -1)), 12)


def counting(n):
    """Fingertips on every seat back between him and the door."""
    dark = n == "dark"
    cabin(range(-3, 6), dark=dark, outside="9fd0f0" if not dark else "10222e")
    m, v = hero(False)
    if dark:
        green = mat("49e07a", 0.4, light=2.6)
        for k in range(-3, 6):
            for i in (-1, 1):
                box((i * 0.2, k * ROW, 0.012), (0.03, 0.2, 0.012), green)
        lamp((0.1, -2.2, 0.5), 16, "5fe08a", 0.8, (0, 0, 1.2))
        lamp((-0.7, -1.4, 1.95), 24, "a8c8ff", 0.6, (0, 0, 1.3))
        lamp((0.5, 1.2, 1.9), 20, "7fa8ff", 0.5, (0, 0, 1.3))
    else:
        lamp((0.5, -2.4, 1.8), 34, "fff0d8", 0.8, (0, -0.5, 1.2))
    top_ = math.floor((1.35 if n == "count" else 0.4) / ROW)
    tally = [(label(str(j + 1), (i * 0.5, (top_ - j) * ROW + 0.27, 1.4), 0.34, mat("ffd93b" if not dark else "5dff9a", 0.4, light=3)), (top_ - j) * ROW + 0.27) for j in range(6) for i in ((1,) if j % 2 else (-1,))]

    def go(t, u, n):
        v = 1.0 if n == "count" else 0.7
        T = t - SHOTS[n][0]
        y0 = 1.5 if n == "count" else 0.5
        y = y0 - v * T
        gait(m, T, (0, y0, 0), 0, v, 1.0 if n == "count" else 1.2)
        back = smooth(t, when(7, "behind") - 0.15, when(7, "behind") + 0.15) if n == "count" else 0
        look(m, 6 - 4 * back, 0, (18 * sin(T * 3.6)) * (1 - back) + 62 * back)
        if back:
            rotate(m, "Spine2", xyz(0, 0, 24 * back))
        face(m, t, Focus=0.6, OpenMouth=0.02)
        update()
        rests(m, y)
        for o, q in tally:
            k = smooth(q - y, -0.05, 0.12)
            o.scale = (k * (1 + 0.5 * sin(pi * k)) + 1e-4,) * 3
        cam((0.06, y - 1.95, 1.5), (0.0, y, 1.24), 27, 0, 0.002)

    return go


def ready(n):
    """Vest on and flat; belt low; head down."""
    rows = range(-1, 6) if n in ("brace", "unbelt") else range(0, 6)
    left = {(k, x) for k in range(-1, 2) for x in (-0.48, -0.95, -1.42)}
    cabin(rows, power=0.7, outside="7ba4bb", skip=left if n in ("brace", "unbelt") else ())
    m, v = hero()
    x = 0.48
    belt, strap, buckle, flap = lap_belt(x, 0, 1.12)
    lamp((-0.9, -0.9, 1.7), 34, "ffe2b8", 0.7, (x, -0.1, 0.9))
    if n == "unbelt":
        level = surface("2f86a6", 0.6, 0.9, 6)
        case = box((x + 0.02, -0.72, 0.2), (0.34, 0.26, 0.3), mat("b5432e", 0.45), 0.05)
        rod((x - 0.07, -0.72, 0.365), (x + 0.11, -0.72, 0.365), 0.012, mat("22282e", 0.5))

    def go(t, u, n):
        v.fill(0)
        sit(m, (x, 0.0, 0), 0, 0.47, 2, fwd=0.4)
        update()
        c = V((x, 0, 0)) + buckle.location
        if n == "vest":
            k = smooth(u, 0.35, 0.6)
            look(m, 16 - 12 * k, 0, -4)
            face(m, t, Focus=0.5, Smile=0.12 * k)
            for s, i in sides:
                p = at(m, (i * (0.16 + 0.05 * sin(t * 6)), -0.03, 1.02))
                p = V((x + i * (0.155 + 0.012 * sin(t * 7)), m.data.bones["Hips"].head_local.y * 0 - 0.215, 0.915))
                contact(m, s, p, at(m, (i * 0.6, 0.1, 1.0)), V((-i * 0.55, 0.25, 0.75)), V((-i * 0.4, 1, 0)), 40)
            cam((0.2 - 0.05 * u, -1.35 + 0.1 * u, 1.24), (x, 0, 1.05), 31, 1.5 * sin(t * 6), 0.004)
        elif n == "belt":
            look(m, 24, 0, 0)
            face(m, t, Focus=0.5)
            tug = 0.05 * smooth(u, 0.25, 0.6)
            contact(m, "Left", c + V((0.075, -0.012, 0.0)), at(m, (0.62, 0.05, 0.98)), V((-0.9, 0.05, -0.25)), V((-0.1, 1, 0.1)), 44)
            contact(m, "Right", c + V((-0.12 - tug, -0.02, 0.005)), at(m, (-0.62, 0.05, 0.98)), V((0.85, 0.05, -0.35)), V((0.1, 1, 0.1)), 58)
            cam((0.3, -1.05 + 0.08 * u, 1.12), (x, -0.12, 0.72), 42, 0, 0.003)
        elif n == "brace":
            k = smooth(u, 0.02, 0.3)
            rotate(m, "Hips", xyz(-6 + 16 * k))
            rotate(m, "Spine", xyz(8 + 24 * k))
            rotate(m, "Spine2", xyz(4 + 18 * k))
            f = m.data.bones["LeftFoot"].head_local.z
            for s, i in sides:
                ankle(m, s, V((x + i * 0.15, -0.36, f)), 0, 0, pole=(0.12 * i, -1, 0.25))
            look(m, 20 + 24 * k, 0, 0)
            face(m, t, Focus=0.7, Pain=0.1)
            update()
            back = -ROW + 0.36
            for s, i in sides:
                contact(m, s, V((x - i * 0.02, back + 0.035 + 0.03 * (i > 0), 0.95 + 0.035 * i)), V((x + i * 0.42, back + 0.12, 0.82)), V((-i * 0.95, -0.05, 0.12)), V((0, -1, 0.0)), 10)
            cam((-1.05 + 0.08 * u, -0.95, 0.98), (x - 0.06, -0.27, 0.72), 29, 3 * sin(t * 13) * k, 0.003 + 0.008 * k)
        else:
            level(0.13, t, 0.018)
            a, b = when(10, "belt"), when(10, "bag")
            k = smooth(t, a - 0.05, a + 0.3)
            flap.rotation_euler.x = rad(-70 * smooth(t, a - 0.2, a))
            open_ = smooth(t, a + 0.05, a + 0.35)
            buckle.location = V((0, -0.237, 0.668)).lerp(V((0.2, -0.12, 0.6)), open_)
            strap.scale = (1, 1 - 0.55 * open_, 1 - 0.12 * open_)
            shake = smooth(t, b - 0.1, b + 0.15)
            look(m, 28 - 8 * shake, 0, -4 + 5 * sin((t - b) * 11) * shake * (1 - smooth(t, b + 0.5, b + 0.8)))
            face(m, t, Focus=0.6)
            c = V((x, 0, 0)) + V((0, -0.237, 0.668))
            contact(m, "Right", (c + V((-0.03, -0.03, 0.02))).lerp(V((x - 0.28, -0.12, 0.74)), k), at(m, (-0.62, 0.05, 0.98)), V((0.8, 0.1, -0.4)), V((0.1, 1, -0.1)), 46)
            stop = V((x + 0.12, -0.46, 0.62))
            contact(m, "Left", (c + V((0.09, -0.02, 0))).lerp(stop, shake), at(m, (0.62, 0.0, 0.98)), V((-0.7, -0.3, -0.35)).lerp(V((-0.2, -0.75, 0.6)), shake), V((-0.1, 1, 0.1)).lerp(V((0, -0.6, -0.8)), shake), 44 - 36 * shake)
            cam((-1.1 + 0.1 * u, -1.2, 1.12), (x - 0.1, -0.3, 0.68), 30, 0, 0.002)

    return go


def wading(n):
    """Knee-deep, seat by seat, toward the green sign."""
    cabin(range(-3, 6), power=0.42, outside="4d87a3")
    m, v = hero()
    level = surface("2f86a6", 0.6, 0.9, 6, (3.6, 10), 0.6)
    lamp((0.4, -2.4, 1.8), 34, "ffe2b8", 0.7, (0, -0.4, 1.2))
    lamp((-0.4, -1.8, 1.0), 14, "49e07a", 0.6, (0, 0, 1.0))
    others = [attendant()[::2], ]

    def go(t, u, n):
        T = t - SHOTS[n][0]
        v.fill(0)
        level(0.42, t, 0.03)
        y0, sp = 0.6, 0.75
        y = y0 - sp * T
        gait(m, T, (0, y0, 0), 0, sp, 1.0, lean=4)
        look(m, 4, 0, -14 + 26 * smooth(u, 0.3, 0.7))
        face(m, t, Focus=0.7, OpenMouth=0.03)
        update()
        rests(m, y)
        w, wv = others[0]
        wv.fill(0)
        gait(w, T, (0, y0 + 0.95, 0), 0, sp, 1.0, phase=0.4, lean=4)
        look(w, 4, 0, 8)
        cam((-0.05, y - 1.85, 1.42), (0, y, 1.1), 27, 1.5 * sin(t * 3), 0.003)

    return go


def threshold(n):
    """Out on the wing. Now he pulls the tab."""
    sea_sky("day", 1.2)
    sea = ocean(chop=0.05, foam=False)
    sea.obj.location.z = -0.75
    white, band = mat("eef1f2", 0.28), mat(TEAL, 0.32)
    W_, H_ = 0.92, 2.0
    for x, w in ((-2.0, 3.08), (2.0, 3.08)):
        box((x, 0.35, 1.2), (w, 0.12, 3.6), white)
        box((x, 0.283, 0.62), (w, 0.01, 0.3), band)
    box((0, 0.35, 2.55), (1.0, 0.12, 1.1), white)
    box((0, 0.35, -0.42), (1.0, 0.12, 0.8), white)
    edge = pipe([(-0.45, 0.28, 0.12), (-0.45, 0.28, 1.75), (-0.28, 0.28, 1.98), (0.28, 0.28, 1.98), (0.45, 0.28, 1.75), (0.45, 0.28, 0.12)], 0.022, mat("9aa6ac", 0.3, 0.5))
    for x in (-1.35, -2.1, 1.35, 2.1):
        box((x, 0.29, 1.32), (0.26, 0.03, 0.38), mat("16222e", 0.12), 0.1)
    # Lit cabin beyond.
    box((0, 2.1, 1.1), (2.4, 0.06, 2.4), mat("cfd8da", 0.6, light=0.25))
    box((0, 1.2, -0.02), (2.4, 1.8, 0.06), mat("3b4a63", 0.9))
    lamp((0.3, 1.3, 1.9), 26, "fff0d8", 0.6, (0, 0.6, 0.8))
    wing = box((0.2, -1.35, -0.12), (4.6, 3.2, 0.1), mat("cfd6d9", 0.35), 0.03)
    for x in (-0.55, 0.95):
        box((x, -1.35, -0.066), (0.03, 3.1, 0.006), mat("2d3a44", 0.5))
    m, v = hero()

    def go(t, u, n):
        sea(t, (0.3 * t, 0))
        for o in ():
            pass
        a, b = when(10, "now"), when(10, "tab")
        s_ = clamp((t - SHOTS[n][0]) / (a - SHOTS[n][0]))
        T = min(t - SHOTS[n][0], 1.0)
        y0 = 0.55
        k = smooth(t, b - 0.02, b + 0.28)
        walk = smooth(t, SHOTS[n][0], a - 0.1)
        y = mix(0.5, -0.45, walk)

        def step():
            gait(m, walk * 1.15, (0, 0.5, 0), 0, 0.95 / 1.15, 1.15)

        def stand():
            body(m, (0, -0.45, 0), 0, 0, 0, 0, 0.16)

        mixpose(m, step, stand, smooth(t, a - 0.3, a + 0.05))
        look(m, 4 + 12 * smooth(t, a, b - 0.1) - 14 * k, 0, 10 * (1 - walk))
        face(m, t, Focus=0.5, Smile=0.35 * k, OpenMouth=0.02)
        update()
        v.fill(k)
        g = smooth(t, a - 0.2, a + 0.2)
        hang_arm(m, "Left", 1, 0.05)
        contact(m, "Left", V((0.44, 0.24, 1.25)).lerp(at(m, (0.4, -0.12, 0.98)), smooth(walk, 0.35, 0.8)), at(m, (0.7, 0.15, 1.0)), V((0.3, 0.2, 0.9)).lerp(to(m, (0.05, -0.5, -0.85)), smooth(walk, 0.35, 0.8)), V((0, 1, 0)).lerp(to(m, (-1, 0, 0)), smooth(walk, 0.35, 0.8)), 24)
        if g > 0:
            was = joint(m, "RightHand")
            pull(m, v, "Right", smooth(t, b - 0.12, b + 0.1))
        cam((-0.55 + 0.35 * u, -3.0 + 0.45 * u, 1.35), (0.0, -0.2, 1.08), 33, 0, 0.0025)

    return go


def under_seat(n):
    """Hand on the yellow pouch under the seat."""
    cabin(range(0, 5), power=0.9)
    lamp((0.2, -1.3, 1.0), 26, "ffe6c0", 0.5, (0.45, 0, 0.4))
    m, v = hero(False)
    pouch = obj(None, (0.44, -0.1, 0.27))
    box((0, 0, 0), (0.27, 0.24, 0.085), mat(YELLOW, 0.45, light=0.1), 0.03, pouch)
    box((0, -0.122, 0.0), (0.2, 0.006, 0.05), mat("1b2733", 0.5), 0.004, pouch)
    label("LIFE VEST", (0, -0.127, 0.0), 0.032, mat("ffffff", 0.5, light=0.5), pouch)
    box((0, -0.135, -0.045), (0.05, 0.02, 0.03), mat("d8261a", 0.4), 0.006, pouch)

    def go(t, u, n):
        k = smooth(u, 0.1, 0.6)
        pouch.location = V((0.48, -0.6, 0.56)).lerp(V((0.48, -0.44, 0.97)), k)
        pouch.rotation_euler = (rad(-20 * (1 - k)), 0, rad(8 * k))
        sit(m, (0.48, 0.02, 0), 0, 0.47, 44 - 40 * k, 0.21, 0.42)
        look(m, 16 - 12 * k, 0, -4)
        face(m, t, Focus=0.5, Smile=0.2 * k)
        update()
        c = pouch.location
        contact(m, "Right", c + V((-0.145, -0.02, 0.0)), joint(m, "RightArm") + V((-0.3, -0.1, -0.35)), V((0.55, -0.25, -0.5)), V((1, 0.1, 0.0)), 40)
        contact(m, "Left", c + V((0.145, -0.02, 0.0)), joint(m, "LeftArm") + V((0.3, -0.1, -0.35)), V((-0.55, -0.4, -0.3)), V((-1, 0.1, 0.0)), 40)
        cam((0.18 + 0.12 * u, -1.95 + 0.1 * u, 1.24), (0.46, -0.1, 0.96 + 0.1 * k), 32, 0, 0.0015)

    return go


def rafting(n):
    """Four in the raft. Then the boats."""
    kind = "dusk" if n == "boats" else "day"
    sea_sky(kind, 0.4)
    sea = ocean("0f4a60" if kind == "day" else "17405a", chop=0.07, foam=False)
    root = obj(None, (0, 0, 0))
    raft(root)
    m, v = hero()
    crew = [(attendant(), (0.72, 0.18, 0), 96, 1), ]
    a = cast("npc_a")
    dye(a, ["Outerwear"], "6a4a8a")
    crew.append(((a, squint(a), Vest(a)), (0.1, 0.78, 0), 170 - 170 + 4, 2))
    if n == "boats":
        b = cast("npc_b")
        dye(b, ["Outerwear"], "3f8a5a")
        crew.append(((b, squint(b), Vest(b)), (-0.7, 0.55, 0), -50, 3))
        boat = obj(None, (2.2, 13, 0))
        box((0, 0, 0.45), (4.2, 1.5, 0.9), mat("f1f3f3", 0.35), 0.16, boat)
        box((0, 0, 0.2), (4.3, 1.6, 0.4), mat("e8601c", 0.35), 0.14, boat)
        box((0.3, 0, 1.25), (2.0, 1.2, 0.8), mat("f1f3f3", 0.35), 0.1, boat)
        box((0.3, -0.61, 1.35), (1.8, 0.02, 0.36), mat("16222e", 0.15), 0.02, boat)
        beam = ball((-0.5, -0.5, 1.72), (0.26,) * 3, mat("fff3c8", 0.3, light=12), boat)
        glow = lamp((0, -2.0, 1.8), 0, "ffe2a8", 0.6, (0, 0, 0.8))
    pose = {}

    def go(t, u, n):
        sea(t, (0.15 * t, 0))
        z = sea.height(0.15 * t, 0, t) * 0.7 + 0.02
        tilt = Q((1, 0, 0), rad(2.2 * sin(t * 1.5))) @ Q((0, 1, 0), rad(2.4 * sin(t * 1.25 + 1)))
        root.location = (0, 0, z)
        root.rotation_euler = tilt.to_euler()
        M = Matrix.Translation(root.location) @ tilt.to_matrix().to_4x4()
        for (r, lids, w), p, yaw, k in crew:
            w.fill(1)
            lids.value = -0.1
            sit(r, V(p) + V((0, 0, 0.12)), yaw, 0.32, 8, fwd=0.42)
            look(r, 2 + 3 * sin(t * 2 + k), 0, 12 * sin(t * 0.9 + k) + (0 if n == "raft" else 14))
            face(r, t, Relief=0.4, Smile=0.2 if n == "raft" else 0.5)
            update()
            for s, i in sides:
                kn = knee(r, s).lerp(joint(r, s + "UpLeg"), 0.2) + V((0, 0, 0.1))
                contact(r, s, kn, at(r, (i * 0.6, 0, 0.9)), to(r, (-i * 0.12, -1, -0.02)), (0, 0, -1), 12)
        v.fill(1)
        if n == "raft":
            # Already over the tube: lowers himself in beside the others, boots inside the raft.
            k = smooth(u, 0.0, 0.5)
            sit(m, (mix(-0.36, -0.42, k), mix(-0.24, -0.05, k), 0.12 + 0.1 * sin(pi * k) * (1 - k)), 14, 0.32 + 0.3 * (1 - k), 10 + 10 * (1 - k), fwd=0.44)
            look(m, 4, 0, 24 * k)
            face(m, t, Focus=0.4 * (1 - k), Smile=0.4 * k)
            update()
            contact(m, "Right", V((-1.05, -0.3, 0.5)), at(m, (-0.7, 0.1, 0.9)), V((-0.2, -1, -0.1)), V((0.1, 0, -1)), 20)
            kn = knee(m, "Left").lerp(joint(m, "LeftUpLeg"), 0.2) + V((0, 0, 0.11))
            contact(m, "Left", kn, at(m, (0.65, 0, 0.9)), to(m, (-0.12, -1, -0.02)), (0, 0, -1), 12)
            for o in [m]:
                pass
            cam((0.35 - 0.2 * u, -3.7 + 0.2 * u, 1.5), (0.0, 0, 0.72), 33, 0, 0.004)
        else:
            k = smooth(t, when(11, "stay") - 0.1, when(11, "stay") + 0.4)
            boat.location = (3.6 - 1.1 * u, 10.5 - 1.0 * u, 0.05 * sin(t * 2))
            sit(m, (-0.4, -0.1, 0.12), 14, 0.32, 6, fwd=0.44)
            look(m, -2, 0, 10 + 34 * k)
            face(m, t, Smile=0.5 * k, Relief=0.4)
            update()
            kn = knee(m, "Right").lerp(joint(m, "RightUpLeg"), 0.2) + V((0, 0, 0.11))
            contact(m, "Right", kn, at(m, (-0.65, 0, 0.9)), to(m, (0.12, -1, -0.02)), (0, 0, -1), 12)
            up = at(m, (0.42 + 0.07 * sin(t * 9), -0.14, 1.95))
            contact(m, "Left", (knee(m, "Left") + V((0, 0, 0.11))).lerp(up, k), at(m, (0.75, 0.05, 1.45)), V((0, -0.9, 0.1)).lerp(V((0.1 + 0.3 * sin(t * 9), -0.05, 1)), k), V((0, 0, -1)).lerp(V((0, -1, 0.05)), k), 8)
            cam((-0.6 + 0.25 * u, -3.9 + 0.15 * u, 1.45), (0.15, 0, 0.95), 32, 0, 0.004)

    return go


def going_home(n):
    import home

    home.cast = lambda name, rescue=False: cast(name, False)
    return home.home(n)


SCENE = {}
for f_, names in (
    (rising, "pop pinned limp ceiling cant"), (cutaway, "cross"), (puffer, "puffer"), (snooze, "sleep tab bag"), (flight, "engines sea impact"),
    (flooding, "flood"), (way_out, "door"), (left_mask, "glasses"), (cabin_hero, "hero"), (counting, "count dark"), (ready, "vest belt brace unbelt"),
    (flight961, "comoros vests"), (wading, "seats"), (threshold, "sill"), (rafting, "raft boats"), (going_home, "porch react chase catch hug"),
):
    for k_ in names.split():
        SCENE[k_] = f_


from reframe import reframed

# Room for the Shorts app's buttons: see cap.py
FRAME = {"ahead": (0.82, 75), "hips": (0.95, -25), "unbelt": (0.95, -25), "seats": (0.95, -25)}


def build(n):
    go = compose(n)
    return reframed(go, *FRAME[n]) if n in FRAME else go


def compose(n):
    """New explanatory shots live in xscenes, which builds on this file."""
    import xscenes, kickoff

    if n in kickoff.NEW:
        go = kickoff.NEW[n](n)
        return go if n in ("slam", "notin") else Natural(go)
    if n in xscenes.NEW:
        go = xscenes.NEW[n](n)
        return go if n in xscenes.SCANS else Natural(go)
    return Natural(SCENE[n](n))
