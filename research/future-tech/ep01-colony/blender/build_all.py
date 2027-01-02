"""Procedural sets for ep01. Builds in memory for render_shots.py.
Standalone: blender -b -P blender/build_all.py -- [--shot A01 ...]
saves editable 12 fps scenes under out/scenes. Animation is evaluated
by the same functions at arbitrary frame rates in render_shots.py.
"""
import argparse
from math import sin, cos, pi, tau, exp
from pathlib import Path
import os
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
            # Concurrent --part workers must never open a half-written base.
            tmp = base.with_name(f'.colony-{os.getpid()}.blend')
            sys.argv = ['build_scene.py','--','--out',str(tmp)]
            runpy.run_path(str(HERE/'build_scene.py'))
            tmp.replace(base)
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
    import look
    look.finish(S,mats,planets)
    if inside:
        city()
    elif q.scene=='orbit':
        orbit()
    else:
        globals()[q.scene]()
    look.label_cards(q,cam,object3d,surface,Mesh)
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
            actions.append(lambda t:setattr(S.view_settings,'exposure',-2*smooth((t-.88)/.12)))
    if a=='mirrors':
        release_stays()
        actions.append(lambda t:tilt(smooth(t*1.6)))
    elif a=='spin':
        spin_ticks()
    elif a=='profile':
        dimension((-16,-4,4.5),(16,-4,4.5),Z)
        dimension((-17,-4,-3.2),(-17,-4,3.2),X)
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
    if q.animation not in ('enter','lake','inverted','river','slope','up'):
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
    if a in ('window','moving','earthview'):
        view_sun(a)
        return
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
                    abs(n.inputs['Color'].default_value[0]-.55)<.001):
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
    if a in ('launch','escape'):
        a = 'launch arcs'
    for o in wings:
        o.hide_render = a not in ('reflect','freight')
    hull.hide_render = a not in ('radii','radiation','reflect','freight')
    if a=='radii':
        other = hull.copy()
        S.collection.objects.link(other)
        other.parent = None
        other.scale = (1,.32,.32)
        other.location.z = 4
        axis.location.z = -2.8
        actions.append(lambda t:setattr(other.rotation_euler,'x',t*tau*(q.end-q.start)/14))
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
        if q.id=='J04':
            hull.hide_render = True
            for o in wings:
                o.hide_render = True
            planet(1,(18,8,0),6)
        freighter()
        return
    if b.v:
        b.make('Orbital paths')

def section():
    b = Mesh()
    cut = q.animation=='cut'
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
    if q.animation in ('strips','ribbon','area'):
        width = tau*3.2/6
        for i in range(6):
            y = (i-2.5)*(width+(.5 if q.animation=='strips' else 0))
            for j in range(32):
                x = j-15.5
                b.box(blue if i%2 else rng.choice([teal,teal,slate]),(x,y,0),(.987,width-.06,.19))
                if i%2==0 or q.animation=='area':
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
        if q.animation=='shield':
            for i in range(-4,5):
                arrow(b,fire,(i+.66,0,3.55),(i,0,.97),.04)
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
    if q.animation=='frame':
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
        if q.animation=='cable':
            b = Mesh()
            for j in range(10):
                v = radial(tau*j/10)
                arrow(b,ice,v*4.8,v*3.5,.06)
            b.make('Clamping force',axis)
            return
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
    body.scale = (.55,)*3
    travel(body,(-.48,.54,1.6),(-.12,.71,1.91))
    if q.animation=='float':
        # Enlarge the bone and muscle as separate schematic specimens.
        diagram = Mesh()
        ivory = surface('Bone ivory',(.91,.78,.59),1.3)
        muscle = surface('Muscle',(.98,.15,.033),1.3)
        for s in (-1,1):
            p = X*1.31+Z*1.76+s*.72*Z-Y*.27
            diagram.ball(ivory,p+X*.09,.143)
            diagram.ball(ivory,p-X*.09,.143)
        diagram.tube(ivory,(1.31,-.27,1.01),(1.31,-.27,2.51),.094)
        diagram.ball(muscle,(1.75,-.27,1.76),(.21,.18,.71))
        arrow(diagram,fire,(2.3,-.3,2.45),(2.3,-.3,1.12),.036)
        diagram.make('Bone and muscle')
    actions.append(lambda t:setattr(body,'rotation_euler',(.25,.42+t*.41,-.28)))
    for i in range(5):
        if q.animation=='float' and i in (1,2):
            continue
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
    if a=='axis':
        base.location = (-8.0024,0,0)
        doll(b,-Z*.93,'drift')
        b.make('Free fall',base).rotation_euler.y = .75
        return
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
        travel(base,(-8.002,0,-.245),(-7.982,0,-.245))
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
        arrow(b,fire,(.6,0,1.8),(.6,0,0),.045)
    elif a=='run':
        runners(base)
    elif a=='ball':
        doll(b,X*-3.04,'throw')
        doll(b,X*3.03)
        def curve(t):
            return V((-2.3+4.9*t,.88*t*t,1.62+5.3*t*(1-t)-.6*t))
        for k in range(16):
            v = V((-2.3+4.9*k/16,0,.019))
            b.beam(teal,v,v+X*.15,.033)
        b.path(ochre,[V((curve(i/36).x,curve(i/36).y,.023)) for i in range(37)],.026)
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
        if a in ('sealed','monitor'):
            canopy(b,base)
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
    bump.inputs['Distance'].default_value = .24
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
    if q.animation=='quarry':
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
    elif q.animation in ('rail','coils','launchrail','longrail'):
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
        pod.box(slate,-1.45*Y,(1.44,.18,.93))
        for i in range(28):
            pod.ball(basalt,(U(-.58,.58),U(-1,1),.67),U(.09,.29),7)
        for s in (-1,1):
            pod.box(ochre,X*.73*s,(.17,2.93,1.58))
            pod.box(ice,X*.88*s,(.058,2.69,.12))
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
        if q.animation=='factory':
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
    if q.id=='D07':
        for i in range(12):
            z = 1.81+i*.69
            b.tube(ochre if i%3 else brass,Z*z,Z*(z+.58),2.47-.071*z,2.43-.071*z,n=40)
        for z in (1.69,10.13):
            b.beam(ice,(2.42,0,z),(4.14,0,z),.087)
        b.beam(ice,(4,0,1.69),(4,0,10.13),.084)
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
    for font in bpy.data.fonts:
        if font.filepath and not font.packed_file and Path(font.filepath).is_file():
            font.pack()
    scene.frame_set(1+scene.frame_end//2)


def arrow(b,m,start,end,r=.048):
    p,v = V(start),V(end)-V(start)
    shoulder = p+v.normalized()*max(v.length*.56,v.length-6*r)
    b.tube(m,p,shoulder,r,n=10)
    b.tube(m,shoulder,end,2.8*r,.001,n=14)

def arc(b,m,p,r,start=0,end=tau,w=.033,u=X,v=Z,head=False):
    pts = [V(p)+r*(u*cos(a)+v*sin(a)) for a in [start+(end-start)*i/72 for i in range(73)]]
    b.path(m,pts[:-4] if head else pts,w)
    if head:
        arrow(b,m,pts[-5],pts[-1],w*1.55)

def dimension(start,end,d):
    b = Mesh()
    p,v = V(start),V(end)
    r = min(.045,(v-p).length*.008)
    for x in (p,v):
        b.tube(ice,x-d*10*r,x+d*10*r,r)
        arrow(b,ice,(p+v)*.5,x,r)
    b.make('Dimension')

def spin_ticks():
    b = Mesh()
    for i in range(60):
        d = radial(i*tau/60)
        b.beam(chalk,18*X+d*3.7,18*X+d*(4.08 if i%5==0 else 3.87),.047)
    arc(b,ice,18*X,4.4,.1,4,.052,Y,Z,True)
    b.make('Fixed scale')
    b = Mesh()
    b.ball(fire,(18.4,0,4),.23)
    b.make('Rotation index',axis)

def view_sun(a):
    for o in wings:
        o.hide_render = True
    p = V(q.eye)
    d = (V(q.aim)-p).normalized()
    # Place the reflected solar image just beyond the transparent lattice.
    sun = Mesh()
    sun.ball(surface('Sun disc',(1,.76,.41),65),O,.45)
    o = sun.make('Solar image')
    pos = p+11*d+Z*.24
    travel(o,pos-Y*(1.7 if a=='moving' else .63),pos+Y*(1.7 if a=='moving' else -.55))
    if a=='earthview':
        for obj in obs:
            if obj.name.startswith('Cloud layer'):
                obj.hide_render = True
        planet(0,p+17*d+Y*1.72,1.31)

def runners(base):
    for s in (-1,1):
        root = object3d('Runner',parent=base)
        root.rotation_euler.z = -s*pi/2
        travel(root,(-5*s,s*1.65,0),(1.2*s,s*1.65,0))
        b = Mesh()
        b.ball(chalk,(0,.11,1.63),(.14,.15,.18))
        b.tube(teal if s<0 else ochre,(0,0,.84),(0,.1,1.43),.14,.22)
        b.make('Vest',root)
        for k in (-1,1):
            for leg in (True,False):
                b = Mesh()
                a = -Z*(.44 if leg else .34)
                foot = 1.83*a+Y*(-.2 if leg else .27)
                b.tube(chalk,O,a,.082,.067)
                b.ball(slate,a,.075)
                b.tube(chalk,a,foot,.071,.048)
                b.ball(ochre,foot,(.082,.12,.059))
                limb = b.make('Stride',root)
                limb.location = (.13*k if leg else .22*k,0 if leg else .1,.88 if leg else 1.36)
                actions.append(lambda t,o=limb,k=k,leg=leg:setattr(o.rotation_euler,'x',
                               k*(.59 if leg else -.59)*sin(t*tau*5)))
        b = Mesh()
        arrow(b,fire if s>0 else ice,(0,0,3.9 if s>0 else 3),(0,0,2),.063)
        b.make('Weight',root)
    b = Mesh()
    arrow(b,fire,(-4,3,.08),(4,3,.08),.09)
    b.make('Spin direction',base)

def canopy(b,base):
    glaze = surface('Greenhouse film',(.04,.49,.65),1)
    t = glaze.node_tree
    mix = t.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = .12
    t.links.new(t.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
    t.links.new(t.nodes.get('Emission').outputs[0],mix.inputs[2])
    t.links.new(mix.outputs[0],t.nodes.get('Material Output').inputs[0])
    for x in (-1,3.2,7.4):
        for i in range(16):
            def point(k,y):
                return V((x+2*cos(k*pi/16),y,2+2*sin(k*pi/16)))
            b.panel(glaze,point(i,-6),point(i,6),point(i+1,6),point(i+1,-6))
            for y in (-6,6):
                b.panel(glaze,point(i,y),point(i+1,y),(x,y,2))
        for y in (-6,6):
            b.panel(glaze,(x-2,y,0),(x+2,y,0),(x+2,y,2),(x-2,y,2))
        for sign in (-1,1):
            b.box(glaze,(x+2*sign,0,1),(.012,12,2))
    b.box(slate,(0,-7,2.7),(4.5,.32,2.14))
    for i in range(12):
        p = V((-1.91+i*.34,-7.21,2))
        b.beam(ice if i<7 else fire,p,p+Z*(1.44-.096*i if q.animation=='sealed' else U(.21,1.48)),.15)

def shuttle():
    b = Mesh()
    b.ball(chalk,O,(.88,1.68,.85))
    b.ball(blue,(0,.94,.32),(.79,.78,.55))
    for s in (-1,1):
        p = X*s*.81
        b.tube(ochre,p-1.3*Y,p+Y,.36,.29)
        b.tube(slate,p-1.63*Y,p-1.3*Y,.34,.27)
        b.ball(ice,p-Y*1.62,.16)
    return b.make('Crossing boat')

def pair():
    a = q.animation
    visible(hull,*wings)
    other = object3d('Counter rotor')
    for o in (hull,*wings):
        twin = o.copy()
        S.collection.objects.link(twin)
        twin.parent = other
    sep = 14.5
    # The two open mirror envelopes clear one another at all phases.
    axis.location.y,other.location.y = -sep,sep
    actions.append(lambda t:setattr(other.rotation_euler,'x',-axis.rotation_euler.x))
    b = Mesh()
    if a in ('counter','twin'):
        for s in (-1,1):
            arc(b,fire if s==1 else ice,(18,sep*s,0),5.6,2,2-s*4.8,.105,Y,Z,True)
    if a=='sunward':
        for s in (-1,1):
            for z in (-3,0,3):
                arrow(b,fire,(32,s*sep,z),(18,s*sep,z),.12)
        b.ball(surface('Solar limb',(1,.6,.28),35),(34,0,0),3)
    if a in ('ferry','tangent'):
        ship = shuttle()
        def route(t):
            return V((18+2*sin(pi*t),sep*(1.66*t-.83),-3.2+6.4*t*t))
        actions.append(lambda t:setattr(ship,'location',route(t)))
        for j in range(36):
            b.ball(ice,route(j/36),.075,8)
        if a=='tangent':
            arrow(b,fire,(18,-sep,-3.2),(18,-3,-3.2),.091)
    b.make('Orientation and trajectory')

def thermal():
    visible(hull)
    b = Mesh()
    if q.animation=='heat':
        visible(*wings)
        for j in range(-14,15,2):
            b.band(fire,j,j+.051,3.61,.047,-2.61,-.23)
            arrow(b,fire,(j,-3,2),(j,-3,4+1.5*cos(j*.35)),.074)
        b.make('Heat in the shell',axis)
        return
    for sign in (-1,1):
        for i in range(14):
            p = X*(i*1.85-12)+sign*Z*3.15
            b.beam(steel,p,p+sign*Z*6.4,.18)
            for j in range(7):
                v = p+sign*(.59+j*.87)*Z
                b.box(blue,v,(1.76,.22,.82))
                for k in range(4):
                    b.box(ochre if j<2 else teal,v+Z*(k-.5)*.13-Y*.126,(1.61,.03,.056))
    fins = b.make('Radiator wings',axis)
    if q.animation=='radiator':
        actions.append(lambda t:setattr(fins,'scale',(1,1,.34+.66*smooth(1.5*t))))
    b = Mesh()
    for x in range(-12,13,3):
        pts = [V((x+.32*sin(.58*i),0,9.56+i*.108)) for i in range(40)]
        b.path(fire,pts,.055)
        arrow(b,fire,pts[-1],pts[-1]+1.17*Z,.099)
        if q.animation=='budget':
            arrow(b,ice,(x,-5,-10),(x,-3,-2),.076)
    rays = b.make('Radiative exchange',axis)
    if q.animation=='radiator':
        actions.append(lambda t:setattr(rays,'hide_render',t<.67))

def wheel(b,center,r,segments=48):
    for i in range(segments):
        a = tau*i/segments
        v = X*cos(a)+Z*sin(a)
        b.box((teal if (i*6//segments)%2 else blue),center+r*v,(r*.11,r*.39,r*6.12/segments),v,Y,v.cross(Y))
        if i%4==0:
            b.box(chalk,center+r*v,(r*.14,r*.42,.043),v,Y,v.cross(Y))
    arc(b,ice,center-Y*r*.21,r*.946,w=r*.011)
    arc(b,steel,center-Y*r*.21,r*1.06,w=r*.018)

def marker(p,r,seconds):
    b = Mesh()
    b.ball(fire,X*r,.16)
    b.beam(ochre,X*(r-.42),X*(r+.42),.12)
    obj = b.make('Period marker')
    obj.location = p
    actions.append(lambda t:setattr(obj.rotation_euler,'y',-tau*t*(q.end-q.start)/seconds))

def gravity_diagram(b,a):
    if a in ('compare','comfort'):
        for s,r,period in [(-1,3.12,PERIOD),(1,1.56,14)]:
            if a=='comfort':
                r,period = 2.46,60 if s==-1 else 30
            p = X*4*s
            wheel(b,p,r)
            marker(p,r,period)
            arc(b,ice if s<0 else fire,p,r*.72,.1,2.1 if s<0 else 5.6,.062,head=True)
        return
    if a=='bucket':
        arc(b,teal,O,3.09)
        b.ball(brass,O,.26)
        b = Mesh()
        b.beam(chalk,O,Z*2.4,.08)
        for s in (-1,1):
            b.beam(brass,2.3*Z,s*.82*X+3*Z,.064)
        b.tube(steel,Z*2.84,Z*3.96,.96,.71)
        b.tube(blue,Z*3.94,Z*4.08,.74)
        b.tube(ochre,Z*2.81,Z*2.91,1)
        b.tube(teal,Z*3.21-Y*.18,Z*3.88-Y*.18,.89,.74)
        b.tube(ice,Z*3.2-Y*.18,Z*3.26-Y*.18,.89)
        arrow(b,fire,(1.4,0,2.4),(1.4,0,3.95),.062)
        obj = b.make('Bucket and water')
        actions.append(lambda t:setattr(obj.rotation_euler,'y',tau*(t-.5)))
        return
    wheel(b,O,3.51)
    if a in ('height','center'):
        if a=='center':
            for i in range(12):
                v = X*cos(i*tau/12)+Z*sin(i*tau/12)
                arrow(b,ice,v*1.35,v*2.7,.043)
            b.ball(fire,O,.14)
            arc(b,ice,O,.52)
            return
        for j in range(4):
            x = (j+1)*.74
            for s in (-1,1):
                arrow(b,ice if j<3 else fire,(s*x,0,.73),(s*x,0,.73-x*.79),.055)
        b.ball(fire,O,.19)
        arc(b,ice,O,.42)
        b.beam(chalk,(-3.3,0,0),(3.3,0,0),.026)
        return
    if a=='speed':
        arrow(b,fire,(-4,-1,2.45),(4,-1,2.45),.085)
        arrow(b,ice,(-4,-1,.28),(0,-1,.28),.085)
        b.box(chalk,(-1,-1,-.39),(2.97,.58,.57))
        b.tube(chalk,(.46,-1,-.39),(1.36,-1,-.51),.34,.12)
        for i in range(8):
            b.box(blue,(-2.28+.35*i,-1.31,-.36),(.243,.04,.23))
    elif a in ('balloon','force','centrifugal','tension'):
        for i in range(12):
            v = X*cos(i*tau/12)+Z*sin(i*tau/12)
            if a=='tension':
                arrow(b,fire,3.51*v-Y,3.51*v-Y+v.cross(Y)*1.26,.055)
            else:
                lo,hi = (1.58,3.19) if a=='balloon' else (2.92,4.32)
                arrow(b,ice if a=='balloon' else fire,lo*v-Y,hi*v-Y,.052)
        if a!='balloon':
            marker(O,3.57,PERIOD)
            arc(b,ice,O,2.39,.11,4.26,.059,head=True)
    else:
        marker(O,3.51,14)
        arc(b,fire,O,2.63,.32,5.7,.08,head=True)
        dimension((-3.5,-1,0),(3.5,-1,0),Z)

def scale_diagram(b,a):
    if a=='fuji':
        wheel(b,X*3.6,3.2)
        x0 = -3.83
        for j in range(40):
            def flank(i):
                x = (i-20)/20
                return V((x0+4.1*x,0,-3.2+6.4/1.7*min(1,1.15*(1-abs(x))**1.68)))
            p,v = flank(j),flank(j+1)
            b.panel(slate if j<20 else steel,p,v,(v.x,0,-3.21),(p.x,0,-3.21))
            if 14<=j<=25:
                b.panel(chalk,p-Y*.02,v-Y*.02,v-Y*.02-Z*.46,p-Y*.02-Z*.46)
        dimension((.52,0,-3.2),(.52,0,3.2),X)
    if a=='train':
        b.tube(slate,(-7,0,1.32),(7,0,1.32),1.4,n=64)
        for i in range(35):
            x = -.4*i+6.8
            b.tube(steel if i%4 else brass,(x,0,1.32),(x+.05,0,1.32),1.44)
            b.box(blue,(x,-1.4,1.32),(.35,.15,.82))
        dimension((-7,0,3.35),(7,0,3.35),Z)
        b.beam(ice,(-6.56,0,-1.69),(6.56,0,-1.69),.074)
        for s in (-1,1):
            for j in range(12):
                h = U(.42,1.49)
                b.box(teal if j%3 else steel,(s*(4.31+j*.25),.51,-1.6+h*.5),(.22,.6,h))
            b.ball(fire,(s*6.56,-.41,-1.69),.23)
    if a in ('tower','load','mountain'):
        b.box(slate,(0,0,-2.08),(11,4,.58))
        b.box(teal,(0,0,-1.78),(11,4,.18))
        if a=='mountain':
            stone = surface('Ridge',(.28,.33,.31))
            pine = surface('Timber line',(.08,.33,.14))
            def ridge(i,j):
                az = tau*j/42
                level = i/16
                r = 5.25*(1-level)**.82*(1+.09*cos(5*az)+.043*sin(9*az))
                return V((r*cos(az),r*.39*sin(az),-1.64+4.84*level+.19*sin(az*7)*(1-level)))
            for i in range(16):
                for j in range(42):
                    m = chalk if i>=14 else stone if i>9 else pine
                    b.panel(m,ridge(i,j),ridge(i,j+1),ridge(i+1,j+1),ridge(i+1,j))
            b.path(brass,[ridge(i,26+2*sin(i*1.22))+Z*.058 for i in range(16)],.054)
            for i in range(4):
                p = V((-4.81+1.35*i,-1.81,-1.22+i*1.28))
                arrow(b,fire,p+Z*(2.56-i*.56),p,.073)
            return
        for j in range(34):
            x,y = U(-5,5),U(-.47,1.76)
            h = U(.14,1.61)
            b.box(chalk if j%2 else steel,(x,y,-1.68+h/2),(.44,.46,h))
        if a=='tower':
            for j in range(15):
                b.box(steel,(0,0,-1.56+.32*j),(1.32,1.44,.32))
                b.box(blue,(0,0,-1.48+.32*j),(1.37,1.5,.19))
            dimension((-1.17,-1,-1.69),(-1.17,-1,3.06),X)
            for x,h in [(2,2.7),(3.59,3)]:
                arrow(b,ice if x==2 else fire,(x,-2,h-1.3),(x,-2,-1.3),.109)
            b.beam(ice,(.68,-1,3.06),(2,-1,3.06),.034)
            b.beam(ice,(2,-1,3.06),(2,-2,1.59),.034)
        else:
            b.box(blue,(0,-1.33,-1.52),(10,1.16,.36))
            for x in (-3,0,3):
                arrow(b,fire,(x,-2,2.56),(x,-2,-1.28),.094)
    if a in ('triangle','distance','balance'):
        p,v,k = V((-4.3,0,-2.24)),V((4.3,0,-2.24)),V((0,5.1,3.18))
        planet(0,p,1.43)
        planet(1,v,.71)
        b.beam(slate,p,v,.048)
        for start in (p,v):
            for j in range(21):
                b.beam(fire if a=='distance' else ice,start.lerp(k,j/21),start.lerp(k,(j+.67)/21),.048)
        axis.location = k
        axis.scale = (.069,)*3
        if a=='balance':
            axis.rotation_euler.y = -.23
            for i in range(3):
                arc(b,teal,k,1.68+i*.36,-.65,2.59,.018)
        visible(hull,*wings)
        arc(b,fire,k,1.41)
    if a=='gravity':
        for i,s in enumerate((-1,1)):
            planet(i,(s*3.69,0,-1.2),2.27 if i==0 else 1.13)
            p = V((s*3.69,-2.5,3.6))
            arrow(b,ice if i else fire,p,p-Z*(.54 if i else 3.24),.08)
    if a=='column':
        planet(0,(0,0,-11.66),11)
        for j in range(22):
            b.box(blue if j%4 else teal,(0,0,-1.21+j*.2),(2,2,.181))
        for x in (-1.8,1.8):
            arrow(b,fire,(x,0,3.4),(x,0,-.42),.084)

def station(b,p):
    b.tube(steel,p-X*3,p+X*3,.53)
    for i in range(-3,4):
        b.tube(chalk,p+X*(i*.76-.3),p+X*(i*.76+.3),.62)
        for s in (-1,1):
            if i%2:
                c = p+X*i*.76+s*Z*1.81
                b.beam(brass,p+X*i*.76,c,.17)
                for k in range(8):
                    b.box(blue,c+Z*(k-3.5)*.21,(1.24,.16,.188))
                    b.beam(steel,c+Z*(k-3.5)*.21-X*.6,c+Z*(k-3.5)*.21+X*.6,.03)
    b.tube(ochre,p-Y*.47,p-Y*1.26,.5)
    b.tube(blue,p-Y*1.26,p-Y*1.51,.44)

def station_diagram(b,a):
    station(b,O if a=='reuse' else -3.62*X)
    if a=='station':
        visible(hull)
        axis.location.x = 3.92
        axis.scale = (.182,)*3
        axis.rotation_euler.y = -.47
        for j in range(6):
            arc(b,ice,(3.93,0,.07),.73+j*.29,pi*.06,pi*.65,.017)
    if a=='delivery':
        ship = shuttle()
        ship.rotation_euler.z = pi/2
        travel(ship,(6,0,0),(1.1,0,0))
        planet(0,(5,8,-4),4.42)
    if a=='reuse':
        arc(b,ice,O,3.86,.1,tau-.026,.063,head=True)
        marker(O,3.86,q.end-q.start)

def walls(b,a):
    if a in ('loads','pressure','plate','heavier'):
        for x in ([-3,3] if a=='heavier' else [0]):
            h = 1.44 if a=='plate' or x==3 else .47
            width = 4.2 if x else 9
            b.box(steel,(x,0,-1.22-h*.5),(width,4,h))
            for j in range(11):
                b.box(slate,(x+(j-5)*width/11,0,-1.21),(width/11-.041,3.95,.04))
            for i in range(4):
                b.box(brass,(x-width/2+.39+i*(width-.78)/3,-2,-1.22-h*.5),(.13,.06,h))
            if a=='plate':
                dimension((5,0,-2.66),(5,0,-1.22),X)
            elif a=='heavier':
                arrow(b,fire,(x,0,1+h*1.55),(x,0,-1),.109)
            elif a=='pressure':
                b.box(teal,(0,0,-1.13),(3.96,3.96,.096))
                for i in (-1.41,0,1.41):
                    for j in (-1.41,0,1.41):
                        arrow(b,ice,(i,j,2.6),(i,j,-1),.071)
            else:
                for i,m in enumerate((ice,fire,brass)):
                    p = X*(i-1)*3
                    arrow(b,m,p+Z*2.3,p-Z*1.1,.16)
                    if i==0:
                        for j in range(23):
                            b.ball(m,p+V((U(-1,1),0,U(2.5,3.54))),.062)
                    if i==1:
                        arc(b,m,p+Z*2.94,.63,0,5,.054,head=True)
                    if i==2:
                        for j in range(4):
                            b.box(chalk,p+X*(j-1.5)*.42+Z*2.91,(.36,.52,U(.66,1.33)))
        return
    if a in ('glass','panes','crack'):
        n = 1 if a=='glass' else 7
        for j in range(n):
            for k in range(1 if n==1 else 4):
                w,h = 10.5/n,6 if n==1 else 1.5
                p = X*(j-3)*1.5+Z*(k-1.5)*1.5 if n>1 else O
                b.box(steel,p,(w,.29,h))
                b.box(blue if (k+j)%2 else teal,p-Y*.11,(w-.1,.12,h-.1))
                b.beam(ice,p-Y*.18-X*(w*.5-.1)-Z*(h*.5-.11),p-Y*.18+X*(w*.5-.1)-Z*(h*.5-.11),.022)
        if a=='glass':
            for s in (-1,1):
                arrow(b,fire,(3*s,-1,0),(6.66*s,-1,0),.13)
        if a=='crack':
            p = V((0,-.24,.73))
            for j in range(9):
                v = X*cos(j*.7)+Z*sin(j*.7)
                b.path(fire,[p,p+v*.31,p+v*.4+X*.13,p+v*.69],.025)
                b.tube(ice,p,p+V((U(-2,2),-3,U(.34,2.39))),.025,.005)
        return
    for z,h in ((.27,.14),(-2.08,.74)):
        for j in range(9):
            if a=='repair' and j==4 and z>0:
                continue
            b.box(steel if z>0 else slate,((j-4)*1.25,0,z),(1.23,3,h))
    if a=='repair':
        arc(b,fire,(0,0,.42),.87,u=X,v=Y,w=.064)
        patch = Mesh()
        patch.box(ochre,O,(1.65,3,.21))
        travel(patch.make('Repair plate'),(4,0,2.7),(0,0,.49))
        return
    rock = Mesh()
    rock.ball(steel,O,(.34,.26,.32),7)
    rock.tube(fire,O,(-1.6,0,3),.19,.002)
    o = rock.make('Micrometeoroid')
    def flight(t):
        u = min(1,t*(3 if a=='double' else 1.33 if a=='impact' else .88))
        o.location = (-2+2*u,0,4-3.63*u)
        o.hide_render = u>=1
    actions.append(flight)
    if a=='double':
        for j in range(27):
            end = V((U(-3,3),U(-1,1),-1.66))
            frag = Mesh()
            frag.ball(fire,O,U(.04,.114),6)
            frag.tube(ochre,O,-.28*end,.042,.006)
            part = frag.make('Fragment')
            def scatter(t,o=part,end=end):
                o.hide_render = t<1/3
                o.location = (Z*.25).lerp(end,smooth((t-.333)*3.36))
            actions.append(scatter)

def resource_diagram(b,a):
    if a=='source':
        planet(0,(-5,1,0),2.7)
        ship = shuttle()
        ship.rotation_euler.z = -pi/2
        travel(ship,(-1,0,.41),(2,0,.09))
        for i in range(55):
            p = V((U(3.9,6.84),U(.5,4),U(-2.92,3.11)))
            b.ball(slate if i%2 else steel,p,U(.079,.68),7)
        return
    if a=='ore':
        for i in range(130):
            p = V((U(-1,1),U(-1,1),U(-1,1))).normalized()*U(1.36,2.11)-X*3.9
            b.ball(rng.choice((slate,steel,coal)),p,U(.39,.81),7)
        for j,m in enumerate((brass,steel,chalk,ice)):
            p = V((3.56,0,j*1.43-2.12))
            arrow(b,m,(-1,0,0),p-X*1.36,.061)
            for k in range(5):
                if j==3:
                    b.ball(m,p+k*.56*X,.21)
                else:
                    b.box(m,p+k*.56*X,(.5,1.1,.92))
        return
    # Equal heights give volume fractions proportional to the sector angle.
    # At half pressure 20% oxygen + 30% other gases remain.
    for i,m in enumerate((ochre,blue)):
        lo,hi = (-pi*.53,-pi*.13) if i==0 else (-pi*.13,pi*1.47)
        sector = Mesh()
        for j in range(80):
            v,w = [3.66*(X*cos(theta)+Y*sin(theta)) for theta in
                   [lo+(hi-lo)*k/80 for k in (j,j+1)]]
            sector.panel(m,O,w,v)
            sector.panel(m,1.61*Z,v+1.61*Z,w+1.61*Z)
            sector.panel(m,v,w,w+1.61*Z,v+1.61*Z)
            sector.beam(fire if not i else ice,v+1.61*Z,w+1.61*Z,.043)
            if j in (0,79):
                d = v if j==0 else w
                sector.panel(m,O,d,d+1.61*Z,1.61*Z)
        o = sector.make('Oxygen' if i==0 else 'Nitrogen and trace gases')
        o.location = -Z*.85
        if i==0:
            travel(o,-Z*.85,X*.63-Y*.98+Z*.14 if a=='pie' else X*.16-Y*.24-Z*.85)
        elif a=='half':
            actions.append(lambda t,o=o:setattr(o.scale,'z',1-.625*smooth(t*1.68)))

def circuit(b,a):
    if a=='breath':
        b.tube(teal,(3,0,-2),(3,0,1.62),.15)
        for j in range(7):
            p = V((3,0,-1.24+j*.45))
            s = 1 if j%2 else -1
            b.ball(teal if j%3 else brass,p+.69*s*X,(.81,.27,.31))
            b.beam(chalk,p,p+X*s,.042)
        doll(b,V((-3.23,0,-1)))
        b.tube(steel,(-3.23,0,-1.38),(-3.23,0,-1.03),1.25)
    else:
        for s in (-1,1):
            p = V((3.37*s,0,-1.79))
            tank(b,p,.94,3.68,teal if s==1 else ochre)
            for x in (-1,1):
                b.path(steel,[p+X*x*.92+Z*.31,p+X*x*1.28+Z*.31,p+X*x*1.28+Z*3.41,p+X*x*.79+Z*3.41],.11)
        for j in range(7):
            b.tube(teal if j%2 else steel,(-1.4+j*.4,0,0),(-1.03+j*.4,0,0),.88-.05*j)
        b.tube(blue,(-2.5,0,0),(2.5,0,0),.32)
    for i,m in enumerate((ice,fire)):
        s = 1 if i==0 else -1
        def flow(u,s=s):
            return V((s*4.28*cos(pi*u),0,s*(1.14+1.99*sin(pi*u))))
        b.path(teal if i==0 else ochre,[flow(j/48) for j in range(49)],.061)
        arrow(b,m,flow(.4),flow(.55),.087)
        for k in range(4):
            dot = Mesh()
            dot.ball(m,O,.14)
            o = dot.make('Recirculation')
            actions.append(lambda t,f=flow,o=o,k=k:setattr(o,'location',f((t+k/4)%1)))

def checklist(b):
    if q.id=='J13':
        # Time, engineering and capital.
        arc(b,ice,O,2.09,w=.061)
        for j in range(12):
            v = X*cos(j*pi/6)+Z*sin(j*pi/6)
            b.beam(steel,v*1.59,v*1.92,.081)
        b.beam(chalk,O,Z*1.26,.15)
        b.beam(fire,O,X*.93-.52*Z,.11)
        b.ball(brass,O,.2)
        for j in range(9):
            p = V((5,0,j*.33-1.6))
            b.tube(brass,p,p+.29*Z,1.35)
            arc(b,ochre,p+.21*Z,1.36,w=.029,u=X,v=Y)
        p = V((-5,0,0))
        arc(b,steel,p,1.44,w=.39)
        for i in range(10):
            d = X*cos(i*tau/10)+Z*sin(i*tau/10)
            b.box(teal,p+d*1.91,(.61,.7,.53),d,Y,d.cross(Y))
        return
    axis.scale = (.192,)*3
    visible(hull,*wings)
    arc(b,teal,O,3.54,w=.031)
    for i in range(6):
        p = 4.75*cos(i*pi/3)*X+3.11*sin(i*pi/3)*Z
        arc(b,ice,p,1.03,w=.029)
        if i==0:
            arc(b,fire,p,.68,0,5,.036,head=True)
        elif i==1:
            for j in range(12):
                b.ball(steel,p+V((U(-.44,.44),0,U(-.42,.42))),.28,6)
        elif i in (2,5):
            for j in range(4):
                b.box([steel,slate,brass,blue][j],p+Z*(j-1.5)*.31,(1.16,.88,.23))
        elif i==3:
            tank(b,p-Z*.72,.54,1.36)
        else:
            b.ball(fire,p,.34)
            for j in range(8):
                d = X*cos(j*pi/4)+Z*sin(j*pi/4)
                b.beam(fire,p+d*.47,p+d*.81,.068)

def graphic():
    a,b = q.animation,Mesh()
    if a in ('compare','comfort','force','bucket','speed','height','center','small','balloon','centrifugal','tension'):
        gravity_diagram(b,a)
    elif a in ('fuji','train','tower','load','mountain','triangle','distance','balance','gravity','column'):
        scale_diagram(b,a)
    elif a in ('station','reuse','delivery'):
        station_diagram(b,a)
    elif a in ('source','ore','pie','nitrogen','half'):
        resource_diagram(b,a)
    elif a in ('water','breath'):
        circuit(b,a)
    elif a=='checklist':
        checklist(b)
    else:
        walls(b,a)
    if b.v:
        b.make(a)

def processing():
    a = q.animation
    b = Mesh()
    collector = a=='catcher'
    # Parabolic dish, axis +X, focus at x = -4 + f.
    f = 2.48
    def dish(r,theta):
        return X*(-4+r*r/(4*f))+r*radial(theta)
    for i in range(36):
        lo,hi = i*tau/36,(i+.978)*tau/36
        for j in range(8):
            r = .53+.41*j
            b.panel(steel if collector else mats['Silvered foil '+str((i+j)%3)],
                    dish(r,lo),dish(r,hi),dish(r+.395,hi),dish(r+.395,lo))
        b.beam(brass,dish(.52,lo),dish(3.81,lo),.033)
        if i%6==0:
            p = dish(3.62,lo)
            if not collector:
                b.path(fire,[p+12*X,p,-1.52*X],.023)
            else:
                b.beam(ice,p,dish(3.62,lo+tau/6),.052)
    b.tube(slate,-5.3*X,-3.6*X,1.31,.68)
    for j in range(6):
        d = radial(tau*j/6)
        b.beam(brass,-5*X+d,dish(3.68,tau*j/6),.089)
    if collector:
        for j in range(47):
            rock = Mesh()
            rock.ball(rng.choice([ochre,steel,slate]),O,U(.085,.34),7)
            obj = rock.make('Gathered ore')
            start = X*8+radial(U(0,tau))*U(.1,2.87)
            actions.append(lambda t,o=obj,j=j,p=start:setattr(o,'location',p.lerp(-4*X,(t*.8+j/47)%1)))
    else:
        b.ball(surface('Melt',(1,.21,.012),23),-1.52*X,.47)
        b.tube(ochre,-2.2*X,-1.71*X,.86)
        b.beam(slate,(-5,0,-2.52),(7,0,-2.52),.38)
        b.beam(steel,(-1.92,0,0),(-1.92,0,-2.52),.26)
        for i,x in enumerate((1.43,3.32,5.21)):
            tank(b,(x,0,-2.31),.75,3,(teal,blue,ochre)[i])
            b.path(brass,[(-1.87,.71,0),(-1.87,1,1.48),(x,1,1.48),(x,0,1.48),(x,0,.94)],.099)
        for i in range(12):
            p = X*(i*.82-3)+Y*3+Z*1.87
            b.box(blue,p,(.78,3.9,.09))
            for j in range(6):
                b.beam(steel,p+Y*(j*.65-1.89)+Z*.056,p+Y*(j*.65-1.89)+Z*.056+X*.79,.028)
        b.beam(steel,(0,0,-2.52),(0,3,1.9),.27)
    b.make('Orbital processing plant')

def workshop():
    b = Mesh()
    a = q.animation
    if a=='farm':
        crops = [surface('Cultivar',color,rough=.71,ambient=.39)
                 for color in ((.12,.54,.051),(.47,.68,.054),(.075,.3,.021))]
        for j in range(18):
            v = radial(j*tau/24-.46)
            p = v*2.04
            b.beam(steel,-6*X+p,6*X+p,.56,.29)
            b.beam(teal,-6*X+p*.87,6*X+p*.87,.41,.18)
            for k in range(50):
                b.ball(crops[j%3],X*(k*.23-5.7)+p*.76,U(.121,.232),7)
        for i in range(-6,7,2):
            b.band(chalk,i,i+.12,2.23,.11)
            b.band(ice,i,i+.064,2.17,.055)
        b.make('Hydroponic drum',axis)
        actions.append(lambda t:setattr(axis.rotation_euler,'x',.27*t))
        return
    for j in range(-16,4):
        b.band(slate,j,j+.93,3.05,.11)
        b.band(steel,j-.06,j+.06,3, .34)
        for i in range(12):
            v = radial(i*tau/12)
            b.beam(chalk,X*j+3.22*v,X*(j+1)+3.22*v,.1)
            b.beam(teal,X*j+3.23*v,X*(j+1)+3.23*radial((i+1)*tau/12),.062)
    b.make('Assembly bed')
    for i in range(4):
        b = Mesh()
        b.band(chalk,0,.15,3.04,.29)
        b.band(brass,.04,.11,3.32,.04)
        for j in range(20):
            b.beam(steel,3.12*radial(j*tau/20),X*.96+3.12*radial(j*tau/20),.075)
        hoop = b.make('Incoming hoop')
        actions.append(lambda t,o=hoop,i=i:setattr(o.location,'x',4+i+(1-smooth(3.4*t-i*.78))*(1+1.5*i)))
    for s in (-1,1):
        arm = Mesh()
        p = V((0,s*3.48,0))
        arm.box(steel,p,(2.84,1.04,1.74))
        arm.box(ochre,p+Y*s*.55,(1.86,.32,1.26))
        for x in (-.94,.94):
            arm.tube(coal,p+X*x-Y*.67,p+X*x+Y*.67,.52)
        joints = [p,p+Z*2.1+X*.38,p+Z*1.69+X*2.23,p+X*2.75+Z*.46]
        for u,v in zip(joints,joints[1:]):
            arm.beam(ochre,u,v,.39)
            arm.beam(steel,u+Z*.27,v+Z*.27,.115)
            arm.tube(slate,v-Y*.35,v+Y*.35,.364)
            arm.tube(brass,v-Y*.38,v+Y*.38,.19)
        arm.tube(chalk,joints[-1],p+X*2.97,.18,.074)
        arm.ball(ice,p+X*2.97,.11)
        obj = arm.make('Assembly crawler')
        def move(t,obj=obj):
            obj.location.x = .95+3*smooth(t)
            obj.rotation_euler.x = -.51+.9*t
        actions.append(move)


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
