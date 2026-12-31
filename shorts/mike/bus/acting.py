from stage import *

sys.path.insert(0, str(HERE.parent / "models"))
import pose as rig
from pose import point, absolute, rotate, xyz_rotation as xyz, hand_pose, part

sides = [("Left", 1), ("Right", -1)]



FINGERS = [f"Hand{f}{j}" for f in ("Index", "Middle", "Ring", "Pinky", "Thumb") for j in (1, 2, 3)]
SHAPES = [(0, "push"), (19, "relax"), (33, "relax"), (52, "grip"), (66, "grip"), (84, "fist")]


def curl(r, side, bend):
    """Finger closure by role. Each finger folds by its own amount, unlike a uniform bend."""
    bend = max(0, bend)
    a, b = SHAPES[-1], SHAPES[-1]
    for lo, hi in zip(SHAPES, SHAPES[1:]):
        if bend <= hi[0]:
            a, b = lo, hi
            break
    hand_pose(r, side, a[1])
    if a[1] == b[1]:
        return
    u = ease((bend - a[0]) / (b[0] - a[0]))
    first = {k: r.pose.bones[side + k].rotation_quaternion.copy() for k in FINGERS}
    hand_pose(r, side, b[1])
    for k, q in first.items():
        bone = r.pose.bones[side + k]
        bone.rotation_quaternion = q.slerp(bone.rotation_quaternion, u)


def settle_hem(o, keep=0.42):
    """A knitted hem hangs from the pelvis. Only part of a thigh lift reaches it."""
    hips = o.vertex_groups["Hips"]
    legs = {g.index: g for g in o.vertex_groups if "UpLeg" in g.name}
    for v in o.data.vertices:
        moved = 0
        for index, w in [(g.group, g.weight) for g in v.groups if g.group in legs]:
            legs[index].add([v.index], w * keep, "REPLACE")
            moved += w * (1 - keep)
        if moved:
            hips.add([v.index], moved, "ADD")


def cast(name, rescue=False):
    path = W.parent / "models" / f"{name}.blend"
    for attempt in range(6):
        try:
            before = path.stat()
            time.sleep(0.08)
            if path.stat().st_mtime_ns != before.st_mtime_ns:
                raise OSError("model updating")
            with bpy.data.libraries.load(str(path), link=False) as (a, b):
                b.collections = [name]
            c = b.collections[0]
            if c is None or not any(o.type == "ARMATURE" for o in c.all_objects):
                raise OSError("model incomplete")
            break
        except (RuntimeError, OSError, IndexError):
            if attempt == 5:
                raise
            time.sleep(3)
    bpy.context.scene.collection.children.link(c)
    r = next(o for o in c.all_objects if o.type == "ARMATURE")
    rig.lite(r, True)
    if name == "mike":
        # Appended datablocks only. Preserve soot and sweat, disable both layers of torn cloth.
        shirt = part(r, "Henley")
        if shirt and "Rip" in shirt.data.attributes:
            rip = shirt.data.attributes["Rip"]
            rip.data.foreach_set("value", np.zeros(len(rip.data), "f"))
            shirt.data.update()
        for patch in r.children:
            if patch.get("part", "").startswith("Under tear"):
                for prop in ("hide_render", "hide_viewport"):
                    patch.driver_remove(prop)
                    setattr(patch, prop, True)
        r["Rescue"] = rescue
        r.update_tag()
    if name in ("npc_a", "npc_b"):
        settle_hem(part(r, "Jacket"))
    for o in r.children:
        k = o.get("part", "").split(".")[0]
        if k in ["Briefcase", "Brass", "Flap", "Handle"]:
            o.hide_render = True
        if not state.full:
            for m in o.modifiers:
                if m.type == "SUBSURF":
                    m.render_levels = 0
    rig.pose(r, "stand")
    return r


def face(r, t, look=0, down=0, **keys):
    skin = part(r, "Skin").data.shape_keys
    breath = sin(4.75 * t)
    phase = (t + 0.29 * sin(t * 0.9)) % 2.32
    blink = smooth(phase, 0.72, 0.79) * (1 - smooth(phase, 0.81, 0.925))
    if skin:
        keys.setdefault("Blink", blink * (1 - keys.get("CloseEyes", 0)))
        keys.setdefault("OpenMouth", 0.055 + 0.045 * breath)
        for k, v in keys.items():
            if k in skin.key_blocks:
                skin.key_blocks[k].value = clamp(v)
    for s, i in sides:
        rotate(
            r,
            s + "Eye",
            xyz(down + 1.1 * sin(t * 4), 0, look + 2.7 * math.tanh(sin(t * 3) * 4) - i * 1.6),
        )
        if not skin:
            eye = part(r, "Globe." + s)
            if eye:
                eye.scale.z = 1 - 0.96 * blink


def transform(r):
    return Matrix.LocRotScale(r.location, r.rotation_euler, r.scale)


def position(r, k, tail=False):
    """Immediate FK for a quaternion rig. Avoid evaluating skin, hair and cloth at every IK iteration."""
    b = r.data.bones[k]
    p = b.tail_local.copy() if tail else b.head_local.copy()
    if not tail:
        b = b.parent
    while b:
        q = b.matrix_local.to_quaternion()
        p = b.head_local + (q @ r.pose.bones[b.name].rotation_quaternion @ q.inverted()) @ (
            p - b.head_local
        )
        b = b.parent
    return p


def joint(r, k):
    return transform(r) @ position(r, k)


def reach(r, side, goal, hint, fingers, normal):
    inv = transform(r).inverted()
    basis = inv.to_quaternion()
    start = position(r, side + "Arm")
    vec = inv @ V(goal) - start
    axis = vec.normalized()
    pole = inv @ V(hint) - start
    pole = (pole - axis * pole.dot(axis)).normalized()
    arm, fore = [r.data.bones[side + k].length for k in ("Arm", "ForeArm")]
    d = max(abs(arm - fore) + 0.00001, min(vec.length, arm + fore - 0.00001))
    along = (arm * arm - fore * fore + d * d) / (2 * d)
    upper = axis * along + pole * sqrt(max(0, arm * arm - along * along))
    point(r, side + "Arm", upper)
    point(r, side + "ForeArm", axis * d - upper)

    def frame(a, b):
        a = a.normalized()
        z = a.cross(b).normalized()
        return Matrix((a, z, a.cross(z))).transposed()

    sign = 1 if side == "Left" else -1
    palm = r.data.bones[side + "HandMiddle1"].head_local - r.data.bones[side + "Hand"].head_local
    rest = frame(palm, V((-sign, 0, -0.51)))
    pose = frame(basis @ V(fingers), basis @ V(normal))
    absolute(r, side + "Hand", (pose @ rest.transposed()).to_quaternion())
    curl(r, side, 13)


def update():
    bpy.context.view_layer.update()


def ankle(r, s, goal, pitch=0, roll=0, pole=(0, -1, 0)):
    """Two-link leg IK in rig space. Targets live in world coordinates through stance."""
    a, b = [r.pose.bones[s + x] for x in ("UpLeg", "Leg")]
    v = transform(r).inverted() @ V(goal) - position(r, a.name)
    l, m = a.bone.length, b.bone.length
    d = max(abs(l - m) + 0.00001, min(v.length, l + m - 0.00001))
    axis = v.normalized()
    bend = (V(pole) - axis * axis.dot(V(pole))).normalized()
    f = (d * d + l * l - m * m) / (2 * d)
    u = axis * f + bend * sqrt(max(0, l * l - f * f))
    point(r, s + "UpLeg", u)
    point(r, s + "Leg", axis * d - u)
    absolute(r, s + "Foot", xyz(pitch, roll))


def gait(r, t, origin, yaw, speed, cycle, running=False, phase=0, lean=0):
    z = rad(yaw)
    forward = V((sin(z), -cos(z), 0))
    left = V((cos(z), sin(z), 0))
    u = t / cycle + phase
    a = 2 * pi * u
    stance = 0.4 if running else 0.61
    bob = (0.035 if running else 0.018) * cos(2 * a - 0.1)
    r.rotation_euler = (0, 0, z)
    r.location = (
        V(origin)
        + forward * (speed * t)
        + left * (0.033 * sin(a))
        + V((0, 0, bob - (0.079 if running else 0.043)))
    )
    rotate(r, "Hips", xyz(0, 3 * sin(a), -7 * cos(a)))
    rotate(
        r,
        "Spine",
        xyz((14 if running else 4) + 1.7 * sin(t * 5) + lean, -3 * sin(a - 0.45), 12 * cos(a - 0.42)),
    )
    absolute(r, "Head", xyz(3 * sin(a - 0.9), -2 * sin(a - 0.9), 3 * cos(a - 0.9)))
    for s, i in sides:
        f = (u + (i < 0) * 0.5) % 1
        swing = clamp((f - stance) / (1 - stance))
        step = speed * cycle * (stance / 2 - f + ease(swing))
        height = sin(pi * swing) ** 1.5 * (0.28 if running else 0.112)
        goal = V(origin) + left * i * 0.135 + forward * (speed * t + step) + V((0, 0, 0.093 + height))
        ankle(r, s, goal, 38 * sin(pi * swing) - 9 * sin(2 * pi * swing), pole=(i * 0.1, -1, 0))
        swing_arm = i * cos(a - 0.68)
        point(r, s + "Arm", (i * 0.3, swing_arm * (1.1 if running else 0.56), -0.91))
        point(
            r,
            s + "ForeArm",
            (
                i * 0.11,
                -0.85 if running else swing_arm * 0.33 - 0.4,
                -0.12 - swing_arm if running else -1,
            ),
        )
        curl(r, s, 33 if running else 15)
    face(r, t, Focus=0.39)


def capture(r):
    return (
        r.location.copy(),
        r.rotation_euler.to_quaternion(),
        {b.name: b.rotation_quaternion.copy() for b in r.pose.bones},
    )


def blend(r, a, b, p):
    r.location = a[0].lerp(b[0], p)
    r.rotation_euler = a[1].slerp(b[1], p).to_euler()
    for bone in r.pose.bones:
        bone.rotation_quaternion = a[2][bone.name].slerp(b[2][bone.name], p)


def contact(r, side, at, pole, fingers, normal, bend=48, tip=False):
    """Pin a fingertip or the interior of the grip to the prop, including wrist offset."""
    sign = 1 if side == "Left" else -1
    n = V(normal).normalized()
    a = V(fingers).normalized()
    n = (n - a * n.dot(a)).normalized()
    hand = side + "Hand"
    wrist = V(at) - a * (0.178 if tip else 0.071) - n * (0 if tip else 0.036)

    def solve():
        reach(r, side, wrist, pole, a, n)
        curl(r, side, bend)
        if tip:
            for k in (1, 2, 3):
                rotate(r, hand + "Index" + str(k), xyz(0, sign * (1 + k)))

    solve()
    if tip:
        error = V(at) - transform(r) @ position(r, hand + "Index3", True)
    else:
        middle = joint(r, hand + "Middle1")
        error = V(at) - (middle.lerp(joint(r, hand), 0.18) + n * (0.024 if bend < 12 else 0.036))
    if error.length > 0.002:
        wrist += error
        solve()
