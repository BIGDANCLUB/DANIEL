"""Additional deform bones and pose-space correctives for the six packed rigs.
Distances in this module are in cm except for Blender bone transforms.
"""

from studio import *
from expression import array, add
from pose import part
from mathutils import Vector

SIDES = (('Left', 1), ('Right', -1))
DIGITS = ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb')
# Offset from the parent roll at each station. Y is the longitudinal bone axis.
ROLL = {'Arm': (0.20, 0.61), 'ForeArm': (0, 0.33, 0.68), 'UpLeg': (0.24, 0.66)}
BEND = '(x*x+z*z)'  # sin^2(swing/2), independent of axial rotation


def driver(curve, r, bone, expr, twist=False):
    d = curve.driver
    while d.variables:
        d.variables.remove(d.variables[0])
    for axis in ('y' if twist else 'wxyz'):
        v = d.variables.new()
        v.name = axis
        v.type = 'TRANSFORMS'
        t = v.targets[0]
        t.id = r
        t.bone_target = bone
        t.transform_type = 'ROT_' + axis.upper()
        t.transform_space = 'LOCAL_SPACE'
        t.rotation_mode = 'SWING_TWIST_Y' if twist else 'QUATERNION'
    d.expression = expr


def direction(r, bone, axis):
    # Rotate local +Y, then express it in the rest axes of the armature.
    row = r.data.bones[bone].matrix_local[axis]
    return f'({2*row[0]:.6f}*(x*y-z*w)+{row[1]:.6f}*(1-2*(x*x+z*z))+{2*row[2]:.6f}*(x*w+y*z))'


def helpers(r):
    bpy.context.view_layer.objects.active = r
    r.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bones = r.data.edit_bones
    for side, s in SIDES:
        for k, roll in ROLL.items():
            src = bones[side + k]
            for i, a in enumerate(roll):
                b = bones.new(side + k + 'Twist' + str(i + 1))
                b.parent = src
                b.head = src.head + src.vector * a
                b.tail = b.head + src.vector * 0.23
                b.roll = src.roll
        for k in ('Arm', 'ForeArm', 'Leg', 'Hand'):
            src = bones[side + k]
            b = bones.new(side + k + 'Hinge')
            b.parent = src.parent
            b.head = src.head
            b.tail = src.tail
            b.roll = src.roll
        for k in ('Clavicle', 'Scapula'):
            src = bones[side + 'Shoulder']
            b = bones.new(side + k)
            b.parent = src
            b.head = src.head + Vector((0, 0.069, -0.057) if k == 'Scapula' else (0, 0, 0))
            b.tail = b.head + Vector((s * src.length * 0.82, 0, 0))
            b.align_roll(Vector((0, 0, 1)))
    bpy.ops.object.mode_set(mode='OBJECT')
    for side, s in SIDES:
        for k, roll in ROLL.items():
            for i, a in enumerate(roll):
                b = r.pose.bones[side + k + 'Twist' + str(i + 1)]
                b.rotation_mode = 'XYZ'
                driver(b.driver_add('rotation_euler', 1), r, side + k, f'{a-1}*y', True)
        for k in ('Arm', 'ForeArm', 'Leg', 'Hand'):
            b = r.pose.bones[side + k + 'Hinge']
            target = k + 'Twist1' if k in ROLL else k
            c = b.constraints.new('COPY_ROTATION')
            c.target = r
            c.subtarget = side + target
            c.target_space = c.owner_space = 'POSE'
            c.influence = 0.5
        up = direction(r, side + 'Arm', 2)
        forward = direction(r, side + 'Arm', 1)
        for k, f in [('Clavicle', 0.31), ('Scapula', 0.46)]:
            b = r.pose.bones[side + k]
            b.rotation_mode = 'XYZ'
            driver(b.driver_add('rotation_euler', 0), r, side + 'Arm', f'{f}*max(0,{up}+.63)')
            driver(b.driver_add('rotation_euler', 2), r, side + 'Arm', f'{s*.21}*min(0,{forward}+.06)')
    bpy.context.view_layer.update()


def unit(x):
    return x / np.maximum(1e-7, np.linalg.norm(x, axis=-1, keepdims=True))


def along(p, v):
    return (p * v).sum(1)


def weights_of(o):
    names = [g.name for g in o.vertex_groups]
    wt = {k: np.zeros(len(o.data.vertices)) for k in names}
    for v in o.data.vertices:
        for g in v.groups:
            wt[names[g.group]][v.index] = g.weight
    return wt


def set_weights(o, wt):
    for k, v in wt.items():
        g = o.vertex_groups.get(k)
        if g:
            g.remove(np.arange(len(v)).tolist())
        elif v.max() < 0.001:
            continue
        else:
            g = o.vertex_groups.new(name=k)
        val = np.round(v * 256).astype(int)
        for a in np.unique(val):
            if a > 0:
                g.add(np.flatnonzero(val == a).tolist(), float(a) / 256, 'REPLACE')


def sculpt(o, p, delta):
    q = (delta * 0.01).astype('f').ravel()
    for verts in [o.data.vertices] + (
        [k.data for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else []
    ):
        v = np.empty_like(q)
        verts.foreach_get('co', v)
        verts.foreach_set('co', v + q)
    o.data.update()
    return p + delta


def shape(o, p, label, delta, r, bone, expr):
    keys = o.data.shape_keys
    if keys and label in keys.key_blocks:
        key = keys.key_blocks[label]
        key.data.foreach_set('co', ((p + delta) * 0.01).astype('f').ravel())
        key.driver_remove('value')
    else:
        if np.max(abs(delta)) < 0.002:
            return
        add(o, label, p + delta)
        key = o.data.shape_keys.key_blocks[label]
    driver(key.driver_add('value'), r, bone, expr)


def bonespace(r, name):
    b = r.data.bones[name]
    a = np.array(b.head_local) * 100
    v = np.array(b.tail_local) * 100 - a
    return a, unit(v), np.linalg.norm(v)


def hands(r, side, p, wt):
    wrist, axis, length = bonespace(r, side + 'Hand')
    knuckles = [bonespace(r, side + 'Hand' + f + '1')[0] for f in DIGITS]
    dorsal = unit(np.cross(knuckles[-2] - knuckles[0], knuckles[1] - wrist))
    if dorsal[0] * wrist[0] < 0:
        dorsal = -dorsal
    offset = np.zeros_like(p)
    for f, kn, width, extra in zip(
        DIGITS, knuckles, [0.95, 1.02, 0.94, 0.86, 1.03], [0.06, 0.29, -0.12, -0.39, 0]
    ):
        prefix = side + 'Hand' + f
        influence = sum(wt.get(prefix + str(j), 0) for j in range(1, 4))
        if np.max(influence) == 0:
            continue
        # Dorsal tendons converge towards the wrist. Stop below the first joint.
        v = unit(kn - wrist)
        t = along(p - wrist, v)
        depth = along(p - kn, dorsal)
        across = along(p - kn, unit(np.cross(v, dorsal)))
        ext = np.linalg.norm(kn - wrist)
        back = smooth((depth + 0.05) / 0.86) * smooth((4.6 - depth) / 1.6)
        if f != 'Thumb':
            ridge = (0.249 * gauss(across / 0.45) - 0.075 * gauss((abs(across) - 0.76) / 0.45)) * gauss(
                (t - 0.62 * ext) / 4
            )
            offset += ((ridge + 0.46 * gauss((t - ext) / 0.96) * gauss(across / 0.84)) * back)[
                :, None
            ] * dorsal
        for j in range(1, 4):
            a, v, l = bonespace(r, prefix + str(j))
            h = along(p - a, v)
            radial = p - a - h[:, None] * v
            joint = 0.12 * gauss(h / 0.52) - 0.054 * gauss((h - 0.73) / 0.36)
            scale = width - 1 + joint - 0.062 * smooth(h / l)
            offset += wt[prefix + str(j)][:, None] * (
                radial * scale[:, None] + v * (extra * (j - 1 + h / l) / 3)[:, None]
            )
    return offset


def outerwear(r, o, p, wt):
    """Draft the lower coat on the jacket itself, continuing the waist loops."""
    from scipy.sparse import csr_matrix

    h = bonespace(r, 'Hips')[0][2]
    coat = r['actor'] in ('npc_man', 'npc_woman')
    long = r['actor'] == 'npc_woman'
    label = o['part'].split('.')[0]
    x, y, z = p.T
    if label == 'Binding':
        if abs(z.mean() - h + 10) > 2:
            return p
    arm = sum((a for k, a in wt.items() if 'Arm' in k or 'Hand' in k), np.zeros(len(p)))
    torso = smooth((0.75 - arm) / 0.58)
    d = z - h
    blend = smooth((15 - d) / 12) * torso
    # Waist, high hip and skirt are one continuous mesh. Keep the lowest
    # row level and use the original edge piping on that same contour.
    t = np.arctan2(x / 19, -(y + 3.3) / 14)
    q = smooth((12 - d) / 22)
    rise = smooth((9 - d) / 18)
    length = 22 if long else 13 if coat else 8
    rx = 16.4 + (8.3 if coat else 5.5) * q
    ry = 12.7 + (5.6 if coat else 3.6) * q
    newz = z - (length - 10) * rise
    newz += smooth((-d - 6) / 3) * (h - length - newz)
    dest = np.c_[rx * np.sin(t), -3.3 - ry * np.cos(t), newz]
    p = sculpt(o, p, (dest - p) * blend[:, None])
    # Drape depends on the nearer thigh, with a shared centre front.
    for k in list(wt):
        wt[k] *= 1 - blend
    leg = (
        smooth((7 - d) / 14)
        * (0.995 if long else 0.88 if coat else 0.78)
        * (0.54 + 0.46 * smooth((12 - y) / 15))
    )
    wt.setdefault('Hips', np.zeros(len(p)))[:] += blend * (1 - leg)
    for side, s in SIDES:
        wt.setdefault(side + 'UpLeg', np.zeros(len(p)))[:] += blend * leg * smooth((s * x + 7) / 14)
    if label == 'Binding':
        return p
    # Diffuse discontinuities along the cloth surface, never across the air
    # gap to the upper arm. Preserve both cuffs, neckline and lapel attachment.
    e = np.empty(len(o.data.edges) * 2, 'i')
    o.data.edges.foreach_get('vertices', e)
    i, j = e.reshape(-1, 2).T
    A = csr_matrix((np.ones(len(i)), (i, j)), shape=(len(p), len(p)))
    A = A + A.T
    rings = A.multiply(1 / np.maximum(A.sum(axis=1), 1)).tocsr()
    sz = bonespace(r, 'LeftArm')[0][2]
    zone = smooth((abs(x) - 6) / 7) * smooth((z - sz + 21) / 10) * smooth((sz + 9 - z) / 4)
    zone = np.maximum(zone, 0.64 * torso * smooth((y + 5) / 6) * smooth((z - h - 8) / 9))
    values = np.array(list(wt.values())).T
    for i in range(12):
        values += 0.67 * zone[:, None] * (rings @ values - values)
    wt.update(zip(list(wt), values.T.copy()))
    wt['Sleeve transition'] = zone
    wt['Fabric ease'] = np.maximum(
        0.9 * zone, torso * smooth((z - h - 9) / 8) * smooth((sz - z) / 5) * smooth((y + 3) / 5)
    )
    for group, steps, strength in [('Fabric ease', 5, 0.58), ('Sleeve transition', 8, 0.68)]:
        o.vertex_groups.new(name=group)
        mod = o.modifiers.new(group, 'SMOOTH')
        mod.vertex_group = group
        mod.factor = strength
        mod.iterations = steps
        o.modifiers.move(len(o.modifiers) - 1, len(o.modifiers) - 2)
    return p


def passenger(r):
    # A few disconnected hip faces from the helper mesh remain underneath
    # the slacks. Exclude only this hidden patch, including during squats.
    skin = part(r, 'Skin')
    hip = skin.vertex_groups.new(name='Under slacks')
    idx = [
        v.index
        for v in skin.data.vertices
        if any(
            ('Leg' in skin.vertex_groups[g.group].name or skin.vertex_groups[g.group].name == 'Hips')
            and g.weight > 0.1
            for g in v.groups
        )
    ]
    hip.add(idx, 1, 'REPLACE')
    mask = skin.modifiers.new('Tailored coverage', 'MASK')
    mask.vertex_group = hip.name
    mask.invert_vertex_group = True
    skirt = part(r, 'Coat skirts')
    if skirt:
        # The old rigid overlay is retained for compatibility. Its hem and
        # silhouette now belong to the uninterrupted jacket surface.
        skirt.hide_render = skirt.hide_viewport = True


def deform(r, o):
    label = o['part'].split('.')[0]
    skin = label == 'Skin'
    main = r['actor'] == 'mike'
    p = array(o)
    wt = weights_of(o)
    if r['actor'].startswith('npc_') and label in ('Binding', 'Jacket'):
        p = outerwear(r, o, p, wt)
    zero = np.zeros(len(p))

    def weight(k):
        return wt.get(k, zero)

    def shift(k, dest, f):
        amount = weight(k) * f
        wt[k] = weight(k) - amount
        wt[dest] = weight(dest) + amount

    def key(name, d, b, ex):
        shape(o, p, name, d, r, b, ex)

    if skin:
        delta = sum(hands(r, side, p, wt) for side, s in SIDES)
        p = sculpt(o, p, delta)
    # Refit both the exposed arm and the sleeve/cuff on the same radial field.
    if main and label in ('Skin', 'Henley', 'Binding'):
        delta = np.zeros_like(p)
        for side, s in SIDES:
            pivot, u, L = bonespace(r, side + 'Arm')
            elbow, v, F = bonespace(r, side + 'ForeArm')
            t = along(p - elbow, u)
            h = along(p - elbow, v)
            blend = smooth((t + 4) / 8)
            radial = p - elbow - (t * (1 - blend))[:, None] * u - (h * blend)[:, None] * v
            mask = smooth((weight(side + 'Arm') + weight(side + 'ForeArm') - 0.12) / 0.65)
            # Taper from the triceps into the epicondyles and from the radial belly to the watch.
            amount = (
                0.199 * gauss((t + 9) / 8.5)
                + 0.16 * gauss(t / 3.9)
                + 0.146 * gauss((h - 8) / 8)
                + 0.068 * gauss((h - F + 5) / 3.5)
            )
            radial[:, 1] *= 1 + 0.46 * gauss((t + 10) / 7.8)
            delta -= radial * (amount * mask)[:, None]
        p = sculpt(o, p, delta)
    if r['actor'] == 'npc_b' and label in ('Skin', 'Jacket', 'Binding'):
        a, _, _ = bonespace(r, 'Neck')
        x, y, z = (p - a).T
        fac = gauss((z - 1) / 5) * smooth((10 - abs(x)) / 3) * smooth((9 - z) / 4)
        p = sculpt(o, p, np.stack([-0.143 * x, -0.119 * y, 0.39 * gauss(y / 5)], 1) * fac[:, None])
    if r['actor'] == 'emily' and skin:
        # Bring the hidden, cut margin up the thigh, inside the lined skirt.
        x, y, z = p.T
        margin = smooth((z - 51) / 9) * smooth((68 - z) / 5)
        p = sculpt(
            o, p, np.c_[0.12 * (10 * np.sign(x) - x), -0.11 * (y + 5.2), 0.55 + 0 * x] * margin[:, None]
        )
    if label == 'Trousers' or (
        label == 'Binding'
        and r['actor'].startswith('npc_')
        and abs(p[:, 0].mean()) < 5
        and abs(p[:, 2].mean() - bonespace(r, 'Hips')[0][2] - 1) < 1.5
    ):
        h = bonespace(r, 'Hips')[0][2]
        x, y, z = p.T
        seam = smooth((z - h + 11) / 12)
        p = sculpt(o, p, np.c_[-0.39 * x, -0.48 * (y + 3), zero + 4.2] * seam[:, None])
        pin = smooth((z - h + 15) / 13)
        for k in list(wt):
            if k in r.data.bones:
                wt[k] *= 1 - pin
        wt['Hips'] = weight('Hips') + pin
    if main and label in ('Denim', 'Outseam', 'Selvedge', 'Patch pocket', 'Seam', 'Binding', 'Henley'):
        # Fasten the waistband and stitch rows to the same pelvis as the buckle.
        z = p[:, 2]
        pin = smooth((z - 86) / 12) * smooth((115 - z) / 6) * smooth((30 - abs(p[:, 0])) / 6)
        for k in list(wt):
            if k in r.data.bones:
                wt[k] *= 1 - pin
        wt['Hips'] = weight('Hips') + pin
    if label in ('Jacket', 'Binding', 'Henley', 'Bodice'):
        x, y, z = p.T
        neck = bonespace(r, 'Neck')[0]
        anchor = smooth((13.2 - abs(x)) / 5.5) * smooth((z - neck[2] + 12) / 7)
        for k in list(wt):
            if k.endswith(('Arm', 'Shoulder')):
                shift(k, 'Spine2', anchor)
        if label == 'Henley':
            front = smooth((-y - 7) / 7) * gauss((z - 141) / 9) * smooth((19 - abs(x)) / 6)
            # Tangent directions reverse at the front/back atlas boundary under
            # the arm. Fade only its normal perturbation on this narrow strip.
            fade = gauss((abs(x) - 20.6) / 7.1) * gauss((z - 138.1) / 8.4)
            fade = np.minimum(1, fade * 2.6)
            o.data.attributes.new('Underarm ease', 'FLOAT', 'POINT').data.foreach_set(
                'value', (1 - 0.995 * fade).astype('f')
            )
            nt = o.data.materials[0].node_tree
            att = nt.nodes.new('ShaderNodeAttribute')
            att.attribute_name = 'Underarm ease'
            for node in list(nt.nodes):
                if node.type in ('NORMAL_MAP', 'BUMP'):
                    strength = node.inputs['Strength']
                    mul = nt.nodes.new('ShaderNodeMath')
                    mul.operation = 'MULTIPLY'
                    mul.inputs[0].default_value = strength.default_value
                    nt.links.new(att.outputs['Fac'], mul.inputs[1])
                    nt.links.new(mul.outputs[0], strength)
            # Preserve sternum plane on forward compression.
            pressure = (
                smooth((abs(x) - 2.15) / 4) * front * (y + 19.9 - 0.012 * x * x - 0.019 * (z - 143) ** 2)
            )
            key('Chest plane', np.c_[zero, -0.68 * pressure, zero], 'Spine', f'min(1,26*{BEND})')
            p = sculpt(o, p, np.c_[zero, -0.35 * pressure, zero])
        if label in ('Henley', 'Bodice', 'Jacket'):
            ar = bonespace(r, 'LeftArm')[0]
            zone = gauss((abs(x) - ar[0]) / 5.9) * gauss((z - ar[2] + 6.7) / 7.6)
            if label == 'Henley':
                zone = np.maximum(
                    zone, 0.98 * gauss((abs(x) - 19.6) / 7.4) * gauss((z - 137) / 8.2)
                ) * weight('Shoulder cloth')
            if label == 'Jacket':
                zone *= smooth((z - ar[2] + 18) / 6)
            g = o.vertex_groups.new(name='Axilla')
            wt[g.name] = zone
            mod = o.modifiers.new('Sleeve drape', 'SMOOTH')
            mod.vertex_group = g.name
            mod.factor = 0.71
            mod.iterations = 46 if main else 7
            o.modifiers.move(len(o.modifiers) - 1, len(o.modifiers) - 2)
    if skin:
        neck, _, _ = bonespace(r, 'Neck')
        x, y, z = (p - neck).T
        g = gauss((z - 1) / 4) * smooth((9 - z) / 4) * smooth((11 - abs(x)) / 4)
        key(
            'Neck tension',
            np.stack([-0.07 * x, -0.04 * y, 0.61 + 0.16 * abs(x)], 1) * g[:, None],
            'Neck',
            f'min(1,10*{BEND})',
        )
    for side, s in SIDES:

        def bone(k):
            return bonespace(r, side + k)

        def auto(tag, q, k, scale=2):
            key(tag + '.' + side, q, side + k, f'min(1,{scale}*{BEND})')

        if skin:
            for f in DIGITS:
                k = 'Hand' + f + '1'
                a, v, l = bone(k)
                d = p - a
                radial = d - along(d, v)[:, None] * v
                auto(
                    'Knuckle.' + f, radial * (0.23 * gauss(np.linalg.norm(d, axis=1) / 1.66))[:, None], k, 2.7
                )
        for k, parent in [('ForeArm', 'Arm'), ('Leg', 'UpLeg')]:
            w = weight(side + k) + weight(side + parent)
            if w.max() < 0.1:
                continue
            arm = k == 'ForeArm'
            a, v, l = bone(k)
            _, u, length = bone(parent)
            axis = unit(u + v)
            h = along(p - a, axis)
            cross = p - a - h[:, None] * axis
            radius = (4.6 if main else 4.1) if arm else 6.6
            g = smooth((w - 0.35) / 0.62)
            # Two linear segments with a slerped, untwisted midsection.
            region = smooth((radius * 2.5 - abs(h)) / radius) * g
            mid = np.maximum(0, 1 - abs(h) / (radius * 1.25))
            before = weight(side + parent)
            after = weight(side + k)
            wt[side + parent] = before * (1 - region) + w * region * (h < 0) * (1 - mid)
            wt[side + k] = after * (1 - region) + w * region * (h >= 0) * (1 - mid)
            wt[side + k + 'Hinge'] = w * region * mid
            front = unit(np.array([0, -1 if arm else 1, 0]) - axis * axis[1] * (-1 if arm else 1))
            lateral = np.cross(axis, front)
            # Correct each quadrant independently, including rotated elbow poles.
            for tag, vec in zip(('Inner', 'Outer', 'Medial', 'Lateral'), (front, -front, lateral, -lateral)):
                u0 = along(cross, vec) / radius
                b = along(cross, np.cross(axis, vec)) / radius
                outside = smooth(-u0) * gauss(b / 0.74)
                inside = smooth(u0)
                j = h / radius
                ridge = (0.325 * gauss(j / 0.39) - 0.064 * gauss((abs(j) - 0.87) / 0.4)) * outside
                if arm:
                    # Small bony apex, followed by a shallow triceps hollow.
                    ridge += outside * (
                        0.37 * gauss((j + 0.06) / 0.25) * gauss(b / 0.54) - 0.21 * gauss((j + 0.71) / 0.31)
                    )
                    if not skin:
                        ridge *= 0.70
                compression = inside * (0.13 * gauss(j / 1.48) + 0.094 * gauss((j + 0.12 * b) / 0.24))
                offset = -vec * ((ridge + compression) * radius)[:, None]
                if not arm:
                    offset += cross * (0.14 * gauss((abs(j) - 0.91) / 0.43))[:, None]
                else:
                    offset -= cross * (0.066 * gauss(j / 0.85))[:, None]
                if not skin:
                    fold = (0.39 * np.sin(3.23 * h + 0.65 * b) - 0.24 * np.cos(1.77 * h - 0.65 * b)) * gauss(
                        j / 1.54
                    )
                    offset += unit(cross) * (fold * (0.17 + inside))[:, None]
                m = r.data.bones[side + k].matrix_local.to_3x3()
                vx, _, vz = np.array(m).T @ vec
                expr = f'min(1,1.65*{BEND})*max(0,({vx:.5f}*(x*y-z*w)+{vz:.5f}*(x*w+y*z))/sqrt(max(.0001,{BEND}*(1-{BEND}))))**2'
                key(('Elbow.' if arm else 'Knee.') + tag + '.' + side, offset * g[:, None], side + k, expr)
            if arm:
                fac = gauss((h + 9) / 5.2) * g
                auto('Flex', (0.34 * front + 0.049 * cross - axis * 0.91) * fac[:, None], k, 2.12)
        if weight(side + 'Arm').max() > 0.01 or weight(side + 'Shoulder').max() > 0.01:
            pivot, u, L = bone('Arm')
            x, y, z = (p - pivot).T
            t = along(p - pivot, u)
            area = (
                smooth((r.data.bones["Neck"].head_local.z * 100 + 3 - p[:, 2]) / 5)
                * gauss(x / 9)
                * gauss((z + 3) / 10)
                * smooth((p[:, 0] * s - 6) / 7)
            )
            area *= smooth((abs(p[:, 0]) - 8) / 6)
            rear = smooth((y + 1) / 6)
            shift(side + 'Shoulder', side + 'Scapula', rear * 0.82)
            shift(side + 'Shoulder', side + 'Clavicle', 0.82)
            shift('Spine2', side + 'Scapula', area * rear * 0.53)
            shift('Spine2', side + 'Clavicle', area * (1 - rear) * 0.43)
            shift(side + 'Arm', side + 'ArmHinge', 0.78 * gauss((t - 1) / 6))
            if label in ('Bodice', 'Jacket', 'Skin', 'Henley', 'Binding'):
                folds = (
                    zero if skin else 0.32 * np.cos(1.04 * (z + 0.59 * s * x) + y * 0.17) * gauss((z + 8) / 4)
                )
                field = np.c_[-0.088 * x, 0.033 * y, 1.54 - 0.076 * z + folds] * area[:, None]
                X, Y, Z = [direction(r, side + 'Arm', i) for i in range(3)]
                for tag, expr, d in [
                    ('Abduct', f'max(0,({s}*{X}-.47)*1.86)', field * 0.72),
                    (
                        'Advance',
                        f'max(0,-{Y})',
                        np.c_[-0.047 * x, -1.23 - 0.05 * y, 0.77 + folds] * area[:, None],
                    ),
                    ('Raise', f'max(0,{Z})', field * 1.5),
                    (
                        'Across',
                        f'max(0,-{s}*{X})',
                        np.c_[-s * 0.84 - 0.04 * x, -1.38 - 0.08 * y, 0.95 + folds] * area[:, None],
                    ),
                ]:
                    key(tag + '.' + side, d, side + 'Arm', expr)
        for k, tag in [('UpLeg', 'Hip'), ('Foot', 'Ankle'), ('Hand', 'Wrist')]:
            a, v, l = bone(k)
            dist = np.linalg.norm(p - a, axis=1)
            if k == 'UpLeg':
                x, y, z = (p - a).T
                f = gauss((z + 3) / 8) * smooth((s * p[:, 0] + 1) / 6) * smooth((18 - abs(x)) / 6)
                if label not in (
                    'Skin',
                    'Trousers',
                    'Denim',
                    'Patch pocket',
                    'Seam',
                    'Selvedge',
                    'Outseam',
                    'Skirt',
                    'Overlap',
                    'Blind hem',
                    'Jacket',
                    'Binding',
                    'Coat skirts',
                ):
                    continue
                front = smooth(-y / 6)
                crease = (
                    0.64 * gauss((z + 3 + 0.38 * s * x) / 1.45) + 0.39 * np.sin(1.7 * z + 0.44 * s * x)
                ) * front
                offset = np.c_[-0.042 * x, crease - 0.046 * y, front * 1.12] * f[:, None]
                if label in ('Jacket', 'Binding') and r['actor'].startswith('npc_'):
                    d = p[:, 2] - bonespace(r, 'Hips')[0][2]
                    pull = (
                        smooth((10 - d) / 14)
                        * smooth((s * p[:, 0] + 5) / 10)
                        * smooth((30 - abs(p[:, 0])) / 5)
                    )
                    loosen = 1 if r['actor'] == 'npc_woman' else 0.62
                    offset += np.c_[0.22 * x, -0.42 * (y + 2) - 2, front * 1.84] * pull[:, None] * loosen
                if label in ('Denim', 'Outseam', 'Selvedge', 'Patch pocket', 'Seam'):
                    seat = (
                        smooth((p[:, 0] * s + 2) / 8)
                        * smooth((103 - p[:, 2]) / 5)
                        * smooth((p[:, 2] - 74) / 13)
                    )
                    gather = gauss((z + 9) / 7) * front
                    pleat = (
                        0.91 * np.sin(1.57 * z - 0.48 * s * x) + 0.54 * np.sin(2.1 * z + 0.21 * s * x)
                    ) * gather
                    offset += (
                        np.c_[
                            -0.17 * x,
                            (0.32 + 0.24 * gauss((z + 17) / 6)) * front * (-y) + pleat,
                            -0.56 * front,
                        ]
                        * seat[:, None]
                    )
                    offset *= smooth((103 - p[:, 2]) / 5)[:, None]
                if label in ('Skirt', 'Overlap', 'Blind hem'):
                    edge = smooth((79 - p[:, 2]) / 18) * smooth((s * p[:, 0] + 6) / 12)
                    offset += np.c_[0.195 * p[:, 0], 0.23 * (y + 4) - 1.1, 1.42 + 0 * y] * edge[:, None]
                if label == 'Trousers':
                    offset -= (
                        np.c_[0.16 * x, 0.18 * y, 1.6 * front]
                        * smooth((z + 19) / 15)[:, None]
                        * smooth((p[:, 0] * s + 6) / 12)[:, None]
                    )
                    offset *= smooth((2 - z) / 8)[:, None]
                auto(tag, offset, k, 2.55)
            else:
                if k == 'Hand':
                    shift(side + k, side + 'HandHinge', 0.87 * gauss(dist / 4.1))
                    shift(side + 'ForeArm', side + 'HandHinge', 0.49 * gauss(dist / 3.7))
                radial = p - a - along(p - a, v)[:, None] * v
                f = gauss(dist / (5.5 if k == 'Foot' else 4.2))
                auto(tag, radial * (f * 0.145)[:, None], k, 3.8)
        for k, stations in ROLL.items():
            if weight(side + k).max() < 0.001:
                continue
            a, v, l = bone(k)
            t = along(p - a, v) / l
            if k == 'ForeArm' and main:
                t = np.minimum(1, t / 0.855)
            w = weight(side + k)
            curve = (*stations, 1.0)
            for j, b in enumerate(curve):
                factor = np.interp(t, curve, np.eye(len(curve))[j])
                wt[side + k + ('Twist' + str(j + 1) if b < 1 else '')] = w * factor
    if skin:
        joint = np.zeros(len(p))
        for side, s in SIDES:
            a, v, l = bonespace(r, side + 'ForeArm')
            joint += gauss(np.linalg.norm(p - a, axis=1) / 8.6)
        wt['Elbow blend'] = joint
        o.vertex_groups.new(name='Elbow blend')
        mod = o.modifiers.new('Olecranon transition', 'CORRECTIVE_SMOOTH')
        mod.vertex_group = 'Elbow blend'
        mod.factor = 0.56
        mod.iterations = 3
        o.modifiers.move(len(o.modifiers) - 1, 1)
    set_weights(o, wt)
    o.modifiers['Skeleton'].use_deform_preserve_volume = label in (
        'Skirt',
        'Overlap',
        'Blind hem',
        'Coat skirts',
    )


def extend_thighs(o):
    """Continue the cut thigh edges underneath the wrap, keeping all UV seams."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(o.data)
    layer = bm.verts.layers.deform.active
    for side, s in SIDES:
        edges = [
            e
            for e in bm.edges
            if e.is_boundary and all(0.49 < v.co.z < 0.68 and s * v.co.x > 0 for v in e.verts)
        ]
        assert len(edges) == 26
        for z, rad in [(0.637, 1.01), (0.704, 1.03), (0.767, 0.91), (0.832, 0.59), (0.85, 0.12)]:
            new = bmesh.ops.extrude_edge_only(bm, edges=edges)['geom']
            edges = [e for e in new if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]
            for v in new:
                if not isinstance(v, bmesh.types.BMVert):
                    continue
                x, y, _ = v.co
                v.co = (s * 0.093 + (x - s * 0.093) * rad, -0.053 + (y + 0.053) * rad, z)
                for shape in bm.verts.layers.shape.values():
                    v[shape] = v.co
                v[layer].clear()
                v[layer][o.vertex_groups[side + 'UpLeg'].index] = 1
        bmesh.ops.holes_fill(bm, edges=edges)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()


def attach_buttons(r):
    """Place each rigid button directly on the animated front panel."""
    panel = part(r, 'Jacket')
    p = array(panel)
    for o in r.children:
        if o.get('part', '').split('.')[0] != 'Button':
            continue
        q = array(o)
        center = q.mean(0)
        # Use the actual front edge at this level, including the raised hem.
        error = np.hypot(p[:, 0], p[:, 2] - center[2])
        take = np.argsort(error + np.maximum(0, p[:, 1] + 6) * 4)[:5]
        g = panel.vertex_groups.new(name='Stitch ' + o['part'])
        for j in take:
            g.add([int(j)], 1 / (0.2 + error[j]), 'REPLACE')
        sculpt(o, q, np.broadcast_to([0, -0.28, 0] - center, q.shape))
        c = o.constraints.new('COPY_LOCATION')
        c.target = panel
        c.subtarget = g.name


def upgrade(r):
    helpers(r)
    if r['actor'] == 'emily':
        extend_thighs(part(r, 'Skin'))
    if r["actor"].startswith("npc_"):
        passenger(r)
    for o in r.children:
        if (
            o.type == 'MESH'
            and 'Skeleton' in o.modifiers
            and o['part'].split('.')[0]
            in (
                'Skin',
                'Jacket',
                'Bodice',
                'Henley',
                'Binding',
                'Patch pocket',
                'Seam',
                'Denim',
                'Trousers',
                'Outseam',
                'Selvedge',
                'Skirt',
                'Overlap',
                'Blind hem',
                'Coat skirts',
            )
        ):
            deform(r, o)
    if r['actor'] == 'mike':
        # Both accessories are rigid bone children. Refit the rigid ring as a
        # unit and align it to the untapered final 4 cm of the forearm.
        for o in r.children:
            if o.parent_bone not in ('RightForeArm', 'LeftForeArm'):
                continue
            a, v, l = bonespace(r, o.parent_bone)
            center = a + v * (l - 2.65)
            q = array(o)
            u = unit(np.cross(-v, [0, -1, 0]))
            w = np.cross(-v, u)
            offset = 0.38 * np.sign(a[0]) * u - 0.15 * w
            if o['part'].split('.')[0] in ('Red hair tie', 'Elastic', 'Watchband'):
                # Rest section radii are 2.15 and 2.79 cm, not a round wrist.
                offset = (
                    offset
                    - 0.326 * along(q - center, u)[:, None] * u
                    - 0.062 * along(q - center, w)[:, None] * w
                )
            else:
                # Move the rigid dial and marks as a unit, retaining circularity.
                offset = offset + 0.37 * (0.68 * u + 0.735 * w)
            sculpt(o, q, np.broadcast_to(offset, q.shape))
    if r['actor'] in ('npc_man', 'npc_woman'):
        attach_buttons(r)
    r['base_faces'] = sum(len(o.data.polygons) for o in r.children if o.type == 'MESH')
    r['joint_revision'] = 5
    bpy.context.view_layer.update()


if __name__ == '__main__':
    for name in sys.argv[1:] or HEIGHT:
        bpy.ops.wm.open_mainfile(filepath=str(ROOT / 'joints/old_models' / (name + '.blend')))
        r = bpy.data.objects[name]
        upgrade(r)
        bpy.context.preferences.filepaths.save_version = 0
        path = OUT / ('.' + name + '.joint.blend')
        bpy.ops.wm.save_as_mainfile(filepath=str(path), compress=True)
        path.replace(OUT / (name + '.blend'))
