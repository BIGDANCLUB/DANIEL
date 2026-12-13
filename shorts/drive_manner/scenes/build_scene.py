"""Assemble the editable 30 fps master. Times below are seconds from the first image."""
import json
import sys
from math import pi, radians, sin, cos, exp
from pathlib import Path
import bpy
from mathutils import Vector,Quaternion
import numpy as np
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'models'))
import stage as S
D=bpy.data
O=D.objects
FPS=30
MASTER=BASE/'scenes/scene_01.blend'
def fr(t):return 1+round(t*FPS)
def prev(t):return t-1/FPS

def load(asset):
    with D.libraries.load(str(BASE/'models'/(asset+'.blend'))) as (src,dst):
        dst.collections=[k for k in src.collections if k not in ('Guides','Studio')]
    for c in dst.collections:sc.collection.children.link(c)
    return dst.collections

def key(o,t,**kwargs):
    for k,v in kwargs.items():
        if k.startswith('['):o[k[2:-2]]=v
        else:setattr(o,k,v)
        o.keyframe_insert(data_path=k,frame=fr(t))
def at(o,t,pos,yaw=0):
    key(o,t,location=pos,rotation_euler=(0,0,radians(yaw)))
def turn(o,t,x=0,y=0,z=0):key(o,t,rotation_euler=tuple(radians(i) for i in (x,y,z)))
def linear():
    for a in D.actions:
        for l in a.layers:
            for strip in l.strips:
                for bag in strip.channelbags:
                    for c in bag.fcurves:
                        for p in c.keyframe_points:p.interpolation='LINEAR'

def traffic():
    v=load('van')[0]
    k=load('kei')[0]
    van=O['Van']
    mint=O['Kei']
    mint.location=(-3.75,.38,0)
    def copy_car(name,h):
        col=D.collections.new(name)
        sc.collection.children.link(col)
        paint=D.materials['Sorbet'].copy()
        paint.name=name+' paint'
        paint.diffuse_color=S.color(h)
        paint.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=paint.diffuse_color
        copies={}
        for o in k.objects:
            c=o.copy()
            col.objects.link(c)
            copies[o]=c
            if o.type=='MESH' and o.active_material.name=='Sorbet':
                c.material_slots[0].link='OBJECT'
                c.material_slots[0].material=paint
        for o,c in copies.items():c.parent=copies.get(o.parent)
        copies[mint].name=name
        return copies[mint],col
    orange,w=copy_car('Waiting','ff9a27')
    parked,_=copy_car('Parked','7192d4')
    parked.location=(3.75,.39,0)
    # The cut skips the drive out of the bays. Show the final reversing arc only.
    van_keys=[(0,0,0,0),(prev(32.5),0,0,0),(32.5,-.63,-2.48,20),(33.5,-.858,-1.82,17),(34.15,-1.155,-.783,10),(34.69,-1.247,-.118,2),(34.93,-1.25,0,0)]
    wait_keys=[(0,1.25,-7.82,180),(prev(35),1.25,-7.82,180),(35,1.25,-3.21,180),(35.48,1.25,-1.54,180),(36.05,1.25,.027,180),(36.4,1.25,.42,180)]
    for car,col,keys,direction in [(van,v,van_keys,-1),(orange,w,wait_keys,1)]:
        for t,x,y,angle in keys:
            at(car,t,(x,y,0),angle)
            for wheel in col.objects:
                if 'radius' in wheel:
                    steer=(angle*.74 if car==van and wheel.location.y<0 else 0)
                    key(wheel,t,rotation_euler=(direction*y/wheel['radius'],0,radians(steer)))
    for t,deg in [(12.7,0),(13.42,65),(14.54,0),(36.25,0),(36.91,64),(37.66,0)]:
        turn(O['Van • Driver door'],t,z=deg)
    return van,orange

def rx(deg):return Quaternion((1,0,0),radians(deg))
def rz(deg):return Quaternion((0,0,1),radians(deg))
def ry(deg):return Quaternion((0,1,0),radians(deg))

class Actor:
    def __init__(self,name):
        cols=load(name)
        self.arm=next(o for c in cols for o in c.objects if o.type=='ARMATURE')
        self.bones=self.arm.pose.bones
        self.kan=name=='kanamori'
        self.poses={}
        for f in [25,49,73,97,121,145,169] if self.kan else [25,49,73,97]:
            sc.frame_set(f)
            self.poses[f]={b.name:(b.matrix.to_quaternion()@b.bone.matrix_local.to_quaternion().inverted()) for b in self.bones}
        self.arm.animation_data_clear()
        self.last={}
    def point(self,name,d):
        b=self.bones[name].bone
        return (b.tail_local-b.head_local).rotation_difference(Vector(d))
    def palm(self,side,d,normal):
        q=self.point('Hand.'+side,d)
        axis=Vector(d).normalized()
        n=Vector(normal)
        n=(n-axis*axis.dot(n)).normalized()
        return (q@Vector((0,0,-1))).rotation_difference(n)@q
    def pose(self,t,f,yaw=0,pitch=0,roll=0,action='',expression=0,amount=1):
        world=self.poses[f].copy()
        world['Head']=rz(yaw)@rx(pitch)@ry(roll)
        world['Neck']=rz(yaw*.36)@rx(pitch*.4)
        active='L'
        if action=='watch':
            # Lift watch beside the jaw while the right hand stays on the wheel.
            world['UpperArm.L']=self.point('UpperArm.L',(.08,-.86,-.56))
            world['Forearm.L']=self.point('Forearm.L',(-.54,.13,.86))
            world['Hand.L']=self.palm('L',(-.56,.31,.82),(.03,.99,.08))
        elif action=='one':
            world['UpperArm.L']=self.point('UpperArm.L',(.34,-.77,-.53))
            world['Forearm.L']=self.point('Forearm.L',(-.39,-.35,.89))
            world['Hand.L']=self.palm('L',(-.085,-.08,1),(-.86,-.32,0))
        elif action=='reach':
            world['UpperArm.L']=self.point('UpperArm.L',(.36,-.74,-.62))
            world['Forearm.L']=self.point('Forearm.L',(-.15,-.98,.15*amount))
            world['Hand.L']=self.palm('L',(-.16,-.96,.12),(-.46,0,-.94))
        elif action=='offer':
            world['UpperArm.L']=self.point('UpperArm.L',(.53,-.26,-.8))
            world['Forearm.L']=self.point('Forearm.L',(.68,-.69,.12))
            world['Hand.L']=self.palm('L',(.44,-.75,.2),(.09,0,1))
        elif action=='spoon':
            # Minase faces +Y. Her left hand reaches the near edge of the counter.
            world['UpperArm.L']=self.point('UpperArm.L',(.14,-.57,-.8))
            world['Forearm.L']=self.point('Forearm.L',(-.043,-1,-.16+amount*.51))
            world['Hand.L']=self.palm('L',(.04,-.91,.27),(-.98,0,.1))
        elif action=='walk':
            for side,s in [('L',1),('R',-1)]:
                world['Thigh.'+side]=rx(s*amount*21)
                world['Shin.'+side]=rx(s*amount*20+max(0,s*amount)*14)
                world['Foot.'+side]=rx(max(0,s*amount)*12)
                world['UpperArm.'+side]=rx(-s*amount*18)@world['UpperArm.'+side]
                world['Forearm.'+side]=rx(-s*amount*21)@world['Forearm.'+side]
        for b in self.bones:
            rest=b.bone.matrix_local.to_quaternion()
            p=world[b.parent.name] if b.parent else Quaternion()
            q=rest.inverted()@p.inverted()@world[b.name]@rest
            if b.name in self.last and self.last[b.name].dot(q)<0:q.negate()
            self.last[b.name]=q.copy()
            key(b,t,rotation_quaternion=q)
        for side in ('L','R'):
            b=self.bones['Hand.'+side]
            grip=1 if f in (25,49) or (side==active and action in ('one','watch','reach','spoon')) else .22
            key(b,t,**{'["Grip"]':float(grip)})
            if self.kan:key(b,t,**{'["Point"]':float(side==active and action in ('one','reach'))})
        if self.kan:key(self.bones['Head'],t,**{'["Expression"]':float(expression)})

def actors(m,k):
    a=m.arm
    for t,p,angle in [(0,(-1.63,-.88,0),106),(6.3,(-1.63,-.88,0),106),(7.36,(-1.63,-.88,0),89),(11.93,(-1.63,-.88,0),103),(12.44,(-1.85,-.94,0),99),(prev(13),(-1.85,-.94,0),103),(13,(-2.27,2.948,.122),168),(13.56,(-2.24,3.087,.122),163),(14.98,(-2.141,4.675,.123),180),(16,(-3.308,5.794,.124),118),(32.5,(-3.308,5.794,.124),118),(33,(1.56,6.383,.124),180)]:
        at(a,t,p,angle)
    mp=m.pose
    mp(0,97,0,4)
    mp(.81,73,-4,-3,-4)
    mp(1.24,73,-3,8)
    mp(1.84,73,2,-3,3)
    mp(2.36,97,1,-3)
    mp(6.34,97,-6,0)
    mp(6.96,97,-29,5,0,'offer')
    mp(7.88,97,-12,2,0,'offer')
    mp(8.48,97,1,-3)
    mp(11.93,97,-5,1)
    mp(12.38,97,1,-9,-6)
    mp(prev(13),97,0,-1,-2)
    mp(13,97,-53,-3,3)
    mp(13.63,97,-34,6)
    for i in range(6):mp(13.72+.236*i,97,-13+i*2,3,0,'walk',amount=(-1)**i)
    mp(15.54,97,0,2)
    mp(38,97,16,8)
    mp(42.75,97,9,19)
    mp(43.25,97,6,4,4)
    mp(43.7,97,5,16)
    mp(44.22,97,1,5,-4)
    mp(44.93,97,4,21,0,'spoon',amount=.0)
    mp(45.54,97,2,22,0,'spoon',amount=.34)
    mp(46.4,97,0,6,0,'spoon',amount=1)
    mp(47.5,97,6,6,0)
    a=k.arm
    for t,p,angle in [(0,(-.452,-.5,-.09),0),(prev(13),(-.452,-.5,-.09),0),(13,(-1.22,-.5,0),-71),(14,(-1.72,.61,0),174),(16.25,(-2.14,3.587,.122),180),(18.99,(-2.14,3.971,.122),175),(19,(-.29,6.17,.124),163),(prev(32.5),(-.29,6.17,.124),163),(32.5,(-.63,-2.48,0),20),(33.5,(-.858,-1.82,0),17),(34.15,(-1.155,-.783,0),10),(34.69,(-1.247,-.118,0),2),(34.93,(-1.25,0,0),0),(prev(36.5),(-1.25,0,0),0),(36.5,(-2.19,3.61,.121),174),(37.95,(-2.14,4.923,.123),170),(40.65,(-1.04,6.002,.124),144),(42.46,(-.746,6.124,.124),125),(46.01,(-.746,6.124,.124),125),(47,(-.746,6.124,.124),150),(49.99,(-.746,6.124,.124),157)]:
        if 32.5<=t<36.5:p=Vector(p)+rz(angle)@Vector((-.452,-.5,-.09))
        at(a,t,p,angle)
    kp=k.pose
    kp(0,25,-22)
    kp(1.75,25,-41)
    kp(2.14,25,-48,-3,3,'watch')
    kp(2.71,25,-58,-9,-3,'watch')
    kp(3.33,25,-57,-5,1,'watch')
    kp(4.16,25,-42,1)
    kp(7.75,25,-51,-4)
    kp(8.87,25,-31,2)
    kp(10.47,25,-51,-7)
    kp(11.16,25,-62,4,-5)
    kp(11.73,25,-56,-4,3)
    kp(prev(13),25,-50,1)
    kp(13,97,4,4)
    kp(16.56,97,3,3)
    kp(17.28,145,-11,12,0,'',1)
    kp(18.17,145,-16,4,-3,'',1)
    kp(prev(19),97,-8,-1)
    kp(19,97,3,-2,2)
    kp(19.48,97,5,-5,0,'one')
    kp(20.16,97,-5,5,2,'one')
    kp(21.02,97,0,-4,0,'one')
    kp(22.39,97,0,0)
    kp(23.91,97,3,-3)
    kp(24.39,97,5,5,-2)
    kp(24.94,97,2,-8,1)
    kp(26,97,-2,-3)
    kp(26.45,145,0,3,0,'',1)
    kp(27.04,145,-6,9,0,'',1)
    kp(27.86,97,-7,14,-4,'',2)
    kp(28.38,97,11,8,0,'reach',1)
    kp(29.79,97,5,5,0,'reach',1)
    kp(31.61,169,5,16,0,'',2)
    kp(prev(32.5),169,2,20,0,'',2)
    kp(32.5,25,-26,1)
    kp(32.84,25,25,4)
    kp(33.36,25,58,0)
    kp(34.92,25,0,2)
    kp(prev(36.5),25,-28,-2)
    for i in range(7):kp(36.5+i*.237,97,-9,-5+4*(i%2),1,'walk',amount=(-1)**i)
    kp(40.58,97,-12,-3)
    kp(41.2,145,-16,11,-3,'reach',1)
    kp(42.48,145,-12,14,-2,'reach',1)
    kp(44.71,145,-6,6,-3,'one',1)
    kp(46.62,145,-4,4,-4,'one',1)
    kp(47.12,97,-3,4,1,'one',2)
    kp(48.17,169,2,13,0,'one',2)
    kp(49.92,169,-3,25,5,'one',2)
    for t,ang,nod in [(0,0,0),(20.93,-11,5),(21.64,-7,0),(22.37,14,0),(24.95,-16,3),(26.14,-14,11),(29.93,-8,2),(30.42,-15,1),(30.96,13,2),(31.49,-11,1),(32.01,4,1),(32.48,0,5),(38,17,18),(40.42,21,4),(43,18,12)]:
        turn(O['Clerk head'],t,nod,0,ang)

def props():
    door=O['Cafe door']
    for t in (13.59,36.5):
        for dt,angle in [(0,0),(.67,83),(1.54,84),(2.16,0)]:
            turn(door,t+dt,z=angle)
        for i,a in enumerate((0,30,-23,15,-11,6,0)):
            turn(O['Door chime'],t+i*.236,x=a)
    for t,p in [(37.99,(-.707,7.132,1.196)),(38,(.162,7.263,1.119)),(38.51,(.246,7.21,1.119)),(39.41,(.847,7.069,1.119)),(40.31,(1.406,6.977,1.119)),(40.95,(1.557,6.948,1.119))]:
        key(O['Service'],t,location=p)
    for t,x,y,z,a in [(44.65,-.137,-.061,.036,0),(45,-.147,-.027,.117,22),(45.33,-.107,-.016,.114,38),(45.52,-.121,-.026,.126,31),(45.86,-.153,-.027,.16,24),(46.36,-.136,-.236,.363,-22)]:
        key(O['Spoon'],t,location=(x,y,z),rotation_euler=(radians(a),0,-.1))
    for i,a in enumerate([0,.105,-.082,.059,-.034,.018,0]):
        t=45.27+i*.105
        key(O['Pudding'],t,rotation_euler=(a*.27,a,0),scale=(1+abs(a)*.23,1+abs(a)*.23,1-abs(a)*.52))
    for t,z in [(prev(38),-4),(38,1.414)]:key(O['Sold board'],t,location=(-.697,6.842,z))
    for t,z in [(prev(38),1.52),(38,-4)]:key(O['Limited board'],t,location=(-.63,4.274,z))

def shots():
    # aim is positioned below centre using vertical lens shift for the permanent heading.
    data=[
    (0,'白線',(-1.534,-7.166,2.095),(0,-1.215,.817),43,.147),
    (1,'水無瀬',(-1.046,-.651,1.542),(-1.629,-.88,1.441),53,.141),
    (2.1,'金時計',(-1.461,-1.087,1.623),(-.444,-.494,1.427),74,.135),
    (3.4,'グリル',(-.815,-4.152,1.043),(-.283,-2.51,.69),54,.163),
    (4.8,'２枠',(0,-5.95,9.398),(0,-.594,.646),35,.12),
    (6.4,'待つ車',(1.59,-7.692,1.465),(.49,-.66,.847),29,.135),
    (8.4,'ドア',(-2.133,-2.126,.816),(-.959,-.439,.816),63,.167),
    (10.5,'窓越し',(-1.281,-.971,1.623),(-.483,-.485,1.52),71,.151),
    (12,'ひく',(-1.091,-.752,1.506),(-1.76,-.921,1.452),56,.141),
    (13,'店へ',(-.426,.179,1.89),(-2.116,3.787,1.176),41,.143),
    (15,'さくらんぼ',(-.802,6.557,1.634),(-.707,7.121,1.409),73,.163),
    (16,'あと１個',(-.444,1.972,1.646),(-.63,4.263,1.52),34,.128),
    (17,'発見',(-2.106,4.91,1.795),(-2.14,3.837,1.725),70,.145),
    (19,'ひとつ',(-.027,7.483,1.878),(-.392,6.197,1.659),65,.139),
    (21,'店員',(.106,6.941,1.737),(.568,8.057,1.641),68,.157),
    (22.5,'店内から',(.975,5.35,2.091),(-.018,.164,.801),32,.153),
    (24,'得意顔',(-.092,7.131,1.796),(-.31,6.149,1.758),81,.156),
    (25,'１台１枠',(-3.875,2.095,1.637),(-3.58,4.268,1.521),33,.14),
    (26,'動揺',(-.074,7.044,1.765),(-.29,6.172,1.739),77,.149),
    (28,'取り置き',(-.551,6.438,1.742),(-.707,7.131,1.398),64,.15),
    (30,'お断り',(.393,6.827,1.779),(.568,8.06,1.649),69,.159),
    (32.5,'左右確認',(.065,-.994,1.573),(-.435,-.432,1.513),52,.121),
    (33.5,'停め直し',(-.318,-4.01,11.832),(-.208,-.471,.153),38,.098),
    (35,'次の車',(.261,-4.807,10.252),(.128,-.874,.426),34,.118),
    (36.5,'ベル',(-2.021,6.508,1.767),(-2.15,4.316,1.582),43,.123),
    (38,'お待たせ',(.095,6.153,1.753),(.162,7.263,1.288),51,.146),
    (41,'俺の？',(.301,6.907,1.738),(-.788,6.199,1.664),54,.148),
    (43,'いただきます',(1.592,7.514,1.671),(1.561,6.414,1.506),58,.138),
    (45,'ひとさじ',(1.754,6.498,1.547),(1.555,6.936,1.265),49,.112),
    (46,'完売',(-.771,5.413,1.523),(-.697,6.845,1.415),39,.118),
    (47,'０個',(-.126,7.357,1.862),(-.788,6.181,1.724),58,.08)]
    S.layer('Camera')
    cam=S.camera(data[0][2],data[0][3],name='Draft 1 • 31 cuts')
    cam.data.sensor_fit='VERTICAL'
    cam.data.sensor_height=36
    def shoot(t,p,a,l,shift):
        key(cam,t,location=p,rotation_euler=(Vector(a)-Vector(p)).to_track_quat('-Z','Y').to_euler())
        key(cam.data,t,lens=l,shift_y=shift)
    for i,(start,name,p,a,l,shift) in enumerate(data,1):
        sc.timeline_markers.new('%02d %s'%(i,name),frame=fr(start))
        stop=prev(data[i][0] if i<len(data) else 50)
        if i==22:
            for t in [start,stop]:
                u=t-start
                offset=Vector((-.63-.228*u,-2.48+.66*u,0))
                rot=rz(20-3*u)
                shoot(t,offset+rot@Vector(p),offset+rot@Vector(a),l,shift)
            continue
        shoot(start,p,a,l,shift)
        p2,a2,l2=p,a,l*1.038
        if i==1:p2=(-.872,-6.947,2.146)
        if i==4:p2=(.851,-4.162,.91);a2=(.318,-2.514,.635)
        if i==5:p2=(.22,-3.924,10.42);l2=34
        if i==7:p2=(-2.032,-1.143,.758);a2=(-.977,-.219,.822);l2=43
        if i==9:a2=(-1.855,-.94,1.449);l2=56
        if i==10:p2=(-.751,1.379,1.878);a2=(-2.161,4.314,1.334)
        if i==11:l2=81
        if i==13:p2=(-2.234,4.986,1.765);a2=(-2.183,3.98,1.757)
        if i==19:a2=(-.28,6.132,1.697)
        if i==20:l2=85
        if i==23:p2=(0,-2.554,11.69)
        if i==24:p2=(.364,-3.638,9.895);a2=(.322,.192,.435)
        if i==25:a2=(-2.139,4.948,1.648);l2=38
        if i==26:
            for t,x,y in [(38.51,.246,7.21),(39.41,.847,7.069),(40.31,1.406,6.977),(stop,1.557,6.948)]:
                shoot(t,(x-.058,y-1.093,1.771),(x,y,1.288),l,shift)
            continue
        if i==27:p2=(.184,6.82,1.796);a2=(-.711,6.203,1.739);l2=65
        if i==31:a2=(-.72,6.264,1.714);l2=62
        shoot(stop,p2,a2,l2,shift)

def lips(m,k):
    path=BASE/'audio/lips.json'
    if not path.exists():return
    data=json.loads(path.read_text())
    f=O['Kanamori • face']
    f.shape_key_add(name='Rest')
    close=f.shape_key_add(name='Close jaw')
    unit=1.84/1226
    for v in close.data:
        x,y,z=v.co/unit
        h=1238-z
        if y<-34 and 140<h<193:
            d=h-162.1+.177*x
            v.co.z+=unit*.84*d*exp(-(abs(d)/14.8)**4-(x/29.8)**4)
    S.layer('Dialogue')
    S.materials={'Mouth':D.materials['Mouth']}
    # Independent lip insert bound to the head bone. The original face remains intact.
    def insert(rig,name,pos,r):
        ob=S.oval(name,pos,r,'Mouth',26,12)
        ob.parent=rig
        ob.parent_type='BONE'
        ob.parent_bone='Head'
        bone=rig.data.bones['Head']
        ob.matrix_parent_inverse=(bone.matrix_local@__import__('mathutils').Matrix.Translation((0,bone.length,0))).inverted()
        return ob
    mv=insert(m.arm,'Minase voice',(0,-.0923,(1238-173.3)*1.65/1226),(.0113,.0023,.0068))
    kv=insert(k.arm,'Last line',(0,-.1118,(1238-164)*unit),(.021,.003,.0095))
    for i,(mval,kval,cl) in enumerate(data):
        if i and i<len(data)-1 and data[i-1]==data[i]==data[i+1]:continue
        t=i/30
        key(mv,t,scale=(.001,.001,.001) if mval<.06 else (.81+.19*mval,1,mval))
        key(kv,t,scale=(1,1,kval) if t>=47 and kval>.08 else (.001,)*3)
        key(O['Clerk voice'],t,scale=(1,1,max(.03,cl)))
        key(close,t,value=(1-kval)*.92 if t<26.4 or 28<=t<41 or 41<=t<46.7 else .0)

def build():
    global sc,O
    bpy.ops.wm.open_mainfile(filepath=str(BASE/'models/cafe_lot.blend'))
    O=D.objects
    sc=S.scene=bpy.context.scene
    S.parent=None
    sc.frame_start=1
    sc.frame_end=1500
    sc.render.resolution_x,sc.render.resolution_y=1080,1920
    sc.render.filepath='//frames/'
    sc.render.fps=30
    sc.eevee.taa_render_samples=32
    sc.eevee.use_raytracing=False
    sc.eevee.shadow_ray_count=3
    sc.eevee.shadow_step_count=6
    sc.eevee.use_fast_gi=True
    sc.eevee.fast_gi_distance=1.26
    O.remove(sc.camera,do_unlink=True)
    traffic()
    m,k=Actor('minase'),Actor('kanamori')
    actors(m,k)
    props()
    shots()
    lips(m,k)
    linear()
    sc.frame_set(1)
    assert len(sc.timeline_markers)==31
    assert len([o for o in sc.objects if o.type=='ARMATURE'])==2
    assert all(i.packed_file for i in D.images if i.users and i.source=='FILE')
    bpy.context.preferences.filepaths.save_version=0
    S.save(MASTER)
if __name__=='__main__':build()
