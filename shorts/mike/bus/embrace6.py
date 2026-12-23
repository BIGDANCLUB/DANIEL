"""World-space contacts for the last two shots. Distances in metres."""

from acting import *
from natural import relax


def plant(m, lean, pull):
    # Set a symmetric stance with a four-degree flexion reserve. No leg stretch.
    m.rotation_euler = (0, 0, rad(90))
    offset = 0.019 * lean
    m.location = (-0.201 - offset, 0.051, 0)
    rotate(m, "Hips", xyz(19.6 * lean + 1.15 * pull))
    hip = position(m, "LeftUpLeg")
    femur, shin = (m.data.bones["Left" + k].length for k in ("UpLeg", "Leg"))
    rest = m.data.bones["LeftFoot"].head_local
    spread = 0.245
    dz = sqrt(
        femur * femur
        + shin * shin
        + 2 * femur * shin * cos(rad(4.5))
        - (spread - hip.x) ** 2
        - (0.041 - offset - hip.y) ** 2
    )
    m.location.z = dz + rest.z - 0.002 - hip.z
    for side, i in sides:
        target = transform(m) @ V((spread * i, 0.041 - offset, rest.z - 0.002 - m.location.z))
        ankle(m, side, target)
        absolute(m, side + "Foot", xyz(0, 0, 9 * i))


def toe_stand(e):
    e.location = (0.174, -0.053, 0.036)
    e.rotation_euler = (0, 0, rad(-90))
    for side, i in sides:
        ankle(e, side, (0.212 + 0.009 * i, -0.064 - 0.067 * i, 0.1113), pitch=15)


def hair(e):
    guides = part(e, "Flow controls")
    k = guides.data.shape_keys.key_blocks
    drop = guides.shape_key_add(name="Drape", from_mix=False)
    for v, p in zip(drop.data, k["TuckBack"].data):
        x, y, z = p.co
        w = smooth(1.565 - z, 0.01, 0.182)
        v.co.x += w * (-0.194 - 0.52 * x)
        v.co.y += w * (0.014 - 0.87 * max(0, y - 0.115))
        v.co.z += w * 0.078
        tuck = smooth(1.57 - z, 0, 0.093) * smooth(x, -0.02, 0.054)
        v.co.x -= 0.064 * tuck
        v.co.y += 0.041 * tuck
        v.co.z += 0.028 * tuck
        # Bring the lower layer forward through the part behind the temple.
        fill = smooth(x, 0.01, 0.059) * smooth(y, -0.084, -0.011) * smooth(0.08 - y, 0, 0.036)
        fill *= smooth(z, 1.493, 1.56) * smooth(1.709 - z, 0, 0.042)
        v.co.y -= 0.058 * fill
        v.co.x += 0.016 * fill
    return k


def wrap(m, e, close, lean, pull):
    # The first reach travels outside the partner's sleeves, the second
    # brings the forearm in against the shoulder blades.
    c = close
    rotate(m, "LeftShoulder", xyz(0, -3 * pull, -14 - 10 * c - 5 * pull))
    rotate(m, "RightShoulder", xyz(1, 6 + 2 * pull, 12 + 6 * c + 5 * pull))
    rotate(e, "LeftShoulder", xyz(0, -9, -25))
    rotate(e, "RightShoulder", xyz(0, 0, 24))
    back = 1 - lean
    open_arm = 1 - close
    reach(
        m,
        "Left",
        (
            0.365 + 0.019 * lean - 0.052 * back + 0.014 * open_arm,
            -0.103 + 0.4 * open_arm - 0.019 * pull,
            1.387 - 0.355 * open_arm**3 + 0.021 * pull,
        ),
        (0.363, 0.277 + 0.19 * open_arm, 1.469 - 0.31 * open_arm - 0.097 * pull),
        (-0.55 + 1.3 * open_arm, -1, -0.26 + 0.13 * pull),
        (-1, 0.57 - 1.28 * open_arm, -0.11),
    )
    reach(
        m,
        "Right",
        (
            0.257 + 0.009 * lean - 0.009 * back + 0.053 * open_arm,
            -0.195 - 0.246 * open_arm + 0.02 * pull,
            1.166 - 0.212 * open_arm**3 + 0.023 * pull,
        ),
        (0.124, -0.39 - 0.064 * open_arm, 1.142 - 0.036 * pull),
        (0.19 + 0.78 * open_arm, 1, 0.19 - 0.13 * pull),
        (-1, 0.21 + 0.64 * open_arm, -0.02),
    )
    open_arm = 1 - smooth(c, 0, 0.476)
    reach(
        e,
        "Left",
        (
            -0.197 + 0.025 * lean - 0.103 * back + 0.21 * open_arm,
            -0.144 - 0.206 * open_arm,
            1.501 - 0.022 * lean + 0.046 * back - 0.012 * pull,
        ),
        (0.015, -0.421, 1.615 - 0.147 * open_arm),
        (-0.26 - 0.74 * open_arm, 0.97 - 0.75 * open_arm, -0.1 - 0.09 * pull),
        (0.94 - 0.82 * open_arm, 0.32 + 0.6 * open_arm, 0),
    )
    reach(
        e,
        "Right",
        (
            -0.16 + 0.025 * lean - 0.119 * back + 0.183 * open_arm,
            0.258 + 0.127 * open_arm,
            1.492 - 0.022 * lean + 0.04 * back - 0.005 * pull,
        ),
        (0.065, 0.407, 1.77),
        (-0.395 - 0.58 * open_arm, -1 + 0.67 * open_arm, -0.2),
        (0.88 - 0.64 * open_arm, -0.54 - 0.46 * open_arm, 0),
    )
    for r in (m, e):
        for s, i in sides:
            curl(r, s, 8 + 2 * c + 4 * pull)
            for f, spread in zip(("Index", "Middle", "Ring", "Pinky"), (7, 2, -3, -9)):
                rotate(
                    r,
                    s + "Hand" + f + "1",
                    xyz(spread * (1.3 - 0.3 * c - 0.23 * pull), i * (7 + 2 * c + 3 * pull)),
                )
    for s, sign in sides:
        dr = (
            (-0.36 + 0.92 * open_arm, -0.84, 0.39)
            if sign > 0
            else (0.31 + 0.43 * open_arm, 0.76, 0.45)
        )
        for j in range(1, 4):
            point(m, s + "HandThumb" + str(j), transform(m).to_quaternion().inverted() @ V(dr))


def posture(m, e, lean, close, pull, t=0, relief=1):
    for r in (m, e):
        rig.pose(r, "rest")
    plant(m, lean, pull)
    toe_stand(e)
    rotate(m, "Spine", xyz(7.3 * lean))
    rotate(m, "Spine2", xyz(-3.8 * lean, lean + 1.8 * pull, -7 - 3 * lean - 2 * pull))
    rotate(e, "Spine", xyz(-14.4 * lean))
    rotate(e, "Spine2", xyz(lean, -2 * lean - 2 * pull, -6 * lean - 3 * pull))
    rotate(m, "Neck", xyz(-8 * lean, 3 * lean, -25 * lean))
    absolute(m, "Head", xyz(12 - 3 * lean + pull, 12 * lean, -12 - 50 * lean - 4 * pull))
    rotate(e, "Neck", xyz(-2 * lean, -7 * lean, 15 * lean))
    absolute(e, "Head", xyz(-9 + 8 * lean, -14 * lean + 1.9 * pull, 50 * lean - 3 * pull))
    wrap(m, e, close, lean, pull)
    for r in (m, e):
        face(
            r,
            t,
            Smile=(0.21 if r == m else 0.24) + 0.045 * pull,
            Relief=0.33 * relief,
            CloseEyes=relief,
            down=7 * (1 - relief) if r == m else -6 * (1 - relief),
            OpenMouth=0.026 * (1 - relief),
        )


def hold(m, e):
    hair(e)["Drape"].value = 1
    posture(m, e, 1, 1, 0)
    update()


def embrace(m, e, run_in):
    from fabric6 import Contact

    contact = Contact(m, e)
    flow = hair(e)
    start, cut = SHOTS["catch"]
    end = SHOTS["hug"][1]
    wake = [
        o.data.shape_keys.key_blocks["Wake"]
        for o in e.children
        if o.type == "MESH" and o.data.shape_keys and "Wake" in o.data.shape_keys.key_blocks
    ]

    def together(t, u, n):
        h = (t - start) / (cut - start)
        q = clamp((t - cut) / (end - cut))
        sec = t - start
        # Firm legs through the impact. Absorb the impulse above the pelvis.
        fold = smooth(h, 0.15, 0.54)
        close = smooth(h, 0.025, 0.57)
        rush = smooth(sec, 0, 0.275)
        exhale = smooth(q, 0.68, 0.965)
        pull = smooth(q, 0.35, 0.569) - 0.28 * exhale
        lean = (
            0.081
            + 0.919 * fold
            - 0.057 * sin(pi * smooth(h, 0.135, 0.346))
            + 0.034 * sin(pi * smooth(h, 0.67, 1.04))
        )
        lean += 0.045 * pull - 0.013 * exhale
        posture(m, e, lean, close, pull, t, smooth(h, 0.244, 0.63))
        if rush < 1:
            end_pose = capture(e)
            rig.pose(e, "stand")
            run_in(e, sec - 0.15)
            absolute(e, "Head", xyz(-9, 2, 5))
            entry = capture(e)
            blend(e, entry, end_pose, rush)
            # Match the velocity of the last stride; brake into two planted toes.
            speed = 2.06 / (SHOTS["chase"][1] - SHOTS["chase"][0])
            e.location.x = 0.174 + (0.148 + 0.15 * speed - 0.174) * (1 - clamp(sec / 0.275)) ** 2
            # Last running step. Maintain ground clearance around the toe
            # pivot instead of interpolating two ankle rotations through the deck.
            for side, i in sides:
                foot = joint(e, side + "Foot")
                pitch = math.degrees(rig.rotation(e, side + "Foot").to_euler().x)
                ground = 0.0737 * cos(rad(pitch)) + 0.163 * sin(rad(pitch)) - 0.002
                if i < 0:
                    foot.z = ground
                else:
                    foot.z = max(ground, foot.z)
                ankle(e, side, foot, pitch)
        for key in wake:
            key.value = (0.84 + 0.14 * cos(2 * pi * (3 - 0.106) - 0.87)) * (
                1 - smooth(h, 0.02, 0.39)
            )
        flow["Drape"].value = smooth(h, 0.04, 0.71)
        sway = (0.56 * cos(12 * h) + 0.19 * sin(9 * h)) * math.exp(-2.81 * h)
        flow["SwayRight"].value = max(0, sway)
        flow["SwayLeft"].value = max(0, -sway)
        flow["FallForward"].value = 0.33 * sin(pi * smooth(h, 0.085, 0.38)) + 0.062 * pull
        relax()
        contact.solve(smooth(h, 0.18, 0.53))
        if n == "catch":
            az = rad(-11 + 19 * ease(u))
            cam(
                (sin(az) * 3.63, -cos(az) * 3.63, 1.13),
                (0.186 * (1 - smooth(u, 0, 0.36)), 0, 0.939),
                53 + 6.7 * smooth(u, 0, 0.53),
                0,
                0,
                3.1,
            )
        else:
            # A fixed camera and focus for at least the last 1.5 s, including
            # when the recorded last line is retimed.
            push = smooth(t, cut, end - 1.565) ** 1.55
            az = rad(8 + 7 * push)
            distance = 3.04 - 0.84 * push
            x = 0.029 + 0.142 * push
            cam(
                (x + sin(az) * distance, -cos(az) * distance, 1.42 + 0.153 * push),
                (x, -0.02, 1.165 + 0.337 * push - 0.047 * sin(pi * push)),
                64 + 18 * push,
                0,
                0,
                2.6,
            )

    return together
