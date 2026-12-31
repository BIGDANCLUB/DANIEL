"""Procedural sets for ep01. Builds in memory for render_shots.py.
Standalone: blender -b -P blender/build_all.py -- [--shot A1 ...]
saves editable 12 fps scenes under out/scenes. Animation is evaluated
by the same functions at arbitrary frame rates in render_shots.py.
"""
import argparse
from math import sin, cos, pi, tau, exp
from pathlib import Path
import random
import runpy
import sys

import bpy
from mathutils import Matrix, Vector as V

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from shots import SHOTS, OUT, PERIOD
X,Y,Z = map(V,((1,0,0),(0,1,0),(0,0,1)))
O = V((0,0,0))
def radial(a):
    return Y*sin(a)-Z*cos(a)

def smooth(u):
    u = min(1,max(0,u))
    return u*u*(3-2*u)

def object3d(name,data=None,parent=None):
    o = bpy.data.objects.new(name,data)
    S.collection.objects.link(o)
    o.parent = parent
    return o

def load():
    base = OUT/'colony.blend'
    if not base.exists():
        argv = sys.argv
        try:
            sys.argv = ['build_scene.py','--','--out',str(base)]
            runpy.run_path(str(HERE/'build_scene.py'))
        finally:
            sys.argv = argv
    bpy.ops.wm.open_mainfile(filepath=str(base),load_ui=False)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.preferences.filepaths.file_preview_type = 'NONE'

def surface(name,color,power=0,metal=0,rough=.42,ambient=.09):
    m = bpy.data.materials.new(name)
    t = m.node_tree
    t.nodes.clear()
    n = t.nodes.new('ShaderNodeEmission' if power else 'ShaderNodeBsdfPrincipled')
    if power:
        n.inputs['Color'].default_value = (*color,1)
        n.inputs['Strength'].default_value = power
    else:
        n.inputs['Base Color'].default_value = (*color,1)
        n.inputs['Roughness'].default_value = rough
        n.inputs['Metallic'].default_value = metal
        n.inputs['Emission Color'].default_value = (*color,1)
        n.inputs['Emission Strength'].default_value = ambient
    t.links.new(n.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    m.cycles.emission_sampling = 'NONE'
    return m

def camera(t):
    cam.location = V(q.eye).lerp(V(q.to),t)
    aim = V(q.aim)+t*V(q.pan)
    cam.rotation_euler = ((aim-cam.location).to_track_quat('-Z','Y').to_matrix()
                          @ Matrix.Rotation(q.roll,3,'Z')).to_euler()

def build(shot):
    global q,S,axis,obs,mats,cam,hull,wings,planets,rng,U,actions
    global chalk,coal,brass,teal,ochre,blue,ice,fire,steel,slate
    load()
    q = shot
    actions = []
    rng = random.Random(1974+sum(map(ord,q.id)))
    U = rng.uniform
    S = bpy.context.scene
    S.name = q.id
    S.render.threads_mode = 'FIXED'
    S.render.threads = 4
    S.render.resolution_percentage = 100
    S.render.image_settings.file_format = 'PNG'
    S.render.image_settings.color_mode = 'RGB'
    S.render.image_settings.compression = 15
    S.render.use_persistent_data = True
    S.render.resolution_x,S.render.resolution_y = 1280,720
    c = S.cycles
    c.device = 'CPU'
    c.denoising_use_gpu = False
    c.use_denoising = True
    c.samples = 24
    c.adaptive_threshold = .14
    c.adaptive_min_samples = 3
    c.max_bounces = c.glossy_bounces = 0
    obs,mats = bpy.data.objects,bpy.data.materials
    hull = next(o for o in obs if o.name.startswith('Hull'))
    axis = hull.parent
    axis.animation_data_clear()
    wings = [obs[f'Heliostat {j}'] for j in range(1,4)]
    planets = [obs['Earth'],obs['Moon']]
    for o in [hull,*wings,*planets]:
        o.hide_render = True
    inside = q.scene in ('city','empty')
    bpy.data.collections['Interior'].hide_render = not inside
    for o in bpy.data.collections['Exterior'].objects:
        if o.type=='LIGHT':
            o.hide_render = inside
    S.camera = cam = object3d('Travelling camera',bpy.data.cameras.new(q.id))
    cam.data.lens = q.lens
    cam.data.clip_start,cam.data.clip_end = .00004,1200
    camera(.5)
    chalk = surface('Porcelain enamel',(.79,.825,.84),metal=.27)
    steel = surface('Aluminum',(.44,.53,.63),metal=.5)
    slate = surface('Basalt',(.115,.17,.24),metal=.34)
    coal = surface('Graphite',(.019,.034,.06),metal=.26)
    teal = surface('Lagoon',(.02,.39,.47),metal=.28)
    ochre = surface('Saffron',(.98,.245,.035),metal=.34)
    brass = surface('Brass',(.93,.55,.13),metal=.59)
    blue = surface('Cobalt glass',(.025,.155,.31),metal=.48,rough=.19)
    ice = surface('Ice',(.18,.79,1),4)
    fire = surface('Amber',(1,.35,.06),5)
    if inside:
        city()
    elif q.scene=='orbit':
        orbit()
    else:
        globals()[q.scene]()
    spin = tau*q.spin*(q.end-q.start)/PERIOD
    def animate(t):
        camera(t)
        axis.rotation_euler.x = spin*(t-.5)
        for action in actions:
            action(t)
    animate(.5)
    return S,animate

def visible(*objects):
    for o in objects:
        o.hide_render = False

def orbit():
    a = q.animation
    visible(hull,*wings)
    cam.data.clip_start = .01
    if a in ('approach','farewell'):
        visible(*planets)
        if a=='farewell':
            actions.append(lambda t:setattr(S.view_settings,'exposure',-20*smooth((t-.88)/.12)))
    if a=='profile':
        for o in wings:
            o.hide_render = True
    elif a not in ('approach','aft','complete','farewell','spin'):
        orbital_fx(a)

def city():
    optimize_city()
    if q.animation in ('stand','ball','fly','recycle','rain','inverted'):
        skylight()
    # Preserve the town and the distance-dependent scattering of build_scene.
    # Look through the window lattice into space and onto the actual mirrors.
    visible(*wings)
    m = mats['Daylight diffusing interlayer']
    t = m.node_tree
    t.nodes.clear()
    clear = t.nodes.new('ShaderNodeBsdfTransparent')
    sky = t.nodes.new('ShaderNodeEmission')
    sky.inputs['Color'].default_value = (.067,.21,.39,1)
    blend = t.nodes.new('ShaderNodeMixShader')
    blend.inputs[0].default_value = .1
    t.links.new(clear.outputs[0],blend.inputs[1])
    t.links.new(sky.outputs[0],blend.inputs[2])
    t.links.new(blend.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    for m in mats:
        if m.name.startswith('Silvered'):
            m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value = 2.8
    if q.animation not in ('enter','lake','inverted','river'):
        city_fx(q.animation)

class Mesh:
    """Batch disconnected parts to avoid per-object scene updates."""
    def __init__(self):
        self.v,self.f,self.mi,self.materials,self.sm = [],[],[],{},[]

    def face(self,m,ids,smooth=False):
        self.f.append(ids)
        self.mi.append(self.materials.setdefault(m,len(self.materials)))
        self.sm.append(smooth)

    def panel(self,m,*points):
        i = len(self.v)
        self.v.extend(points)
        self.face(m,tuple(range(i,len(self.v))))

    def box(self,m,p,size,x=X,y=Y,z=Z):
        a,b,c = (s*d*.5 for s,d in zip(size,(x,y,z)))
        i = len(self.v)
        self.v.extend(V(p)+u*a+v*b+w*c for w in (-1,1)
                      for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)))
        self.face(m,(i+3,i+2,i+1,i))
        self.face(m,tuple(range(i+4,i+8)))
        for j in range(4):
            k = (j+1)%4
            self.face(m,(i+j,i+k,i+k+4,i+j+4))

    def beam(self,m,a,b,w,d=None):
        a,b = V(a),V(b)
        x = (b-a).normalized()
        y = x.cross(Y if abs(x.z)>.98 else Z).normalized()
        self.box(m,(a+b)*.5,((a-b).length,w,d or w),x,y,x.cross(y))

    def tube(self,m,a,b,r,end=None,n=24):
        a,b = V(a),V(b)
        z = (b-a).normalized()
        x = z.cross(Y if abs(z.z)>.98 else Z).normalized()
        y = z.cross(x)
        i = len(self.v)
        for p,s in ((a,r),(b,r if end is None else end)):
            self.v.extend(p+s*(x*cos(j*tau/n)+y*sin(j*tau/n)) for j in range(n))
        self.face(m,tuple(reversed(range(i,i+n))))
        self.face(m,tuple(range(i+n,i+2*n)))
        for j in range(n):
            k = (j+1)%n
            self.face(m,(i+j,i+k,i+k+n,i+j+n),n>=12)

    def ball(self,m,p,r,n=20):
        size = V((r,r,r) if isinstance(r,(int,float)) else r)
        i = len(self.v)
        for k in range(n//2+1):
            a = pi*(k/(n//2)-.5)
            for j in range(n):
                self.v.append(V(p)+size*V((cos(j*tau/n)*cos(a),sin(j*tau/n)*cos(a),sin(a))))
        for k in range(n//2):
            for j in range(n):
                l,h = i+k*n+j,i+k*n+(j+1)%n
                self.face(m,(l,h,h+n,l+n),n>8)

    def band(self,m,x1,x2,r,h,a=0,b=tau,n=100):
        for j in range(n):
            u,v = (radial(a+(b-a)*k/n) for k in (j,j+1))
            p,l = x1*X,x2*X
            self.panel(m,p+u*(r+h),p+v*(r+h),l+v*(r+h),l+u*(r+h))
            self.panel(m,l+u*r,l+v*r,p+v*r,p+u*r)
            self.panel(m,p+u*r,p+v*r,p+v*(r+h),p+u*(r+h))
            self.panel(m,l+u*(r+h),l+v*(r+h),l+v*r,l+u*r)
        for x,y,u in [(x1,x2,radial(a)),(x2,x1,radial(b))]:
            self.panel(m,x*X+u*r,x*X+u*(r+h),y*X+u*(r+h),y*X+u*r)

    def path(self,m,pts,r):
        for a,b in zip(pts,pts[1:]):
            self.tube(m,a,b,r,n=8)

    def make(self,name,parent=None):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f)
        for m in self.materials:
            mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',self.mi)
        mesh.polygons.foreach_set('use_smooth',self.sm)
        mesh.update()
        return object3d(name,mesh,parent)

def travel(o,a,b):
    actions.append(lambda t:setattr(o,'location',V(a).lerp(V(b),t)))

def planet(i,p,r):
    o = planets[i]
    visible(o)
    o.location = p
    o.scale = (r/(3.1 if i else 14),)*3
    return o

def gleam(p,r,m=None):
    m = m or fire
    b = Mesh()
    b.ball(m,O,r)
    for d in [X,Z]:
        b.tube(m,O,d*4*r,r*.29,.001)
        b.tube(m,O,-d*4*r,r*.29,.001)
    o = b.make('Glint')
    o.location = p
    return o

def optimize_city():
    import bmesh
    c = S.cycles
    c.adaptive_threshold = .27
    c.adaptive_min_samples = 1
    for light in bpy.data.lights:
        if light.name.startswith('Side reflector'):
            light.use_shadow = False
            light.energy *= .62
    # Retain the trunks and main crowns, omit subpixel twig clusters.
    for obj in obs:
        if obj.name.startswith('Grove '):
            mesh = obj.data
            bm = bmesh.new()
            bm.from_mesh(mesh)
            num = 8+14*(1 if int(obj.name[-2:])%2 else 3)
            bmesh.ops.delete(bm,geom=list(bm.verts)[num:],context='VERTS')
            bm.to_mesh(mesh)
            bm.free()
    for m in mats:
        if m.name.startswith('Leaves'):
            t = m.node_tree
            bs = t.nodes.get('Principled BSDF')
            for name in ('Base Color','Emission Color','Normal'):
                socket = bs.inputs[name]
                if name!='Normal':
                    socket.default_value = socket.links[0].from_node.color_ramp.evaluate(.5)
                t.links.remove(socket.links[0])

def release_stays():
    # The reference model includes fixed tension stays. Remove those thin
    # spans for the unfolding variant so they never sweep through the city.
    import bmesh
    for o in wings:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        vertices = list(bm.verts)
        remove = []
        for i in range(0,len(vertices),8):
            box = vertices[i:i+8]
            lengths = [(box[k].co-box[0].co).length for k in (1,3,4)]
            if min(lengths)<.019 and max(lengths)>2:
                remove.extend(box)
        bmesh.ops.delete(bm,geom=remove,context='VERTS')
        bm.to_mesh(o.data)
        bm.free()

def tilt(f):
    # Pivot each mirror around its own transverse hinge at the -X end.
    for j,o in enumerate(wings):
        a = pi/3+j*tau/3
        hinge = -15.65*X+radial(a)*3.58
        o.matrix_basis = (Matrix.Translation(hinge)
                          @ Matrix.Rotation(-.296*(1-f),4,V((0,cos(a),sin(a))))
                          @ Matrix.Translation(-hinge))

def city_fx(a):
    if a in ('air','vacuum'):
        for o in bpy.data.collections['Interior'].objects:
            if o.name.startswith(('City','Wood','Cloud','Parkland')):
                o.hide_render = True
        b = Mesh()
        for j in range(3):
            mid = j*tau/3
            for k in range(-16,16):
                b.band(slate,k+.014,k+.986,3.16,.034,mid-pi/6,mid+pi/6,32)
                b.band(steel,k-.014,k+.014,3.145,.048,mid-pi/6,mid+pi/6,32)
                for side in (-1,1):
                    p = k*X+radial(mid+side*.47)*3.135
                    b.beam(ice,p,p+.24*X,.018)
        b.make('Unoccupied pressure vessel')
    if a in ('air','vacuum','dark','morning','evening'):
        illumination(a)
    elif a=='rain':
        rain()
    else:
        actors(a)

def illumination(a):
    release_stays()
    # Animate scattering and direct light independently of the luminous town.
    lights = [(o.data,o.data.energy) for o in bpy.data.collections['Interior'].objects if o.type=='LIGHT']
    channels = []
    for m in mats:
        if not m.node_tree:
            continue
        t = m.node_tree
        for n in list(t.nodes):
            if n.type=='BSDF_PRINCIPLED':
                s = n.inputs['Emission Strength']
                if m.name=='Curtain wall' and a in ('dark','evening','morning'):
                    brick = next(v for v in t.nodes if v.type=='TEX_BRICK')
                    brick.inputs['Color2'].default_value = (.94,.97,1,1)
                    warm = t.nodes.new('ShaderNodeValToRGB')
                    ramp = warm.color_ramp
                    ramp.elements[0].position = .72
                    ramp.elements[1].position = .78
                    ramp.elements[1].color = (1,.46,.095,1)
                    t.links.new(brick.outputs[0],warm.inputs[0])
                    t.links.new(warm.outputs[0],n.inputs['Emission Color'])
                    channels.append((s,0,.38 if a=='dark' else 3.2))
                else:
                    channels.append((s,s.default_value,.008))
            if n.type=='EMISSION' and (n.inputs['Color'].default_value[0] in (.23,1.6)
                    or m.name.startswith(('Cirrus','Daylight')) or
                    abs(n.inputs['Color'].default_value[0]-.23)<.001):
                channels.append((n.inputs['Strength'],1,.016))
    def apply(t):
        level = {'dark':.018,'morning':smooth(t*1.35),'evening':1-smooth(t*1.55),
                 'air':smooth(t),'vacuum':0}[a]
        tilt(level)
        if a=='vacuum':
            for o in wings:
                o.hide_render = True
        for light,energy in lights:
            light.energy = energy*(.034+.966*level)
        for socket,full,low in channels:
            socket.default_value = low+(full-low)*level
    actions.append(apply)

def orbital_fx(a):
    b = Mesh()
    for o in wings:
        o.hide_render = a not in ('reflect','freight')
    hull.hide_render = a not in ('radii','radiation','reflect','freight','balance')
    if a=='radii':
        other = hull.copy()
        S.collection.objects.link(other)
        other.parent = None
        other.scale = (1,.32,.32)
        other.location.z = 4
        axis.location.z = -2.8
        actions.append(lambda t:setattr(other.rotation_euler,'x',t*tau*.84))
    elif a=='balance':
        planet(0,(-15,0,0),6.4)
        planet(1,(18,0,0),1.75)
        axis.scale = (.105,)*3
        axis.location.x = 11
        axis.rotation_euler.y = -.54
        gleam((11,-.5,0),.18)
        for j in range(38):
            x = -8+j*.62
            b.beam(steel,(x,0,0),(x+.24,0,0),.037)
    elif a=='launch arcs':
        for i,(x,r,h) in enumerate([(-8,5.7,3.8),(8,2.15,7.3)]):
            planet(i,(x,0,-2),r)
            def arc(u,x=x,r=r,h=h):
                return V((x-1+6*u,-.5,-2+r-.1+h*(2*u-1.4*u*u)))
            b.path(fire,[arc(j/60) for j in range(61)],.029)
            pod = gleam(O,.17)
            actions.append(lambda t,f=arc,p=pod:setattr(p,'location',f(t)))
    elif a=='dawn':
        earth = planet(0,(0,0,-23),25)
        for n in mats['Earth'].node_tree.nodes:
            if n.type=='VECT_MATH' and n.operation=='DOT_PRODUCT':
                n.inputs[1].default_value = (.35,.69,.61)
        sun = gleam((4,5,2.65),.82)
        travel(sun,(4,5,1.4),(4,5,4.3))
        for j in range(32):
            a0 = U(0,tau)
            v = X*cos(a0)+Z*sin(a0)
            b.tube(fire,(0,0,0),v*U(1,2.7),.048,.001)
        b.make('Corona',sun)
        actions.append(lambda t:setattr(earth.rotation_euler,'z',.09*t))
        return
    elif a=='radiation':
        for j in range(55):
            p = V((U(-15,15),U(-4,4),U(4,18)))
            v = V((U(-.6,.1),U(-.1,.1),-1))
            b.tube(fire if j%3 else ice,p,p+v*U(.8,5),.006,.045)
        travel(b.make('Flux'),(2,0,3),(-2,0,-13))
        return
    elif a=='field':
        planet(0,O,4.95)
        flux = Mesh()
        for s in (-1,1):
            for j in range(4):
                path = []
                for k in range(101):
                    u = k*pi/100
                    path.append(s*X*(4+j*1.63)*sin(u)**2+Z*6.1*cos(u)+Y*.25)
                b.path(teal,path,.035)
            for j in range(6):
                def bend(u,j=j,s=s):
                    x = 32*u-16
                    z = .32+j*.72+6.1*exp(-((x+1)/7.5)**2)
                    return X*x+s*Z*z-Y*.3
                b.path(fire,[bend(k/90) for k in range(91)],.017)
                dot = gleam(O,.076)
                actions.append(lambda t,f=bend,d=dot,j=j:setattr(d,'location',f((t*.83+j*.235)%1)))
    elif a=='reflect':
        release_stays()
        # -X incident rays reflected in the plane of each opening heliostat.
        actions.append(lambda t:tilt(smooth(t*1.87)))
        for j in range(3):
            a0 = pi/3+j*tau/3
            for u in (10,19,28):
                r = radial(a0)
                p = -15.65*X+3.58*r+u*(cos(.296)*X+sin(.296)*r)
                d = -cos(.592)*X-sin(.592)*r
                end = p+d*((p.dot(r)-3.2)/sin(.592))
                b.beam(fire,p,p+35*X,.055)
                b.beam(fire,p,end,.085)
                b.ball(fire,p,.19)
        rays = b.make('Reflected sunlight',axis)
        actions.append(lambda t:setattr(rays,'hide_render',t<.47))
        return
    elif a=='freight':
        freighter()
        return
    if b.v:
        b.make('Orbital paths')

def section():
    b = Mesh()
    cut = q.id=='B3'
    lo,hi = (-16,16) if cut else (-.67,.67)
    for j in range(6):
        a = j*pi/3-pi/6
        for k in range(24):
            l = a+k*pi/72
            m = blue if j%2 else rng.choice([teal,teal,ochre,slate])
            b.band(m,lo,hi,2.9,.3,l,l+pi/72,3)
            if cut and j%2==0:
                for i in range(18):
                    d = radial(l+.021)
                    p = X*U(11,15.97)+d*2.9
                    b.beam(rng.choice([chalk,steel]),p,p-d*U(.05,.32),.066)
        b.band(brass,lo,hi+.04,2.84,.4,a-.011,a+.011,2)
        if j%2:
            b.band(ice,hi,hi+.02,2.95,.056,a+.015,a+pi/3-.015,32)
        else:
            b.band(surface('Turf',(.16,.53,.12)),hi,hi+.02,2.89,.18,a+.01,a+pi/3-.01,32)
    for i in range(8 if cut else 2):
        x = hi-i*(1.3 if cut else 1.25)
        b.band(steel,x-.1,x,3.2,.09)
        b.band(brass,x-.07,x-.03,3.29,.03)
    b.make('Section through the six strips',axis)

def diagram():
    b = Mesh()
    if q.id=='B2':
        width = tau*3.2/6
        for i in range(6):
            y = (i-2.5)*width
            for j in range(32):
                x = j-15.5
                b.box(blue if i%2 else rng.choice([teal,teal,slate]),(x,y,0),(.987,width-.06,.19))
                if i%2==0:
                    for k in range(14):
                        b.box(rng.choice([steel,chalk]),(U(x-.43,x+.43),U(y-1.42,y+1.42),.2),
                              (.13,.17,U(.14,.66)))
            b.beam(ice if i%2 else brass,(-16,y-width/2,.1),(16,y-width/2,.1),.049)
        b.make('Developed cylinder surface')
    else:
        soil = surface('Regolith',(.42,.31,.23))
        for i,(m,z,d,w) in enumerate([(slate,-1.2,.37,9),(steel,-.84,.3,9),
                                    (brass,-.62,.12,9),(soil,.06,1.19,4.4)]):
            b.box(m,(-2.3 if i==3 else 0,0,z),(w,5,d))
        for i in range(2000):
            b.ball(rng.choice([soil,slate,soil,steel]),(U(-4.46,-.14),U(-2.48,2.48),.65),
                   U(.031,.16),6)
        for j in range(6):
            b.box(teal if j%2 else blue,(2.25,0,-.39+j*.22),(4.31,4.96,.19))
            b.beam(ice,(.1,-2.5,-.32+j*.22),(4.4,-2.5,-.32+j*.22),.02)
        for x in (0,4.48,-4.48):
            b.box(chalk,(x,0,.15),(.17,5.17,1.56))
        for y in (-1.55,0,1.55):
            b.beam(steel,(0,y,.87),(4.48,y,.87),.079)
        b.make('Shield and laminated panes')

def frame():
    b = Mesh()
    for x in range(-16,17,2):
        b.band(steel,x-.06,x+.06,3.1,.14)
        b.band(brass,x-.02,x+.02,3.24,.03)
    for j in range(24):
        a = j*pi/12
        b.beam(chalk,-16*X+radial(a)*3.13,16*X+radial(a)*3.13,.085)
        for i in range(-16,16,2):
            b.beam(slate,i*X+radial(a)*3.13,(i+2)*X+radial(a+pi/12)*3.13,.044)
    b.make('Spars and hoops',axis)
    if q.id=='E1':
        for j in range(16):
            b = Mesh()
            for k in range(24):
                a = (k-2)*pi/12
                x = j*2-16
                b.band(blue if (k//4)%2 else rng.choice([steel,chalk,slate]),x+.07,x+1.93,
                       3.14,.066,a+.006,a+pi/12-.006,9)
            o = b.make('Cladding',axis)
            def place(t,o=o,j=j):
                u = smooth(t*17-j)
                o.hide_render = u==0
                o.scale = (1,2-u,2-u)
            actions.append(place)
    else:
        b = Mesh()
        b.band(slate,-16,16,3.1,.09)
        for j in range(7):
            x = -.54+j*.18
            b.band(brass if j%3==0 else chalk,x-.075,x+.075,3.24,.143)
        b.make('Cable bed',axis)
        # Unwind a moving contact point, filling the final circumferential layer.
        cable = []
        for j in range(120):
            b = Mesh()
            a = 1+j*tau/120
            b.band(ochre,-.07,.07,3.39,.12,a,a+tau/120,2)
            cable.append(b.make('Winding',axis))
        b = Mesh()
        b.tube(ochre,3.46*radial(0),3.46*radial(0)+Y*12,.071)
        guide = b.make('Cable feed',axis)
        def wind(t):
            n = int(120*t)
            guide.rotation_euler.x = 1+n*tau/120
            for j,o in enumerate(cable):
                o.hide_render = j>=n
        actions.append(wind)

def skylight():
    # Approximate the three long solar collectors analytically on distant
    # scenery. Keep the original colour maps and the exponential aerial haze.
    for m in mats:
        if not m.node_tree:
            continue
        t = m.node_tree
        bs = t.nodes.get('Principled BSDF')
        if not bs or not any(n.type=='LIGHT_PATH' for n in t.nodes):
            continue
        if m.name=='Ripples':
            continue
        normal = t.nodes.new('ShaderNodeNewGeometry').outputs['Normal']
        d = t.nodes.new('ShaderNodeVectorMath')
        d.operation = 'DOT_PRODUCT'
        t.links.new(normal,d.inputs[0])
        d.inputs[1].default_value = (.68,-.32,1)
        lum = t.nodes.new('ShaderNodeMath')
        lum.operation = 'MULTIPLY_ADD'
        t.links.new(d.outputs['Value'],lum.inputs[0])
        lum.inputs[1].default_value = .78
        lum.inputs[2].default_value = 1.18
        glow = t.nodes.new('ShaderNodeEmission')
        color = bs.inputs[0]
        if color.is_linked:
            t.links.new(color.links[0].from_socket,glow.inputs[0])
        else:
            glow.inputs[0].default_value = color.default_value
        t.links.new(lum.outputs[0],glow.inputs[1])
        for link in list(bs.outputs[0].links):
            t.links.new(glow.outputs[0],link.to_socket)

def doll(b,p=O,pose='stand'):
    joint = slate
    b.ball(chalk,p+Z*1.62,(.152,.147,.186),32)
    b.tube(joint,p+Z*1.39,p+Z*1.5,.087)
    b.tube(chalk,p+Z*.9,p+Z*1.37,.131,.217)
    b.ball(teal,p+Z*.93,(.177,.132,.149))
    b.tube(ochre,p+Z*1.025,p+Z*1.09,.16,.17)
    for s in (-1,1):
        shoulder = p+X*s*.216+Z*1.33
        hip = p+X*s*.096+Z*.867
        knee = p+X*s*.119+Z*.493
        foot = p+X*s*.13+Z*.115
        elbow = p+X*s*.295+Z*1.028
        hand = p+X*s*.329+Z*.731-Y*.063
        if pose in ('drift','fly'):
            elbow = shoulder+X*s*.317+Z*.021
            hand = elbow+X*s*.302+Z*.12*s
            knee += X*s*.099-Y*.171
            foot += X*s*.164+Y*.05
        if pose=='throw' and s==1:
            elbow = shoulder+X*.266+Z*.104
            hand = elbow+X*.26+Z*.176
        for a,z,r in ((hip,knee,.094),(knee,foot,.078),(shoulder,elbow,.068),(elbow,hand,.06)):
            b.tube(chalk,a,z,r,r*.75)
            b.ball(joint,a,r*1.01)
        b.ball(ochre,hand,.078)
        b.ball(teal,foot-Y*.048,(.092,.161,.115))

def cabin():
    b = Mesh()
    for x in range(-4,4):
        for i in range(-8,4):
            b.box(slate,(x+.5,i+.5,-.08),(.982,.982,.16))
            b.box(steel,(x+.5,i+.5,3.66),(.98,.98,.18))
        for i in range(4):
            b.box(steel,(x+.5,3,i+.5),(.98,.12,.98))
    for s in (-1,1):
        for j in range(7):
            y = 2.6-j*1.35
            b.box(coal,(s*3.2,y,1.8),(.35,1.37,3.6))
            for k in range(3):
                b.box(chalk,(s*3,y,k*1.15+.63),(.3,1.25,1))
                b.box(teal,(s*2.82,y,k*1.15+.62),(.1,.9,.13))
            b.beam(ice,(s*2.42,-7,3.5),(s*2.42,3,3.5),.098)
            b.beam(ochre,(s*2.63,-7,.27),(s*2.63,3,.27),.091)
        b.box(teal,(s*2,2.85,1.8),(.18,.1,3.6))
    for i,m in enumerate([coal,ochre,slate,ice,blue]):
        b.tube(m,(0,2.85-i*.06,1.8),(0,2.79-i*.06,1.8),[1.43,1.32,1.26,1.11,1.07][i],n=12)
    b.make('Cabin')
    b = Mesh()
    doll(b,-Z*.93,'drift')
    body = b.make('Floating')
    travel(body,(-.25,0,1.6),(.12,.14,1.91))
    actions.append(lambda t:setattr(body,'rotation_euler',(.25,.42+t*.41,-.28)))
    for i in range(5):
        b = Mesh()
        if i%2:
            b.beam(ochre,-Z*.22,Z*.2,.092)
            b.tube(steel,(0,-.05,.23),(0,.05,.23),.121,n=6)
            b.tube(coal,(0,-.056,.23),(0,.056,.23),.063,n=6)
        else:
            b.box(teal,O,(.32,.17,.28))
            b.box(chalk,-Y*.09,(.23,.03,.17))
        item = b.make('Tool')
        x,z = [(-1.8,.9),(1.65,2.6),(1.37,.89),(-1.35,2.34),(.43,2.86)][i]
        travel(item,(x,-.5,z),(x+.17,-.31,z+.27))
        actions.append(lambda t,o=item,i=i:setattr(o,'rotation_euler',(t,i+.84*t,i)))

def rain():
    b = Mesh()
    for j in range(2400):
        p = V((U(-9.84,-8.34),U(-.72,.84),U(-1.45,.27)))
        b.tube(ice,p,p-Z*U(.012,.061),.00024,.00077,n=4)
    travel(b.make('Rain curtains'),(0,0,.14),(.034,0,-.28))
    for o in obs:
        if o.name.startswith('Cloud layer'):
            travel(o,O,.22*X)

def actors(a):
    base = object3d('Local metres')
    base.scale = (.001,)*3
    base.location = (-9.5,0,-3.105)
    b = Mesh()
    if a=='fly':
        base.location = (-8,0,-.245)
        doll(b,-Z*.93,'fly')
        for s in (-1,1):
            for k in range(9):
                def edge(j,t):
                    u = j/9
                    return V((s*(.11+u*3.32),.17+u*u*.48,
                              .69+.39*u-.65*u*u-t*(.94-.76*u)))
                b.panel(teal if k%3 else ochre,edge(k,0),edge(k+1,0),edge(k+1,1),edge(k,1))
                b.beam(chalk,edge(k,0),edge(k,1),.024)
                b.beam(chalk,edge(k,0),edge(k+1,0),.044)
        body = b.make('Glider',base)
        travel(base,(-8,0,-.245),(-7.98,0,-.245))
        actions.append(lambda t:setattr(body,'rotation_euler',(-.63,.24*sin(t*tau),.2)))
        return
    for i in range(-13,13):
        for j in range(-12,8):
            b.box(steel if i in (-7,6) else chalk,(i*2+1,2*j+1,-.1),(1.986,1.986,.2))
    b.box(slate,(0,-4,-.33),(52,40,.38))
    for i in range(-25,26,2):
        b.tube(slate,(i,15,.0),(i,15,1.16),.041)
    for z in (.23,1.12):
        b.beam(teal,(-26,15,z),(26,15,z),.055)
    if a=='stand':
        doll(b,X*-.46)
    elif a=='ball':
        doll(b,X*-3.04,'throw')
        doll(b,X*3.03)
        def curve(t):
            return V((-2.3+4.9*t,.88*t*t,1.62+5.3*t*(1-t)-.6*t))
        ball = Mesh()
        ball.ball(ochre,O,.173)
        ball.ball(fire,O,(.176,.176,.028))
        ball = ball.make('Ball',base)
        actions.append(lambda t:setattr(ball,'location',curve(t)))
        for j in range(31):
            dot = Mesh()
            dot.ball(ochre,curve(j/31),.036,10)
            o = dot.make('Path',base)
            actions.append(lambda t,o=o,j=j:setattr(o,'hide_render',t<j/31))
    else:
        greenhouse(b)
    b.make('Lakeside deck',base)

def tank(b,p,r,h,band=None):
    band = band or teal
    p = V(p)
    b.tube(slate,p,p+Z*.28*r,r*1.09)
    b.tube(chalk,p+Z*.22*r,p+Z*(h-.6*r),r)
    b.ball(chalk,p+Z*(h-.6*r),(r,r,.6*r))
    for i,z in enumerate([.17,.68,.77]):
        b.tube(steel if i==0 else band,p+Z*z*h,p+Z*(z+.054)*h,r*1.02)
    b.tube(slate,p+Z*h,p+Z*(h+.21*r),.24*r)
    b.tube(ochre,p+Z*(h+.18*r),p+Z*(h+.43*r),r*.121)

def freighter():
    b = Mesh()
    for x in (-1.9,-.64,.64,1.9):
        for s in (-1,1):
            tank(b,(x,s*.65,-1.35),.57,2.6)
        b.box(steel,(x,0,1.46),(1.24,2.84,.29))
    for z in (-1.51,1.65):
        for s in (-1,1):
            b.beam(ochre,(-2.6,1.35*s,z),(2.6,1.35*s,z),.145)
    for x in (-2.89,2.89):
        b.box(slate,(x,0,0),(.74,2.85,3.54))
        b.box(chalk,(x,0,1.36),(.85,3,.65))
    for s in (-1,1):
        for h in (-.66,.66):
            p = V((3.26,s*.7,h))
            b.tube(steel,p,p+.45*X,.32,.52)
            b.tube(ice,p+.45*X,p+.49*X,.39)
    ship = b.make('Tank tender')
    ship.scale = (.77,)*3
    travel(ship,(27,-1.1,1.6),(20,0,.2))

def greenhouse(b):
    for j in range(3):
        tank(b,(-7,j*3-5,0),1.34,6.2,blue)
        p = V((-7,j*3-5,6.64))
        b.path(teal,[p,p+Z, p+Z+4*X,p+4*X-5*Z],.14)
    for x in (-1,3.2,7.4):
        for i in range(7):
            y = i*2-6
            b.path(chalk,[V((x+2*cos(k*pi/14),y,2+2*sin(k*pi/14))) for k in range(15)],.07)
            for s in (-1,1):
                b.beam(steel,(x+2*s,y,0),(x+2*s,y,2),.098)
                b.box(teal,(x+s*.88,y,1),(1.32,1.95,.48))
                for j in range(10):
                    b.ball(mats['Leaves 3'],(x+s*U(.35,1.5),y+U(-.94,.94),1.44),(.26,.28,U(.34,.68)),8)
        for z in (0,2,4):
            for s in (-1,1):
                xx = x+(s*2 if z!=4 else 0)
                b.beam(ice if z==2 else steel,(xx,-6,z),(xx,6,z),.069)
    for j in range(3):
        p = V((-9,-9,.24+j*.34))
        b.path(ochre if j==1 else teal,[p,p+17*X,p+17*X+3*Y],.142)

def moon():
    b = Mesh()
    soil = surface('Ash',(.26,.245,.233),rough=.91)
    basalt = surface('Mare',(.118,.112,.108))
    t = soil.node_tree
    noise = t.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 3.1
    noise.inputs['Detail'].default_value = 4
    t.links.new(t.nodes.new('ShaderNodeTexCoord').outputs['Object'],noise.inputs[0])
    bump = t.nodes.new('ShaderNodeBump')
    t.links.new(noise.outputs[0],bump.inputs['Height'])
    bump.inputs['Distance'].default_value = .092
    t.links.new(bump.outputs[0],t.nodes.get('Principled BSDF').inputs['Normal'])
    b.box(soil,(0,0,-.6),(360,360,1.2))
    for j in range(155):
        a = j*tau/155
        r = U(49,128)
        b.ball(rng.choice([soil,basalt]),(r*cos(a),r*sin(a),-.4),(U(6,21),U(6,18),U(2,9)),8)
    for j in range(1500):
        x,y = U(-35,35),U(-22,39)
        if abs(x)<2 or max(abs(x),abs(y))<7:
            continue
        r = U(.05,.45)
        b.ball(rng.choice([soil,basalt]),(x,y,0),(r,.91*r,.67*r),6)
    if q.id=='D3':
        # Place Earth high above the far rim.
        planet(0,(-117,120,20),8.5)
        for i in range(5):
            b.tube(soil,(-12,11,1.14*i),(-12,11,1.14*(i+1)),13-i*1.78,12-i*1.78,n=19)
        vehicle = Mesh()
        for x in (-2,0,2):
            for s in (-1,1):
                p = V((x,s*1.47,.74))
                vehicle.tube(coal,p-.32*Y,p+.32*Y,.74)
                vehicle.tube(ochre,p-.34*Y,p+.34*Y,.43)
                vehicle.tube(slate,p-.36*Y,p+.36*Y,.23)
        vehicle.box(steel,(0,0,1.36),(6.5,2.71,.73))
        vehicle.box(ochre,(.6,0,2.17),(5.16,3.55,.99))
        vehicle.box(slate,(-2.57,0,2.11),(1.34,3.1,1.75))
        vehicle.box(blue,(-2.57,0,2.65),(1.39,3.18,.68))
        vehicle.box(chalk,(-2.57,0,3.1),(1.68,3.33,.19))
        for i in range(81):
            vehicle.ball(basalt,(U(-1.5,2.7),U(-1.46,1.46),U(2.54,2.86)),U(.21,.49),6)
        travel(vehicle.make('Hauler'),(6,-1,0),(4,-1,0))
        p = -5*X+Y
        for s in (-1,1):
            b.box(coal,p+s*Y*1.51+.57*Z,(5.88,1.14,1.14))
            for i in range(-3,4):
                a = p+s*Y*1.57+.57*Z+.77*i*X
                b.tube(steel,a-.55*Y,a+.55*Y,.368)
        b.box(ochre,p+Z*1.75,(4.79,3.61,1.35))
        b.box(blue,p+Z*2.98-X,(1.84,2.84,1.37))
        b.box(chalk,p+Z*3.74-X,(2.16,3,.23))
        elbow = p+X*2.3+Z*6.85
        end = p+X*4.95+Z*3.89
        b.beam(ochre,p+Z*2,elbow,.87,.65)
        b.beam(steel,p+Z*2+X,elbow+X*.5,.21)
        b.beam(ochre,elbow,end,.61,.44)
        b.ball(slate,elbow,.58)
        b.box(steel,end-Z*.58,(1.4,2.35,1.56))
        for k in range(-2,3):
            b.beam(ochre,end+X*.53+Y*k*.45-Z*1.22,end+X*.95+Y*k*.45-Z*1.74,.15)
    elif q.id=='D4':
        for i in range(-14,156,2):
            z = 1.1+.055*i
            b.box(slate,(0,i,z*.5),(3.3,1.44,z))
            b.box(steel,(0,i,z),(4.2,1.26,.24))
            for s in (-1,1):
                b.box(ochre,(s*1.46,i,z+.52),(.67,1.69,.97))
                b.box(steel,(s*1.46,i,z+1.06),(.46,1.17,.22))
        for s in (-1,1):
            b.beam(ice,(1.01*s,-15,1.13),(1.01*s,156,10.535),.121)
            b.beam(steel,(.65*s,-15,.59),(.65*s,156,9.995),.24)
        pod = Mesh()
        pod.box(chalk,O,(1.68,2.85,1.37))
        pod.box(fire,-1.45*Y,(1.44,.18,.93))
        for s in (-1,1):
            pod.tube(ice,-Y*1.5+X*.46*s,-Y*7+X*.46*s,.29,.018)
        pod = pod.make('Mass driver load')
        def shoot(t):
            y = -9+36*t*t+122*t**7
            pod.location = (0,y,2.28+.055*y)
        actions.append(shoot)
    else:
        for j in range(6):
            tank(b,(.82+2.28*(j%3),-2+3*(j//3),0),.91,4.73)
        b.tube(slate,(-3,0,0),(-3,0,5),2.74,2.25)
        b.tube(steel,(-3,0,5),(-3,0,6.3),2.25,1.11)
        for j in range(5):
            p = V((-3,0,.5+j*.86))
            b.tube(ochre if j%2 else fire,p,p+.24*Z,2.8-.091*j)
        b.tube(steel,(-3,0,6),(-3,0,7.65),.77)
        for i in range(3):
            x = .82+i*2.28
            b.path(teal,[(-3,0,6.9),(x,0,6.9),(x,-2,6.9),(x,-2,4.96)],.146)
        if q.id=='J3':
            for s in (-1,1):
                for j in range(4):
                    p = X*(8.3+4*j)*s+Y*5
                    b.box(steel,p+Z*2,(3.85,15,4))
                    b.box(blue,p+Z*2.44,(3.93,15.2,1.61))
                    for k in range(6):
                        b.box(chalk,p+Y*(k*2.5-6.25)+Z*4,(3.94,2.35,.37))
                    tank(b,p+5*Y+Z*4,1.45,4.5,ochre)
            for j in range(20):
                for k in range(3):
                    p = V((j*2-19,-6-k*3,1.05))
                    b.box(blue,p,(1.94,2.91,.13),X,Y*.92+Z*.39,Z*.92-Y*.39)
                    b.tube(steel,p-Z,p,.09)
    b.make('Lunar works')

def pad():
    actions.append(lambda t: setattr(cam,'rotation_euler', (Z*(9+16*t**1.55)-cam.location).to_track_quat('-Z','Y').to_euler()))
    obs['Distant stars'].hide_render = True
    t = S.world.node_tree
    bg = next(n for n in t.nodes if n.type=='BACKGROUND')
    t.links.remove(bg.inputs[0].links[0])
    bg.inputs[0].default_value = (.16,.38,.69,1)
    b = Mesh()
    b.box(slate,(0,0,-.5),(800,800,1))
    b.tube(steel,O,Z*1.2,7,n=12)
    b.tube(coal,Z*1.2,Z*1.36,4,n=12)
    for x in (-6,-4):
        for y in (-1,1):
            b.beam(ochre,(x,y,0),(x,y,19),.26)
            for j in range(9):
                z = j*2
                b.beam(steel,(x,y,z),(x,-y,z+2),.17)
                b.beam(chalk,(x,y,z),(-10-x,y,z+2),.18)
                b.box(slate,(-5,0,z),(2.49,2.49,.16))
    for i in range(18):
        x = U(-46,42)
        b.box(steel,(x,U(18,45),1),(5,8,U(2,5)))
    b.make('Gantry')
    b = Mesh()
    b.tube(chalk,Z*1.3,Z*10.7,2.25,1.51,n=8)
    b.tube(teal,Z*10.7,Z*12,1.51,1.82,n=8)
    b.tube(steel,Z*12,Z*13.8,1.82,n=8)
    b.tube(chalk,Z*13.8,Z*15.7,1.82,.44,n=8)
    b.ball(ochre,Z*15.7,.44)
    for j in range(4):
        p = X*cos(j*pi/2)*1.69+Y*sin(j*pi/2)*1.69
        b.tube(slate,p+Z*.2,p+Z*1.94,.79,.48)
        b.beam(ochre,p*1.39+Z*1.33,p*.97+Z*10.33,.32)
        b.tube(fire,p,p-Z*9,.66,.044)
        b.tube(ice,p,p-Z*4,.43,.03)
    ship = b.make('Four chamber lifter')
    actions.append(lambda t:setattr(ship.location,'z',1.71+15*t**1.55))
    for j in range(34):
        b = Mesh()
        b.ball(chalk,O,(U(.9,2.3),U(.9,1.62),U(.73,1.97)),12)
        cloud = b.make('Vapour')
        p = V((U(-9,9),U(-5,6),U(.22,1.8)))
        travel(cloud,p*.23,p*1.36)
        actions.append(lambda t,o=cloud:setattr(o,'scale',(.34+1.4*t,)*3))

def bake(shot):
    """Key the same evaluated state for playback without a Python handler."""
    scene,animate = build(shot)
    scene.render.fps = 12
    scene.frame_end = shot.frames(12)
    scene.render.filepath = f'//../frames/{shot.id}/'
    for collection in (bpy.data.collections['Interior'],bpy.data.collections['Exterior']):
        collection.hide_viewport = collection.hide_render
    properties = [(scene.view_settings,'exposure')]
    for o in scene.objects:
        properties.extend((o,k) for k in ('location','rotation_euler','scale','hide_render'))
        if o.type=='LIGHT':
            properties.append((o.data,'energy'))
    for m in mats:
        if m.node_tree:
            for node in m.node_tree.nodes:
                if node.type in ('BSDF_PRINCIPLED','EMISSION'):
                    socket = node.inputs['Strength' if node.type=='EMISSION' else 'Emission Strength']
                    properties.append((socket,'default_value'))
    values = [[] for _ in properties]
    for i in range(scene.frame_end):
        animate(i/(scene.frame_end-1))
        for (owner,key),samples in zip(properties,values):
            v = getattr(owner,key)
            samples.append(tuple(v) if key in ('location','rotation_euler','scale') else v)
    for (owner,key),samples in zip(properties,values):
        keys = ('hide_render','hide_viewport') if key=='hide_render' else (key,)
        for path in keys:
            if all(v==samples[0] for v in samples):
                setattr(owner,path,samples[0])
                continue
            for i,v in enumerate(samples,1):
                setattr(owner,path,v)
                owner.keyframe_insert(data_path=path,frame=i)
    # Strip the unused portions of the base kit from the standalone copy.
    for o in list(scene.objects):
        if o == scene.camera or o == axis:
            continue
        if o.type=='CAMERA' or all(c.hide_render for c in o.users_collection) or (
                o.hide_render and not o.animation_data and not o.children):
            bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.orphans_purge(do_recursive=True)
    scene.frame_set(1+scene.frame_end//2)

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--shot',nargs='+',choices=list(s.id for s in SHOTS))
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    dest = OUT/'scenes'
    dest.mkdir(parents=True,exist_ok=True)
    for shot in SHOTS:
        if args.shot and shot.id not in args.shot:
            continue
        bake(shot)
        bpy.ops.wm.save_as_mainfile(filepath=str(dest/(shot.id+'.blend')),compress=True)
