"""Exercise the saved drivers. Measure sections of the same surface throughout a bend."""

from joint_review import *
from scipy.spatial import ConvexHull
from articulation import bonespace, unit, along, ROLL
from expression import array
import warnings


def flex(r, name, angle, roll=0):
    b = r.data.bones[name]
    v = b.tail_local - b.head_local
    axis = v.cross(
        Vector((0, 1 if name.endswith('Leg') and not name.endswith('UpLeg') else -1, 0))
    ).normalized()
    rotate(r, name, Quaternion(axis, radians(angle)) @ Quaternion(v.normalized(), radians(roll)))


def update():
    bpy.context.view_layer.update()
    return bpy.context.evaluated_depsgraph_get()


class Section:
    def __init__(self, r, name, label):
        self.r = r
        self.name = name
        self.o = part(r, label)
        obj = self.o.evaluated_get(update())
        a, v, l = bonespace(r, name)
        p = array(obj)
        h = along(p - a, v)
        near = (
            (np.linalg.norm(p - a - v * h[:, None], axis=1) < (11 if name.endswith('Leg') else 9))
            & (h > -12)
            & (h < l)
        )
        edges = np.empty(len(obj.data.edges) * 2, 'i')
        obj.data.edges.foreach_get('vertices', edges)
        edges = edges.reshape(-1, 2)
        self.e = edges[near[edges].all(1)]
        self.h = h

    def widths(self, stations):
        p = array(self.o.evaluated_get(update()))
        b = self.r.pose.bones[self.name]
        v = np.array(b.vector.normalized())
        a = np.array(b.head) * 100
        side = unit(np.cross(v, [1, 0, 0]))
        cross = np.c_[side, np.cross(v, side)]
        values = []
        for t in stations:
            # Centre plane follows the mean rotation, distal planes follow the segment.
            n = v
            if t == 0:
                n = np.array(self.r.pose.bones[self.name + 'Hinge'].vector.normalized())
            g = (p - a) @ n - t
            i, j = self.e.T
            take = (g[i] * g[j] < 0) & (abs(self.h[i] - t) < 6) & (abs(self.h[j] - t) < 6)
            u, w = i[take], j[take]
            pts = p[u] + (p[w] - p[u]) * (g[u] / (g[u] - g[w]))[:, None]
            basis = np.c_[side, unit(np.cross(n, side))] if t == 0 else cross
            if t == 0:
                basis[:, 0] = np.cross(basis[:, 1], n)
            assert len(pts) >= 5, (self.name, t, len(pts))
            values.append(2 * math.sqrt(ConvexHull(pts @ basis).volume / pi))
        return np.array(values)


def inspect(name):
    reset()
    r = load(name)
    assert len(r.data.bones) == 80
    assert all(d.driver.is_valid for d in r.animation_data.drivers)
    for side in ('Left', 'Right'):
        neutral(r)
        for k, stations in ROLL.items():
            flex(r, side + k, 0, 80 if k != 'UpLeg' else 45)
            update()
            for i, amount in enumerate(stations):
                b = r.pose.bones[side + k + 'Twist' + str(i + 1)]
                expected = radians((80 if k != 'UpLeg' else 45) * (amount - 1))
                assert abs(b.rotation_euler.y - expected) < 1e-4, (name, b.name, b.rotation_euler.y, expected)
        assert (
            part(r, 'Jacket' if name.startswith('npc_') else 'Skin')
            .data.shape_keys.key_blocks['Flex.' + side]
            .value
            < 1e-5
        )
    if name == 'npc_man':
        for o in r.children:
            if o['part'].startswith('Binding') and abs(array(o)[:, 0].mean()) > 30:
                assert any(
                    'ForeArm' in g.name
                    and any(
                        vg.group == g.index and vg.weight > 0.05 for v in o.data.vertices for vg in v.groups
                    )
                    for g in o.vertex_groups
                )
    d = {}
    for k, label, angle in [
        ('ForeArm', 'Skin' if name in ('emily', 'mike') else 'Jacket', 135),
        ('Leg', 'Skin' if name == 'emily' else ('Denim' if name == 'mike' else 'Trousers'), 130),
    ]:
        neutral(r)
        bone = 'Left' + k
        section = Section(r, bone, label)
        stations = [0, 5, 8, 11, 14, 17, 20]
        base = section.widths(stations)
        rows = {}
        for a in ([0, 45, 90, 135] if k == 'ForeArm' else [0, 90, 130]):
            for twist in ([-80, 0, 80] if k == 'ForeArm' else [0]):
                flex(r, bone, a, twist)
                vals = section.widths(stations)
                rows[f'{a}/{twist}'] = dict(cm=vals.round(3).tolist(), ratio=(vals / base).round(4).tolist())
        d[k] = rows
    neutral(r)
    for n in [90, 130]:
        for k in ['UpLeg', 'Leg']:
            flex(r, 'Left' + k, n)
        update()
        assert np.isfinite(array(part(r, 'Skin').evaluated_get(update()))).all()
    neutral(r)
    for tag, v in [
        ('Abduct', (1, 0, 0)),
        ('Advance', (0, -1, 0)),
        ('Raise', (0, 0, 1)),
        ('Across', (-0.8, -0.6, 0)),
    ]:
        point(r, 'LeftArm', v)
        update()
        jacket = part(r, {'mike': 'Henley', 'emily': 'Bodice'}.get(name, 'Jacket'))
        strength = jacket.data.shape_keys.key_blocks[tag + '.Left'].value
        assert strength > 0.5, (name, tag, strength)
    neutral(r)
    for style in HANDS:
        hand_pose(r, 'Left', style)
        update()
    for o in r.children:
        if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data:
            assert all(d.driver.is_valid for d in o.data.shape_keys.animation_data.drivers), o.name
    neutral(r)
    update()
    with warnings.catch_warnings(record=True) as alarm:
        warnings.simplefilter('always')
        errors = [target_hand(r, 'Left', (0.62, -0.59, 1.28)), target_foot(r, 'Left', (0.14, -0.27, 0.26))]
        assert max(errors) < 0.004, (name, errors)
        for k in LIMITS:
            bone = 'Left' + k if k != 'Neck' else k
            r.pose.bones[bone].rotation_quaternion = Quaternion((0, 1, 0), radians(120))
        assert len(limit_joints(r)) >= len(LIMITS)
        assert not limit_joints(r, False, False) and alarm
    print(name, 'IK', errors, 'sections', [(k, d[k]['90/0']['ratio']) for k in d], flush=True)
    (J / (name + '_sections.json')).write_text(json.dumps(dict(sections=d, errors=errors), indent=1))


if __name__ == '__main__':
    for n in sys.argv[1:] or HEIGHT:
        inspect(n)
