"""Functions usable both in bpy and Blender's text editor. Units are metres."""
import bpy
from math import radians,sin,cos
from mathutils import Vector, Quaternion, Euler, Matrix

def neutral(rig):
    rig.location=(0,0,0)
    rig.rotation_euler=(0,0,0)
    for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
def rotate(rig,name,q):
    """Apply a rotation in armature rest axes, relative to the parent."""
    b=rig.pose.bones[name]
    m=b.bone.matrix_local.to_quaternion()
    b.rotation_mode='QUATERNION'
    b.rotation_quaternion=m.inverted()@q@m
def xyz_rotation(x=0,y=0,z=0):
    return Euler(tuple(map(radians,(x,y,z))),'XYZ').to_quaternion()
def rotation(rig,name):
    b=rig.pose.bones[name]
    r=b.bone.matrix_local.to_quaternion()
    q=r@b.rotation_quaternion@r.inverted()
    return rotation(rig,b.parent.name)@q if b.parent else q
def absolute(rig,name,q):
    parent=rig.pose.bones[name].parent
    rotate(rig,name,rotation(rig,parent.name).inverted()@q if parent else q)
def point(rig,name,v,twist=0):
    b=rig.data.bones[name]
    axis=Vector(v).normalized()
    q=(b.tail_local-b.head_local).normalized().rotation_difference(axis)
    absolute(rig,name,Quaternion(axis,radians(twist))@q)
def curl(rig,side,angle):
    s=1 if side=='Left' else -1
    for f in ['Index','Middle','Ring','Pinky','Thumb']:
        for j,m in enumerate([.77,1,.62]):
            rotate(rig,side+'Hand'+f+str(j+1),xyz_rotation(-angle*.23 if f=='Thumb' else 0,angle*m*s*(.15 if f=='Thumb' else 1)))

def part(root,name):
    return next((p for p in root.children if p.get('part')==name),None)
def lite(root,enabled=True):
    for name,hide in [('Hair',enabled),('Hair.preview',not enabled)]:
        ob=part(root,name)
        if ob is not None and part(root,'Hair.preview') is not None:
            ob.hide_viewport=hide
            ob.hide_render=hide
def pose(rig,action='stand'):
    neutral(rig)
    if 'Tear' in rig:
        rig['Tear']=False
        rig.update_tag()
    for o in rig.children:
        if o.type=='MESH' and o.data.shape_keys and 'Overhead' in o.data.shape_keys.key_blocks:
            o.data.shape_keys.key_blocks['Overhead'].value=float(action=='hang')
    if action=='rest':return
    # upper arm, forearm, thigh, shin, pitch of foot, finger curl
    moves={
      'stand':((.24,.07,-1),(.08,-.25,-1),(.04,-.09,-1),(.045,.03,-1),0,12),
      'walk':((.22,.48,-1),(.11,.03,-1),(.04,-.43,-1),(.02,-.33,-1),-4,17),
      'run':((.31,.88,-.49),(.22,-1,-.75),(.025,-1,-.37),(.08,.61,-1),8,47),
      'sit':((.31,-.38,-1),(-.12,-1,-.49),(.19,-1,-.11),(.05,-.08,-1),0,10),
      'squat':((.61,-1,-.42),(-.27,-1,.06),(.47,-1,.21),(.15,.46,-1),0,16),
      'crawl':((.22,-.49,-1),(-.08,-.18,-1),(.14,-.14,-1),(.13,1,.346),87,4),
      'hang':((.81,-.22,.73),(-.13,-.2,1),(.02,-.26,-1),(.07,.39,-1),29,49),
      'pushup':((.63,.57,-.77),(-.05,-.07,-1),(.05,1,-.25),(.05,1,-.28),67,0),
      'hug':((.52,-1,-.14),(-.8,-1,.28),(.015,-.14,-1),(.025,.16,-1),0,8)}
    trail={'walk':((.19,-.46,-1),(.09,-.85,-1),(.03,.36,-1),(.02,.65,-1),21,15),
           'run':((.33,-.83,-.84),(-.32,-.77,1),(.06,.74,-1),(.1,1,.12),49,45),
           'crawl':((.12,.43,-1),(-.11,-.09,-1),(.14,.53,-1),(.11,1,.197),94,5)}
    pitch,head={'crawl':(86,39),'pushup':(79,51),'run':(20,2),'squat':(34,7),'sit':(4,0),'walk':(5,0),'hug':(7,12)}.get(action,(0,0))
    if action in ['crawl','pushup']:
        pelvis=73 if action=='crawl' else 46
        rotate(rig,'Hips',xyz_rotation(pelvis))
        pitch-=pelvis
    if action=='hang':
        for s,k in [(1,'Left'),(-1,'Right')]:
            rotate(rig,k+'Shoulder',xyz_rotation(0,-s*27,0))
    for k,weight in [('Spine',.65),('Spine1',.27),('Spine2',.08)]:rotate(rig,k,xyz_rotation(pitch*weight))
    absolute(rig,'Neck',xyz_rotation(.46*(pitch+head)))
    absolute(rig,'Head',xyz_rotation(head))
    for s,side in [(1,'Left'),(-1,'Right')]:
        arm,fore,leg,shin,toe,angle=trail[action] if s<0 and action in trail else moves[action]
        if rig.get('actor')=='emily' and action=='stand':
            arm=(.24,.03,-1);fore=(.19,-.26,-1)
        if rig.get('actor')=='npc_man' and side=='Right':
            arm=(.28,0,-1);fore=(.09,-.19,-1);angle=57
        for k,d in [('Arm',arm),('ForeArm',fore),('UpLeg',leg),('Leg',shin)]:
            point(rig,side+k,(d[0]*s,d[1],d[2]))
        absolute(rig,side+'Foot',xyz_rotation(toe))
        if action=='stand' and rig.get('actor')=='npc_man' and s<0:
            absolute(rig,'RightHand',xyz_rotation(0,0,-12))
        if action in ('crawl','pushup'):point(rig,side+'Hand',(s*.26,-1,.08 if action=="crawl" else -.09),s*80)
        if action=='sit':point(rig,side+'Hand',(-s*.46,-1,-.21),s*52)
        if action=='crawl':
            # Palm down, close to the floor.
            b=rig.data.bones[side+'HandMiddle1'].head_local-rig.data.bones[side+'Hand'].head_local
            axis=Vector((s*.15,-1,.04)).normalized()
            q=b.rotation_difference(axis)
            n=q@Vector((-s,0,-.54)).normalized()
            n=(n-axis*axis.dot(n)).normalized()
            target=Vector((0,0,-1))
            from math import atan2
            absolute(rig,side+'Hand',Quaternion(axis,atan2(axis.dot(n.cross(target)),n.dot(target)))@q)
        if action=='squat':point(rig,side+'Hand',(-s*.12,-1,-.1),s*51)
        if action=='stand' and rig.get('actor')!='npc_man':point(rig,side+'Hand',(s*.16,-.13,-1))
        if action=='hang':point(rig,side+'Hand',(0,-.5,1),s*67)
        curl(rig,side,angle)
        if action in ('pushup', 'crawl', 'hang', 'hug', 'stand') and not (
            rig.get('actor') == 'npc_man' and s < 0
        ):
            hand_pose(
                rig,
                side,
                {'pushup': 'push', 'crawl': 'push', 'hang': 'grip', 'hug': 'hug', 'stand': 'relax'}[action],
            )
    limit_joints(rig)
    bpy.context.view_layer.update()

# Local swing and axial roll in degrees, relative to the fitted A-pose.
# These are working limits for this cast. Low-level rotate/absolute stay lossless.
LIMITS = {
    'Shoulder': (40, 32),
    'Arm': (164, 96),
    'ForeArm': (145, 85),
    'Hand': (78, 24),
    'UpLeg': (136, 52),
    'Leg': (148, 16),
    'Foot': (56, 27),
    'Neck': (48, 55),
}


def _axes(q):
    swing, twist = q.normalized().to_swing_twist('Y')
    if swing.w < 0:
        swing.negate()
    return swing, twist


def limit_joints(rig, apply=True, warn=True, names=None):
    """Return (bone, channel, degrees, maximum) violations before clamping."""
    import warnings
    from math import degrees

    errors = []
    for name in (
        names
        if names is not None
        else ['Neck'] + [s + k for s in ('Left', 'Right') for k in LIMITS if k != 'Neck']
    ):
        kind = name.removeprefix('Left').removeprefix('Right')
        b = rig.pose.bones[name]
        swing, t = _axes(b.matrix_basis.to_quaternion())
        limit, roll = LIMITS[kind]
        if kind == 'Hand':
            # Ulnar/radial deviation has a narrower range than wrist flexion.
            axis = b.bone.matrix_local.to_quaternion() @ swing.axis
            limit = 1 / ((axis.y / 78) ** 2 + ((1 - axis.y**2) / 32**2)) ** 0.5
        a = degrees(swing.angle)
        violations = []
        for channel, value, m in [('swing', a, limit), ('twist', degrees(t), roll)]:
            if abs(value) > m + 0.002:
                violations.append((name, channel, value, m))
                if warn:
                    warnings.warn(
                        f'{name} {channel} {value:.1f}° exceeds ±{m:.1f}°', RuntimeWarning, stacklevel=2
                    )
        if apply and violations:
            b.rotation_mode = 'QUATERNION'
            b.rotation_quaternion = Quaternion(swing.axis, radians(min(a, limit))) @ Quaternion(
                (0, 1, 0), max(-radians(roll), min(t, radians(roll)))
            )
        errors.extend(violations)
    return errors


# Each triple gives MCP, PIP and DIP flexion. Last row is the opposing thumb.
HANDS = {
    'relax': ((9, 14, 6), (13, 21, 10), (21, 32, 17), (31, 43, 24), (7, 10, 9)),
    'grip': ((48, 61, 31), (54, 68, 39), (58, 73, 44), (64, 76, 48), (32, 24, 27)),
    'push': ((0, 0, 0), (0, 2, 0), (1, 2, 0), (2, 3, 1), (0, 1, 1)),
    'fist': ((68, 95, 52), (76, 98, 58), (80, 99, 57), (84, 98, 53), (42, 29, 32)),
    'point': ((0, 3, 1), (58, 87, 48), (68, 92, 54), (77, 95, 52), (25, 22, 18)),
    'hug': ((12, 9, 5), (14, 14, 7), (18, 18, 10), (24, 22, 13), (12, 14, 8)),
}


def hand_pose(rig, side, style='relax', amount=1):
    """Blend continuously from an open palm to a stored hand shape."""
    s = 1 if side == 'Left' else -1
    f = max(0, min(1, amount))
    spread = {'fist': 0, 'grip': 0.18, 'point': 0.25, 'relax': 0.42, 'push': 1, 'hug': 0.86}[style]
    for name, angles, fan in zip(
        ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb'), HANDS[style], (7, 1, -4, -11, 0)
    ):
        parent = Quaternion()
        total = 0
        for j, deg in enumerate(angles):
            bone = side + 'Hand' + name + str(j + 1)
            rest = rig.data.bones[bone]
            v = (rest.tail_local - rest.head_local).normalized()
            if name == 'Thumb':
                # Opposition sweeps across the palm, then around the index finger.
                aim = {
                    'fist': ((-0.63, -0.03, -0.78), (-0.22, 0.71, -0.67), (0.14, 0.97, -0.18)),
                    'point': ((-0.72, -0.24, -0.61), (-0.42, 0.48, -0.77), (-0.08, 0.93, -0.37)),
                    'grip': ((-0.89, -0.26, -0.39), (-0.74, 0.59, -0.33), (-0.19, 0.96, -0.22)),
                }
                if style in aim:
                    x, y, z = aim[style][j]
                    direction = Vector((s * x, y, z)).normalized()
                else:
                    direction = xyz_rotation(deg * 0.74, s * deg * 0.23) @ v
            else:
                total += deg
                # Align phalanges on a single flexion plane before closing.
                a = radians(total - 13)
                direction = Vector((-s * sin(a), 0.045 - fan * 0.016 * spread, -cos(a))).normalized()
            local = (parent @ v).rotation_difference(direction)
            q = parent.inverted() @ local @ parent
            parent = local @ parent
            opened = xyz_rotation(fan if j == 0 else 0)
            rotate(rig, bone, opened.slerp(q, f))


def _normal(v, axis):
    v = Vector(v) - axis * axis.dot(Vector(v))
    return v.normalized() if v.length > 1e-6 else axis.orthogonal().normalized()


def _target(rig, side, goal, hint, arm, move):
    import warnings

    upper, lower = ('Arm', 'ForeArm') if arm else ('UpLeg', 'Leg')
    a, b = [rig.pose.bones[side + k] for k in (upper, lower)]
    s = 1 if side == 'Left' else -1
    l, m = a.bone.length, b.bone.length

    def vector():
        bpy.context.view_layer.update()
        return rig.matrix_world.inverted() @ Vector(goal) - a.head

    d = vector()
    longest = l + m - 0.0001
    shortest = (l * l + m * m + 2 * l * m * cos(radians(LIMITS[lower][0] - 7))) ** 0.5
    if d.length > longest or d.length < shortest:
        warnings.warn(
            f'{side}{upper} target at {d.length:.3f} m outside {shortest:.3f}–{longest:.3f} m',
            RuntimeWarning,
            stacklevel=3,
        )
        if move:
            if arm and d.length > longest:
                shoulder = rig.pose.bones[side + 'Shoulder']
                toward = (a.head + d - shoulder.head).normalized()
                point(rig, shoulder.name, shoulder.vector.normalized().lerp(toward, 0.32))
                limit_joints(rig, names=[shoulder.name])
                d = vector()
            reach = max(shortest, min(longest, d.length))
            delta = d.normalized() if d.length > 1e-6 else Vector((0, 0, -1))
            rig.matrix_world.translation += rig.matrix_world.to_3x3() @ (delta * (d.length - reach))
            d = vector()
    axis = d.normalized() if d.length > 1e-6 else Vector((0, 0, -1))
    pole = (
        rig.matrix_world.inverted() @ Vector(hint) - a.head
        if hint is not None
        else Vector((s * 0.47, 0.38, -1) if arm else (s * 0.1, -1, 0.15))
    )
    bend = _normal(pole, axis)
    distance = max(shortest, min(longest, d.length))
    f = (l * l + distance**2 - m * m) / (2 * distance)
    first = axis * f + bend * max(0, l * l - f * f) ** 0.5
    second = axis * distance - first
    point(rig, a.name, first)
    # Aim the flexor side at the plane of the next segment.
    from math import atan2

    n = first.normalized()
    front = _normal(rotation(rig, a.name) @ Vector((0, -1 if arm else 1, 0)), n)
    want = _normal(second, n)
    twist = atan2(n.dot(front.cross(want)), front.dot(want))
    point(rig, a.name, first, twist * 180 / 3.141592653589793)
    limit_joints(rig, names=[a.name])
    # Parallel transport the upper frame to avoid antipodal roll on the lower bone.
    base = rotation(rig, a.name)
    v = base @ (b.bone.tail_local - b.bone.head_local)
    absolute(rig, b.name, v.rotation_difference(second) @ base)
    limit_joints(rig, names=[b.name])
    return b


def target_hand(rig, side, target, hint=None, fingers=None, normal=None, move=True):
    """World-space wrist goal and optional elbow pole, finger direction and palm normal."""
    b = _target(rig, side, target, hint, True, move)
    s = 1 if side == 'Left' else -1
    hand = side + 'Hand'
    if fingers is not None:

        def frame(a, n):
            a = a.normalized()
            u = _normal(n, a)
            return Matrix((a, u, a.cross(u))).transposed()

        basis = rig.matrix_world.to_quaternion().inverted()
        rest = rig.data.bones[hand + 'Middle1'].head_local - rig.data.bones[hand].head_local
        begin = frame(rest, Vector((-s, 0, -0.51)))
        end = frame(basis @ Vector(fingers), basis @ Vector(normal if normal is not None else (0, 0, -1)))
        desired = (end @ begin.transposed()).to_quaternion()
        absolute(rig, hand, desired)
        _, roll = _axes(rig.pose.bones[hand].rotation_quaternion)
        b.rotation_quaternion = b.rotation_quaternion @ Quaternion((0, 1, 0), roll)
        limit_joints(rig, names=[b.name])
        absolute(rig, hand, desired)
    else:
        rotate(rig, hand, xyz_rotation())
    limit_joints(rig, names=[hand])
    bpy.context.view_layer.update()
    return (rig.matrix_world @ rig.pose.bones[hand].head - Vector(target)).length


def target_foot(rig, side, target, hint=None, orientation=None, move=True):
    """World-space ankle target and optional world-space sole rotation."""
    _target(rig, side, target, hint, False, move)
    name = side + 'Foot'
    absolute(rig, name, rig.matrix_world.to_quaternion().inverted() @ (orientation or Quaternion()))
    limit_joints(rig, names=[name])
    bpy.context.view_layer.update()
    return (rig.matrix_world @ rig.pose.bones[name].head - Vector(target)).length


def reach(root, side, target, hint, fingers, normal):
    target_hand(root, side, target, hint, fingers, normal)
    hand_pose(root, side, 'hug')
    bpy.context.view_layer.update()


def embrace(m, e):
    for r in (m,e):pose(r,'stand')
    m.location=(-.158,.079,0);m.rotation_euler.z=radians(65)
    e.location=(.148,-.06,0);e.rotation_euler.z=radians(-76)
    rotate(m,'Spine2',xyz_rotation(5,5,-3))
    rotate(m,'Neck',xyz_rotation(12,13,-13))
    absolute(m,'Head',xyz_rotation(20,14,-34))
    rotate(e,'Spine2',xyz_rotation(3,-5,9))
    rotate(e,'Neck',xyz_rotation(12,-9,16))
    absolute(e,'Head',xyz_rotation(3,-21,43))
    for r in [m,e]:
        point(r,'LeftUpLeg',(.04,-.13,-1))
        point(r,'RightUpLeg',(-.07,.08,-1))
        for side in ['Left','Right']:
            point(r,side+'Leg',(.021 if side=='Left' else -.021,.048,-1))
            absolute(r,side+'Foot',xyz_rotation(0))
    rotate(m,'LeftShoulder',xyz_rotation(0,0,-33))
    rotate(m,'RightShoulder',xyz_rotation(0,0,16))
    reach(m,'Right',(.119,-.264,1.148),(-.08,-.48,1.25),(.92,.59,.094),(-.35,1,0))
    reach(m,'Left',(.329,-.187,1.321),(.372,.152,1.218),(-.764,-.73,.1),(-.81,.72,0))
    reach(e,'Left',(-.157,-.142,1.223),(.009,-.25,1.162),(-.92,.44,.26),(.55,.94,.39))
    reach(e,'Right',(-.117,.226,1.257),(.01,.201,1.147),(-1,-.22,.4),(.05,-1,.02))
    curl(e,'Left',5)
    for f,angle in zip(('Index','Middle','Ring','Pinky'),(8,1,-4,-10)):
        rotate(e,'LeftHand'+f+'1',xyz_rotation(angle,2))
    for j,direction in enumerate(((-.70,-.09,.83),(-.55,.03,.86),(-.58,.29,.79)),1):
        point(e,'LeftHandThumb'+str(j),e.matrix_world.to_quaternion().inverted()@Vector(direction))
    if 'Tear' in e:
        e['Tear']=True
        e.update_tag()
    flow=part(e,'Flow controls').data.shape_keys.key_blocks
    flow['SwayRight'].value=.42
    bpy.context.view_layer.update()


def aim_arm(rig, side, direction, twist=0):
    """Place a raised or cross-body upper arm, including shoulder excursion."""
    s = 1 if side == 'Left' else -1
    v = Vector(direction).normalized()
    local = rotation(rig, 'Spine2').inverted() @ v
    across = max(0, -s * local.x)
    forward = max(0, -local.y)
    rotate(
        rig,
        side + 'Shoulder',
        xyz_rotation(0, -s * max(0, local.z) * 23, -s * min(39, forward * 15 + across * 39)),
    )
    point(rig, side + 'Arm', v, twist)
    limit_joints(rig, names=[side + 'Shoulder', side + 'Arm'])
