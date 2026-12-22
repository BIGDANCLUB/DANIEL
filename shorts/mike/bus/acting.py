from stage import *

sys.path.insert(0, str(HERE.parent / "models"))
import pose as rig
from pose import point, absolute, rotate, xyz_rotation as xyz, curl, part, reach

sides = [("Left", 1), ("Right", -1)]


def cast(name, rescue=False):
    path = W.parent / "models" / f"{name}.blend"
    for attempt in range(6):
        try:
            before=path.stat()
            time.sleep(.08)
            if path.stat().st_mtime_ns!=before.st_mtime_ns: raise OSError('model updating')
            with bpy.data.libraries.load(str(path), link=False) as (a,b):
                b.collections=[name]
            c=b.collections[0]
            if c is None or not any(o.type=="ARMATURE" for o in c.all_objects): raise OSError("model incomplete")
            break
        except (RuntimeError,OSError,IndexError):
            if attempt==5: raise
            time.sleep(3)
    bpy.context.scene.collection.children.link(c)
    r = next(o for o in c.all_objects if o.type == "ARMATURE")
    rig.lite(r, True)
    if name == "mike":
        r["Rescue"] = rescue
        r.update_tag()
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


def joint(r, k):
    return r.matrix_world @ r.pose.bones[k].head


def update():
    bpy.context.view_layer.update()


def ankle(r, s, goal, pitch=0, roll=0, pole=(0, -1, 0)):
    """Two-link leg IK in rig space. Targets live in world coordinates through stance."""
    a, b = [r.pose.bones[s + x] for x in ("UpLeg", "Leg")]
    v = r.matrix_world.inverted() @ V(goal) - a.head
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
    update()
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
