"""Pavement-level inserts. All positions are in metres, angles in radians."""

from set_bus import *
from acting import *


def light_street(n):
    for x, y, c in [
        (-7, 3, "ffae43"),
        (7, 8, "38dfff"),
        (-8, -5, "7ae4ff"),
        (8, -4, "ff7634"),
        (-6, 18, "ffa76a"),
    ]:
        lamp((x, y, 4), 1520, c, 3, (0, y - 1, 1))
        if n == "wreck" and x > 0 and y > 0:
            continue
        o = obj(None, (x, y, 3.8))
        o.rotation_euler.z = -math.copysign(1.17, x)
        box((0, 0, 0), (3.6, 0.19, 1.21), seal, 0.077, o)
        for j in (-1, 1):
            box((0, -0.106, 0.531 * j), (3.54, 0.034, 0.047), led(c, 7), 0.01, o)
        for k in range(-2, 3):
            for i in (-1, 1):
                box(
                    (k * 0.632, -0.109, 0.187 * i), (0.47, 0.03, 0.142), led(c, 4), 0.011, o
                ).rotation_euler.y = (0.64 * i)
        rod((0, 0, -3.81), (0, 0, -0.4), 0.063, chrome(), o)
    lamp((1.6, 8, 7.4), 3890, "9feaff", 4, (0, 0, 1.63))
    lamp((-1, -8, 6.2), 2460, "9bd5ff", 5, (0, -2, 0.61))
    for j in range(38):
        x = random.uniform(-5.7, 5.7)
        y = random.uniform(-11, 21)
        ball(
            (x, y, 0.001),
            (random.uniform(0.28, 1.7), random.uniform(0.7, 3.3), 0.009),
            mat("293344", 0.08, 0.51, grain=5),
        )


def skid(n, bus, axles, fire):
    drops = []
    spray = n == "wheel"
    if spray:
        lamp((0.5, 4.55, 2.8), 540, "b1e9ff", 2.3, (1, 4, 0), bus)
    if n in ("roll", "engine", "wheel"):
        for k in range(380 if spray else 296):
            material = (
                random.choice([led("c8eeff", 1.32), chrome(), led("6ac2e2", 0.63)])
                if spray
                else random.choice([led("ffbb22", 11), led("ff6b11", 9), chrome(), led("a6d7ff", 2.2)])
            )
            if spray:
                o = ball((0, 0, 0), (0.014, 0.016, random.uniform(0.018, 0.113)), material, bus)
            else:
                o = box(
                    (0, 0, 0),
                    (random.uniform(0.008, 0.042), 0.009, random.uniform(0.031, 0.267)),
                    material,
                )
            v = V(
                (
                    random.uniform(0.4, 3.7) if spray else random.uniform(-4.6, 6.4),
                    random.uniform(2.6, 11),
                    random.uniform(0.26, 5.8),
                )
            )
            drops.append((o, random.random(), random.uniform(-5.73, 5.31), v))
    impact = when(4, "slams")
    stop = when(4, "flames")

    def move(t, u, n):
        x = y = yaw = angle = compress = 0
        dt = t - impact
        if n == "curve":
            y = 18 - 12.8 * u
            x = -0.008 * y**2 - 1.73
            yaw = math.atan(0.016 * y)
            angle = 0.009 + 0.018 * sin(7 * u)
            compress = 0.044 * sin(7 * u)
            cam(
                (-0.37, -5.73 - 1.26 * u, 0.29 + 0.21 * u),
                (x + 1.1, y - 5.42, 1.5),
                53 - 15 * u,
                -5 + 6 * u,
                0.005,
            )
        if n == "wheel":
            y = 6 - 11.8 * u
            x = -2.081 + 1.72 * u * u
            yaw = 0.14 - 0.37 * ease(u)
            angle = 0.028 * ease(u) + 0.013 * cos(8 * u)
            compress = 0.077 * smooth(u, 0.17, 0.54) - 0.055 * smooth(u, 0.54, 0.88)
            rot = xyz(0, 0, math.degrees(yaw))
            cam(
                V((x, y, 0)) + rot @ V((3.91 - 0.74 * u, 1.39 + 1.67 * u, 0.29)),
                V((x, y, 0)) + rot @ V((1.37, 3.24, 0.74)),
                30,
                6 - 10 * u,
                0.01,
            )
        if n == "roll":
            f = clamp((t - SHOTS[n][0]) / (impact - SHOTS[n][0]))
            # Linger at tipping point, then accelerate onto the offside.
            angle = 0.199 + 0.475 * (1 - (1 - f) ** 2.35) + 0.897 * f**4.18
            if dt >= 0:
                angle = pi / 2 - 0.114 * abs(sin(16 * dt)) * math.exp(-6.1 * dt)
            compress = 0.082 * (1 - f)
            y = 15.2 - 6.5 * f - 4 * max(0, dt)
            x = 1.21 - 1.76 * f
            yaw = -0.29 + 0.31 * f
            shake = 0.007 + (0.098 * math.exp(-8 * dt) if dt >= 0 else 0)
            cam(
                (-4.36, -4.91 + 0.27 * u, 0.225 - 0.1 * f),
                (x - 1.52 * f - 1.38 * (1 - f), y - 5.05, 1.471),
                34 + 1.1 * f,
                -8 + 10 * f,
                shake,
            )
        if n in ("engine", "wreck"):
            f = clamp((t - SHOTS["engine"][0]) / (stop - SHOTS["engine"][0]))
            partway = u
            u = (t - SHOTS["engine"][0]) / (SHOTS["wreck"][1] - SHOTS["engine"][0])
            y = 8.1 * (1 - f) ** 2
            x = -0.65 * (1 - f)
            yaw = -0.076 * sin(f * pi)
            angle = (
                pi / 2
                - 0.069 * sin(11 * f) * math.exp(-3 * f)
                - 0.097 * sin(13 * max(0, t - stop + 0.12)) * math.exp(-3 * max(0, t - stop + 0.12))
            )
            # The running gear sweeps by the lens, then pan to the rear grille.
            p = smooth(f, 0.04, 0.98)
            cam(
                (4.36 - 0.74 * p - 1.89 * u, 9.11 + 3.55 * p, 0.345 + 0.83 * p + 0.964 * u),
                (-0.81 - 0.67 * p, y + 1.94 + 3.71 * p, 1.12 + 0.57 * p + 0.53 * u),
                22 + 8 * p + 2 * u,
                7 - 9 * u,
                0.004 + 0.026 * (1 - f),
            )
            if n == "wreck":
                cam(
                    (11.52 + 1.32 * partway, 16.49 + 0.9 * partway, 2.98 + 1.74 * partway),
                    (-1.69, 1.11, 2.51),
                    31,
                    0,
                    0.002,
                )
            for fn in fire:
                fn(t, 0.004 + smooth(t, stop - 0.25, stop + 0.72))
        bus.location = (x, y, abs(sin(angle)) * 1.364 - compress)
        bus.rotation_euler = (0, -angle, yaw)
        axles.location.z = compress
        if n in ("curve", "wheel"):
            track_lenses(n, bus)
        for wheel in axles.children:
            if wheel.type == "EMPTY":
                wheel.rotation_euler.x = -y / 0.536 if spray else -0.94 * y
        for o, seed, dy, v in drops:
            if spray:
                age = (0.61 * seed + t) % 0.535
                o.location = V((1.296, 3.21, 0.023)) + v * age
                o.hide_render = False
            else:
                age = (seed * 0.69 + dt) % 0.613
                o.location = (
                    V((x - (0.33 if n == "engine" else 2.47) + dy * 0.12, y + dy, 0.043)) + age * v
                )
                o.hide_render = dt < -0.037 or t > stop - 0.4 + 0.73 * seed
            o.location.z = max(0.023, o.location.z - 6 * age * age)
            o.rotation_euler = (v - V((0, 0, 12 * age))).to_track_quat("Z", "Y").to_euler()

    return move


def assist(n, people, fire):
    m, w, *extra = people
    wrap = coat_motion(w)
    balance_olive(m)

    def move(t, u, n):
        for fn in fire:
            fn(t)
        sec = t - SHOTS["aid"][0]
        mid = V((-5.36, -4.41, 0.021))
        axis = V((0.788, -0.616, 0))
        fwd = V((-0.616, -0.788, 0))
        for j, r in enumerate((m, w)):
            gait(
                r,
                sec,
                mid + axis * (0.277 if j else -0.277),
                -38,
                1.31,
                0.858,
                False,
                j * 0.143,
                5 + j * 7,
            )
            absolute(
                r,
                "Head",
                xyz(
                    13 + j * 6,
                    (-1) ** j * 9,
                    (35 + 17 * smooth(u, 0.03, 0.56) - 8 * smooth(u, 0.72, 1)) if not j else -14,
                ),
            )
            face(
                r,
                t,
                look=11 if not j else 0,
                Focus=0.23,
                Pain=0.136 + j * 0.23,
                Relief=0.31,
                down=8,
                OpenMouth=0.036,
            )
        wrap(t)
        update()
        arm = joint(w, "LeftArm")
        reach(
            m,
            "Left",
            arm + V((0.008, 0.014, 0.039)),
            joint(w, "Spine2") - fwd * 0.261 + V((0, 0, 0.12)),
            fwd + V((0, 0, -0.25)),
            -axis,
        )
        shoulder = joint(m, "RightArm")
        reach(
            w,
            "Right",
            shoulder + V((0, 0, 0.039)) - fwd * 0.083,
            joint(m, "Neck") - fwd * 0.24,
            fwd - V((0, 0, 0.68)),
            axis,
        )
        if extra:
            gait(extra[0], sec, (-4.7, -2.36, 0), -42, 1.58, 0.71, True)
        if n == "aid":
            center = mid + fwd * sec * 1.31
            cam(
                center + fwd * (2.56 - 0.25 * u) + axis * 0.32 + V((0, 0, 1.43)),
                center + V((0, 0, 1.293)),
                37,
                -1 + u,
                0.008,
                4,
            )
        else:
            cam(
                (-11.6 - 2.2 * u, -15.54 - 1.2 * u, 1.53 + 0.77 * u),
                (-4.63 - 1.43 * u, -3.63 - 1.32 * u, 2.19),
                26 + 2 * u,
                -2 + 3 * u,
            )

    return move


def track_lenses(n, bus):
    """Screen space on the spinning plane and headlight beams, before postprocessing."""
    from bpy_extras.object_utils import world_to_camera_view

    update()
    sc = bpy.context.scene

    def proj(q):
        p = world_to_camera_view(sc, sc.camera, bus.matrix_world @ V(q))
        return (p.x, 1 - p.y)

    if n == "curve":
        values = [[proj((s * 0.96, -5.8, 0.875)), proj((s * 1.38, -8.48, 0.494))] for s in (-1, 1)]
    else:
        z = next(i for i in bus.children if i.type == "EMPTY" and len(i.children) > 9).location.z
        values = [
            [
                proj((1.377, h + y * 0.541, z + 0.539 + x * 0.541))
                for x, y in [(-1, -1), (-1, 1), (1, 1), (1, -1)]
            ]
            for h in (3.01, 4.16)
        ]
    dest = W / "tracking"
    dest.mkdir(exist_ok=True)
    (dest / f"{n}_{round(state.t*100000)}.json").write_text(json.dumps(values))


def coat_motion(w):
    """Flare the jacket below the waist and follow each thigh around the step."""
    cloth = part(w, "Coat skirts")
    if not cloth.data.shape_keys:
        cloth.shape_key_add(name="Basis")
    k = cloth.shape_key_add(name="Swing", from_mix=False)
    k.value = 1
    p = np.empty((len(k.data), 3), "f")
    k.data.foreach_get("co", p.ravel())
    low = p[:, 2].min()
    h = w.data.bones["Hips"].head_local.z
    hem = np.clip((h + 0.065 - p[:, 2]) / (h + 0.065 - low), 0, 1)
    left = np.clip(0.5 + p[:, 0] / 0.137, 0, 1)

    def wrap(t):
        swing = []
        for side, _ in sides:
            delta = position(w, side + "Leg") - position(w, side + "UpLeg")
            swing.append(min(0.21, max(-0.21, delta.y * 0.69)))
        v = p.copy()
        v[:, 2] -= 0.061 * hem
        v[:, 0] *= 1 + 0.057 * hem
        v[:, 1] += hem * ((p[:, 1] + 0.04) * 0.42 - 0.021 + left * swing[0] + (1 - left) * swing[1])
        v[:, 1] += 0.009 * np.cos(55 * p[:, 0] + 6 * t) * hem
        k.data.foreach_set("co", v.ravel())
        cloth.data.update()

    return wrap
