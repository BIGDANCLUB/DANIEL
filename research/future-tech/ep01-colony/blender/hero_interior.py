"""Estuary at the evening mirror. Coordinates in metres, Y along the axis.

blender -b -P blender/hero_interior.py -- --res 1920x1080 --samples 64 --gpu
build() creates a separate scene and returns it. Select any of its three cameras
with set_view(scene, number). No dependency on the other episode scripts.
"""
import argparse
from collections import defaultdict
from math import cos, sin, exp, pi, tau, sqrt, hypot, radians
from pathlib import Path
import random
import sys
import time

import bpy
from mathutils import Matrix, Vector
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
OUT = ROOT / 'out' / 'hero'
R = 3200.
SUN = Vector((.285, 1, .167)).normalized()
V = Vector
Z = V((0, 0, 1))
rng = random.Random()
U, pick, chance = rng.uniform, rng.choice, rng.random


def place(x, y, h=0):
    a = x / R
    return V(((R-h)*sin(a), y, R-(R-h)*cos(a)))


def basis(x, angle=0):
    return Matrix.Rotation(-x/R, 3, 'Y') @ Matrix.Rotation(angle, 3, 'Z')


def link(name, data, coll=None):
    ob = bpy.data.objects.new(name, data)
    (coll or S.collection).objects.link(ob)
    return ob


class Mesh:
    """Batch disconnected solids and UV-mapped facade strips in local frames."""
    def __init__(self):
        self.verts, self.faces, self.ids, self.uv = [], [], [], []
        self.mat = {}
        self.frame()

    def frame(self, origin=(0, 0, 0), rot=None):
        self.origin = V(origin)
        self.rot = rot if rot is not None else Matrix.Identity(3)

    def face(self, mat, indices, uv=None):
        self.ids.append(self.mat.setdefault(mat, len(self.mat)))
        self.faces.append(indices)
        if uv:
            self.uv.append((len(self.faces)-1, uv))

    def row(self, pts):
        i = len(self.verts)
        self.verts.extend(self.origin + self.rot @ V(p) for p in pts)
        return list(range(i, len(self.verts)))

    def join(self, m, low, high, floors=None):
        u = 0
        for j, a in enumerate(low):
            k = (j+1) % len(low)
            b = low[k]
            uv = None
            if floors:
                v, w = floors
                end = u + max(1, round((self.verts[b]-self.verts[a]).length/2.02))
                uv = ((u, v), (end, v), (end, w), (u, w))
                u = end
            self.face(m, (a, b, high[k], high[j]), uv)

    def solid(self, m, low, high):
        a, b = self.row(low), self.row(high)
        self.join(m, a, b)
        self.face(m, a[::-1])
        self.face(m, b)

    def box(self, m, x, y, z, w, d, h):
        pts = [(x+i*w*.5, y+j*d*.5) for i, j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        self.solid(m, [(a,b,z-h*.5) for a,b in pts], [(a,b,z+h*.5) for a,b in pts])

    def rod(self, m, p, q, r, top=None, sides=6):
        p, q = V(p), V(q)
        v = (q-p).normalized()
        x = v.orthogonal().normalized()
        y = v.cross(x)
        ring = [x*cos(i*tau/sides)+y*sin(i*tau/sides) for i in range(sides)]
        self.solid(m, [p+r*t for t in ring], [q+(top or r)*t for t in ring])

    def finish(self, name, coll=None, backdrop=False):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.verts, [], self.faces)
        for m in self.mat:
            me.materials.append(m)
        me.polygons.foreach_set('material_index', np.asarray(self.ids, dtype=np.int32))
        if self.uv:
            data = np.zeros((len(me.loops), 2), np.float32)
            for i, coords in self.uv:
                j = me.polygons[i].loop_start
                data[j:j+len(coords)] = coords
            me.uv_layers.new().data.foreach_set('uv', data.ravel())
        me.update()
        ob = link(name, me, coll)
        if backdrop:
            ob.visible_shadow = ob.visible_diffuse = False
        return ob


class Shader:
    def __init__(self, name):
        self.mat = bpy.data.materials.new(name)
        self.mat.cycles.emission_sampling = 'NONE'
        self.t = self.mat.node_tree
        self.t.nodes.clear()
        self.out = self.node('OutputMaterial')
        self.geo = self.node('NewGeometry')
        self.pos = self.geo.outputs['Position']
        self.ray = self.node('LightPath').outputs['Ray Length']

    def plug(self, inp, val):
        if isinstance(val, bpy.types.NodeSocket):
            self.t.links.new(val, inp)
        else:
            inp.default_value = val

    def node(self, kind, *args, **kw):
        n = self.t.nodes.new('ShaderNode'+kind)
        for i, val in enumerate(args):
            if val is not None:
                self.plug(n.inputs[i], val)
        for k, val in kw.items():
            self.plug(n.inputs[k], val)
        return n

    def math(self, op, *args, clamp=False):
        n = self.node('Math', *args)
        n.operation = op
        n.use_clamp = clamp
        return n.outputs[0]

    def vec(self, op, a, b):
        n = self.node('VectorMath', a, b)
        n.operation = op
        return n.outputs[1 if op == 'DOT_PRODUCT' else 0]

    def mix(self, f, a, b, mode='MIX'):
        n = self.node('MixRGB', f, a, b)
        n.blend_type = mode
        return n.outputs[0]

    def noise(self, v, scale, detail=4):
        return self.node('TexNoise', v, Scale=scale, Detail=detail,
                         Roughness=.64).outputs[0]

    def emit(self, color, power=1):
        return self.node('Emission', color, power).outputs[0]

    def bsdf(self, color, rough=.45, metal=0, **kw):
        return self.node('BsdfPrincipled', **{'Base Color':color, 'Roughness':rough,
                         'Metallic':metal, **kw}).outputs[0]

    def progress(self):
        value = self.node('Value').outputs[0]
        phases.append(value)
        return value

    def level(self, night=0, day=1):
        value = self.node('Value').outputs[0]
        controls.append((value,night,day))
        return value

    def end(self, surf, fog=0):
        if fog:
            # Single-scattering approximation, evaluated at each hit, also in reflections.
            # Most of a view from the axis lies above the dense weather layer.
            if SHOT in ('I12','I13'):
                fog *= .29
            depth = self.math('MULTIPLY', self.ray, -fog)
            f = self.math('EXPONENT', depth)
            air = self.mix(self.halo(34), (.19,.39,.63,1), (1.27,.63,.24,1))
            surf = self.node('MixShader', f, self.emit(air,self.level(.085)), surf).outputs[0]
            far = self.math('MULTIPLY',self.math('SUBTRACT',self.ray,9000),.000125,clamp=True)
            surf = self.node('MixShader',far,surf,self.emit((.43,.59,.74,1),self.level(.076))).outputs[0]
        self.plug(self.out.inputs[0], surf)
        return self.mat

    def halo(self, sharpness):
        dot = self.vec('DOT_PRODUCT', self.geo.outputs['Incoming'], tuple(-SUN))
        directions.append(dot.node.inputs[1])
        return self.math('POWER', self.math('MAXIMUM', dot, 0), sharpness)


def paint(name, c, metal=0, rough=.48, light=0, fog=.00027):
    s = Shader(name)
    return s.end(s.emit((*c,1), light) if light else s.bsdf((*c,1), rough, metal), fog)


def glass(name, c, density):
    s = Shader(name)
    op = s.math
    uv = s.node('TexCoord').outputs['UV']
    u, v, _ = s.node('SeparateXYZ', uv).outputs
    frame = op('MAXIMUM', op('LESS_THAN', op('FRACT', u), .073),
               op('LESS_THAN', op('FRACT', v), .22))
    cell = s.node('CombineXYZ', op('FLOOR',u), op('FLOOR',v), 0).outputs[0]
    rand = s.node('TexWhiteNoise', cell).outputs[0]
    row = op('FRACT',v)
    line = op('FRACT',op('MULTIPLY',u,2))
    crossbar = op('LESS_THAN',op('ABSOLUTE',op('SUBTRACT',row,.8)),.025)
    frame = op('MAXIMUM',frame,op('MAXIMUM',crossbar,op('LESS_THAN',line,.073)))
    tint = s.mix(rand, (*c,1), (.022,.053,.078,1))
    tint = s.mix(frame, tint, (.15,.19,.2,1))
    # Room depth, curtain coverage and shadow of the concrete sill.
    blinds = op('FRACT',op('MULTIPLY',rand,147))
    covered = op('GREATER_THAN',row,op('ADD',.47,op('MULTIPLY',blinds,.56)))
    tint = s.mix(covered,tint,(.075,.115,.118,1))
    shadow = op('MULTIPLY',op('SUBTRACT',row,.7),1.8,clamp=True)
    tint = s.mix(shadow,tint,(.009,.022,.027,1))
    lit = op('MULTIPLY', op('LESS_THAN', rand, density*.63), op('SUBTRACT',1,frame))
    dim = op('ADD',.21,op('MULTIPLY',blinds,.92))
    lit = op('MULTIPLY',lit,op('MULTIPLY',dim,op('SUBTRACT',1,op('MULTIPLY',covered,.91))))
    lamp = s.mix(op('FRACT',op('MULTIPLY',rand,23)), (1,.32,.05,1), (1,.77,.42,1))
    surf = s.bsdf(tint, .21, .48, **{'Emission Color':lamp,
                  'Emission Strength':op('MULTIPLY',lit,s.level(5.5,2.35))})
    return s.end(surf, .00027)


def terrain_material():
    s = Shader('Heather, exposed shale and alluvium')
    op = s.math

    def stone(folder, scale, default):
        p = ASSETS/'textures'/folder
        if not all((p/f).is_file() for f in ('Diffuse.jpg','Displacement.jpg')):
            return (*default,1), s.noise(s.pos, .7)
        uv = s.vec('MULTIPLY', s.pos, (scale,)*3)

        def tex(key):
            img = bpy.data.images.load(str(p/(key+'.jpg')), check_existing=True)
            if key != 'Diffuse':
                img.colorspace_settings.name = 'Non-Color'
            n = s.node('TexImage', uv)
            n.image = img
            n.projection = 'BOX'
            n.projection_blend = .25
            return n.outputs[0]
        return tex('Diffuse'), tex('Displacement')

    grass, g = stone('aerial_grass_rock', .047, (.16,.22,.056))
    rocks, r = stone('rock_face_03', .16, (.17,.14,.11))
    earth, e = stone('forest_ground_04', .22, (.16,.088,.04))
    up = s.vec('DOT_PRODUCT', s.geo.outputs['Normal'], (0,0,1))
    patch = s.noise(s.pos,.092)
    slope = op('ADD', op('SUBTRACT',1,up), op('MULTIPLY',patch,.36))
    t = op('MULTIPLY',op('SUBTRACT',slope,.23),9,clamp=True)
    m = op('MULTIPLY',op('SUBTRACT',patch,.5),9,clamp=True)
    grass = s.mix(.87,grass,(.42,1.12,.45,1),'MULTIPLY')
    base = s.mix(t, s.mix(m, grass, earth), rocks)
    scrub = s.noise(s.pos,.017,5)
    band = op('MULTIPLY',op('SUBTRACT',s.ray,720),.003,clamp=True)
    trees = s.mix(op('MULTIPLY',op('SUBTRACT',scrub,.4),4.8,clamp=True),
                  (.038,.081,.011,1),(.16,.17,.092,1))
    base = s.mix(band,base,trees)
    fissure = op('MULTIPLY',op('SUBTRACT',s.noise(s.pos,.49,6),.35),2.8,clamp=True)
    base = s.mix(fissure,base,(.36,.48,.45,1),'MULTIPLY')
    bump = s.node('Bump', Strength=.64, Distance=.14, Height=s.mix(t,s.mix(m,g,e),r))
    return s.end(s.bsdf(base,.86,Normal=bump.outputs[0]), .00032)


def water():
    s = Shader('Capillary waves | deep jade')
    pos = s.pos
    if SHOT=='I03':
        drift = s.math('MULTIPLY',s.math('SUBTRACT',s.progress(),.5),-2.1)
        pos = s.vec('ADD',pos,s.node('CombineXYZ',0,drift,0).outputs[0])
    uv = s.vec('MULTIPLY', pos, (.44,1.8,1))
    small = s.node('Bump', Strength=.42, Distance=.015, Height=s.noise(uv,3.4,2))
    large = s.node('Bump', Strength=.56, Distance=.071, Height=s.noise(uv,.45,3),
                   Normal=small.outputs[0])
    chop = s.node('Bump', Strength=.63, Distance=.21, Height=s.noise(uv,.105,3),
                  Normal=large.outputs[0])
    surf = s.bsdf((.006,.056,.077,1), .05, .39, Normal=chop.outputs[0], IOR=1.333)
    return s.end(surf,.00027)


def palette():
    global white, alloy, dark, copper, aqua, turf, gold, ice, red, walls, facades, lake, ground
    white = paint('Porcelain',(.78,.8,.77),.14)
    alloy = paint('Brushed titanium',(.38,.43,.47),.56)
    dark = paint('Graphite',(.027,.052,.068),.42)
    copper = paint('Burnished copper',(.72,.21,.054),.32)
    aqua = paint('Verdigris',(.03,.26,.27),.29)
    turf = paint('Roof sedum',(.14,.28,.05))
    gold = paint('Tungsten', (1,.39,.064),light=9)
    ice = paint('Quartz', (.56,.9,1),light=5)
    red = paint('Beacon', (1,.045,.005),light=15)
    walls = [white, white, alloy, paint('Ivory',(.71,.63,.49)),
             paint('Blue-grey',(.27,.36,.42)), paint('Pumice',(.49,.53,.55))]
    facades = [glass('Curtain '+str(i), c,d) for i,(c,d) in enumerate([
        ((.075,.25,.29),.11), ((.13,.21,.27),.06), ((.14,.33,.32),.17),
        ((.08,.12,.15),.22), ((.25,.34,.37),.045)])]
    lake, ground = water(), terrain_material()


def field(x, y, size):
    """Continuous band-limited relief on a jittered lattice."""
    a, b = x/size, y/size
    i, j = np.floor(a).astype(int), np.floor(b).astype(int)
    u, v = a-i, b-j
    u, v = u*u*(3-2*u), v*v*(3-2*v)
    i %= 511
    j %= 511
    return ((hashes[i,j]*(1-u)+hashes[i+1,j]*u)*(1-v)
            +(hashes[i,j+1]*(1-u)+hashes[i+1,j+1]*u)*v)


hashes = np.random.default_rng(307).uniform(-1,1,(512,512))


hashes[-1,:] = hashes[0,:]
hashes[:,-1] = hashes[:,0]


def river_x(y):
    return 4*np.sin(.116*y)+.075*(y+284)


def relief(x, y):
    # Shore meanders, wooded headlands, and the near bluff.
    coast = 294+44*np.sin(x*.014)+25*np.sin(.034*x)+30*field(x,y,75)
    edge = np.maximum.reduce([y-coast, -y-248+42*np.sin(.018*x),
                              abs(x)-430+67*np.sin(y*.021)+.00056*y*y])
    h = 28*np.tanh(edge*.006)+3
    h += 84*np.exp(-((x+58)/165)**2-((y+462)/123)**2)
    h += 48*np.exp(-((x-292)/91)**2-((y+228)/120)**2)
    h += 42*np.exp(-((x+367)/118)**2-((y-70)/92)**2)
    h += 8*field(x,y,68)+3*field(x,y,27)+1.5*field(x,y,9)
    h += .58*field(x,y,3.2)+.2*field(x,y,1.08)+.072*field(x,y,.37)
    distant = np.clip((np.maximum(y-715, abs(x)-515))/450,0,1)
    h += distant*(100+98*field(x,y,270)+38*field(x,y,100)+17*field(x,y,44))
    gap = np.exp(-((x-.285*y)/205)**2)*np.clip((y-390)/450,0,1)
    if SHOT=='I03':
        # The tidal creek opens into the existing lake at zero elevation.
        bank = abs(x-river_x(y)) + .63*field(x,y,3.1)+.26*field(x,y,.55)
        bed = .61*(bank-4.3)+.52*field(x,y,6)
        h = np.where((y<-234)&(y>-384),np.minimum(h,bed),h)
    return h*(1-.82*gap)


def grid(name, x, y, h, mat, far=False):
    x,y,h = np.broadcast_arrays(x,y,h)
    a = x/R
    xyz = np.stack([(R-h)*np.sin(a),y,R-(R-h)*np.cos(a)],axis=-1)
    ids = np.arange(x.size,dtype=np.int32).reshape(x.shape)
    f = np.stack([ids[:-1,:-1],ids[:-1,1:],ids[1:,1:],ids[1:,:-1]],axis=-1)
    me = bpy.data.meshes.new(name)
    me.vertices.add(x.size)
    me.vertices.foreach_set('co',xyz.astype('f').ravel())
    me.loops.add(f.size)
    me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(f.size//4)
    me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype=np.int32))
    me.polygons.foreach_set('use_smooth',np.ones(f.size//4,dtype=bool))
    me.materials.append(mat)
    me.update()
    ob = link(name,me)
    if far:
        ob.visible_shadow = ob.visible_diffuse = False


def landscape():
    global height
    def spacing(*stops):
        return np.r_[np.concatenate([np.linspace(a,b,n,endpoint=False)
                     for (a,n),(b,_) in zip(stops, stops[1:])]),stops[-1][0]]
    xs = spacing((-1676,100),(-500,142),(-74,230),(64,165),(500,100),(1676,0))
    ys = spacing((-1000,25),(-490,240),(-310,75),(-196,154),(225,175),
                 (720,100),(1800,0))
    x,y = np.meshgrid(xs,ys)
    h = relief(x,y)
    grid('Bluff and tidal basin', x,y,h,ground)
    grid('Lake',np.linspace(-560,560,451)[None,:],np.array([[-510],[555]]),0,lake)

    def height(x,y):
        i = min(len(xs)-2,max(0,int(xs.searchsorted(x))-1))
        j = min(len(ys)-2,max(0,int(ys.searchsorted(y))-1))
        u = (x-xs[i])/(xs[i+1]-xs[i])
        v = (y-ys[j])/(ys[j+1]-ys[j])
        return (h[j,i]*(1-u)+h[j,i+1]*u)*(1-v)+(h[j+1,i]*(1-u)+h[j+1,i+1]*u)*v


def firmament():
    # The panes are black. Only the reflected disc, glare and stars are outside.
    s = Shader('Space beyond the heliostats')
    op = s.math
    incoming = s.geo.outputs['Incoming']
    cells = s.node('TexVoronoi',incoming,Scale=93)
    stars = op('LESS_THAN',cells.outputs['Distance'],.048)
    sky = s.mix(stars,(.0003,.0006,.0015,1),(2.6,2.93,3.1,1))
    if SHOT == 'I07':
        # Orthographic disc in the far field, behind the mullions.
        center = V((.119,.405,.907)).normalized()
        v = s.vec('ADD',incoming,tuple(center))
        v = s.vec('MULTIPLY',v,(13,)*3)
        r2 = s.vec('DOT_PRODUCT',v,v)
        z = op('SQRT',op('MAXIMUM',0,op('SUBTRACT',1,r2)))
        normal = s.vec('ADD',v,s.vec('MULTIPLY',tuple(center),s.node('CombineXYZ',z,z,z).outputs[0]))
        sea = s.mix(z,(.018,.29,.94,1),(.006,.047,.35,1))
        land = op('GREATER_THAN',s.noise(normal,2.6,7),.53)
        globe = s.mix(land,sea,(.21,.34,.093,1))
        clouds = s.noise(s.vec('MULTIPLY',normal,(4,10,4)),1,7)
        globe = s.mix(op('MULTIPLY',op('SUBTRACT',clouds,.46),8,clamp=True),globe,(1,1,1,1))
        globe = s.mix(op('POWER',op('SUBTRACT',1,z),3),globe,(.22,.81,1.8,1))
        light = op('ADD',.06,op('MAXIMUM',0,s.vec('DOT_PRODUCT',normal,(1.5,.04,.64))))
        globe = s.mix(light,(0,0,0,1),globe)
        sky = s.mix(op('LESS_THAN',r2,1),sky,globe)
    glare = s.mix(s.halo(88),(0,0,0,1),(.29,.12,.035,1))
    glare = s.mix(s.halo(560),glare,(1.35,.59,.18,1),'ADD')
    disk = op('GREATER_THAN',s.halo(1),cos(.013))
    glare = s.mix(disk,glare,(160,111,50,1))
    sky = s.mix(s.level(),sky,glare,'ADD')
    if SHOT in ('G01','G08','G09'):
        # Project the closing edge of each of the three external mirror
        # leaves onto its glazing bay. One sector spans 120 degrees.
        x,y,z = s.node('SeparateXYZ',s.pos).outputs
        theta = op('ARCTAN2',x,op('SUBTRACT',R,z))
        u = op('FRACT',op('MULTIPLY',theta,3/tau))
        edge = op('MULTIPLY_ADD',s.level(),.52,.24)
        closed = op('GREATER_THAN',u,edge)
        seam = op('LESS_THAN',op('FRACT',op('MULTIPLY',y,.004)),.012)
        foil = s.mix(seam,(.007,.015,.029,1),(.031,.063,.087,1))
        sky = s.mix(closed,sky,foil)
    # Grazing rays travel through many kilometres of *interior* atmosphere.
    end_color = (.43,.59,.74,1)
    fade = op('MULTIPLY',op('SUBTRACT',s.ray,9400),.00012,clamp=True)
    air = s.mix(s.level(),(.023,.043,.08,1),end_color)
    if EMPTY:
        fade = op('MULTIPLY',fade,s.level())
    space = s.end(s.emit(s.mix(fade,sky,air)))
    s = Shader('Axial scattering')
    cap = Mesh()
    cloud = s.noise(s.vec('MULTIPLY',s.pos,(.65,.5,2.8)),.00096,7)
    wisps = s.math('MULTIPLY',s.math('SUBTRACT',cloud,.5),2.1,clamp=True)
    haze = s.mix(wisps,end_color,(1.12,1.34,1.57,1))
    if EMPTY:
        # Concentric expansion joints remain visible until the chamber fills.
        op = s.math
        x,_,z = s.node('SeparateXYZ',s.pos).outputs
        z = op('SUBTRACT',z,R)
        radial = op('SQRT',op('ADD',op('MULTIPLY',x,x),op('MULTIPLY',z,z)))
        seam = op('LESS_THAN',op('FRACT',op('MULTIPLY',radial,.0032)),.12)
        plate = s.mix(seam,(.036,.061,.104,1),(.1,.185,.259,1))
        plate = s.mix(op('LESS_THAN',radial,510),plate,(.004,.009,.014,1))
        haze = s.mix(s.level(),plate,end_color)
    cap.face(s.end(s.emit(haze,1 if EMPTY else s.level(.082))),cap.row([(-3500,17998,-50),(3500,17998,-50),
                                                (3500,17998,6700),(-3500,17998,6700)]))
    cap.finish('Distant air',backdrop=True)

    s = Shader('Upper watersheds')
    op = s.math
    n = s.noise(s.pos,.0017,7)
    # Water follows low contours of the curved terrain.
    x,_,z = s.node('SeparateXYZ',s.pos).outputs
    r = op('SUBTRACT',R,z)
    alt = op('SUBTRACT',R,op('SQRT',op('ADD',op('MULTIPLY',x,x),op('MULTIPLY',r,r))))
    shore = op('GREATER_THAN',op('ADD',alt,op('MULTIPLY',n,19)),44)
    color = s.mix(s.noise(s.pos,.009,5),(.008,.053,.023,1),(.19,.35,.082,1))
    farms = s.vec('MULTIPLY',s.pos,(.008,.017,.014))
    blocks = s.node('TexWhiteNoise',s.vec('FLOOR',farms,(0,0,0))).outputs[0]
    fields = s.mix(blocks,(.056,.13,.018,1),(.64,.55,.26,1))
    color = s.mix(op('MULTIPLY',op('SUBTRACT',n,.48),4.3,clamp=True),color,fields)
    if SHOT=='G09':
        # A time lapse from longer days to the rust tones of autumn.
        color = s.mix(s.progress(),color,(1.63,.74,.28,1),'MULTIPLY')
    color = s.mix(shore,(.005,.086,.205,1),color)
    # Atmospheric perspective saturates above the lower weather layer.
    upland = s.end(s.bsdf(color,.56,**{'Emission Color':color,'Emission Strength':s.level(.05,.84)}),.000026)
    valley = paint('Distant wooded slopes',(.073,.116,.052),rough=.95,fog=.00025)
    if EMPTY:
        shell = Shader('Bare pressure shell')
        bare = shell.end(shell.bsdf((.22,.29,.37,1),.46,.52,
                         **{'Emission Color':(.028,.067,.12,1),'Emission Strength':.85}),.000065)
    rib = paint('Recessed girders',(.045,.08,.105),.46,fog=.000064)
    trim = paint('Solar rail',(.42,.48,.51),.58,fog=.000104)
    guide = paint('Safety strip',(.25,.66,1),light=2.4,fog=0)
    arc = pi*R/3
    ribs = Mesh()
    distant = Mesh()
    farwall = [paint('Far settlement',c,fog=.000118) for c in
               [(.72,.69,.58),(.25,.37,.36),(.08,.14,.18),(.64,.72,.71)]]
    for i in range(6):
        lo, hi = (i-.5)*arc, (i+.5)*arc
        xs = np.linspace(lo,hi,129)[None,:]
        if i%2:
            grid('Mirror bay',xs,np.array([[-18000],[18000]]),-20,space,True)
            for j in range(17):
                x = lo+j*arc/16
                w = 23 if j%16 == 0 else (7 if j%4 == 0 else 2.8)
                ribs.frame(place(x,0,6),basis(x))
                ribs.box(rib,0,0,0,w,36000,w*1.8)
                if j%4 == 0:
                    ribs.box(trim,0,0,w,.35*w,36000,2)
            for j in range(-61 if EMPTY else -6,62):
                y = j*292+52
                w = 11 if j%5 == 0 else 3.6
                for a,b in zip(xs[0,::4],xs[0,4::4]):
                    ribs.frame(place((a+b)/2,y,1),basis((a+b)/2))
                    ribs.box(rib,0,0,0,b-a+.4,w,w*1.5)
        elif EMPTY:
            grid('Bare hull',xs,np.array([[-18000],[18000]]),0,bare,True)
            for x in (lo+104,hi-104):
                ribs.frame(place(x,0,24),basis(x))
                for j in range(-32,33):
                    ribs.box(guide,0,540*j,0,17,310,8)
            for j in range(-32,33):
                for a,b in zip(xs[0,::4],xs[0,4::4]):
                    ribs.frame(place((a+b)/2,j*540,8),basis((a+b)/2))
                    ribs.box(trim,0,0,0,b-a+1,16,26)
        else:
            ys = np.linspace(1800 if not i else -2500,18000,344)[:,None]
            z = 65+field(xs,ys,325)*60+field(xs,ys,133)*30+field(xs,ys,49)*16
            if not i:
                z *= 1-.88*np.exp(-((xs-.285*ys)/335)**2)
                z[0] = relief(xs,np.full_like(xs,1800))
            grid('Antipodal land',xs,ys,z,upland if i else valley,True)
            # Local grids have distinct orientations, densities and rooflines.
            for _ in range(111 if i else 59):
                x0,y0 = U(lo+230,hi-230),U(2120 if not i else -640,12500)
                if not i and (abs(x0-.285*y0)<.078*y0 or y0<4700):
                    continue
                angle = U(-.93,.93)
                kind = rng.randrange(4)
                spacing = (48,54,41,64)[kind]
                tone = pick(farwall)
                for k in range(-3,4):
                    for j in range(-3,4):
                        if chance() < (.37,.18,.46,.25)[kind]:
                            continue
                        u,v = k*spacing+U(-4,4),j*spacing+U(-4,4)
                        x,y = x0+u*cos(angle)-v*sin(angle),y0+v*cos(angle)+u*sin(angle)
                        ii = min(127,max(0,int((x-lo)/arc*128)))
                        jj = min(342,max(0,int((y-ys[0,0])/(18000-ys[0,0])*343)))
                        ground_z = z[jj,ii]
                        if ground_z<40:
                            continue
                        h = (U(29,82),U(23,56)+206*chance()**4,U(14,38),U(20,65))[kind]
                        distant.frame(place(x,y,ground_z),basis(x,angle+U(-.09,.09)))
                        w,d = U(.32,.62)*spacing,U(.4,.73)*spacing
                        m = tone if chance()<.7 else pick(farwall)
                        distant.box(m,0,0,h*.5-39,w,d,h+78)
                        distant.box(turf if kind==2 else pick(farwall),0,0,h+2,w*.76,d*.7,5)
                        if chance()<.19:
                            distant.box(gold,0,0,h+6,w*.27,d*.17,2)
        # Structural edge beams, alternating setbacks, maintenance lights.
        ribs.frame(place(lo,0,18),basis(lo))
        for w,h,m in [(52,40,rib),(33,61,trim),(19,71,rib)]:
            ribs.box(m,0,0,0,w,36000,h)
        for k in range(-10,105):
            ribs.box(trim,0,k*158,32,63,19,29)
            ribs.box(gold,0,k*158,48,9,9,3)
    ribs.finish('Six longitudinal sills and glazing bars',backdrop=True)
    if not EMPTY:
        distant.finish('Far districts',backdrop=True)


def footprint(kind):
    if kind in (2,5,9,10,12,14,17):
        count = {2:20,5:8,9:6,10:24,12:16,14:3,17:12}[kind]
        return [(cos(i*tau/count),sin(i*tau/count)) for i in range(count)]
    if kind in (4,8,15):
        return [(side*.48+.52*cos(i*pi/8),sin(i*pi/8))
                for side,start in [(1,-4),(-1,4)] for i in range(start,start+9)]
    if kind == 11:
        return [(-1,-1),(.08,-1),(.08,-.15),(1,-.15),(1,1),(-1,1)]
    bevel = .31 if kind in (0,3,7) else .07
    return [(a*x-b*y,b*x+a*y) for a,b in [(1,0),(0,1),(-1,0),(0,-1)]
            for x,y in [(1,-1+bevel),(1,1-bevel)]]


def architecture(b, x, y, w, d, h, kind, angle, detailed):
    """Sweep a different section/elevation pair for each family."""
    z = height(x,y)
    b.frame(place(x,y,z),basis(x,angle))
    ward = (int((x+1120)//253)+3*int(y//228))%4
    wall = pick([pick(walls), (white,alloy,walls[3],walls[4])[ward]])
    gl = pick([pick(facades), facades[ward]])
    accent = pick([white,alloy,copper,aqua])
    pts = footprint(kind)
    floors = max(2,round(h/3.8))
    unit = h/floors

    def profile(t):
        # Needle, stepped garden apartments, rotunda, terraced setbacks,
        # curved sail, octagonal lantern, green courtyard, bundled spire,
        # oval hotel, honeycomb, hourglass, elbow, twisting drum, cantilever,
        # triangular blade, lenticular arch, offset lofts and fluted crown.
        return [
            (1-.54*t,.08*t,0), (1-.14*int(t*4),0,.18*int(t*4)),
            (1,0,0),(1-.15*int(t*3),-.095*int(t*3),0),
            (1-.46*t*t,.48*t*t,0),(.88+.12*sin(t*pi),0,0),
            (1-.32*int(t*1.5),0,0), (1-.17*int(t*4),0,0),
            (.95-.13*t,0,0), (1-.24*int(t*1.4),0,0),
            (1-.29*sin(pi*t),.23*t,0),(1,0,0),
            (.92-.14*t,0,0),(.76+.23*int(t*1.6),.19*int(t*1.6),0),
            (1-.34*t,0,0),(.78+.22*sin(t*pi),-.29*t,0),
            (.93,.2*(-1)**int(t*3),0),(.88+.12*cos(t*2*pi),0,0)
        ][kind]

    def ring(level, t, overhang=0, scale=1):
        a,dx,dy = profile(min(.999,t))
        phi = .94*t if kind == 12 else 0
        return [((u*cos(phi)-v*sin(phi))*(w*a*.5*scale+overhang)+dx*w*.5,
                 (u*sin(phi)+v*cos(phi))*(d*a*.5*scale+overhang)+dy*d*.5,level)
                for u,v in pts]

    # Plinths extend into the slope below the lowest corner.
    base = min(height(x+u*w*.68,y+v*d*.68)-z for u in (-1,1) for v in (-1,1))
    b.solid(wall,ring(min(-10,base-6),0,.55),ring(1,0,.55))
    interval = [5,4,4,3,5,5,2,4,3,4,6,5,7,3,5,6,3,5][kind]
    tiers = {1:4,3:3,6:1.5,7:4,9:1.4,13:1.6,16:3}
    step = 1 if detailed else max(2,floors//4)
    for i in range(0,floors,step):
        j = min(floors,i+step)
        t, u = i/floors,j/floors
        if kind in tiers:
            u = t
        lo,hi = i*unit,j*unit
        a = b.row(ring(lo,t))
        c = b.row(ring(hi,u))
        b.join(gl,a,c,(i,j))
        if kind in tiers and profile(u) != profile(j/floors):
            b.face(turf if kind in (1,6) else wall,c)
            b.face(wall,b.row(ring(hi,j/floors))[::-1])
        if detailed:
            b.solid(accent if i%interval==0 else wall,
                    ring(lo-.14,t,.76 if kind in (1,6,8,16) else .31),
                    ring(lo+.21,t,.76 if kind in (1,6,8,16) else .31))
            if kind in (1,3,6,11,13,16):
                # Solid balcony aprons and deep sill shadows for the housing stock.
                b.solid(white if kind in (1,6,16) else wall,
                        ring(lo+.22,t,.69),ring(lo+1.21,t,.69))
                for j0 in range(0,len(pts),2):
                    b.rod(wall,ring(lo,t,.52)[j0],ring(hi,t,.52)[j0],.64,sides=4)
            elif kind in (0,4,14) and i%6==0:
                b.solid(white,ring(lo-.3,t,.84),ring(lo+.68,t,.84))
    b.solid(wall,ring(h-.28,1,.48),ring(h+.85,1,.48))
    b.solid(turf if kind in (1,6,11,16) else dark,ring(h+.86,1,0),ring(h+.98,1,0))
    a,dx,dy = profile(.999)
    cx,cy = w*dx*.5,d*dy*.5
    for i in range(1 if not detailed else 4):
        size = a*w*U(.09,.23)
        px,py = cx+U(-.2,.2)*a*w,cy+U(-.2,.2)*a*d
        b.box(pick([alloy,wall,dark]),px,py,h+1+size*.31,size,size*.74,size*.66)
    if detailed and kind in (0,2,4,5,7,8,9,10,12,14,15,17):
        stride = 3 if len(pts)>10 else 1
        for j in range(0,len(pts),stride):
            l = h*(1.09 if kind in (0,4,7,14) and j%2==0 else 1.007)
            t = 0
            for k in range(1,7):
                u = k/6
                b.rod(wall, ring(l*t,t,.18)[j],ring(l*u,u,.18)[j],
                      min(w*.026,1.03),sides=4)
                t = u
    if detailed and h>65:
        # Paired ceramic sunshades sweep back from the public concourse.
        for j in ([0,len(pts)//2] if kind in (4,8,15) else [1]):
            for k in range(15):
                ta,tb = k/15,(k+1)/15
                def blade(t):
                    p = ring(h*t,t,.86)[j]
                    q = ring(h*t,t,.86)[(j+1)%len(pts)]
                    return V(p).lerp(V(q),.18+.55*t*t)
                a0,a1 = blade(ta),blade(tb)
                b.rod(white,a0,a1,1.16,.95,5)
                b.rod(accent,a0+V((1,0,0)),a1+V((1,0,0)),.48,sides=5)
        if kind in (0,4,10,14,17):
            for t in (.26,.66,.94):
                z0 = round(t*floors)*unit
                t = z0/h
                b.solid(white,ring(z0-.55,t,1.03),ring(z0+.63,t,1.03))
                b.solid(accent,ring(z0+.62,t,.86),ring(z0+1.04,t,.86))
    if kind in (0,5,7,14,17) or h>118:
        spire = min(49,h*U(.11,.32))
        b.rod(alloy,(cx,cy,h),(cx,cy,h+spire),1.36,.16)
        b.rod(red,(cx,cy,h+spire),(cx,cy,h+spire+.75),.43)
        b.rod(accent,(cx,cy,h+1),(cx,cy,h+spire*.32),a*w*.21,a*w*.1,10)


def city():
    global lots
    lots = []
    b = Mesh()

    def add(x,y,w,d,h,k,angle=0,hero=False):
        if height(x,y)<3 or (not hero and .165*y < x < .46*y and h>32):
            return
        radius = .54*hypot(w,d)
        if any((x-a)**2+(y-bb)**2<(r+radius)**2 for a,bb,r in lots):
            return
        lots.append((x,y,radius))
        architecture(b,x,y,w,d,h,k,angle,y<860 and abs(x)<610)

    for params in [
        (-118,399,49,40,208,4,-.28),(-172,453,37,43,160,0,.18),
        (-64,369,37,32,94,10,.34),(-213,349,44,37,112,8,.08),
        (-25,456,32,38,143,7,.27),(-277,431,54,31,89,1,-.1),
        (-136,305,45,29,57,15,-.29),(20,390,38,31,76,12,.43),
        (70,440,30,38,93,14,-.2),(317,409,46,39,153,17,.1),
        (379,372,34,38,106,2,.4),(418,453,42,38,167,5,.4),
        (-406,340,34,32,136,9,.07),(-471,411,50,36,162,3,-.15),
        (-333,360,41,36,73,13,.25),(-82,299,30,28,44,6,.26),
        (52,344,39,34,40,11,.25),(259,340,30,35,47,16,.29)
    ]:
        add(*params,hero=True)
    for i in range(1270):
        x,y = U(-970,970),U(251,1480)
        w,d = U(16,47),U(18,45)
        h = U(12,48)+chance()**6*(79 if y>526 else 51)
        if y>930:
            h *= .46
        ward = (int((x+1120)//253)+3*int(y//228))%4
        types = ((2,4,5,7,14),(1,3,6,11,16),(0,9,10,12,17),(8,11,13,15))
        add(x,y,w,d,h*(1.3,.67,1.5,.76)[ward],pick(types[ward]),
            (.23,-.15,.55,-.44)[ward]+U(-.14,.14))
    for i in range(530):
        x,y = U(-525,540),U(227,582)
        add(x,y,U(11,25),U(11,24),U(9,32),pick([1,6,8,11,13,15,16]),U(-.43,.42))
    b.finish('Quays, garden terraces and heliotowers')
    print('Buildings',len(lots),flush=True)


def transit():
    b = Mesh()

    def track(x):
        return place(x,.33*x+30+.00029*x*x,24+4*cos(x/164))

    for x in range(-512,512,4):
        p,q = track(x),track(x+4)
        frame = (q-p).to_track_quat('X','Z').to_matrix()
        b.frame((p+q)*.5,frame)
        for z,w,h,m in [(-.75,3.6,1.35,dark),(.04,5.7,.45,white),(.4,3.7,.38,alloy)]:
            b.box(m,0,0,z,(p-q).length+.08,w,h)
        if x%16 == 0:
            b.box(gold,0,-2.86,.1,1.6,.16,.21)
        if x%64 == 0 and height(x,p.y)<23:
            b.frame(p,frame)
            for sign in (-1,1):
                b.rod(white,(0,0,-38),(sign*1.5,0,-7),2.05,1.2,8)
                b.rod(white,(sign*1.5,0,-8),(sign*12,0,-1.36),1.25,.62)
                b.rod(alloy,(0,0,-15),(sign*15,0,-1.36),.27)
            b.rod(dark,(0,0,-32),(0,0,-23),3.3)
    for i in range(5):
        x = -75+i*15
        p,q = track(x-7),track(x+7)
        b.frame((p+q)*.5,(q-p).to_track_quat('X','Z').to_matrix())
        for m,z,w,h in [(aqua,.95,2.68,.89),(white,1.49,3.12,.5),
                        (dark,2.32,3.06,1.22),(white,3.12,2.96,.47)]:
            length = (p-q).length+.2
            b.box(m,0,0,z,length,w,h)
        for j in range(-3,4):
            b.box(gold if j%3 else ice,j*1.81,-1.54,2.38,1.41,.04,.57)
            b.box(dark,j*1.81-.14,-1.58,2.38,.09,.05,.64)
        b.box(copper,0,-1.58,1.57,length,.06,.24)
        if i in (0,4):
            sign = -1 if i==0 else 1
            a = (p-q).length*.5
            for m,z,w,h,off in [(white,1.61,1.53,.68,0),(dark,2.62,1.47,.62,1)]:
                b.solid(m,[(sign*a,-w,z-h),(sign*(a+4-off),-.8,z-h),
                           (sign*(a+4-off),.8,z-h),(sign*a,w,z-h)],
                        [(sign*a,-w,z+h),(sign*(a+3-off),-.73,z+.1),
                         (sign*(a+3-off),.73,z+.1),(sign*a,w,z+h)])
            b.box(ice if i else red,sign*(a+4),0,1.49,.21,1.54,.34)
    b.finish('Reed viaduct | five car local')

    # Short-haul survey skiff with two swept outriggers and a glazed bow.
    b = Mesh()
    b.frame((68,-68,154),Matrix.Rotation(-.41,3,'Z') @ Matrix.Rotation(.27,3,'X'))
    for m,a,c,r,t in [(alloy,-8,-4,.39,1.46),(white,-4,3,1.46,1.71),
                      (dark,3,7,1.71,.82),(white,7,8,.82,.28)]:
        b.rod(m,(a,0,0),(c,0,0),r,t,12)
    for sign in (-1,1):
        edge = [(2,0,0),(-4,0,0),(-7,sign*8,1),(-5.6,sign*8,1)]
        b.solid(white,edge,[(x,y,z+.29) for x,y,z in edge])
        b.rod(copper,(-8,sign*7,1),(-3,sign*7,1),.56,.34,10)
        b.rod(ice,(-8.2,sign*7,1),(-8,sign*7,1),.39)
        b.rod(white,(-6,sign*7,1),(-8,sign*8,3),.51,.13)
    b.finish('Forktail')
    promenade()


def promenade():
    """A waterside walk with breaks for coves and three ferry landings."""
    b = Mesh()
    for start,end in ((-432,-280),(-195,-24),(24,137),(239,394)):
        pts = []
        for x in range(start,end+1,6):
            y = next((k for k in range(383,128,-2) if height(x,k)<0),231)
            pts.append(y-5)
        for _ in range(4):
            pts = [(a+2*c+d)/4 for a,c,d in zip([pts[0]]+pts,pts,pts[1:]+[pts[-1]])]
        for i,(y,yn) in enumerate(zip(pts,pts[1:])):
            x = start+i*6
            p,q = place(x,y,1.62),place(x+6,yn,1.62)
            b.frame((p+q)*.5,(q-p).to_track_quat('X','Z').to_matrix())
            l = (q-p).length
            b.box(alloy,0,0,-.43,l+.43,5.4,.86)
            b.box(white,0,-2.69,-.14,l+.43,.22,.28)
            b.box(dark,0,-2.54,1.04,l+.15,.08,.09)
            b.box(dark,0,-2.54,.5,.14,.14,1.11)
            b.box(dark,0,0,-3,.84,3.2,5.8)
            if not i%2:
                b.box(alloy,0,2.4,1.75,.15,.15,3.5)
                b.box(gold,0,2.4,3.5,.36,.36,.58)
            if i==10:
                b.box(white,0,6,-.2,19,21,.54)
                b.box(dark,0,6,2,14,8,4)
                b.box(copper,0,5,4,18,12,.38)
                for j in range(-3,4):
                    b.box(gold,2*j,1.98,2.2,1.4,.12,1.21)
                b.box(alloy,0,-11,-.48,3,18,.64)
                b.box(alloy,0,-21,-.51,23,3,.63)
    b.finish('Lakeshore ferries')



def append_model(name, suffix):
    file = ASSETS/'models'/name/(name+'.blend')
    if not file.is_file():
        return None
    key = name+'_'+suffix
    with bpy.data.libraries.load(str(file), link=False) as (src,dst):
        if key not in src.objects:
            return None
        dst.objects = [key]
    ob = dst.objects[0]
    ob.location = (0,0,0)
    for img in bpy.data.images:
        if img.filepath and name in img.filepath:
            path = file.parent/'textures'/Path(img.filepath).name
            if path.exists():
                img.filepath = str(path)
    # A little skylight transmitted through the crown keeps leaf cards legible.
    for m in ob.data.materials:
        if not m or not m.node_tree or m.get('estuary'):
            continue
        m['estuary'] = True
        t = m.node_tree
        for n in list(t.nodes):
            if n.type == 'BSDF_PRINCIPLED':
                color = n.inputs['Base Color']
                if color.is_linked:
                    if SHOT=='G09' and 'tree' in name:
                        tint = t.nodes.new('ShaderNodeMixRGB')
                        tint.blend_type = 'MULTIPLY'
                        tint.inputs[2].default_value = (2.7,.64,.18,1)
                        phase = t.nodes.new('ShaderNodeValue').outputs[0]
                        phases.append(phase)
                        t.links.new(phase,tint.inputs[0])
                        t.links.new(color.links[0].from_socket,tint.inputs[1])
                        t.links.new(tint.outputs[0],color)
                    t.links.new(color.links[0].from_socket,n.inputs['Emission Color'])
                    controls.append((n.inputs['Emission Strength'],.025,.28))
        output = next((n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
        if output and output.inputs[0].is_linked:
            src = output.inputs[0].links[0].from_socket
            fog = t.nodes.new('ShaderNodeMapRange')
            fog.inputs['From Max'].default_value = 14700 if SHOT in ('I12','I13') else 3340
            t.links.new(t.nodes.new('ShaderNodeLightPath').outputs['Ray Length'],fog.inputs[0])
            scattered = t.nodes.new('ShaderNodeEmission')
            tint = t.nodes.new('ShaderNodeMixRGB')
            tint.inputs[1].default_value = (.19,.39,.63,1)
            tint.inputs[2].default_value = (.96,.55,.22,1)
            sunward = t.nodes.new('ShaderNodeVectorMath')
            sunward.operation = 'DOT_PRODUCT'
            t.links.new(t.nodes.new('ShaderNodeNewGeometry').outputs['Incoming'],sunward.inputs[0])
            sunward.inputs[1].default_value = tuple(-SUN)
            falloff = t.nodes.new('ShaderNodeMath')
            falloff.operation = 'POWER'
            falloff.inputs[1].default_value = 35
            t.links.new(sunward.outputs[1],falloff.inputs[0])
            t.links.new(falloff.outputs[0],tint.inputs[0])
            controls.append((scattered.inputs[1],.027,1))
            directions.append(sunward.inputs[1])
            t.links.new(tint.outputs[0],scattered.inputs[0])
            mix = t.nodes.new('ShaderNodeMixShader')
            t.links.new(fog.outputs[0],mix.inputs[0])
            t.links.new(src,mix.inputs[1])
            t.links.new(scattered.outputs[0],mix.inputs[2])
            t.links.new(mix.outputs[0],output.inputs[0])
            m.cycles.emission_sampling = 'NONE'
    coll = bpy.data.collections.new(key)
    coll.objects.link(ob)
    return coll,ob.dimensions.z


def copse(i, bark, greens):
    b = Mesh()
    coll = bpy.data.collections.new('Canopy %02d'%i)
    b.rod(bark,(0,0,-.05),(0,0,.72),.032,.016,5)
    slender = i%3==1
    for k in range(14):
        t = k/14
        a = k*2.4
        r = U(.085,.21)*(.57 if slender else 1)
        w = U(.11,.22)*(.66 if slender else 1)
        x,y,z = r*cos(a),r*sin(a),.41+t*.44
        b.rod(bark,(0,0,z-.24),(x,y,z),.014,.009,4)
        m = pick(greens[i%3:i%3+3])
        rows = []
        for h,s in [(-.97,.14),(-.45,.84),(.21,1),(.68,.75),(1,.12)]:
            pts = []
            for j in range(7):
                angle = j*tau/7+h*.4
                l = s*w*U(.7,1.28)
                pts.append((x+cos(angle)*l,y+sin(angle)*l,z+h*.19*U(.83,1.25)))
            rows.append(b.row(pts))
            if len(rows)>1:
                b.join(m,rows[-2],rows[-1])
        b.face(m,rows[-1])
    ob = b.finish(coll.name,coll)
    for p in ob.data.polygons:
        p.use_smooth = True
    return coll,1


def scatter(coll, samples):
    me = bpy.data.meshes.new('Sites')
    me.from_pydata([p for p,_,_ in samples],[],[])
    for name,index in [('growth',1),('turn',2)]:
        attr = me.attributes.new(name,'FLOAT_VECTOR','POINT')
        attr.data.foreach_set('vector',np.array([s[index] for s in samples],dtype='f').ravel())
    ob = link(coll.name,me)
    ng = bpy.data.node_groups.new('Grove | '+coll.name,'GeometryNodeTree')
    for io in ['INPUT','OUTPUT']:
        ng.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
    src = ng.nodes.new('GeometryNodeCollectionInfo')
    src.inputs['Collection'].default_value = coll
    inst = ng.nodes.new('GeometryNodeInstanceOnPoints')
    ng.links.new(ng.nodes.new('NodeGroupInput').outputs[0],inst.inputs['Points'])
    ng.links.new(src.outputs[0],inst.inputs['Instance'])
    for name,target in [('growth','Scale'),('turn','Rotation')]:
        n = ng.nodes.new('GeometryNodeInputNamedAttribute')
        n.data_type = 'FLOAT_VECTOR'
        n.inputs['Name'].default_value = name
        ng.links.new(n.outputs[0],inst.inputs[target])
    ng.links.new(inst.outputs[0],ng.nodes.new('NodeGroupOutput').inputs[0])
    ob.modifiers.new('Shared geometry','NODES').node_group = ng


def forest():
    bark = paint('Bark',(.09,.042,.016))
    greens = [paint('Coppice',c,rough=.85) for c in [
        (.047,.127,.025),(.113,.214,.027),(.043,.092,.009),
        (.17,.26,.047),(.24,.31,.056)]]
    simple = [copse(i,bark,greens) for i in range(7)]
    trees = [append_model(name,'LOD1') or simple[i] for i,name in enumerate(
        ('island_tree_01','tree_small_02','island_tree_02'))]
    stones = [append_model('rock_moss_set_01','rock0'+str(i)) for i in [2,4,6]]
    stones.append(append_model('boulder_01','LOD3'))
    herbs = [append_model('grass_medium_01','large_a_LOD1'),
             append_model('shrub_sorrel_01','c')]
    pts = defaultdict(list)

    def plant(model,x,y,size,sink=.04,tilt=.05):
        if not model:
            return
        coll,h = model
        scale = size/h
        loc = place(x,y,height(x,y)-size*sink)
        rot = (U(-tilt,tilt),-x/R+U(-tilt,tilt),U(0,tau))
        pts[coll].append((loc,(scale,scale,scale*U(.87,1.23)),rot))

    for x,y,h in [(-14,-410,12),(-24,-394,11),(-20,-387,13),(21,-405,10),
                  (34,-382,12),(-48,-369,16),(46,-367,16)]:
        plant(pick(trees),x,y,h)
    for _ in range(270):
        x,y = U(-211,214),U(-414,-221)
        if height(x,y)>2 and abs(x)>.34*(432+y)+U(-9,33):
            plant(pick(trees),x,y,U(5,16))
    for _ in range(170):
        x,y = U(-640,640),U(170,1150)
        for k in range(75):
            u,v = rng.gauss(x,34),rng.gauss(y,35)
            if height(u,v)<.9 or any((u-a)**2+(v-b)**2<r*r*.64 for a,b,r in lots):
                continue
            plant(pick(trees) if v<427 and k%2 else pick(simple),u,v,U(5,18))
    for _ in range(2800):
        x,y = U(-540,540),U(180,420)
        if .85<height(x,y)<13:
            plant(pick(trees) if y<365 and chance()<.82 else pick(simple),x,y,U(4,12))
    for _ in range(1800):
        x,y = pick([-1,1])*U(285,526),U(-210,289)
        if height(x,y)>1 and abs((.33*x+30+.00029*x*x)-y)>8:
            plant(pick(simple),x,y,U(6,17))
    for _ in range(2350):
        x,y = U(-545,545),U(172,392)
        if -.76<height(x,y)<2.1:
            plant(pick(stones),x,y,U(.7,3.45),.24,.35)
    for _ in range(118):
        x,y = U(-42,32),U(-424,-409)
        plant(pick(stones),x,y,U(.26,2.33),.29,.34)
    for _ in range(430):
        x,y = U(-46,45),U(-429,-348)
        plant(pick(stones),x,y,U(.13,2.36),.24,.31)
    for _ in range(9300):
        x,y = U(-27,26),U(-430,-399)
        if abs(x)<.88*(y+432):
            plant(pick(herbs),x,y,U(.12,.48),.055,.24)
    for _ in range(68):
        x,y = U(-24,23),U(-423,-397)
        for j in range(34):
            plant(pick(herbs),rng.gauss(x,.85),rng.gauss(y,1.03),U(.27,.97),.07,.32)
    # Thin turf gives way to broken outcrops along the lip of the bluff.
    for x,y,d in [(-8,-413,2.7),(5,-405,3.4),(-19,-393,4.3),(31,-380,4)]:
        for k in range(19):
            plant(pick(stones),rng.gauss(x,2.3),rng.gauss(y,2),
                  d*U(.19,1),.31,.48)
    for k in range(124):
        x,y = U(-36,38),U(-409,-365)
        for j in range(40):
            plant(pick(herbs),rng.gauss(x,1.2),rng.gauss(y,1.32),U(.28,.89),.05,.29)
    # Use the detailed canopy throughout the waterfront, down to the ferry stops.
    detailed_trees = [tree for tree in trees if tree not in simple]
    for model,_ in simple:
        if not detailed_trees:
            break
        far = []
        for loc,scale,rot in pts[model]:
            if loc.y<536:
                coll,h = pick(detailed_trees)
                pts[coll].append((loc,tuple(a/h for a in scale),rot))
            else:
                far.append((loc,scale,rot))
        pts[model] = far
    # Fractured treeline on the rising banks and lateral ridge.
    for _ in range(435):
        x0,y0 = U(-1450,1450),U(570,1710)
        for k in range(74):
            x,y = rng.gauss(x0,55),rng.gauss(y0,60)
            if height(x,y)<46 or y>1780:
                continue
            plant(pick(simple),x,y,U(6,20),.09,.13)
    if SHOT in ('A02','I01','I12','I13'):
        for _ in range(54):
            x0,y0 = U(-455,445),U(-801,-402)
            for _ in range(49):
                x,y = rng.gauss(x0,27),rng.gauss(y0,31)
                if abs(x)>13 and height(x,y)>6:
                    plant(pick(trees),x,y,U(6,17))
    if SHOT=='I03':
        for _ in range(1750):
            y = U(-320,-249)
            x = river_x(y)+pick([-1,1])*U(4.4,15)
            if height(x,y)>.09:
                plant(pick(herbs),x,y,U(.14,.57))
                if chance()<.13:
                    plant(pick(stones),x,y,U(.31,1.36),.32,.4)
        for _ in range(70):
            y = U(-325,-256)
            x = river_x(y)+pick([-1,1])*U(14,32)
            plant(pick(trees),x,y,U(5,16))
    for coll,samples in pts.items():
        scatter(coll,samples)
    print('Instances',sum(map(len,pts.values())),flush=True)
    expanded = sum(len(group)*sum(len(o.data.polygons) for o in coll.objects)
                   for coll,group in pts.items())
    print('Including repeated geometry',expanded+sum(len(o.data.polygons)
          for o in S.objects if o.type=='MESH'),flush=True)
    source = {o.data for c in pts for o in c.objects}
    source.update(o.data for o in S.objects if o.type=='MESH')
    print('Unique polygons',sum(len(me.polygons) for me in source),flush=True)


def set_view(scene, view):
    scene.camera = scene['estuary_camera_%d'%view]


def cameras():
    for i,(eye,az,el,lens) in enumerate([
        ((1,-432,height(1,-432)+4.9), 1,-6.5,24),
        ((17,-197,4),-3,7.65,29),
        ((-64,23,18),28,32,17)
    ],1):
        cam = link('Estuary %d'%i,bpy.data.cameras.new('Lens'))
        S['estuary_camera_%d'%i] = cam
        cam.data.clip_end = 40000
        cam.data.clip_start = .22
        cam.data.lens = lens
        cam.location = eye
        a,e = radians(az),radians(el)
        cam.rotation_euler = V((sin(a)*cos(e),cos(a)*cos(e),sin(e))).to_track_quat('-Z','Y').to_euler()
        print(cam.name,eye,flush=True)


def illuminate(t):
    """One reflected direction drives both the solar image and its shadows."""
    def ease(u):
        u = min(1,max(0,u))
        return u*u*(3-2*u)

    level = {'night':0,'vacuum':0,'air':ease(t),'rain':.45,
             'dawn':.06+.94*ease(1.42*t)}.get(TIME,1)
    if SHOT=='G08':
        level = 1-ease(1.08*t)
    if SHOT in ('G06','G07','I07'):
        direction = V(({'G06':.04,'G07':-.2+.4*t,'I07':-.119}[SHOT],.42,.91))
    elif TIME=='day':
        direction = V((-.46,1,.258))
    elif TIME=='dawn':
        direction = V((-.38,1,.106+.23*t))
    else:
        direction = SUN.copy()
    direction.normalize()
    for socket in phases:
        socket.default_value = t
    for socket in directions:
        socket.default_value = tuple(-direction)
    for socket,night,day in controls:
        socket.default_value = night+(day-night)*level
    for i,(lamp,power) in enumerate(lights):
        # Residual blue light from the street network, never a second sun.
        low = (.0,.0,.38 if EMPTY else .18)[i]
        lamp.data.energy = power*(low+(1-low)*level)
    lights[0][0].rotation_euler = direction.to_track_quat('Z','Y').to_euler()


def lighting():
    world = S.world = bpy.data.worlds.new('Skylight')
    world.node_tree.nodes.get('Background').inputs[0].default_value = (.35,.54,.85,1)
    world.node_tree.nodes.get('Background').inputs[1].default_value = .015
    warm = TIME in ('dusk','dawn')
    for name,col,power,direction,size in [
        ('Mirror | low sun',(1,.61,.28) if warm else (1,.91,.73),10.4 if TIME!='rain' else 3,SUN,.016),
        ('Mirror spill',(1,.48,.17) if warm else (.85,.91,1),3.75 if warm else 1.8,V((1,.23,.24)),.084),
        ('Sky return',(.57,.74,1),1.56 if TIME=='day' else .91,V((-.49,-.31,.86)),.75)]:
        lamp = link(name,bpy.data.lights.new(name,'SUN'))
        lights.append((lamp,power))
        lamp.data.energy, lamp.data.color, lamp.data.angle = power,col,size
        lamp.rotation_euler = direction.to_track_quat('Z','Y').to_euler()
    S.view_settings.view_transform = 'AgX'
    S.view_settings.look = 'AgX - High Contrast'
    tree = bpy.data.node_groups.new('Mirror bloom','CompositorNodeTree')
    tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    src = tree.nodes.new('CompositorNodeRLayers')
    src.scene = S
    glow = tree.nodes.new('CompositorNodeGlare')
    glow.inputs['Type'].default_value = 'Fog Glow'
    glow.inputs['Threshold'].default_value = 2.2
    glow.inputs['Strength'].default_value = .37
    glow.inputs['Size'].default_value = .56
    out = tree.nodes.new('NodeGroupOutput')
    tree.links.new(src.outputs[0], glow.inputs[0])
    tree.links.new(glow.outputs[0],out.inputs[0])
    S.compositing_node_group = tree


def device(gpu):
    if gpu:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for api in ('OPTIX','CUDA'):
            try:
                prefs.compute_device_type = api
                prefs.refresh_devices()
                if any(d.type==api for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = d.type==api
                    print('Cycles',api,flush=True)
                    return 'GPU'
            except (TypeError,RuntimeError):
                continue
    print('Cycles CPU',flush=True)
    return 'CPU'


def build(view=1, gpu=False, *, shot=None, time_of_day='dusk'):
    global S, SHOT, TIME, EMPTY, controls, directions, lights, phases
    SHOT, TIME = shot, time_of_day
    EMPTY = TIME in ('air','vacuum')
    controls, directions, lights, phases = [], [], [], []
    rng.seed(1173)
    S = bpy.data.scenes.new('Estuary')
    bpy.context.window.scene = S
    S.render.engine = 'CYCLES'
    S.render.compositor_device = 'CPU'
    S.render.resolution_x,S.render.resolution_y = 1920,1080
    S.render.resolution_percentage = 100
    S.render.image_settings.file_format = 'PNG'
    S.render.image_settings.color_mode = 'RGB'
    S.render.threads_mode = 'FIXED'
    S.render.threads = 4
    c = S.cycles
    c.device = device(gpu)
    c.use_denoising = True
    c.denoising_use_gpu = False
    c.denoiser = 'OPENIMAGEDENOISE'
    c.samples = 64
    c.adaptive_min_samples = 6
    c.adaptive_threshold = .086
    c.max_bounces = c.glossy_bounces = 1
    c.transmission_bounces = c.diffuse_bounces = c.volume_bounces = 0
    c.transparent_max_bounces = 6
    c.sample_clamp_indirect = 8
    c.caustics_refractive = c.caustics_reflective = False
    lighting()
    palette()
    overhead = shot in ('B10','G07','I07')
    if not EMPTY and not overhead:
        landscape()
    firmament()
    rng.seed(337)
    if not EMPTY and not overhead:
        city()
        transit()
        forest()
    if not shot:
        cameras()
        set_view(S,view)
    illuminate(.5)
    return S


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--res', default='1920x1080')
    p.add_argument('--samples',type=int, default=64)
    p.add_argument('--gpu',action='store_true')
    p.add_argument('--view',type=int,choices=[1,2,3])
    opt = p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    OUT.mkdir(parents=True,exist_ok=True)
    start = time.perf_counter()
    scene = build(opt.view or 1,opt.gpu)
    scene.cycles.samples = opt.samples
    scene.render.resolution_x,scene.render.resolution_y = map(int,opt.res.lower().split('x'))
    print('Build %.2fs'%(time.perf_counter()-start),flush=True)
    for i in ([opt.view] if opt.view else [1,2,3]):
        set_view(scene,i)
        scene.render.filepath = str(OUT/f'hero_{i}.png')
        start = time.perf_counter()
        bpy.ops.render.render(write_still=True,scene=scene.name)
        print('View %d %.2fs'%(i,time.perf_counter()-start),flush=True)
        if sys.platform.startswith('linux'):
            import resource
            print('Peak RSS %.1f MiB'%(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024),flush=True)


if __name__ == '__main__':
    main()

