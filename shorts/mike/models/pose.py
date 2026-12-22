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
    bpy.context.view_layer.update()

def reach(root,side,target,hint,fingers,normal):
    """Solve a two-link arm from wrist position and elbow pole in scene space."""
    bpy.context.view_layer.update()
    inv=root.matrix_world.inverted()
    r=inv.to_quaternion()
    a=root.pose.bones[side+'Arm']
    e=root.pose.bones[side+'ForeArm']
    target=inv@Vector(target)
    d=target-a.head
    x=d.normalized()
    z=inv@Vector(hint)-a.head
    z=(z-x.dot(z)*x).normalized()
    l1,l2=a.bone.length,e.bone.length
    dist=min(l1+l2-.0001,d.length)
    c=(l1*l1+dist*dist-l2*l2)/(2*dist)
    upper=x*c+z*max(0,l1*l1-c*c)**.5
    lower=x*dist-upper
    point(root,a.name,upper)
    point(root,e.name,lower)
    s=1 if side=='Left' else -1
    def basis(t,n):
        t=t.normalized()
        u=t.cross(n).normalized()
        return Matrix((t,u,t.cross(u))).transposed()
    t=root.data.bones[side+'HandMiddle1'].head_local-root.data.bones[side+'Hand'].head_local
    start=basis(t,Vector((-s,0,-.51)))
    end=basis(r@Vector(fingers),r@Vector(normal))
    absolute(root,side+'Hand',(end@start.transposed()).to_quaternion())
    curl(root,side,14)
    for k,angle in zip(['Index','Middle','Ring','Pinky'],[11,-1,-7,-17]):
        rotate(root,side+'Hand'+k+'1',xyz_rotation(angle,s*13))
    bpy.context.view_layer.update()

def embrace(m,e):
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
