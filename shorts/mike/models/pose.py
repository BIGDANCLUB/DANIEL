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
    if action=='rest':return
    # upper arm, forearm, thigh, shin, pitch of foot, finger curl
    moves={
      'stand':((.24,.07,-1),(.08,-.25,-1),(.04,-.09,-1),(.045,.03,-1),0,12),
      'walk':((.22,.48,-1),(.11,.03,-1),(.04,-.63,-1),(.02,-.45,-1),-9,17),
      'run':((.29,.87,-.54),(.22,-1,-.65),(.025,-1,-.37),(.08,.61,-1),8,47),
      'sit':((.31,-.38,-1),(-.12,-1,-.49),(.19,-1,-.11),(.05,-.08,-1),0,10),
      'squat':((.61,-1,-.42),(-.27,-1,.06),(.47,-1,.21),(.15,.46,-1),0,16),
      'crawl':((.22,-.62,-1),(-.08,-.18,-1),(.2,.12,-1),(.17,1,-.1),70,4),
      'hang':((.32,-.23,1),(-.22,-.13,1),(.02,-.26,-1),(.07,.39,-1),29,49),
      'pushup':((.63,.57,-.77),(-.05,-.07,-1),(.05,1,-.16),(.05,1,-.22),59,0),
      'hug':((.52,-1,-.14),(-.8,-1,.28),(.015,-.14,-1),(.025,.16,-1),0,8)}
    trail={'walk':((.19,-.46,-1),(.09,-.85,-1),(.03,.36,-1),(.02,.65,-1),21,15),
           'run':((.33,-1,-.47),(-.32,-.62,1),(.06,.74,-1),(.1,1,.12),49,45),
           'crawl':((.12,.43,-1),(-.11,-.09,-1),(.12,.83,-1),(.11,1,-.44),67,5)}
    pitch,head={'crawl':(76,14),'pushup':(79,51),'run':(20,2),'squat':(34,7),'sit':(4,0),'walk':(5,0),'hug':(7,12)}.get(action,(0,0))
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
        if action in ('crawl','pushup'):point(rig,side+'Hand',(s*.26,-1,-.16),s*80)
        if action=='sit':point(rig,side+'Hand',(-s*.46,-1,-.21),s*52)
        if action=='hang':point(rig,side+'Hand',(0,-.5,1),s*67)
        curl(rig,side,angle)
    bpy.context.view_layer.update()
