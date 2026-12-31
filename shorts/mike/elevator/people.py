"""Costume changes and body mechanics for this episode."""

from script import *
from acting import *
from car import led, steel


def dye(r, names, colour, gain=2.6, bands=None):
    """Recolour a cloth material and keep its woven light and shade."""
    done = set()
    for o in r.children:
        if o.type != "MESH":
            continue
        for m in o.data.materials:
            if not m or m in done or m.name.split(".")[0] not in names:
                continue
            done.add(m)
            b = m.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
            if not b.is_linked:
                b.default_value = (*col(colour), 1)
                continue
            grey = node(m, "RGBToBW")
            m.node_tree.links.new(b.links[0].from_socket, grey.inputs[0])
            ramp = node(m, "ValToRGB")
            for e, k, at in zip(ramp.color_ramp.elements, (0.25, 1.35), (0, 1 / gain)):
                e.position = at
                e.color = (*(min(1, v * k) for v in col(colour)), 1)
            wire(m, grey, ramp)
            out = ramp
            if bands:
                tex = node(m, "TexCoord")
                sep = node(m, "SeparateXYZ")
                wire(m, tex, sep, "Generated", 0)
                stripe = node(m, "ValToRGB")
                stripe.color_ramp.interpolation = "CONSTANT"
                e = stripe.color_ramp.elements
                e[0].color, e[1].color = (0, 0, 0, 1), (0, 0, 0, 1)
                for a, c in bands:
                    e.new(a).color = (1, 1, 1, 1)
                    e.new(c).color = (0, 0, 0, 1)
                wire(m, sep, stripe, "Z", 0)
                blend = node(m, "MixRGB")
                wire(m, stripe, blend, 0, 0)
                wire(m, ramp, blend, 0, 1)
                blend.inputs[2].default_value = (0.93, 0.9, 0.36, 1)
                out = blend
            m.node_tree.links.new(out.outputs[0], b)


def dye_hair(r, colour):
    """Strands take their tint from a per-hair attribute. Swap it for one natural shade."""
    c = V(col(colour))
    for o in r.children:
        if not (o.get("part") or "").startswith("Hair") or o.get("part") == "Hair tie":
            continue
        for m in o.data.materials:
            for l in list(m.node_tree.links):
                if l.from_node.bl_idname == "ShaderNodeAttribute" and l.to_socket.type == "RGBA":
                    s = l.to_socket
                    m.node_tree.links.remove(l)
                    s.default_value = (*c, 1)


def squint(r):
    """Eyelid control for passengers. 0 open, 1.6 shut."""
    from shots import strain

    k = strain(r)
    k.slider_max = 2
    k.slider_min = -1  # below 0 the lids open wide
    return k


def victim(case=False):
    """The night worker: a younger man, dark hair, brown jacket, mustard tie, no glasses."""
    r = cast("npc_man")
    dye(r, ["Outerwear"], "7a4a2c")
    dye(r, ["Lapel"], "5d3720")
    dye(r, ["Slacks"], "39424f")
    dye(r, ["Loose blue silk"], "c98a1e")
    for name in ("Hair roots", "Brows"):
        dye(r, [name], "1c120d")
    dye_hair(r, "3a2417")
    for o in r.children:
        k = o.get("part", "").split(".")[0]
        if k in ("Glasses", "Bridge", "Temple"):
            o.hide_render = True
        if case and k in ("Briefcase", "Brass", "Flap", "Handle"):
            o.hide_render = False
    r["lids"] = 0.0
    return r, squint(r)


def companion():
    r = cast("npc_woman")
    dye(r, ["Outerwear"], "d08a2c")
    dye(r, ["Lapel"], "a86a1d")
    dye(r, ["Hair roots"], "2b160d")
    dye_hair(r, "4b2c1c")
    return r, squint(r)


def firefighter():
    r = cast("npc_a")
    dye(r, ["Outerwear"], "c59a4e", bands=[(0.2, 0.27), (0.55, 0.62)])
    dye(r, ["Slacks"], "8e713c")
    hat = obj()
    red = mat("c02a1c", 0.25)
    o = ball((0, 0, 0.06), (0.25, 0.3, 0.25), red, hat)
    ball((0, 0.02, 0.035), (0.33, 0.44, 0.035), red, hat)
    box((0, 0, 0.12), (0.03, 0.3, 0.13), "e0b23a", 0.012, hat)
    box((0, -0.15, 0.09), (0.09, 0.02, 0.1), "f0c64c", 0.012, hat)

    def wear():
        q = (transform(r).to_quaternion() @ rig.rotation(r, "Head"))
        hat.location = joint(r, "Head") + q @ V((0, -0.015, 0.125))
        hat.rotation_euler = q.to_euler()

    return r, wear


def body(r, p, yaw, crouch=0.0, lean=0.0, twist=0.0, width=0.15, stagger=0.0, lift=(0, 0), toe=(0, 0), back=0.0):
    """Planted stance. crouch lowers the pelvis, back moves it behind the heels."""
    rig.pose(r, "rest")
    turn = Q((0, 0, 1), rad(yaw))
    r.rotation_euler = (0, 0, rad(yaw))
    r.location = V(p) + V((0, 0, -0.016 - crouch)) + turn @ V((0, back, 0))
    rotate(r, "Hips", xyz(lean * 0.35))
    rotate(r, "Spine", xyz(lean * 0.4, 0, twist * 0.5))
    rotate(r, "Spine2", xyz(lean * 0.25, 0, twist * 0.5))
    h = r.data.bones["LeftFoot"].head_local.z
    for (s, i), up, tip in zip(sides, lift, toe):
        goal = V(p) + turn @ V((i * width, -i * stagger, h + up))
        ankle(r, s, goal, tip, pole=(0.12 * i, -1, 0))
    for s, i in sides:
        hang_arm(r, s, i)


def hang_arm(r, s, i, fwd=0.0, out=0.24, bend=0.28, fist=14):
    point(r, s + "Arm", (i * out, -fwd, -1))
    point(r, s + "ForeArm", (i * 0.09, -fwd - bend, -1))
    curl(r, s, fist)


def shrug(r, **up):
    for s, i in sides:
        if s in up:
            rotate(r, s + "Shoulder", xyz(0, -i * 24 * up[s], 0))


def at(r, v):
    """Body coordinates (standing pose axes) to world."""
    return transform(r) @ V(v)


def to(r, v):
    return transform(r).to_quaternion() @ V(v)


def lying(r, feet, yaw=0, z=0.125, roll=0, splay=0.16, knee=0.07):
    """Flat on the back. yaw 0 puts the head toward +Y."""
    rig.pose(r, "rest")
    q = Q((0, 0, 1), rad(yaw)) @ Q((1, 0, 0), rad(-90)) @ Q((0, 0, 1), rad(roll))
    r.rotation_euler = q.to_euler()
    r.location = (feet[0], feet[1], z)
    for s, i in sides:
        point(r, s + "UpLeg", (i * splay, -knee, -1))
        point(r, s + "Leg", (i * splay * 0.8, knee * 0.9, -1))
        absolute(r, s + "Foot", xyz(14, 0, i * 16))
    absolute(r, "Head", xyz(4, 0, 0))


def spread_arms(r, out=1.0, up=-0.75, grip=8):
    for s, i in sides:
        point(r, s + "Arm", (i * out, 0.1, up))
        point(r, s + "ForeArm", (i * out * 0.8, 0.02, up - 0.25))
        # Palms rest on the floor.
        a = V((i * out * 0.7, 0.03, up - 0.3)).normalized()
        n = V((0, 1, 0))
        n = (n - a * n.dot(a)).normalized()
        palm_to(r, s, a, n)
        curl(r, s, grip)


def palm_to(r, s, a, n):
    """Set a hand by finger direction and palm normal in body space."""
    sign = 1 if s == "Left" else -1

    def frame(a, b):
        a = a.normalized()
        z = a.cross(b).normalized()
        return Matrix((a, z, a.cross(z))).transposed()

    palm = r.data.bones[s + "HandMiddle1"].head_local - r.data.bones[s + "Hand"].head_local
    rest = frame(palm, V((-sign, 0, -0.51)))
    absolute(r, s + "Hand", (frame(V(a), V(n)) @ rest.transposed()).to_quaternion())


def shield(r, k=1.0, start=None):
    """Forearms crossed over the brow and crown. k blends in from the current arms."""
    head = r.data.bones["Head"].head_local
    for s, i in sides:
        was = joint(r, s + "Hand")
        rotate(r, s + "Shoulder", xyz(0, -i * 22 * k, -i * 10 * k))
        goal = at(r, (-i * 0.045, head.y - 0.16 - 0.035 * (i > 0), head.z + 0.165 + 0.035 * i))
        hint = at(r, (i * 0.46, head.y - 0.3, head.z - 0.02))
        reach(r, s, was.lerp(goal, k), hint, to(r, (-i, 0.12, 0.34)), to(r, (0, 1, -0.1)))
        curl(r, s, 24)


def transform_of(c):
    return Matrix.LocRotScale(c[0], c[1], V((1, 1, 1)))


def hip_at(r, c):
    return r.data.bones["Hips"].head_local


def mixpose(r, make_a, make_b, u):
    if u <= 0:
        return make_a()
    if u >= 1:
        return make_b()
    make_a()
    a = capture(r)
    make_b()
    b = capture(r)
    hip = [transform_of(c) @ hip_at(r, c) for c in (a, b)]
    blend(r, a, b, u)
    # Carry the pelvis, not the feet, along the straight path between both poses.
    r.location += hip[0].lerp(hip[1], u) - joint(r, "Hips")


def look(r, pitch=0, roll=0, yaw=0):
    """Aim the head in body space, sharing a third of the turn with the neck."""
    rotate(r, "Neck", xyz(pitch * 0.2, 0, yaw * 0.3))
    absolute(r, "Head", xyz(pitch, roll, yaw))
