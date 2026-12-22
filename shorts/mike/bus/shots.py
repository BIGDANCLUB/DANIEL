from set_bus import *
from acting import *


def diagram(n):
    root, _ = cabin(True)
    rider = obj(None, (0.7, 0, 0.57), root)
    yellow = led("ffc332", 0.75)
    ball((0, 0, 0.611), (0.222, 0.224, 0.277), yellow, rider)
    ball((0, 0, 0.324), (0.412, 0.22, 0.344), yellow, rider)
    ball((0, 0, 0.158), (0.292, 0.192, 0.381), yellow, rider)
    ball((0, 0, 0.005), (0.365, 0.216, 0.205), yellow, rider)
    cyl((0, 0, 0.472), 0.071, 0.149, yellow, rider)
    ball((0, -0.108, 0.602), (0.044, 0.046, 0.06), yellow, rider)
    for i in (-1, 1):
        ball((0.108 * i, 0, 0.618), (0.043, 0.051, 0.078), yellow, rider)
        for path, widths in [
            (
                [
                    (0.164, -0.02, 0.405),
                    (0.241, -0.086, 0.161),
                    (0.144, -0.348, 0.096),
                    (0.105, -0.394, 0.088),
                ],
                [0.069, 0.052, 0.043],
            ),
            (
                [
                    (0.083, 0, 0.021),
                    (0.121, -0.369, -0.014),
                    (0.14, -0.334, -0.426),
                    (0.14, -0.461, -0.453),
                ],
                [0.089, 0.066, 0.053],
            ),
        ]:
            pts = [(i * x, y, z) for x, y, z in path]
            for j, d in enumerate(widths):
                rod(pts[j], pts[j + 1], d, yellow, rider)
                ball(pts[j], (2 * d,) * 3, yellow, rider)
                ball(pts[j + 1], (2 * d,) * 3, yellow, rider)
    rod((0.172, -0.121, 0.428), (-0.151, -0.157, 0.039), 0.026, seal, rider)
    lamp((1, -2, 3), 220, "fff4e8", 3, (0, 0, 1))
    lamp((-3, -1, 1), 140, "9adeff", 2, (0, 0, 1))

    def step(t, u, n):
        a = pi / 2 * (smooth(u, 0.17, 0.64) if n == "turn" else 1)
        root.rotation_euler.y = -a
        root.location = (1.12 * sin(a), 0, 1.36 - 1.12 * cos(a))
        if n == "plunge":
            d = clamp((t - when(2, "fall")) / (SHOTS[n][1] - when(2, "fall")))
            rider.location.x = 0.7 - 1.37 * min(1, 2 * d * d)
            rider.rotation_euler.y = 0.44 * sin(pi * d)
        cam((0.59 * cos(3 * u), -5.99 + 0.35 * u, 1.74), (0, 0, 1.22), 36 + 1.2 * u, shake=0)

    return step


def setup(n):
    if n == "inside":
        return skid_inside()
    if n in ["section", "plunge", "turn"]:
        return diagram(n)
    if n in ["curve", "roll", "wheel", "engine", "wreck", "aid", "verge"]:
        return outside(n)
    if n == "circus":
        return circus()
    if n in ["hook", "button", "hero", "fasten", "stat", "inside", "brace", "fall", "release"]:
        return belted(n)
    return aisle(n)


def road(n=""):
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (
        0.027,
        0.061,
        0.123,
        1,
    )
    asphalt = mat("374250", 0.215, 0.34, grain=3)
    box((0, 0, -0.1), (100, 180, 0.2), asphalt)
    steel = chrome()
    for k in range(-14, 19):
        y = k * 3
        x = -0.008 * y * y

        def strip(dx, w, length, c, z):
            q = box((x + dx, y, z), (w, length, 0.013), c)
            q.rotation_euler.z = math.atan(0.016 * y)

        strip(0, 0.127, 1.68, shell, 0.009)
        for j in [-1, 1]:
            strip(6.58 * j, 0.147, 3.09, shell, 0.011)
            strip(0.23 * j, 0.056, 3.09, gold, 0.009)
            if not ((-6 if n in ("aid", "verge") else -3) <= k <= 2 and j == -1):
                rod((x + 7 * j, y, 0.022), (x + 7 * j, y, 0.887), 0.067, steel)
                for z in [0.51, 0.762]:
                    rod((x + 7 * j, y, z), (-0.008 * (y + 3) ** 2 + 7 * j, y + 3, z), 0.068, steel)
                box((x + 7 * j, y, 0.863), (0.148, 0.138, 0.071), led("ffa137", 3))
            if (
                k % 4 == 0
                and k != 0
                and not (n == "wreck" and k == 4 and j == 1)
                and not (n in ("aid", "verge") and k == -4 and j == -1)
            ):
                rod((x + 8 * j, y, 0), (x + 8 * j, y, 7.3), 0.097, steel)
                rod((x + 8 * j, y, 7.3), (x + 5.8 * j, y, 7.49), 0.061, steel)
                box((x + 5.8 * j, y, 7.48), (0.854, 0.36, 0.142), led("ffca81", 8), 0.032)
                if abs(y) < 32:
                    lamp((x + 5.8 * j, y, 7.23), 712, "ffcb85", 1.24, (x + 4 * j, y, 0))
            if n == "wreck" and j > 0 and y >= 12:
                continue
            if j < 0 and -19 < y < 6:
                continue
            h = random.uniform(4, 17)
            block = obj(None, (x + j * random.uniform(14, 23), y, h * 0.5))
            box((0, 0, 0), (6, 4, h), random.choice(["172a38", "263d49", "252d33"]), 0.08, block)
            for f in range(2, int(h), 2):
                if random.random() < 0.71:
                    box(
                        (-j * 3.01, 0, f - h * 0.5),
                        (0.1, 2.73, 0.67),
                        led(random.choice(["ffc977", "79c9fb"]), 1.4),
                        0,
                        block,
                    )
    lamp((2, -7, 9), 1350, "addbff", 8, (0, 0, 0))
    lamp((-7, 6, 7), 1700, "69beff", 6, (0, 3, 0))


def blaze(p, w, h, angle=0, par=None, seed=0, jets=False):
    center = obj(None, p, par)
    center.rotation_euler.z = angle
    layers = [
        layer(
            (0, 0.15, (0.49 if jets else 0.18) * h),
            w * 1.91,
            h * 1.76,
            True,
            center,
            0,
            seed,
            jets=jets,
        ),
        layer((0, 0, 0), w, h, False, center, 0.06, seed + 1, jets=jets),
        layer((0.06, -0.21, 0.014), w * 0.91, h * 0.73, False, center, -0.35, seed + 4, jets=jets),
    ]
    l = lamp((0, -0.35, 0.23 * h), 78 * h * h, "ff841e", w * 0.36, par=center)

    def step(t, s=1):
        center.scale = (s,) * 3
        for _, f in layers:
            f(t)
        l.data.energy = (
            (8 if h > 3 else 63) * h * h * s * s * (1 + 0.19 * sin(23 * t) + 0.12 * cos(33 * t))
        )

    return step


def outside(n):
    road(n)
    panorama(city=n in ("roll", "engine", "wreck", "aid"))
    if n == "curve":
        rng = random.Random(913)
        for k in range(21):
            level = rng.uniform(3, 11)
            x = k * 3 - 37
            box((x, 43, level / 2), (2.95, 3.4, level), "0d202e")
            for i in range(2, int(level * 1.3)):
                if rng.random() < 0.71:
                    box(
                        (x + 0.38, 41.26, i * 0.73),
                        (rng.uniform(0.17, 1.54), 0.05, 0.18),
                        led(rng.choice(["ffb671", "98d5ff"]), 2),
                    )
    from crash import light_street, skid, assist

    light_street(n)
    bus = coach()
    axles = coach_detail(bus, n == "wheel")
    lamp((-3, -12, 4.5), 820, "c7eaff", 4, (0, 0, 1))
    lamp((4, 4, 4), (183 if n == "wheel" else 1450), "ff802d", 3, (0, 0, 1))
    fire = []
    if n in ("engine", "wreck"):
        fire = [
            blaze((-1, 5.78, 0.4), 3.37, 4.7, 2.9, jets=True),
            blaze((-2.3, 5.86, 0.75), 2.2, 3, 3.5, seed=1, jets=True),
        ]
    if n in ("aid", "verge"):
        fire = [
            blaze((-1.42, y, 1.62), 4.25, h, -0.69, seed=y, jets=True)
            for y, h in [(-2.6, 3.7), (0.08, 5.6), (2.7, 6.2), (5.2, 5.8)]
        ]
        fire.extend(
            blaze((-3.62, y, 0.48), 3.38, h, -0.94, seed=y, jets=True)
            for y, h in [(1.71, 3.67), (4.06, 4.21)]
        )
        people = [cast(k, True) for k in ("mike", "npc_woman", "npc_a")]
        lamp((-7.72, -8.58, 2.52), 103, "ffdfba", 2.08, (-5.72, -4.79, 1.32))
        lamp((-4.68, -4.66, 2.47), 167, "ff983d", 1.73, (-6, -6, 1.23))
        lamp((-9, -10, 3.51), 222, "c4e0ff", 3, (-6, -4, 1))
        bus.location.z = 1.36
        bus.rotation_euler.y = -pi / 2
        return assist(n, people, fire)
    return skid(n, bus, axles, fire)


def light_inside(on=True, behind=False, cool=False):
    lamp((-0.97, -1.34, 2.12), 49, "b6dfff", 1.64, (-1, 0, 1.47))
    lamp((-0.24, -1.02, 0.93), 27, "ffd7b6", 1.04, (-1, 0, 1.49))
    lamp((-1.93, -2.47, 1.48), 41, "c2dfff", 0.72, (-1, -2, 1))
    lamp((-1.83, 0.85, 2.26), 88, "9edbff", 0.88, (-1, 0, 1))
    if on:
        warm = lamp((-1.86, -0.32, 1.54), 41, "ff8630", 0.62, (-1.08, 0, 1.49))
        f = (
            blaze((-1.676, 1.927, 0.156), 1.49, 2.43)
            if behind
            else blaze((-1.61, 1.13, 0.54), 1.61, 2.1)
        )

        def fire(t):
            warm.data.energy = (0.17 if cool else 1) * (38 + 10 * sin(17 * t) + 7 * sin(26 * t))
            f(t)

        return fire


def harness(base, shoulder=False):
    belt = obj(None, par=base)
    matl = mat("1a2028", 0.68, grain=175)

    def webbing(pts, w):
        for a, b in zip(pts, pts[1:]):
            d = V(b) - V(a)
            o = box((V(a) + V(b)) * 0.5, (w, 0.014, d.length + 0.016), matl, 0.004, belt, profile=0.5)
            o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()

    webbing(
        (
            [
                (0.903, 0.05, 1.27),
                (0.779, -0.358, 1.194),
                (0.729, -0.442, 1.129),
                (0.654, -0.472, 1.011),
                (0.472, -0.369, 0.666),
            ]
            if shoulder
            else [
                (0.903, 0.05, 1.27),
                (0.849, -0.325, 1.178),
                (0.714, -0.422, 1.012),
                (0.472, -0.369, 0.666),
            ]
        ),
        0.064,
    )
    webbing(
        [(0.458, -0.358, 0.646), (0.684, -0.362, 0.634), (0.89, -0.287, 0.61), (0.927, 0.05, 0.55)],
        0.066,
    )
    buckle = obj(None, (0.449, -0.389, 0.666), base)
    box((0, 0, 0), (0.128, 0.065, 0.165), rubber, 0.021, buckle, profile=0.5)
    box((0, -0.034, 0), (0.099, 0.015, 0.123), chrome(), 0.007, buckle, profile=0.5)
    red = box((0, -0.048, 0), (0.082, 0.023, 0.103), led("ff2012", 0.52), 0.011, buckle, profile=0.5)
    label("PRESS", (0, -0.062, 0.006), 0.019, "ffe7c7", buckle)
    box((0, 0, 0.084), (0.09, 0.033, 0.007), rubber, 0.003, buckle, profile=0.5)
    return belt, buckle, red


def belted(n):
    up = n in ("fasten", "stat", "inside")
    base, _ = cabin(up=up)
    man = n in ("hook", "button", "inside", "fall")
    r = cast("npc_man" if man else "mike")
    rig.pose(r, "sit")
    state0 = capture(r)
    belt, buckle, red = harness(base, n in ("hero", "brace", "release"))
    if n in ("stat", "fasten", "brace", "release"):
        buckle.location = (0.381, -0.492, 0.706)
        if n != "fasten":
            rod((0.381, -0.49, 0.736), (0.466, -0.389, 0.69), 0.029, rubber, belt)
    if n == "fasten":
        # Pull both straps through the moving tongue, with their opposite ends fixed.
        runs = []
        for segment in belt.children:
            if segment.location.x < 0.61:
                segment.hide_render = True
        for anchor in ((0.714, -0.422, 1.012), (0.684, -0.362, 0.634)):
            band = box((0, 0, 0), (0.064, 0.014, 1), mat("1a2028", 0.68, grain=175), 0.004, base, profile=0.5)
            runs.append((band, V(anchor)))
        tongue = obj(None, par=base)
        box((0, 0, 0.064), (0.091, 0.032, 0.073), rubber, 0.008, tongue, profile=0.5)
        for i in (-1, 1):
            box((0.025 * i, 0, 0), (0.014, 0.013, 0.068), chrome(), 0.004, tongue, profile=0.5)
        box((0, 0, -0.031), (0.058, 0.014, 0.018), chrome(), 0.005, tongue, profile=0.5)
    rail_x = 0.839 if n == "hero" else 0.965
    if not up:
        rod((rail_x, -0.553, 0.605), (rail_x, -0.553, 1.313), 0.023, chrome(), base)
        for z in (0.605, 1.313):
            rod((rail_x, -0.553, z), (rail_x, -0.836, z), 0.024, seal, base)
        box((rail_x, -0.553, 1.115), (0.048, 0.049, 0.173), gold, 0.017, base)
    if n == "hero":
        lamp((-0.55, -0.82, 2.32), 46, "88ceff", 0.91, (-0.98, -0.29, 1.95))
        # The grip sits on a raised, rubber-coated section of the webbing.
        rod((0.533, -0.489, 0.824), (0.713, -0.512, 1.117), 0.026, mat("27323b", grain=121), base)
        for d in (0.047, 0.937):
            a = loc((0.533, -0.489, 0.824), (0.713, -0.512, 1.117), d)
            rod(a, a + V((0.009, -0.001, 0.015)), 0.031, chrome(), base)
        # Lower the resting lip corners for the concentrated close-up. Local shot data only.
        skin = part(r, "Skin")
        eyes = (r.data.bones["RightEye"].head_local + r.data.bones["LeftEye"].head_local) * 0.5
        key = skin.shape_key_add(name="Resolve", from_mix=False)
        vv = np.empty((len(key.data), 3), "f")
        key.data.foreach_get("co", vv.ravel())
        x, y, z = (np.array(skin.matrix_basis.to_3x3()) @ vv.T) - np.array(eyes)[:, None]
        vv[:, 2] -= 0.0063 * np.exp(
            -(((np.abs(x) - 0.028) / 0.013) ** 2)
            - ((z + 0.067) / 0.017) ** 2
            - ((y + 0.012) / 0.044) ** 2
        )
        key.data.foreach_set("co", vv.ravel())
        key.value = 1
        glow = lamp((-1.6, -0.669, 1.64), 12, "ff852b", 0.28, (-1.26, -0.34, 1.918))
    if up:
        lamp((0.28, -1.07, 1.83), 71, "c2e4ff", 1.17, (0.6, 0, 0.9))
        lamp((1.13, -0.39, 0.83), 23, "ffc186", 0.54, (0.63, 0, 1.05))
    else:
        fire = light_inside(cool=n == "hero")
    if n in ("brace", "release"):
        seat(base, -0.301, -0.323, True)
        for x, y, z in [(-1.184, -0.901, 0.69), (-0.65, -1.121, 0.381)]:
            box((x, y, z), (0.314, 0.396, 0.05), mat("21455b", grain=50), 0.021)
            for i in range(5):
                box((x, y + 0.071 * (i - 2), z + 0.026), (0.289, 0.017, 0.009), rubber, 0.004)
            rod((x + 0.132, y, z), (x + 0.132, y, 0.137), 0.031, chrome())
        rod((-1.228, -0.394, 2.198), (-0.906, -0.898, 2.109), 0.021, gold)
        for x, y, z in [(-1.558, -1.096, 1.504), (-0.556, -1.066, 1.583)]:
            rod((x - 0.107, y, z), (x + 0.107, y, z), 0.023, gold)
            rod((x + 0.107, y, z), (x + 0.107, y, 1.213), 0.021, chrome())
            rod((x + 0.107, y, 1.213), (x + 0.107, -0.811, 1.213), 0.021, chrome())
            rod((x + 0.107, -0.811, 1.213), (-0.67, -0.811, 1.213), 0.022, chrome())
            box((x + 0.107, -0.811, 1.213), (0.084, 0.068, 0.082), seal, 0.013)
        box((-0.031, -0.543, 0.529), (0.064, 0.612, 0.426), mat("28536b", grain=183), 0.031, base)
        for j in (-1, 1):
            rod(
                (-0.048, -0.538 + j * 0.28, 0.339),
                (-0.048, -0.538 + j * 0.28, 0.744),
                0.025,
                chrome(),
                base,
            )
            rod(
                (-0.051, -0.538 + j * 0.28, 0.493),
                (-0.279, -0.521 + j * 0.21, 0.471),
                0.026,
                chrome(),
                base,
            )
        rod((0.938, -0.394, 0.694), (0.938, -0.394, 1.294), 0.023, gold, base)
        rod((0.991, -0.41, 1.185), (0.991, 0.18, 1.185), 0.024, gold, base)
    for o in r.children:
        if o.get("part") == "Tailoring.005" and not up:
            # The loose end drops across the shirt along world gravity.
            verts = o.data.vertices
            hi = max(v.co.z for v in verts)
            for vertex in verts:
                f = max(0, hi - vertex.co.z)
                vertex.co.x -= f * 0.62
                vertex.co.y -= f * 0.27
                vertex.co.z += f * 0.23

    def step(t, u, n):
        blend(r, state0, state0, 0)
        fall = release = 0
        if not up:
            fire(t)
        if n == "fall":
            fall = clamp((t - when(5, "and drops")) / (when(5, "there") - when(5, "and drops")))
        if n == "release":
            release = smooth(t, when(8, "open"), when(8, "slow") + 0.2)
        press = {
            "hook": 0.27 + 0.47 * ease(u),
            "button": 0.74 + 0.24 * ease(u),
            "fasten": smooth(u, 0.1, 0.86),
            "fall": smooth(t, when(5, "punches"), when(5, "buckle")),
            "release": smooth(u, 0, 0.18),
        }.get(n, 0)
        brace = (
            1 if n == "release" else smooth(t, when(8, "feet"), when(8, "below")) if n == "brace" else 0
        )
        grab = (
            1
            if n == "release"
            else smooth(t, when(8, "one arm"), when(8, "locked") + 0.21) if n == "brace" else 0
        )
        drop = min(1, fall * fall * 1.4)
        dip = 0.044 * sin(10 * fall) * (fall > 0.8)
        breath = sin(t * 5.5)
        sway = 0.016 * sin(6 * t) if not up else 0.005 * cos(5 * t)
        r.location = (
            0.675 + sway - 1.32 * drop - 0.94 * release + dip,
            -0.113 - 0.47 * drop - 0.57 * release,
            0.593 - r.data.bones["Hips"].head_local.z + 0.011 * breath + 0.31 * release + 0.234 * drop,
        )
        tilt = 10 * (not up) + 11 * press + 4 * breath + 15 * release
        rotate(r, "Spine", xyz(tilt, -6 + 2 * sin(t * 6 - 0.7) + 23 * drop, 3 * sin(5 * t)))
        rotate(r, "Spine2", xyz(1.8 * breath, -2, 3 * sin(4 * t - 0.4)))
        absolute(
            r,
            "Head",
            xyz(
                (9 if not man else 17) + 11 * sin(t * 2.6 - 0.63) + 11 * press,
                -9 + 8 * sin(4 * t - 0.83),
                -15 + 9 * cos(t * 3 - 0.74) + 24 * drop,
            ),
        )
        if n == "hero":
            absolute(r, "Head", xyz(4 - 8 * smooth(u, 0.25, 0.78), -7, -7 - 18 * smooth(u, 0.23, 0.68)))
            glow.data.energy = 3.9 + 1.2 * sin(17 * t) + 0.61 * sin(11 * t)
        face(r, t, -6 + 6 * sin(4 * t), 5 + 12 * press, Focus=0.71, Pain=0.23 * release)
        if n == "hero":
            face(r, t, -8, -4, Focus=1, Smile=0, Relief=0, OpenMouth=0)
            for side, sg in sides:
                rotate(
                    r,
                    side + "Eye",
                    xyz(-1 - 5 * smooth(u, 0.16, 0.61), 0, -3 - 11 * smooth(u, 0.09, 0.68) - 1.32 * sg),
                )
        for s, i in sides:
            k = brace if i > 0 else smooth(brace, 0, 0.78)
            target = loc(
                (0.68 + i * 0.165 - 0.11 * (not up), -0.537, 0.104),
                (0.098, -0.537 + i * 0.071, 0.546 + i * 0.109),
                k,
            )
            target.x -= drop * 1.25 + 0.47 * release
            target.y -= 0.55 * drop
            target.z += 0.08 * sin(4 * t + i) * (not up) * (1 - k) + 0.29 * drop
            avoid = n in ("hook", "button") and i < 0
            if avoid:
                target.x += 0.153
            ankle(r, s, target, 0, 85 * k, pole=(0.156 if avoid else 0.3 * i, -1, 0.25))
        if n == "fasten":
            insert = smooth(u, 0.24, 0.837)
            at = loc((0.559, -0.536, 0.956), (0.381, -0.492, 0.803), insert)
            tongue.location = at
            tongue.rotation_euler.y = 0.36 * (1 - insert)
            contact(
                r,
                "Right",
                at + V((0.003, -0.018, 0.062)),
                (0.135, -0.394, 0.822),
                (0.76, 0.14, -0.63),
                (0.15, 1, 0),
                38,
            )
            for j, v in enumerate(((0.55, -0.34, -0.23), (0.37, -0.07, -0.46), (0.21, 0.37, -0.49)), 1):
                point(r, "RightHandThumb" + str(j), v)
            contact(
                r,
                "Left",
                (0.845, -0.347, 0.74),
                (1.106, -0.195, 0.71),
                (-0.39, -0.49, -1),
                (0, 0.2, -1),
                9,
            )
            eye = at + tongue.rotation_euler.to_quaternion() @ V((0, 0.018, 0.078))
            for band, anchor in runs:
                d = anchor - eye
                band.location = eye + d * 0.5
                band.scale.z = d.length + 0.008
                band.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        elif n == "stat":
            for side, i in sides:
                contact(
                    r,
                    side,
                    (0.683 + i * 0.149, -0.394, 0.729),
                    (0.69 + i * 0.391, -0.18, 0.774),
                    (-i * 0.166, -0.84, -0.5),
                    (0, 0.23, -1),
                    9,
                )
        else:
            if n == "hero" or (n == "brace" and not grab):
                contact(
                    r,
                    "Right",
                    (0.62, -0.501, 0.966) if n == "hero" else (0.636, -0.465, 0.977),
                    (0.213, -0.302, 0.731),
                    (0.91, 0.04, -0.49) if n == "hero" else (0.73, 0.21, 0.44),
                    (0.16, 0.99, -0.18),
                    58 if n == "hero" else 46,
                )
                # The thumb crosses back to the webbing, opposing the wrapped fingers.
                for j, v in enumerate(((0.12, 0.14, 0.73), (0.62, 0.33, 0.54), (0.47, 0.81, 0.12)), 1):
                    if n == "hero":
                        v = [(0.49, -0.04, 0.62), (0.79, 0.58, 0.07), (0.49, 0.82, -0.35)][j - 1]
                    point(r, "RightHandThumb" + str(j), v)
            else:
                # The index fingertip is the constraint. Uncurl only this digit.
                reach_button = press if n != "brace" else grab
                p = loc((0.418, -0.532, 0.71), (0.446, -0.459, 0.673), reach_button)
                if n in ("brace", "release"):
                    p += V((-0.068, -0.101, 0.04))
                if n == "brace":
                    p = loc((0.636, -0.465, 0.977), p, grab)
                p += V(
                    (
                        -0.884 * drop - 0.852 * release,
                        -0.59 * drop - 0.57 * release,
                        0.17 * drop + 0.13 * release,
                    )
                )
                contact(
                    r,
                    "Right",
                    p,
                    (p.x - 0.34, p.y + 0.264, p.z + 0.197),
                    (0.47, 0.37, -0.93),
                    (0.53, 0.61, 0.38),
                    47,
                    True,
                )
                for j, v in enumerate(
                    ((0.57, -0.22, -0.71), (0.22, 0.13, -0.84), (0.04, 0.54, -0.49)), 1
                ):
                    point(r, "RightHandThumb" + str(j), v)
            rail = loc((rail_x, -0.553, 1.046), (0.938, -0.394, 1.228), grab)
            rail += V(
                (
                    -0.942 * drop - 0.427 * release,
                    -0.53 * drop - 0.48 * release,
                    0.061 * drop + 0.156 * release,
                )
            )
            contact(
                r,
                "Left",
                rail,
                loc((1.247, -0.381, 0.815), (1.201, -0.241, 0.702), grab),
                (-0.528, -1, 0.04),
                (-1, 0.38, 0.03),
                53,
            )
        retract = max(smooth(fall, 0, 0.41), smooth(release, 0, 0.25))
        belt.scale.x = 1 - retract
        belt.location.x = 0.896 * (1 - belt.scale.x)
        red.location.y = -0.048 + 0.008 * press
        if not up:
            rot = xyz(0, -90 + 63 * drop + 51 * release)
            hip = r.data.bones["Hips"].head_local
            r.location = V((0, 0, 1.26)) + xyz(0, -90) @ (r.location + hip) - rot @ hip
            r.rotation_euler = rot.to_euler()
        if n == "release":
            climb_down(r, t)
        if n == "hook":
            cam(
                (-1.141 - 0.12 * u, -1.849 + 0.215 * u, 1.09 + 0.14 * u),
                (-1.031, -0.228, 1.859),
                35 + 2 * u,
                43 + 12 * u,
                0.005,
            )
        if n == "button":
            cam((-0.843, -1.114 + 0.09 * u, 1.483), (-0.719, -0.424, 1.702), 43 + 6 * u, 21, 0.001)
        if n == "hero":
            focal = joint(r, "LeftEye").lerp(joint(r, "RightEye"), 0.5)
            reveal = 1 - smooth(u, 0.16, 0.548)
            cam(
                focal + V((-0.251 + 0.122 * u, -1.061 + 0.24 * u - 0.297 * reveal, -0.178)),
                focal + V((0.083 + 0.104 * reveal, 0.015, 0.154 * reveal - 0.018)),
                45 + 7 * u - 7 * reveal,
                68 + 5 * u,
                0.0013,
                3.6,
            )
        if n == "fasten":
            cam(
                (0.321, -1.245 + 0.133 * u, 1.103),
                (0.443 + 0.061 * (1 - press), -0.483, 0.901 - 0.057 * press),
                42 + 5 * press,
                -7 * u,
            )
        if n == "stat":
            cam((-0.32 + 0.29 * u, -1.97, 1.47), (0.568, -0.2, 1.006), 42 + 6 * u, -5)
        if n in ("fall", "release", "brace"):
            side = drop + release
            if n == "brace":
                cam(
                    (-0.287 - 0.899 * u, -3.227 + 0.13 * u, 1.72 - 0.446 * u),
                    (-0.806 - 0.026 * grab, -0.25, 1.617),
                    34 + grab,
                    7 - 13 * u,
                )
            else:
                cam(
                    (
                        (-1.225 + 0.32 * u, -3.65 + 0.184 * u, 1.69 - 0.29 * side)
                        if n == "release"
                        else (-1.27, -3.49 + 0.53 * u, 1.77 - 0.64 * side)
                    ),
                    (
                        (-1.011, -0.676, 1.445 - 0.218 * side + 0.063 * sin(pi * side))
                        if n == "release"
                        else (-1.101, -0.25, 1.41 - 0.45 * side)
                    ),
                    35,
                    4 - 12 * side,
                    0.003 + 0.019 * sin(fall * pi) ** 6,
                )

    return step


def low_walk(r, t, hip, yaw, cycle=0.96, progress=0, reach_door=0):
    z = rad(yaw)
    u = t / cycle
    a = pi * 2 * u
    f = V((sin(z), -cos(z), 0))
    left = V((cos(z), sin(z), 0))
    r.rotation_euler = (0, 0, z)
    r.location = (
        V(hip)
        - V((0, 0, r.data.bones["Hips"].head_local.z))
        + left * 0.047 * sin(a)
        + V((0, 0, 0.031 * cos(a * 2)))
    )
    rotate(r, "Hips", xyz(53, 4 * sin(a), -6 * cos(a)))
    rotate(r, "Spine", xyz(16 + 2 * sin(t * 5), 0, 11 * cos(a - 0.46)))
    absolute(
        r, "Head", xyz(21 - 15 * reach_door + 5 * sin(a - 0.7), 7 * sin(a - 0.41), 9 * cos(a - 0.82))
    )
    update()
    for side, i in sides:
        v = (u + 0.5 * (i < 0)) % 1
        k = clamp((v - 0.61) / 0.39)
        offset = (0.305 - v + ease(k)) * progress * cycle
        foot = V(hip) + left * (i * 0.173) + f * (-0.46 + offset)
        foot.z = 0.221 + 0.086 * sin(pi * k)
        ankle(r, side, foot, 74, pole=(0.22 * i, -0.12, -1))
        w = (v + 0.5) % 1
        k = clamp((w - 0.61) / 0.39)
        offset = (0.305 - w + ease(k)) * progress * cycle
        hand = V(hip) + left * i * 0.285 + f * (0.68 + offset)
        hand.z = (
            0.082 + 0.109 * smooth(-hand.y, 1.403, 1.59) if not reach_door else 0.173
        ) + 0.122 * sin(pi * k)
        if i == 1:
            hand += f * reach_door * 0.192
        reach(
            r,
            side,
            hand,
            hand + left * i * 0.241 - f * 0.22 + V((0, 0, 0.28)),
            f + left * 0.06 * i,
            (0, 0, -1),
        )
    face(r, t, look=8 * cos(a - 0.64), Focus=0.77, OpenMouth=0.2 + 0.14 * sin(t * 7))


def smoke(clear_face=False):
    panels = []
    for i, y in enumerate([-0.68, 0.58, 1.91, -2.27]):
        o, f = layer((-1.16, y, 1.27 + 0.114 * i), 4.38, 1.87, True, angle=0.048 * i, seed=i)
        panels.append((o, f))

    def move(t):
        for i, (o, f) in enumerate(panels):
            o.location.z = (
                (1.919 if clear_face and i == 3 else 1.294) + 0.069 * i + 0.057 * sin(3 * t + i)
            )
            f(t * 0.71)

    return move


def bag():
    leather = mat("955733", grain=67)
    b = obj(None, (-1.19, -0.94, 0.226))
    box((0, 0, 0), (0.62, 0.188, 0.39), leather, 0.026, b, profile=0.5)
    box((0, -0.095, 0.085), (0.589, 0.031, 0.171), "76412b", 0.011, b, profile=0.5)
    for i in [-1, 1]:
        box((i * 0.184, -0.112, 0), (0.056, 0.022, 0.086), mat("ebc47e", 0.32, 0.8), 0.007, b, profile=0.5)
        rod((i * 0.108, 0, 0.175), (i * 0.097, 0, 0.245), 0.016, leather, b)
    rod((-0.097, 0, 0.245), (0.097, 0, 0.245), 0.018, leather, b)
    return b


def glasses():
    o = obj(None, (-1.21, -1.64, 0.111))
    m = mat("422520", 0.128, 0.39)
    for i in [-1, 1]:

        def pt(k):
            return (0.033 * i + 0.029 * sin(k * pi / 14), 0, 0.019 * cos(k * pi / 14))

        for k in range(28):
            rod(pt(k), pt(k + 1), 0.00172, m, o)
        rod((i * 0.061, 0, 0.007), (i * 0.069, 0.126, -0.013), 0.00144, m, o)
        ball((i * 0.033, 0, 0), (0.056, 0.005, 0.036), mat("513221", 0.077, 0.89), o)
    rod((-0.006, 0, 0.006), (0.006, 0, 0.006), 0.00172, m, o)
    return o


def phone():
    o = obj(None, (0, 0, 1.38))
    box((0, 0, 0), (0.084, 0.013, 0.171), chrome(), 0.006, o)
    box((0, -0.0068, 0), (0.081, 0.003, 0.168), rubber, 0.0014, o)
    box((0, -0.0085, 0), (0.075, 0.001, 0.156), led("173843", 0.6), 0, o)
    label("911", (0, -0.01, 0.032), 0.032, led("ffffff", 2), o)
    label("EMERGENCY", (0, -0.01, 0.058), 0.0075, led("e4f9ff", 1.2), o)
    rod((0, -0.01, -0.038), (0, -0.011, -0.038), 0.015, led("27d783", 1.2), o)
    label("CALL", (0, -0.012, -0.038), 0.0076, "ffffff", o)
    return o


def aisle(n):
    if n == "call":
        background = distant_fire()
        o = phone()
        o.scale = (1.17, 1.17, 1.17)
        r = cast("mike", True)
        # Three-quarter split angle. Put the display in front of his cheek.
        lamp((0.82, 0.44, 2.18), 88, "ff9237", 0.68, (0, 0, 1.62))
        glow = lamp((-0.108, -0.37, 1.473), 5, "95eaff", 0.192, (0, 0, 1.68))
        lamp((0.72, -0.793, 1.52), 15, "afcaff", 0.8, (0, 0, 1.55))
        lamp((-0.49, -0.72, 2.13), 11, "ffda93", 0.76, (0, 0, 1.67))

        def call(t, u, n):
            background(t)
            z = smooth(u, 0.04, 0.59)
            tap = smooth(t, when(12, "nine"), when(12, "one one"))
            r.location.z = -0.038 + 0.008 * sin(4 * t)
            absolute(r, "Head", xyz(24 - 6 * z, 2, -19))
            rotate(r, "Spine", xyz(4, 0, -9))
            face(r, t, look=-5, down=9, Focus=0.93, OpenMouth=0.028)
            o.rotation_euler = (0.21, -0.167 + 0.103 * z, 0.51)
            o.location = (-0.138, -0.494 + 0.026 * z, 1.375 + 0.092 * z + 0.004 * sin(6 * t))
            glow.data.energy = 0.69 + 0.57 * tap
            update()

            def to(p):
                return o.matrix_world @ V(p)

            contact(
                r,
                "Right",
                to((-0.032, 0.006, -0.007)),
                (-0.49, -0.266, 1.142),
                o.matrix_world.to_quaternion() @ V((-0.92, -0.22, 0.21)),
                o.matrix_world.to_quaternion() @ V((0, -1, 0)),
                61,
            )
            contact(
                r,
                "Left",
                to((0.008 + 0.043 * (1 - tap), -0.016 - 0.035 * (1 - tap), -0.04)),
                (0.29, -0.452, 1.22),
                (-1, -0.05, 0.61),
                (0, 1, -0.64),
                36,
                True,
            )
            cam(
                (0.226 - 0.156 * z, -1.382 + 0.153 * z, 1.632),
                (-0.106, -0.336, 1.57 + 0.034 * z),
                45 + 2 * u,
                0,
                0.0006,
                5.3,
            )

        return call
    window = n in ("window", "support")
    base, (h, sp) = cabin(empty=True, vent=window)
    fire = light_inside(behind=n == "low")
    if n not in ("escape", "glasses", "case", "handle") and not window:
        haze = smoke(n == "fumes")
    else:
        haze = None
    if n in ("door", "fumes", "low", "handle", "escape", "support"):
        r = cast(
            "npc_man" if n in ("door", "fumes") else "npc_woman" if n == "escape" else "mike", True
        )
    if n == "fumes":
        squint = strain(r)
        lamp((-0.49, -2.89, 1.82), 26, "bfddff", 0.784, (-1.13, -1.99, 1.77))
    if n == "handle":
        # View through the opening, just beyond the overturned roof.
        box((-10, 0, -0.053), (16, 28, 0.095), mat("293948", 0.23, 0.38, grain=6))
        box((-4, 0, 0.008), (0.127, 22, 0.012), shell)
        for j in range(-1, 6):
            y = 2 * j
            rod((-6.4, y, 0.05), (-6.4, y, 0.85), 0.064, chrome())
            rod((-6.4, y, 0.67), (-6.4, y + 2, 0.67), 0.073, chrome())
            box((-6.4, y, 0.85), (0.081, 0.174, 0.063), led("ffb33f", 2))
            box((-9.1, y, 3.5), (2, 2.03, 7.1), "192638")
            for k in range(3):
                box(
                    (-8.088, y, 1.27 + 1.8 * k),
                    (0.053, 1.23, 0.68),
                    led(["ffd08d", "68cfff"][(j + k) % 2], 1.5),
                )
        lamp((-4, 3, 3.21), 414, "8cd3ff", 0.68, (-4, 2, 0))
    if n == "escape":
        box((-3.8, 0, -0.08), (3, 6, 0.145), mat("34475a", 0.2, 0.4, grain=6))
        lamp((-4.38, -0.697, 2.273), 41, "92d6ff", 1.24, (-2.49, 0, 1.17))
        lamp((-2.758, 1.132, 1.914), 16, "ffad5c", 0.74, (-2.65, 0, 1.22))
    if window:
        w = obj(None, (-1.77, -0.93, 2.45))
        box((0.517, 0, 0.01), (1.053, 1.473, 0.041), mat("355067", 0.163, 0.34), 0.016, w)
        for j in [-1, 1]:
            box((0.517, j * 0.711, 0), (1.13, 0.052, 0.082), chrome(), 0.018, w)
        box((0.918, 0, -0.028), (0.139, 1.33, 0.021), led("ba241a", 0.74), 0.01, w)
        sign = label("EMERGENCY EXIT", (0.918, 0, -0.044), 0.126, led("ffffff", 1.52), w)
        sign.rotation_euler = (-pi, 0, pi / 2)
        rod((0.717, -0.25, -0.079), (0.717, 0.25, -0.079), 0.028, gold, w)
        rod((-0.675, -1.307, 1.84), (-0.675, -0.51, 1.84), 0.024, chrome())
        for side_y in (-1.307, -0.51):
            rod((-0.675, side_y, 1.84), (-0.47, side_y, 1.84), 0.021, chrome())
            rod((-0.47, side_y, 1.838), (-0.47, side_y, 2.42), 0.021, chrome())
            for x in (-0.675, -0.47):
                ball((x, side_y, 1.84), (0.064,) * 3, seal)
        lamp((-0.9, -1.1, 3.21), 179, "abdbff", 1, (-1, -1, 1.5))
    if n == "case":
        b = bag()
    if n == "glasses":
        g = glasses()
        box((-1.22, -2.08, 0.22), (0.202, 0.025, 0.014), led("ff7628", 8), 0.005)
        lamp((-1.19, -1.695, 0.242), 1.4, "ff7628", 0.087)

    def step(t, u, n):
        fire(t)
        if haze:
            haze(t)
        if n in ("low", "door"):
            atdoor = n == "door"
            v = smooth(t, when(5, "door"), when(5, "flat")) if atdoor else 0
            speed = 0.532 if atdoor else 0.651
            a, btime = SHOTS[n]
            travel = min(t - a, when(5, "door") - a) if atdoor else t - a
            y = (0.01 if atdoor else 0.847) - travel * speed
            low_walk(r, t, (-1.13, y, 0.573), 0, 1.104, speed * (1 - v), v)
            if atdoor:
                cam(
                    (-0.39, -2.92 - 0.18 * u, 1.99 + 0.27 * u),
                    (-1.13, y - 0.721 - v * 0.43, 0.49 - v * 0.29),
                    36,
                    -13 + 28 * u,
                )
            else:
                cam(
                    (-1.73 + 0.29 * u, y - 2.47, 0.31 + 0.4 * u),
                    (-1.12, y - 0.57, 0.914),
                    32,
                    5 - 7 * u,
                )
        if n == "fumes":
            rise = smooth(t, when(5, "stands"), when(5, "windows"))
            up = smooth(t, when(5, "reach"), when(5, "overhead"))
            cough = smooth(t, when(5, "smoke"), when(5, "breaths"))
            d = smooth(t, when(5, "breaths"), when(5, "he never"))
            r.location = (
                -1.12 + 0.088 * sin(5 * t),
                -1.883,
                0.16 - 0.53 * (1 - rise) - 0.77 * d + 0.029 * sin(12 * t) * cough,
            )
            rotate(r, "Hips", xyz(13 * (1 - rise), -4 * sin(t * 5), 0))
            rotate(r, "Spine", xyz(29 * (1 - rise) + cough * 16 + 53 * d, 13 * d, 0))
            spasm = sin(14 * t) ** 4 * cough
            squint.value = 0.22 + 0.38 * up + 0.28 * spasm
            absolute(r, "Head", xyz(-17 * rise + 29 * cough + 13 * d + 10 * spasm, 4, 13))
            rotate(r, "Spine2", xyz(9 * spasm))

            update()
            for s, i in sides:
                ankle(r, s, (-1.12 + i * 0.164, -1.933 + i * 0.115, 0.223), pole=(0.33 * i, -1, 0))
                knee = joint(r, s + "Leg") + V((0, -0.085, 0.047))
                rim = V((-1.149 + i * 0.313, -2.061, 2.425))
                action = smooth(up, 0.03, 0.99)
                q = knee.lerp(rim, action)
                mouth = joint(r, "Head") + V((-0.046, -0.196, -0.066))
                guard = mouth if i < 0 else joint(r, "Spine2") + V((0.091, -0.161, 0.053))
                q = q.lerp(guard, cough)
                if i < 0:
                    q += V((-0.228, -0.072, -0.315)) * sin(pi * cough)
                q = q.lerp(V((-1.123 + i * 0.317, -2.499, 0.168)), smooth(d, 0.1, 0.97))
                elbow = joint(r, s + "Arm") + V((0.32 * i, -0.224, -0.286))
                toward = V((-0.19 * i, -0.66, -1)).lerp(V((0.16 * i, -1, 0.195)), action)
                toward = toward.lerp(V((-0.76 * i, 0.09, 0.571)), cough * (1 - d))
                normal = V((0, 1, -0.25)).lerp(V((0, 0, 1)), action)
                normal = normal.lerp(V((0, 1, -0.29)), cough)
                normal = normal.lerp(V((0, 0, -1)), d)
                contact(r, s, q, elbow, toward, normal, 6 + 13 * cough * (1 - d))
            cam(
                (-0.77, -3.56, 1.36 + 0.23 * rise - 0.58 * d),
                (-1.12, -1.96, 1.147 + 0.521 * rise - 0.915 * d),
                33 + u * 6,
                -7 + 16 * d,
            )
        if n == "glasses":
            g.location.z = (
                0.17
                + 0.215 * max(0, 1 - 8 * u * u)
                + 0.024 * abs(sin(37 * (u - 0.35))) * max(0, 1 - u * 1.53)
            )
            g.rotation_euler = (
                0.15 + 1.2 * (1 - smooth(u, 0, 0.43)),
                0.34 * (1 - smooth(u, 0, 0.35)),
                -0.19,
            )
            cam(
                (-1.267 + 0.08 * u, -1.981 + 0.091 * u, 0.229),
                (-1.211, -1.635, 0.171),
                44,
                4,
                0.0003,
                6,
            )
        if n == "find":
            q = smooth(t, when(10, "front"), when(10, "hatch most"))
            cam(
                (-0.477, -1.38 + 0.83 * q, 0.816 + 0.383 * q),
                loc((-1.12, -2.49, 0.093), (-2.219, 0, 1.261), q),
                27 + 8 * q,
                5 * sin(pi * q),
            )
        if n in ("handle", "escape"):
            twist = smooth(t, when(10, "turn"), when(10, "handle"))
            push = smooth(t, when(10, "handle"), SHOTS["escape"][0])
            drive = smooth(t, when(10, "turn"), when(10, "handle"))
            sp.rotation_euler.x = pi * 0.46 * twist
            h.rotation_euler.y = 1.32 * push
            if n == "handle":
                r.location = (
                    -1.38 - 0.15 * drive - 0.377 * push,
                    0.046 - 0.116 * push,
                    -0.186 + 0.037 * sin(t * 5) - 0.09 * push,
                )
                r.rotation_euler.z = -pi / 2
                rotate(r, "Hips", xyz(3 + push * 3, -4 * twist, 2))
                rotate(r, "Spine", xyz(4 + 5 * push, 2, 6 * drive + 12 * push))
                absolute(r, "Head", xyz(26 - 18 * push, 6, -17 + 24 * push))
                face(r, t, Focus=0.93, Pain=0.49 * push, down=12)
                update()
                for s, i in sides:
                    ankle(r, s, (-1.397 - 0.143 * i, -i * 0.232, 0.162), pole=(i * 0.31, -1, 0))
                    goal = sp.matrix_world @ V((0.094, -i * 0.144, 0.014))
                    target = loc((-1.73, -i * 0.301, 1.023), goal, smooth(u, 0.04, 0.42))
                    rot = sp.matrix_world.to_quaternion()
                    # The lower grip moves beyond arm length as the top hinge opens.
                    # Release it after the twist and plant this palm on the fixed jamb.
                    plant = smooth(u, 0.76, 0.869) if i > 0 else 0.0
                    target = loc(target, (-2.16, -0.561, 1.238), plant)
                    target.x += 0.082 * sin(pi * plant)
                    contact(
                        r,
                        s,
                        target,
                        (-1.54, -i * (0.54 + 0.172 * plant), 0.83 + 0.092 * plant),
                        loc(rot @ V((-0.76, 0, 0.68)), (-0.11, -0.028, 1), plant),
                        loc(rot @ V((-0.48, 0, -1)), (-1, 0.153, 0.02), plant),
                        8 + 42 * smooth(u, 0.26, 0.48) - 42 * plant,
                    )
                cam(
                    (-0.993 - 0.11 * u, -1.02 - 0.28 * u, 1.593 - 0.11 * u),
                    (-1.872 - 0.299 * push, -0.065, 1.228 + 0.033 * push),
                    31 + 2 * twist,
                    -2 + 3 * u,
                )
            else:
                out = smooth(u, 0.53, 0.97)
                x = -1.791 - 1.54 * u
                r.rotation_euler.z = -pi / 2
                r.location = (x, 0, 1.034 - r.data.bones["Hips"].head_local.z - 0.327 * out)
                rotate(r, "Hips", xyz(34 - 25 * out, 0, -6))
                rotate(r, "Spine", xyz(22 - 9 * out, 7 * sin(9 * u), 4))
                absolute(r, "Head", xyz(9 + 12 * out, 5, 8))
                face(r, t, down=12, OpenMouth=0.21)
                for side, i in sides:
                    advance = smooth(u, 0.08 + 0.23 * (i < 0), 0.71 + 0.21 * (i < 0))
                    ground = smooth(u, 0.414 + 0.171 * (i < 0), 0.779 + 0.166 * (i < 0))
                    foot = (-1.826 - 1.15 * advance, -0.148 * i, 0.86 - 0.757 * ground)
                    ankle(r, side, foot, 46 * (1 - ground), pole=(0.22 * i, -1, 0.26))
                    release = smooth(u, 0.41 + 0.064 * i, 0.82 + 0.06 * i)
                    target = loc(
                        (-2.349, -0.381 * i, 0.748), (x - 0.45, -0.29 * i, 0.628 + 0.24 * i), release
                    )
                    contact(
                        r, side, target, (x - 0.084, -i * 0.49, 1.166), (-1, 0, -0.17), (0, 0, -1), 10
                    )
                cam(
                    (-4.129 - 1.12 * u, -0.263, 1.119 + 0.201 * u),
                    (-2.46 - 1.24 * u, 0, 1.151),
                    28,
                    -3 + 6 * u,
                )
        if window:
            v = smooth(t, when(11, "and have"), when(11, "hold"))
            w.rotation_euler.y = -0.216 * v + 0.021 * sin(16 * t) * v
            if n == "window":
                cam((-0.22, -0.93, 0.685 + 0.389 * u), (-0.961, -0.93, 2.45), 24, 0)
            else:
                r.location = (-0.982, -0.863, 0.283 + 0.05 * v)
                boxpos = V((-1, -0.853, 0.14))
                if not hasattr(step, "podium"):
                    step.podium = box(boxpos, (0.93, 0.877, 0.28), seal, 0.036)
                absolute(r, "Head", xyz(-32 + 8 * cos(t * 4), -5, -12))
                rotate(r, "Spine", xyz(3, 5 * sin(4 * t), 5))
                face(r, t, down=-14, Focus=0.71)
                update()
                for s, i in sides:
                    ankle(r, s, (-1 + i * 0.156, -0.85 + i * 0.067, 0.373))
                rot = w.matrix_world.to_quaternion()
                contact(
                    r,
                    "Right",
                    w.matrix_world @ V((0.53, -0.086, -0.053)),
                    (-1.52, -1.13, 1.93),
                    rot @ V((0.91, -0.35, 0)),
                    rot @ V((0, 0, 1)),
                    4,
                )
                contact(
                    r,
                    "Left",
                    (-0.672, -0.984, 1.842),
                    (-0.56, -0.892, 1.293),
                    (0.78, 0.07, 0.58),
                    (0.77, 0, -1),
                    52,
                )
                cam(
                    (-0.385, -2.67 + 0.12 * u, 1.396 + 0.19 * u), (-0.995, -0.937, 1.98), 27, -8 + 6 * u
                )
        if n == "case":
            b.rotation_euler.z = 0.343
            cam((-0.811, -2 + 0.15 * u, 0.966), (-1.193, -0.932, 0.292), 37, 8)

    return step


def circus():
    r = cast("npc_b")
    # A bespoke cobalt unitard on the extra's body.
    silk = mat("2255af", 0.29, 0.14)
    for o in r.children:
        if o.get("part") in ("Jacket", "Trousers", "Coat skirts", "Tailoring"):
            for i in range(len(o.data.materials)):
                o.data.materials[i] = silk
    gilt = mat("efbd4c", 0.35, 0.53)
    cyl((0, 0, -0.11), 2.8, 0.21, gilt)
    cyl((0, 0, -0.049), 2.72, 0.098, "82243e")
    cyl((0, 0, -0.027), 1.91, 0.057, "d4a15c")
    for i in range(-30, 31):
        ball((i * 0.235, 3.21 + 0.151 * sin(i * 2), 2.3), (0.434, 0.41, 8), ["7a142c", "531833"][i % 2])
        ball((i * 0.225, 2.836, 3.48 + 0.142 * cos(i * 0.34)), (0.1,) * 3, led("ffce75", 5))
    cats = []
    for i in range(3):
        x = (i - 1) * 0.784
        z = [1.39, 1.86, 1.39][i]
        fur = ["d98140", "efe6d7", "646373"][i]
        cyl((x, 1.235, z / 2), 0.281, z, "184f69")
        cyl((x, 1.235, z), 0.317, 0.075, gilt)
        c = obj(None, (x, 1.212, z))
        ball((0, 0, 0.184), (0.292, 0.266, 0.372), fur, c)
        ball((0, -0.075, 0.42), (0.413, 0.337, 0.359), fur, c)
        for j in [-1, 1]:
            ball((j * 0.091, -0.223, 0.455), (0.069, 0.048, 0.082), rubber, c)
            ball((j * 0.079, -0.245, 0.473), (0.019,) * 3, "ffffff", c)
            ball((j * 0.042, -0.231, 0.371), (0.103, 0.066, 0.075), "fae0c8", c)
            mesh(
                (0, 0, 0),
                [
                    (j * 0.174, -0.088, 0.682),
                    (j * 0.024, -0.172, 0.504),
                    (j * 0.196, -0.181, 0.461),
                    (j * 0.133, 0.05, 0.452),
                ],
                [(0, 1, 2), (2, 3, 0), (0, 3, 1)],
                fur,
                c,
            )
            for k in range(3):
                rod((j * 0.069, -0.26, 0.38), (j * 0.255, -0.25, 0.34 + k * 0.042), 0.003, "ffffff", c)
        ball((0, -0.265, 0.402), (0.041, 0.033, 0.034), "ad6561", c)
        sign = obj(None, (0.17, -0.152, 0.16), c)
        rod((0, 0, 0), (0, 0, 0.591), 0.021, gilt, sign)
        box((0, 0, 0.692), (0.427, 0.04, 0.326), gilt, 0.02, sign)
        box((0, -0.019, 0.692), (0.391, 0.024, 0.291), "fffee4", 0.012, sign)
        label("10", (0, -0.038, 0.693), 0.27, "151a27", sign)
        cats.append((c, sign))
    lamp((0, -1.41, 4.71), 525, "ffdeb7", 1.7, (0, 0, 0.2))
    lamp((-1.74, 0.46, 2.96), 183, "9bbaff", 1.04, (0, 0, 1))
    d = bpy.data.lights.new("Spot", "SPOT")
    d.energy = 1360
    d.spot_size = 0.79
    d.spot_blend = 0.29
    obj(d, (0, -0.56, 4.21))

    def step(t, u, n):
        lift = clamp((u - 0.119) / 0.486)
        tuck = sin(pi * lift) ** 2
        bend = 0.196 * (sin(pi * clamp(u / 0.13)) + sin(pi * clamp((u - 0.594) / 0.17)))
        show = smooth(u, 0.583, 0.862)
        for i, (c, sign) in enumerate(cats):
            c.rotation_euler.z = 0.18 * sin(9 * t + i)
            sign.rotation_euler.y = 1.66 * (
                1 - smooth(u, 0.63 + 0.045 * i, 0.81 + 0.045 * i)
            ) + 0.076 * sin(i + 13 * t)
        rot = xyz(360 * ease(lift))
        hip = r.data.bones["Hips"].head_local
        r.rotation_euler = rot.to_euler()
        r.location = (
            V((-0.32 + 0.64 * lift, -0.681, hip.z - bend + 1.28 * 4 * lift * (1 - lift))) - rot @ hip
        )
        rotate(r, "Spine", xyz(31 * tuck + 76 * bend, 0, 0))
        absolute(r, "Head", xyz(18 * tuck - 5 * show))
        for s, i in sides:
            point(r, s + "Arm", (i * (0.31 + show), -0.84 * tuck, -0.881 + 1.42 * show - 0.73 * tuck))
            point(r, s + "ForeArm", (i * (0.24 + show), -0.28, -0.98 + 1.51 * show + 1.13 * tuck))
            point(r, s + "UpLeg", (i * 0.098, -1.52 * tuck - 3 * bend, -1 + 1.755 * tuck))
            point(r, s + "Leg", (i * 0.04, 1.16 * tuck + 3 * bend, -1 + 0.38 * tuck))
            absolute(r, s + "Foot", xyz(34 * tuck))
        face(r, t)
        cam(
            (0.81 - 1.21 * u, -5.34 + 0.41 * u, 1.64),
            (0, 0, 1.471 + 0.25 * tuck),
            35 + 2 * u,
            3 * sin(2 * pi * u),
        )

    return step


def skid_inside():
    base, _ = cabin(up=True)
    characters = []
    for name, x, y in (("mike", 0.69, 0), ("npc_woman", -0.69, 0), ("npc_man", 0.245, 1.23)):
        r = cast(name)
        rig.pose(r, "sit")
        anchor = obj(None, (x - 0.69, y, 0), base)
        harness(anchor)
        rod((0.421, -0.59, 0.943), (0.96, -0.59, 0.943), 0.02, chrome(), anchor)
        for dx in (0.421, 0.96):
            rod((dx, -0.59, 0.943), (dx, -0.59, 0.23), 0.023, seal, anchor)
        characters.append((r, x, y))
    thrown = bag()
    cup = obj()
    cyl((0, 0, 0), 0.048, 0.124, "c45d34", cup)
    cyl((0, 0, 0.062), 0.053, 0.013, shell, cup)
    lamp((0.3, -0.613, 1.029), 48, "ff5929", 0.51)
    lights = [lamp((x, -0.88, 1.85), 64, "c7eaff", 0.91, (x, 0, 0.94)) for x in (0.7, -0.7)]

    def step(t, u, n):
        f = smooth(u, 0.08, 0.92)
        for j, (r, x, y) in enumerate(characters):
            whiplash = sin(pi * min(1, u * 1.26 - 0.064 * j))
            r.location = (
                x - 0.062 * f,
                y - 0.107,
                0.59 - r.data.bones["Hips"].head_local.z - 0.043 * f,
            )
            rotate(r, "Hips", xyz(4 * f, -7 * f, 0))
            rotate(r, "Spine", xyz(7 + 5 * whiplash, -17 * whiplash - 5 * f, 3 * whiplash))
            absolute(r, "Head", xyz(2 + 14 * f, -26 * smooth(u, 0.26, 0.94), -9 - 11 * whiplash))
            face(r, t + j, down=-5, look=-11, Shout=0.43 * f, Blink=0.84 * smooth(u, 0.52, 0.87))
            for side, i in sides:
                ankle(r, side, (x + 0.168 * i - 0.064 * f, y - 0.485, 0.104))
                contact(
                    r,
                    side,
                    (x + 0.195 * i, y - 0.59, 0.943),
                    (x + i * 0.407, y - 0.311, 0.651),
                    (0, -1, -0.48),
                    (0, 0, -1),
                    51,
                )
        thrown.location = (1.12 - 2.42 * f, -0.75 - 0.28 * f, 1.977 - 0.503 * f * f)
        thrown.rotation_euler = (2.84 * f, 0.28 + 4.2 * f, 0.26)
        cup.location = (0.41 - 1.58 * u, -0.541, 1.239 + 0.53 * sin(pi * u))
        cup.rotation_euler = (3 * u, 6 * u, 1)
        flash = 0.13 if int(12 * u) in (3, 6, 7, 10) else 1
        for l in lights:
            l.data.energy = 79 * flash
        for m in mats.values():
            bs = m.node_tree.nodes.get("Principled BSDF")
            if m.name.startswith("cff5ff"):
                bs.inputs["Emission Strength"].default_value = flash * 4
        cam(
            (-0.175 + 0.29 * u, -2.55 + 0.131 * f, 1.17 + 0.081 * f),
            (0, 0.236, 1.1),
            19.2,
            -4 - 17 * f,
            0.019,
        )

    return step


def climb_down(r, t):
    """Hand-over-hand support and two distinct weight transfers, in the overturned world."""
    z0 = when(8, "clicks")
    end = SHOTS["release"][1]
    q = clamp((t - z0) / (end - z0))
    if not q:
        return
    descend = smooth(q, 0.15, 1)
    first = smooth(q, 0.16, 0.46)
    second = smooth(q, 0.48, 0.795)
    lower = smooth(q, 0.81, 1.0)
    turn = smooth(q, 0.12, 0.89)
    hip = r.data.bones["Hips"].head_local
    start = transform(r) @ hip
    centre = loc(start, (-0.91, -0.715, 1.261), smooth(q, 0.1, 0.744))
    centre += V((-0.049 * lower, -0.141 * lower, -0.314 * lower))
    centre.x += 0.062 * sin(first * pi) - 0.064 * sin(second * pi)
    rot = xyz(0, -90 + 78 * turn)
    r.location = centre - rot @ hip
    r.rotation_euler = rot.to_euler()
    absolute(r, "Head", xyz(14 + 17 * turn, 2, 13 * turn - 9))
    rotate(r, "Spine", xyz(17 + 6 * turn, -6 + 6 * descend, -13 * turn))
    for s, i in sides:
        weight = second if i > 0 else first
        initial = V((-0.546 - i * 0.109, -0.537 + i * 0.071, 1.358))
        target = V((-0.65, -1.121, 0.499)) if i > 0 else V((-1.184, -0.901, 0.808))
        goal = loc(initial, target, weight)
        goal.z += 0.062 * sin(weight * pi)
        goal.y -= (0.24 if i > 0 else 0.13) * sin(weight * pi)
        ankle(r, s, goal, 13 * sin(weight * pi), 85 - 78 * turn, pole=(0.25 * i, -1, 0.29))
    hold = loc((-1.228, -0.394, 2.198), (-0.906, -0.898, 2.109), smooth(q, 0.08, 0.413))
    left = loc(hold, (-0.556, -1.066, 1.583), lower)
    contact(
        r,
        "Left",
        left,
        (-0.609, -0.602, 1.839 - 0.26 * turn),
        (-0.04, -1, -0.47),
        (-0.12, 0.38, -1),
        56 - 20 * sin(pi * lower),
    )
    # Take the lower bar with the free hand before letting go of the high one.
    right = smooth(q, 0.06, 0.458)
    if right:
        pose = capture(r)
        contact(
            r,
            "Right",
            (-1.558, -1.096, 1.504),
            (-1.719, -0.853, 1.184 - 0.061 * turn),
            (-0.6, -0.86, -0.12),
            (-0.09, 0.27, -1),
            53,
        )
        blend(r, pose, capture(r), right)


def strain(r):
    # The passenger rig has no expression controls. Lower the lids and knit the brow.
    skin = part(r, "Skin")
    if not skin.data.shape_keys:
        skin.shape_key_add(name="Basis")
    key = skin.shape_key_add(name="Squint", from_mix=False)
    v = np.empty((len(key.data), 3), "f")
    key.data.foreach_get("co", v.ravel())
    eyes = (r.data.bones["RightEye"].head_local + r.data.bones["LeftEye"].head_local) * 0.5
    x, y, z = (v - np.float32(eyes)).T
    w = np.exp(-(((abs(x) - 0.032) / 0.019) ** 4) - ((y + 0.01) / 0.03) ** 2)
    v[:, 2] -= w * (
        0.006 * np.exp(-(((z - 0.006) / 0.008) ** 2))
        - 0.003 * np.exp(-(((z + 0.006) / 0.005) ** 2))
        + 0.003 * np.exp(-(((z - 0.017) / 0.012) ** 2))
    )
    key.data.foreach_set("co", v.ravel())
    return key


def distant_fire():
    # The raised crown of the road keeps the vehicle just above the hand.
    panorama()
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (
        0.012,
        0.025,
        0.058,
        1,
    )
    box((0, 10, -0.11), (99, 122, 0.2), mat("374250", 0.22, 0.41, grain=7))
    lane = obj(None, (-15.27, 42.42, 0.85))
    lane.rotation_euler.z = -0.45
    bus = coach()
    coach_detail(bus)
    bus.parent = lane
    bus.location = (1.54, 0, 1.36)
    bus.rotation_euler.y = -pi / 2
    box((0, 0, -0.16), (42, 17, 0.31), mat("273246", 0.24, 0.31, grain=12), 0, lane)
    lamp((-21, 31, 8), 3760, "aadfff", 6, (-15, 42, 1.6))
    lamp((-3, -5, 3.1), 648, "ff8737", 3.1, (0, 0, 1.12), lane)
    lamp((3, -7, 4), 751, "81d4ff", 2.4, (0, 0, 1.02), lane)
    lights = [
        blaze((-1.47, y, 1.24), 5, h, -1.33, par=lane, seed=y, jets=True)
        for y, h in [(-3.2, 4.6), (-1.1, 5.75), (1.59, 7.05), (3.7, 5.93)]
    ]
    for x in (-36, -29, -24, 1, 5):
        rod((x, 45, 0), (x, 45, 6.4), 0.086, chrome())
        ball((x, 45, 6.4), (0.52, 0.52, 0.21), led("ffc07b", 6))

    def advance(t):
        for fn in lights:
            fn(t)

    return advance
