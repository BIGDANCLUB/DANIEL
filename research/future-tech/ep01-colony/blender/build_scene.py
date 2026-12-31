"""円筒の街 | kilometre coordinates, X spin axis, +X sunward."""
import argparse
from math import pi, tau, sin, cos, asin
from pathlib import Path
import random
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix

parser = argparse.ArgumentParser()
parser.add_argument('--out', type=Path, default=Path('out/colony.blend'))
out = parser.parse_args(sys.argv[sys.argv.index('--')+1:]).out.resolve()
out.parent.mkdir(exist_ok=True, parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
S = bpy.context.scene
S.name = '円筒の街'
S.unit_settings.system = 'METRIC'
S.unit_settings.scale_length = 1000
S.render.engine = 'CYCLES'
S.render.fps = 24
S.render.resolution_x, S.render.resolution_y = 1920,1080
S.render.resolution_percentage = 100
S.view_settings.view_transform = 'AgX'
S.view_settings.look = 'AgX - High Contrast'
C = S.cycles
C.device = 'CPU'
C.use_denoising = True
C.denoising_use_gpu = False
C.denoiser = 'OPENIMAGEDENOISE'
C.max_bounces = C.glossy_bounces = 1
C.diffuse_bounces = C.transmission_bounces = C.volume_bounces = 0
C.transparent_max_bounces = 8
C.samples = 48
C.use_adaptive_sampling = True
C.adaptive_threshold = .085
C.adaptive_min_samples = 4
C.caustics_reflective = C.caustics_refractive = False
C.sample_clamp_indirect = 5
C.seed = 1974
rng = random.Random(1974)
rand, U, choice = rng.random, rng.uniform, rng.choice
V = Vector
X,Y,Z = V((1,0,0)),V((0,1,0)),V((0,0,1))
def radial(a):
    return V((0,sin(a),-cos(a)))
def tangent(a):
    return V((0,cos(a),sin(a)))
def cyl(x,a,r):
    return x*X + r*radial(a)
def collection(name):
    c = bpy.data.collections.new(name)
    S.collection.children.link(c)
    return c
ext,inn,rig = map(collection, ('Exterior','Interior','Cameras and axis'))
def link(name,data,group,parent=None):
    ob = bpy.data.objects.new(name,data)
    group.objects.link(ob)
    ob.parent = parent
    return ob
axis = link('円筒の街 • 114 s',None,rig)
S.frame_end = 114*S.render.fps
axis.driver_add('rotation_euler',0).driver.expression = f'(frame-1)*{tau/S.frame_end}'
def camera(name,eye,aim,lens,roll=0):
    ob = link(name,bpy.data.cameras.new(name),rig,axis if name.startswith('int') else None)
    ob.location = eye
    ob.rotation_euler = ((V(aim)-V(eye)).to_track_quat('-Z','Y').to_matrix() @ Matrix.Rotation(roll,3,'Z')).to_euler()
    ob.data.lens = lens
    ob.data.clip_start,ob.data.clip_end = .001,1500
    return ob
wide = S.camera = camera('ext_wide',(36,-40,4),(0,0,0),36,.31)
wide.data.shift_x = .018
wide.data.shift_y = -.024
camera('ext_mirror',(18,-9,5.4),(6,-2,4.6),33,.21)
camera('int_enter',(-15.55,0,-1.85),(-6,0,-2.7),16)
camera('int_ground',(-9.46,-.286,-3.101),(-5.1,2.32,-1.59),16)
def sun(name,group,direction,energy,color,angle=.012,shadow=True):
    data = bpy.data.lights.new(name,'SUN')
    data.energy, data.color, data.angle, data.use_shadow = energy,color,angle,shadow
    ob = link(name,data,group,axis if group == inn else None)
    ob.rotation_euler = V(direction).to_track_quat('Z','Y').to_euler()
sun('Solar key',ext,(1,-.49,.84),6.5,(1,.89,.72))
sun('Blue limb',ext,(-.6,.8,.24),3.2,(.43,.7,1),.09)
# Parallel light proxies avoid the cost of solving specular caustics.
sun('Clerestory',inn,(.68,-.32,1),5.1,(1,.87,.65),.021)
for a in (-pi/3,pi/3):
    sun('Side reflector',inn,radial(a)-.42*X,3.25,(1,.925,.83),.035)

# Node utilities. Socket arguments can be constants or earlier node outputs.
def put(tree,socket,v):
    if isinstance(v,bpy.types.NodeSocket):
        tree.links.new(v,socket)
    else:
        socket.default_value = v
def node(tree,kind,**inputs):
    n = tree.nodes.new('ShaderNode'+kind)
    for k,v in inputs.items():
        put(tree,n.inputs[k.replace('_',' ')],v)
    return n
def math(t,op,a,b=0):
    n = node(t,'Math')
    n.operation = op
    put(t,n.inputs[0],a)
    put(t,n.inputs[1],b)
    return n.outputs[0]
def mix(t,a,b,f):
    n = node(t,'MixRGB')
    for i,v in enumerate((f,a,b)):
        put(t,n.inputs[i],v)
    return n.outputs[0]
def ramp(t,v,stops):
    n = node(t,'ValToRGB',Fac=v)
    r = n.color_ramp
    r.elements.remove(r.elements[1])
    for i,(p,c) in enumerate(stops):
        e = r.elements.new(p) if i else r.elements[0]
        e.position,e.color = p,(*c,1)
    return n.outputs[0]
def noise(t,scale,detail=4,pos=None,warp=0):
    if pos is None:
        pos = node(t,'TexCoord').outputs['Object']
    return node(t,'TexNoise',Vector=pos,Scale=scale,Detail=detail,Roughness=.64,Distortion=warp).outputs[0]
def material(name):
    m = bpy.data.materials.new(name)
    m.node_tree.nodes.clear()
    m.cycles.emission_sampling = 'NONE'
    return m,m.node_tree
def finish(t,shader,clear=False):
    if clear:
        lp = node(t,'LightPath')
        shader = node_mix(t,shader,node(t,'BsdfTransparent').outputs[0],lp.outputs['Is Shadow Ray'])
    node(t,'OutputMaterial',Surface=shader)
def node_mix(t,a,b,f):
    n = node(t,'MixShader')
    for i,v in enumerate((f,a,b)):
        put(t,n.inputs[i],v)
    return n.outputs[0]
def glow(name,color,power):
    m,t = material(name)
    finish(t,node(t,'Emission',Color=(*color,1),Strength=power).outputs[0])
    return m
def pbr(name,base,metal=0,rough=.5,scale=0,ambient=.065,inside=False,bump=0):
    m,t = material(name)
    if callable(base):
        c = base(t)
    elif scale:
        v = noise(t,scale)
        c = ramp(t,v,[(.25,tuple(.48*k for k in base)),(.73,tuple(1.26*k for k in base))])
    else:
        c = (*base,1)
    n = node(t,'BsdfPrincipled',Base_Color=c,Metallic=metal,Roughness=rough,
             Emission_Color=c,Emission_Strength=ambient)
    if bump:
        n.inputs['Normal'].default_value = (0,0,1)
        put(t,n.inputs['Normal'],node(t,'Bump',Height=noise(t,scale*5,2),Strength=.34,Distance=bump).outputs[0])
    shader = n.outputs[0]
    if name.startswith('Laminated'):
        # Low-cost thin glass over the dark pressure membrane.
        shader = node_mix(t,shader,node(t,'BsdfTransparent',Color=(.35,.77,.9,1)).outputs[0],.21)
    if inside:
        shader = haze(t,shader)
    finish(t,shader)
    return m
def haze(t,shader):
    d = node(t,'LightPath').outputs['Ray Length']
    trans = math(t,'EXPONENT',math(t,'MULTIPLY',d,-.044))
    fog = node(t,'Emission',Color=(.23,.49,.78,1)).outputs[0]
    return node_mix(t,fog,shader,trans)
def landmat(name,c,scale=0,metal=0,rough=.64,amb=.26,bump=0):
    return pbr(name,c,metal,rough,scale,amb,True,bump)

# Environment is dark to the camera, with a soft blue reflection field.
S.world = bpy.data.worlds.new('Night')
t = S.world.node_tree
t.nodes.clear()
v = node(t,'SeparateXYZ',Vector=node(t,'TexCoord').outputs['Normal']).outputs['Z']
sky = ramp(t,math(t,'MULTIPLY',v,.5),[(0,(.022,.045,.092)),(.21,(.4,.71,1)),(.47,(.04,.105,.21))])
sky = mix(t,sky,(.0018,.0037,.009,1),node(t,'LightPath').outputs['Is Camera Ray'])
node(t,'OutputWorld',Surface=node(t,'Background',Color=sky).outputs[0])
S.world.cycles.sampling_method = 'NONE'

# Batch small disconnected solids into a few indexed meshes.
class Batch:
    def __init__(self):
        self.v,self.f,self.mi,self.mats = [],[],[],{}
    def points(self,pts):
        start = len(self.v)
        self.v.extend(pts)
        return start
    def face(self,m,ids):
        self.f.append(ids)
        self.mi.append(self.mats.setdefault(m,len(self.mats)))
    def quad(self,m,*pts):
        i = self.points(pts)
        self.face(m,(i,i+1,i+2,i+3))
    def box(self,m,p,w,d,h,x=X,y=Y,z=Z):
        a,b,c = .5*w*x,.5*d*y,.5*h*z
        i = self.points([p+s*a+u*b+v*c for v in (-1,1) for s,u in ((-1,-1),(1,-1),(1,1),(-1,1))])
        self.face(m,(i+3,i+2,i+1,i))
        self.face(m,(i+4,i+5,i+6,i+7))
        for j in range(4):
            k = (j+1)%4
            self.face(m,(i+j,i+k,i+k+4,i+j+4))
    def beam(self,m,p,q,w,d=None):
        x = (q-p).normalized()
        y = x.cross(Z if abs(x.z)<.92 else Y).normalized()
        self.box(m,(p+q)*.5,(q-p).length,w,d or w,x,y,x.cross(y))
    def band(self,m,x0,x1,r0,r1,a0=0,a1=tau,N=192,inward=False):
        i = self.points([cyl(x,a0+(a1-a0)*k/N,r) for k in range(N+1) for x,r in ((x0,r0),(x1,r1))])
        for k in range(i,i+2*N,2):
            ids = (k,k+2,k+3,k+1)
            self.face(m,ids[::-1] if inward else ids)
    def ring(self,m,x,w,r,h,N=192):
        l,u = x-w*.5,x+w*.5
        self.band(m,l,u,r+h,r+h,N=N)
        self.band(m,l,l,r,r+h,N=N)
        self.band(m,u,u,r+h,r,N=N)
        self.band(m,u,l,r,r,N=N)
    def build(self,name,group=ext,parent=axis,smooth=False):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f)
        for m in self.mats:
            mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',self.mi)
        if smooth:
            mesh.polygons.foreach_set('use_smooth',[True]*len(self.f))
        mesh.update()
        return link(name,mesh,group,parent)

steel = pbr('Pale ceramic alloy',(.71,.765,.79),.52,.32,22,bump=.00045)
titan = pbr('Oxidised titanium',(.205,.26,.32),.76,.34,14)
dark = pbr('Carbon seals',(.036,.059,.082),.48,.39,36)
gold = pbr('Anodised bronze',(.76,.35,.09),.68,.31,33)
lamp = glow('Maintenance lights',(1,.48,.17),5)
white = glow('Running lights',(.58,.9,1),4)
tiles = [pbr(f'Ablative plating {i}',(.52*k,.595*k,.65*k),.59,.37,26,bump=.00035)
         for i,k in enumerate((.66,.83,.92,1,1.08))]
glass = [pbr(f'Laminated glazing {i}',(.024*k,.16*k,.22*k),.56,.135,3,.4)
         for i,k in enumerate((.72,.92,1.08))]
def silver(t):
    a = node(t,'SeparateXYZ',Vector=node(t,'TexCoord').outputs['Generated']).outputs['X']
    return ramp(t,a,[(0,(.055,.14,.31)),(.24,(.26,.53,.79)),(.48,(.77,.91,1)),
                     (.59,(.98,.96,.84)),(.71,(.45,.75,1)),(1,(.07,.18,.38))])
mirrors = [pbr(f'Silvered foil {i}',silver,.89,.082,.0,k) for i,k in enumerate((.35,.39,.42))]
B = Batch()
def shellbox(m,x,a,r,w,d,h):
    B.box(m,cyl(x,a,r),w,d,h,X,-tangent(a),radial(a))
for j in range(6):
    a = j*pi/3
    l = a-pi/6
    B.band(dark,-16,16,3.183,3.183,l,l+pi/3,64)
    rows = 14 if j%2 else 20
    for row in range(rows):
        lo,hi = l+pi/3*row/rows,l+pi/3*(row+1)/rows
        mid = (lo+hi)/2
        for k in range(64 if j%2 else 96):
            step = .5 if j%2 else 1/3
            x = -16+(k+.5)*step
            r = 3.2 if j%2 else U(3.195,3.203)
            B.band(choice(glass if j%2 else tiles),x-step/2+.004,x+step/2-.004,r,r,lo+.00095,hi-.00095,2)
            if j%2:
                continue
            if rand()<.21:
                shellbox(titan,x,mid,r+.004,.208,.099,.012)
                shellbox(choice([steel,dark,titan]),x,mid,r+.013,.189,.084,.009)
                if rand()<.42:
                    for s in range(-3,4):
                        shellbox(steel,x+s*.023,mid,r+.02,.006,.073,.007)
                shellbox(choice([lamp,gold]),x+.079,mid+.011,r+.021,.019,.008,.005)
            if row in (2,16):
                shellbox(choice([steel,dark,titan]),x,mid,3.23,.295,.132,U(.06,.11))
                shellbox(steel,x,mid,3.286,.127,.086,.021)
    for da,r,d,h,m in [(0,3.2,.18,.13,titan),(.018,3.27,.046,.059,steel),
                       (-.018,3.27,.046,.059,steel),(0,3.28,.037,.045,gold)]:
        shellbox(m,0,l+da,r,32,d,h)
    for k in range(-32,32):
        x = k*.5+.25
        shellbox(choice([steel,titan]),x,l,3.309,.24,.112,.053)
        shellbox(choice([white,lamp]),x,l,3.338,.071,.012,.005)
for k in range(-32,33):
    x = k*.5
    if k%8 == 0:
        B.ring(dark,x,.292,3.193,.171)
        B.ring(steel,x,.176,3.36,.038)
        for s in (-1,1):
            B.ring(gold,x+s*.115,.024,3.36,.029)
            B.ring(titan,x+s*.18,.044,3.2,.112)
        for j in range(72):
            shellbox(titan,x,tau*j/72,3.40,.25,.089,.029)
            shellbox(white,x,tau*j/72,3.418,.058,.024,.01)
    elif k%2 == 0:
        B.ring(titan,x,.058,3.204,.112)
        for s in (-1,1):
            B.ring(steel,x+s*.028,.019,3.31,.027)
    else:
        B.ring(dark,x,.022,3.208,.049)
for sign in (-1,1):
    def cap(m,x,r,u,v):
        B.band(m,sign*x,sign*u,r,v,inward=sign<0)
    cap(titan,16,3.34,16.32,3.03)
    cap(dark,16.32,3.03,16.33,0)
    for j in range(48):
        a = j*pi/24
        for k in range(7):
            r = 3.01-.28*k
            x = 16.34+.055*k
            B.band(choice(tiles),sign*x,sign*(x+.052),r,r-.272,a+.002,a+pi/24-.002,4,sign<0)
        if j%2==0:
            B.beam(steel,cyl(sign*16.358,a,2.99),cyl(sign*16.78,a,1.05),.071,.083)
            shellbox(titan,sign*16.475,a,2.72,.145,.191,.22)
            shellbox(lamp,sign*16.553,a,2.72,.013,.12,.032)
    for m,x,r,u,v in [(gold,16.31,3.11,16.34,3.04),(titan,16.32,3,16.4,2.93),
                        (dark,16.68,1.21,16.85,1.09),(steel,16.85,1.09,16.89,.93),
                        (gold,16.89,.93,16.91,.89),(dark,16.91,.89,16.91,0),
                        (titan,16.91,.76,17.07,.68),(steel,17.07,.68,17.14,.43),
                        (dark,17.14,.43,17.14,0),(gold,17.14,.26,17.16,.24)]:
        cap(m,x,r,u,v)
    for j in range(36):
        shellbox(white,sign*16.93,j*tau/36,.815,.014,.074,.025)
B.build('Hull • 6.4 × 32 km')
# The slope sends axial incident light toward the corresponding window.
for j in range(3):
    B = Batch()
    a = pi/3+j*tau/3
    R,T = radial(a),tangent(a)
    alpha = .296
    D,N = X*cos(alpha)+R*sin(alpha),X*sin(alpha)-R*cos(alpha)
    def wing(u,v,h=0):
        return cyl(-15.65,a,3.58)+u*D+v*T+h*N
    for i in range(64):
        for k in range(8):
            u,v = .25+i*.5,(k-3.5)*.432
            B.box(choice(mirrors),wing(u,v),.495,.427,.021,D,T,N)
        for s in (-1,1):
            B.box(choice(tiles),wing(u,s*1.759),.49,.082,.113,D,T,N)
            B.box(white if i%4==0 else gold,wing(u,s*1.804),.14,.012,.033,D,T,N)
    B.box(titan,wing(16,0,-.031),32,3.5,.036,D,T,N)
    for s in (-1,1):
        v = s*1.712
        B.beam(gold,wing(0,v,.072),wing(32,v,.072),.028)
        B.beam(steel,wing(0,v,-.218),wing(32,v,-.218),.046)
        B.beam(titan,wing(0,v),cyl(-15.65,a+s*.51,3.14),.24)
        B.beam(steel,wing(2,v),cyl(-14.3,a+s*.51,3.22),.154)
        for i in range(64):
            B.beam(steel,wing(i*.5,v,-.052),wing(i*.5+.25,v,-.219),.028)
            B.beam(titan,wing(i*.5+.25,v,-.219),wing((i+1)*.5,v,-.052),.028)
        for u in (8,16,24,32):
            B.beam(titan,wing(u,v,.06),cyl(-16+u,a+s*.51,3.34),.017)
    for i in range(0,65,4):
        B.box(steel,wing(i*.5,0,-.04),.049,3.61,.132,D,T,N)
    B.build(f'Heliostat {j+1}')

def planet(t,moon=False):
    p = node(t,'TexCoord').outputs['Generated']
    if moon:
        n = noise(t,5,7,p,.31)
        return ramp(t,n,[(.28,(.07,.061,.06)),(.47,(.18,.17,.16)),(.53,(.42,.39,.34)),(.71,(.63,.61,.58))])
    n = noise(t,3.35,7,p,.26)
    base = ramp(t,n,[(.25,(.008,.036,.13)),(.52,(.012,.15,.39)),(.534,(.055,.34,.44)),
                     (.54,(.22,.32,.16)),(.64,(.41,.29,.136)),(.73,(.15,.22,.11))])
    cloud = ramp(t,noise(t,11,8,p,.6),[(.517,(0,)*3),(.65,(1,)*3)])
    return mix(t,base,(.95,.98,1,1),cloud)
def screen(x,y,d):
    return wide.location + wide.rotation_euler.to_matrix() @ V((36*x/wide.data.lens,36*y/wide.data.lens,-1))*d
for moon in (False,True):
    r = 3.1 if moon else 14
    pos = screen(-.236,-.155,248) if moon else screen(-.322,-.098,248)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=r,location=pos)
    ob = bpy.context.object
    ob.name = 'Moon' if moon else 'Earth'
    ob.visible_shadow = False
    for g in list(ob.users_collection):
        g.objects.unlink(ob)
    ext.objects.link(ob)
    for f in ob.data.polygons:
        f.use_smooth = True
    m,t = material(ob.name)
    c = planet(t,moon)
    shader = node(t,'BsdfPrincipled',Base_Color=c,Roughness=.75).outputs[0]
    if not moon:
        rim = node(t,'LayerWeight',Blend=.22).outputs['Facing']
        shader = node_mix(t,shader,node(t,'Emission',Color=(.12,.62,1.6,1),Strength=1.8).outputs[0],rim)
    # A gradual terminator on the distant bodies.
    facing = node(t,'VectorMath')
    facing.operation = 'DOT_PRODUCT'
    put(t,facing.inputs[0],node(t,'NewGeometry').outputs['Normal'])
    facing.inputs[1].default_value = (.82,.47,.32)
    phase = math(t,'MULTIPLY',math(t,'ADD',facing.outputs['Value'],.11),3.4)
    shader = node_mix(t,node(t,'Emission',Color=(.003,.008,.018,1)).outputs[0],shader,phase)
    finish(t,shader)
    ob.data.materials.append(m)
B = Batch()
stars = [glow(f'Star {k}',c,p) for k,(c,p) in enumerate([((.59,.8,1),.36),((1,.93,.74),.56),((.72,.87,1),1.8)])]
for i in range(78000):
    p = V((rng.gauss(0,1),rng.gauss(0,1),rng.gauss(0,1))).normalized()*430
    r = .081+rand()**5*.139
    u,v = p.cross(Z).normalized()*r,p.cross(p.cross(Z)).normalized()*r
    B.quad(choice(stars),p-u-v,p+u-v,p+u+v,p-u+v)
B.build('Distant stars',ext,None).visible_shadow = False

# Geometry Nodes instances, one point per tree or building. All point
# transforms are specified in the local tangent frame of the settlement.
class Scatter:
    def __init__(self,name):
        self.name = name
        self.library = bpy.data.collections.new(name+' • kit')
        self.points,self.rot,self.size,self.ids = [],[],[],[]
    def add(self,p,a,scale,index):
        self.points.append(p)
        self.rot.extend((a,0,0))
        self.size.extend(scale)
        self.ids.append(index)
    def build(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.points,[],[])
        for key,values in [('orientation',self.rot),('dimensions',self.size),('type_id',self.ids)]:
            is_id = key=='type_id'
            att = mesh.attributes.new(key,'INT' if is_id else 'FLOAT_VECTOR','POINT')
            att.data.foreach_set('value' if is_id else 'vector',values)
        ob = link(self.name,mesh,inn,axis)
        tree = bpy.data.node_groups.new(self.name,'GeometryNodeTree')
        for io in ('INPUT','OUTPUT'):
            tree.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
        src = tree.nodes.new('NodeGroupInput')
        dst = tree.nodes.new('NodeGroupOutput')
        kit = tree.nodes.new('GeometryNodeCollectionInfo')
        kit.inputs['Collection'].default_value = self.library
        kit.inputs['Separate Children'].default_value = True
        inst = tree.nodes.new('GeometryNodeInstanceOnPoints')
        inst.inputs['Pick Instance'].default_value = True
        tree.links.new(src.outputs[0],inst.inputs['Points'])
        tree.links.new(kit.outputs[0],inst.inputs['Instance'])
        for i,(key,sock) in enumerate([('orientation','Rotation'),('dimensions','Scale'),('type_id','Instance Index')]):
            n = tree.nodes.new('GeometryNodeInputNamedAttribute')
            n.data_type = 'INT' if i==2 else 'FLOAT_VECTOR'
            n.inputs['Name'].default_value = key
            tree.links.new(n.outputs[0],inst.inputs[sock])
            n.location = (-380,-300-i*155)
        tree.links.new(inst.outputs[0],dst.inputs[0])
        src.location,kit.location,dst.location = (-380,180),(-380,10),(300,0)
        ob.modifiers.new(self.name,'NODES').node_group = tree
        print(self.name,len(self.ids),flush=True)

def panes(t):
    n = node(t,'SeparateXYZ',Vector=node(t,'TexCoord').outputs['Object'])
    xy = math(t,'ADD',n.outputs[0],n.outputs[1])
    uv = node(t,'CombineXYZ',X=xy,Y=n.outputs[2]).outputs[0]
    return node(t,'TexBrick',Vector=uv,Color1=(.014,.053,.09,1),Color2=(.13,.32,.417,1),
                Mortar=(.51,.59,.62,1),Scale=1,Brick_Width=.006,Row_Height=.0036,Mortar_Size=.00032,
                Mortar_Smooth=.00008).outputs[0]
walls = [landmat('Limestone',(.78,.695,.55)),landmat('Porcelain',(.86,.89,.89)),
         landmat('Sand',(.56,.39,.24)),landmat('Slate',(.19,.245,.28))]
roof = landmat('Reflecting roof',(.55,.62,.63))
facade = landmat('Curtain wall',panes,metal=.27,rough=.21,amb=.51)
buildings = Scatter('City blocks')
for i in range(16):
    b = Batch()
    tall = i>=8
    w,d,h = .044,.036,.15 if tall else .034
    pale = choice(walls[:3])
    def block(m,x,y,z,l,w,h):
        b.box(m,V((x,y,z+h/2)),l,w,h)
    block(walls[3],0,0,-.002,w*1.19,d*1.17,.007)
    block(pale,0,0,.005,w*1.2,d*1.17,.0025)
    for j in range(1+i%3):
        low,high = .007+j*(h-.007)/(1+i%3),.007+(j+1)*(h-.007)/(1+i%3)
        x = .0018*j
        ww,dd = w*(1-.12*j),d*(1-.1*j)
        block(facade,x,0,low,ww,dd,high-low)
        block(pale,x,0,high-.0015,ww+.002,dd+.002,.002)
        for s in (-1,1):
            for side in (-1,1):
                block(pale,x+s*ww*.472,side*dd*.452,low,.0036,.0041,high-low)
        if tall:
            block(pale,x,0,low,ww+.0016,.004,high-low)
            for k in range(1,4):
                block(roof,x,0,low+k*(high-low)/4,ww+.0012,dd+.001,.0008)
        if i%2:
            block(pale,x,0,low,ww*.16,dd+.0015,high-low)
        if i%4==2:
            for k in range(1,5):
                block(pale,x,0,low+k*(high-low)/5,ww+.001,dd+.001,.001)
    block(roof,.002,0,h,w*.56,d*.43,.0035)
    block(walls[3],.004,.003,h+.0035,.011,.006,.002)
    if tall and i%3==0:
        block(pale,.004,0,h+.003,.001,.001,h*.15)
    b.build(f'Block {i:02}',buildings.library,None)
trees = Scatter('Woodlands')
greens = [landmat(f'Leaves {i}',c,scale=1280,amb=.24,bump=.00034) for i,c in enumerate(
    [(.032,.115,.036),(.126,.24,.042),(.074,.204,.065),(.215,.31,.059),(.023,.103,.064)])]
bark = landmat('Bark',(.14,.075,.044))
# Two resolutions of foliage are shared by all ten tree prototypes.
def sphere_template(level):
    mesh = bmesh.new()
    bmesh.ops.create_icosphere(mesh,subdivisions=level,radius=1)
    mesh.verts.index_update()
    verts = [v.co.copy() for v in mesh.verts]
    faces = [tuple(v.index for v in f.verts) for f in mesh.faces]
    mesh.free()
    return verts,faces
leaf_templates = (sphere_template(1),sphere_template(2))
for i in range(10):
    b = Batch()
    b.box(bark,V((0,0,.003)),.0013,.0013,.009)
    for k in range(1 if i%2 else 3):
        w = U(.004,.006) if i%2 else .0039
        off = V((.003*cos(k*2.1),.003*sin(k*2.1),.009+U(-.002,.002))) if i%2==0 else V((0,0,.01))
        start = b.points([off+V((0,0,w*1.33)),off-V((0,0,w*1.35))])
        for row in range(2):
            b.points([off+V((cos(j*tau/6+.5*row)*w*U(.76,1.18),sin(j*tau/6+.5*row)*w*U(.76,1.18),
                            (.46-row)*w*U(.61,1.45))) for j in range(6)])
        m = greens[i%5]
        for j in range(6):
            a,u = start+2+j,start+2+(j+1)%6
            for f in [(start,a,u),(a,a+6,u),(u,a+6,u+6),(start+1,u+6,a+6)]:
                b.face(m,f)
    # Small peripheral clusters break up the crown silhouette.
    local = random.Random(312+i)
    def cluster(p,w,detail):
        verts,faces = leaf_templates[detail]
        root = b.points([p+w*local.uniform(.76,1.18)*v for v in verts])
        for ids in faces:
            b.face(m,tuple(root+v for v in ids))
    for j in range(24):
        a = j*2.4
        w = local.uniform(.0016,.0028)
        z = (j+.5)/24
        r = (.0031+.0022*sin(z*pi))*(1.22 if i%2==0 else .91)
        p = V((r*cos(a),r*sin(a),.006+.007*z))
        if j>18:
            p *= .62
            p.z = local.uniform(.012,.015)
        cluster(p,w,1)
        for k in range(5):
            d = V(tuple(local.uniform(-1,1) for _ in range(3))).normalized()
            cluster(p+d*w*.94,w*local.uniform(.33,.64),0)
    b.build(f'Grove {i:02}',trees.library,None,True)

def daylight(t):
    n = noise(t,.79,5)
    return ramp(t,n,[(.2,(.05,.29,.71)),(.59,(.28,.79,1.68)),(.8,(3.8,4,4.2))])
window,t = material('Daylight diffusing interlayer')
finish(t,node(t,'Emission',Color=daylight(t),Strength=1.48).outputs[0],True)
arch = landmat('White arches',(.73,.78,.81),metal=.38,amb=.67)
frame = landmat('Mullions',(.22,.31,.36),metal=.48,amb=.57)
B = Batch()
for i in range(3):
    a = pi/3+i*tau/3
    B.band(window,-16,16,3.197,3.197,a-pi/6,a+pi/6,96,True)
    for j in range(-8,9):
        u = a+pi/6*j/8
        b = abs(j)==8
        B.box(arch if b else frame,cyl(0,u,3.15 if b else 3.18),32,.088 if b else .009,.108 if b else .013,X,tangent(u),-radial(u))
    for j in range(-31,32):
        x = j*.5
        w = .034 if j%4==0 else .009
        B.band(arch if j%4==0 else frame,x-w/2,x+w/2,3.153,3.153,a-pi/6,a+pi/6,52,True)
        if j%4==0:
            for s in [-1,1]:
                B.band(frame,x+s*w/2,x+s*w/2,3.153,3.197,a-pi/6,a+pi/6,52,s>0)
for s in (-1,1):
    B.band(arch,16*s,16*s,3.21,0,inward=s>0)
    for r in (.35,1.14,2.16,3):
        B.band(frame,15.99*s,15.99*s,r,r-.046,inward=s>0)
    for j in range(48):
        a = j*pi/24
        B.beam(frame,cyl(15.981*s,a,.35),cyl(15.981*s,a,3.14),.019)
        B.box(arch,cyl(15.95*s,a,2.24),.1,.078,.23,X,tangent(a),-radial(a))
        if j%2 == 0:
            B.box(frame,cyl(15.94*s,a,1.15),.13,.145,.227,X,tangent(a),-radial(a))
    B.band(frame,15.94*s,15.94*s,.47,0,inward=s>0)
    B.band(arch,15.93*s,15.93*s,.39,.21,inward=s>0)
B.build('Window galleries',inn)

# Ground coordinates use arc length across the strip. Waterways follow
# continuous splines of varying width, roads and plots stop at their banks.
R = 3.166
def ground(x,y,a,h=0):
    return cyl(x,a+y/R,R-h)
def river(x,i):
    t = x+9.5+i*3.36
    c = .44*sin(.82*t)-.167*sin(1.89*t)+.04*sin(4.17*t)
    w = .079+.39*(.5+.5*cos(1.29*t))**5+.029*sin(2.04*t)+.007*sin(29*t)
    return c,w
def bank(x,y,i):
    c,w = river(x,i)
    return abs(y-c)-w
def water_color(t):
    n = noise(t,4,6,warp=.38)
    return ramp(t,n,[(.24,(.012,.073,.138)),(.52,(.009,.122,.18)),(.78,(.031,.27,.28))])
water = landmat('Ripples',water_color,88,.37,.16,.29,.00068)
grass = landmat('Meadow',(.123,.216,.045),7)
sand = landmat('Pebble shore',(.64,.51,.29),26)
reeds = landmat('Reeds',(.08,.25,.077),39)
plots = [landmat(f'Terrace {i}',c,18) for i,c in enumerate(
    [(.31,.426,.109),(.26,.325,.083),(.117,.258,.077),(.065,.16,.061),(.3,.31,.12)])]
road = landmat('Road surface',(.115,.13,.137),14)
paving = landmat('Promenade',(.47,.444,.34),26)
bridge = landmat('Bridge',(.79,.73,.59),metal=.26)
for i in range(3):
    a = i*tau/3
    B = Batch()
    def g(x,y,h=0):
        return ground(x,y,a,h)
    def patch(m,x,y,w,d,h):
        B.quad(m,g(x,y,h),g(x+w,y,h),g(x+w,y+d,h),g(x,y+d,h))
    B.band(grass,-16,16,R,R,a-pi/6,a+pi/6,224,True)
    for k in range(1280):
        x = -16+k*.025
        def coast(u):
            c,w = river(u,i)
            return [g(u,c+s*(w+.01*sin(12*u+s)+.004*cos(44*u+s)+extra),h)
                    for s in (-1,1) for extra,h in ((.027,.0004),(.01,.0006),(0,.0009))]
        one,two = coast(x),coast(x+.025)
        for j in (0,3):
            for l,m in enumerate((reeds,sand)):
                n = l+j
                ids = [one[n],two[n],two[n+1],one[n+1]]
                B.quad(m,*(ids if j==0 else ids[::-1]))
        # Subdivide wide lakes to keep water above the cylindrical substrate.
        def cross(u,pts):
            ang = [(p.y*cos(a)+p.z*sin(a))/(R-.0009) for p in (pts[2],pts[5])]
            left,right = map(asin,ang)
            return [g(u,R*(left+(right-left)*k/16),.0009) for k in range(17)]
        f1,f2 = cross(x,one),cross(x+.025,two)
        for j in range(16):
            B.quad(water,f1[j],f2[j],f2[j+1],f1[j+1])
    for ix in range(-80,80):
        x = ix*.2
        for iy in range(-8,8):
            y = iy*.2
            offset = bank(x+.1,y+.1,i)
            if offset < -.125:
                continue
            city = .72*sin(x*1.57+y*2+i)+.48*cos(y*5.5-x*1.19)+.44*sin(x*3.1-y*1.89)
            urban = city>.17
            if offset>.16:
                patch(choice(plots) if not urban else paving,x+.007,y+.007,.187,.187,.0004)
                if urban or ix%3==0:
                    patch(road,x-.005,y,.012,.2,.00045)
                if urban or iy%3==0:
                    patch(road,x,y-.005,.2,.012,.00046)
                if not urban and city>-.35:
                    for j in range(5):
                        patch(grass,x+.018+j*.035,y+.008,.003,.18,.00055)
            if urban:
                for k in range(3):
                    for l in range(3):
                        u,v = x+.038+k*.062+U(-.004,.004),y+.039+l*.061+U(-.004,.004)
                        if bank(u,v,i)<.062 or rand()<.19:
                            continue
                        tall = rand()<.09+max(0,city-.55)*.45
                        s = U(.61,.97)
                        buildings.add(g(u,v),a+v/R,(s,U(.58,1.07),U(.45,1.34) if tall else U(.36,1.44)),rng.randrange(8)+8*tall)
            count = 12 if urban else 96 if city<-.32 else 19
            for j in range(count):
                u,v = x+U(.009,.191),y+U(.009,.191)
                if urban:
                    v = y+choice([.012,.188])
                if bank(u,v,i)<.019:
                    continue
                w = U(.66,1.84)
                trees.add(g(u,v),a+v/R,(w,w,U(.6,1.44)),rng.randrange(10))
    for j in range(34):
        x = -15.8+j*.95
        c,w = river(x,i)
        for n in range(74):
            u = x+U(-.36,.36)
            b,r = river(u,i)
            v = b+choice([-1,1])*(r+U(.019,.055))
            trees.add(g(u,v),a+v/R,(1,1,U(.76,1.4)),rng.randrange(10))
    for x in (-14,-11.4,-8.6,-5.8,-3.8,-1,1.6,4.6,7.2,10,13.4):
        c,w = river(x,i)
        length = w+.09
        for s in (-1,1):
            # Approach paths, pylons and paired suspension cables
            end = c+s*length
            y = round(end/.2)*.2
            if (y-end)*s<.02:
                y += s*.2
            B.beam(road,g(x,end,.002),g(x,y,.001),.019,.001)
            if w>.12:
                for side in (-1,1):
                    u = x+side*.0105
                    top = g(u,c+s*length*.51,.068)
                    B.beam(bridge,g(u,c+s*length*.51),top,.0039)
                    B.beam(frame,top,g(u,end,.005),.0014)
                    B.beam(frame,top,g(u,c,.023),.0014)
                    B.beam(frame,top,g(u,c+s*length*.25,.023),.0011)
        for j in range(20):
            v = c-length+2*length*j/20
            u = v+2*length/20
            def elevation(v):
                return .002+.018*(1-((v-c)/length)**2)
            B.beam(road,g(x,v,elevation(v)),g(x,u,elevation(u)),.021,.004)
            for s in (-1,1):
                B.beam(bridge,g(x+s*.01,v,elevation(v)+.002),g(x+s*.01,u,elevation(u)+.002),.0016)
            if j in (4,8,12,16):
                B.beam(bridge,g(x,v),g(x,v,elevation(v)),.006,.017)
    B.build(f'Parkland and canals {i+1}',inn)
trees.build()
buildings.build()

# Ragged condensate banks around the axis. Low-opacity sheets with
# procedurally eroded edges keep the density independent of volume steps.
for i in range(2):
    m,t = material('Cirrus')
    pos = node(t,'TexCoord').outputs['Generated']
    n = node(t,'SeparateXYZ',Vector=pos)
    edge = math(t,'SINE',math(t,'MULTIPLY',n.outputs[1],pi))
    density = math(t,'MULTIPLY',edge,math(t,'MAXIMUM',0,math(t,'SUBTRACT',noise(t,1.08,7,warp=.28),.46)))
    density = math(t,'MINIMUM',.74,math(t,'MULTIPLY',density,2.74))
    cloud = node(t,'Emission',Color=(1.6,1.88,2.07,1)).outputs[0]
    finish(t,node_mix(t,node(t,'BsdfTransparent').outputs[0],cloud,density),True)
    b = Batch()
    for j in range(64):
        x = -16+.5*j
        def puff(u,v):
            return V((u,v+sin(u*1.3)*.2,.18+.45*i+.09*sin(u*2.4+i)+v*.10))
        b.quad(m,puff(x,-1.7),puff(x+.5,-1.7),puff(x+.5,1.7),puff(x,1.7))
    b.build('Cloud layer',inn).visible_shadow = False

# Leave the materials editable without overlapping nodes in the shader editor.
def layout(t):
    levels = {}
    def place(n,depth):
        if levels.get(n,-1)>=depth:
            return
        levels[n] = depth
        for socket in n.inputs:
            for edge in socket.links:
                place(edge.from_node,depth+1)
    for n in t.nodes:
        if n.type.startswith('OUTPUT_'):
            place(n,0)
    rows = {}
    for n,level in levels.items():
        n.location = (410-310*level,rows.get(level,300))
        rows[level] = n.location.y-(830 if n.type=='BSDF_PRINCIPLED' else 460)
for mat in bpy.data.materials:
    if mat.node_tree:
        layout(mat.node_tree)
layout(S.world.node_tree)
inn.hide_render = True
S.frame_set(1)
S.render.filepath = '//blender_stills/ext_wide.png'
bpy.ops.wm.save_as_mainfile(filepath=str(out))
