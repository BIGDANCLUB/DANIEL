"""Small parametric modelling tools. Design space is Three XYZ, Blender is X,-Z,Y."""
from math import cos, sin, pi, atan2, sqrt, hypot, copysign, radians, ceil
from collections import defaultdict
from mathutils import Vector
import bpy

class Model:
    def clear(self, far):
        self.far = far
        self.origins = {}
        self.parents = {}
        self.geometry = defaultdict(list)
        self.userdata = {}
        self.part('World', parent=None)
        self.part('Coachwork')

    def part(self, name, pivot=None, parent='World', **metadata):
        self.active = name
        if name in self.parents:
            return
        self.parents[name] = parent
        self.origins[name] = Vector(pivot if pivot is not None else (0, 0, 0))
        if metadata:
            self.userdata[name] = metadata

    def add(self, mat, vertices, faces, flip=False, uv=None):
        if flip:
            faces = [tuple(reversed(f)) for f in faces]
        self.geometry[self.active].append((mat, vertices, faces, uv))

    def to_blender(self):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        objects, mats = {}, {}
        scene = bpy.context.scene
        scene.name = 'Ambulance'
        scene.unit_settings.system = 'METRIC'
        for name, parent in self.parents.items():
            origin = self.origins[name]
            batches = self.geometry[name]
            mesh = None
            if batches:
                vertices, polygons, ids, slots = [], [], [], {}
                texcoords = []
                for material, points, faces, uv in batches:
                    if material not in slots:
                        slots[material] = len(slots)
                    first = len(vertices)
                    vertices.extend((x-origin.x, origin.z-z, y-origin.y) for x,y,z in points)
                    polygons.extend(tuple(first+i for i in face) for face in faces)
                    ids.extend([slots[material]] * len(faces))
                    if uv:
                        texcoords.append((first, uv))
                mesh = bpy.data.meshes.new(name+'Mesh')
                mesh.from_pydata(vertices, [], polygons, shade_flat=False)
                for m in slots:
                    if m not in mats:
                        mats[m] = bpy.data.materials.new(m)
                        mats[m].diffuse_color = (*linear(PALETTE[m][0]), PALETTE[m][3])
                    mesh.materials.append(mats[m])
                mesh.polygons.foreach_set('material_index', ids)
                mesh.update()
                if mesh.validate(verbose=False):
                    raise ValueError('Invalid topology in '+name)
                mesh.set_sharp_from_angle(angle=radians(58))
                if texcoords:
                    uvmap = mesh.uv_layers.new(name='Lettering', do_init=False)
                    lookup = {start+i:t for start,uv in texcoords for i,t in enumerate(uv)}
                    uvdata = []
                    for face in polygons:
                        for vertex in face:
                            u,v = lookup.get(vertex,(0,0))
                            uvdata.extend((u,1-v))
                    uvmap.data.foreach_set('uv',uvdata)
            obj = bpy.data.objects.new(name, mesh)
            scene.collection.objects.link(obj)
            if parent:
                obj.parent = objects[parent]
                origin = origin-self.origins[parent]
            obj.location = (origin.x, -origin.z, origin.y)
            objects[name] = obj
        bpy.context.view_layer.update()

car = Model()
part = car.part

def linear(hexcolor):
    def channel(c):
        return c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4
    return tuple(channel(int(hexcolor[i:i+2],16)/255) for i in (0,2,4))

# sRGB, metallic, roughness, opacity, optional clearcoat strength
PALETTE = {}
def colour(name, rgb, metal=.05, rough=.4, alpha=1., coat=0):
    PALETTE[name] = (rgb,metal,rough,alpha,coat)

colour('Paint','f7f8f5',.43,.255,1,.57)
colour('Stripe','d20920',.3,.235,1,.5)
colour('Marking','182c41',.17,.34)
colour('Gasket','191b20',.03,.6)
colour('Seal','292e36',.13,.48)
colour('Well','101217',.02,.82)
colour('Intake','08090c',0,.51)
colour('Obsidian','11141a',.46,.19,1,.25)
colour('Chrome','e9eef4',.97,.13)
colour('Alloy','bac1ca',.84,.26)
colour('Satin','828c99',.78,.35)
colour('Graphite','3c434d',.63,.31)
colour('Mirror','b8c9d4',1,.053)
colour('Window','527a89',.21,.106,.23)
colour('Windshield','466373',.18,.11,.265)
colour('Tint','1e3546',.38,.122,1,.52)
colour('Frost','bfd4db',.34,.211,1,.65)
colour('FrostBack','9baeb5',.12,.35)
colour('Etching','d8e4e9',.27,.33)
colour('Plate','f2f1e5',.16,.42)
colour('Tyre','211f21',.01,.70)
colour('Sidewall','292a2e',.01,.61)
colour('Tread','1a191c',0,.76)
colour('Rotor','77746f',.82,.4)
colour('Blackout','231c24',.3,.24)
colour('Lens','9abfd9',.26,.12,.15)
colour('Projector','8eb9d8',.62,.112)
colour('Headlamp','def3ff',.32,.17)
colour('Day running','deefff',.21,.19)
colour('Indicator','ff920e',.27,.22,1,.35)
colour('Stop','db0012',.3,.20,1,.38)
colour('Brake strip','fc2020',.14,.2)
colour('Ruby lens','e90016',.095,.134,.40,.5)
colour('Garnet','600316',.4,.21,1,.32)
colour('Ruby','c80820',.33,.21,1,.52)
colour('Lamp core','f8252d',.21,.19,1,.32)
colour('Flare','ff7570',.18,.2)
colour('Reflector','fa2532',.21,.31,1,.4)
colour('Prism','fff5dc',.42,.32)
colour('Liner','737c82',.03,.72)
colour('Dashboard','293039',.07,.56)
colour('Leather','384047',.06,.57)
colour('Fabric','52606b',0,.83)
colour('Stitch','96a0a5',0,.61)
colour('Gauge','82c9e2',.11,.28)
colour('Screen','0a1c2c',.34,.16)
colour('Medic','bfcac6',.08,.4)

def steps(n, low=1):
    return low if car.far else n

def seq(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]

def mix(a,b,k):
    return a+(b-a)*k

def interp(table,v):
    for (u,a),(w,b) in zip(table,table[1:]):
        if v<=w:
            return mix(a,b,max(0.,(v-u)/(w-u)))
    return table[-1][1]

def axes(center=(0,0,0), u=(1,0,0), v=(0,1,0), d=(0,0,1)):
    a,b,c = center
    i,j,k = u
    l,m,n = v
    x,y,z = d
    return lambda s,t,h=0: (a+s*i+t*l+h*x, b+s*j+t*m+h*y, c+s*k+t*n+h*z)

front = axes()
top = axes(v=(0,0,1),d=(0,1,0))
def side(sign):
    return axes(u=(0,0,1), d=(sign,0,0))

def offset(frame, x=0,y=0,z=0, sx=1, sy=1, sz=1):
    return lambda u,v,d=0: frame(x+sx*u,y+sy*v,z+sz*d)

def mirrored(frame,x,y,d):
    e=.00005
    p=Vector(frame(x,y,d))
    u=Vector(frame(x+e,y,d))-p
    v=Vector(frame(x,y+e,d))-p
    w=Vector(frame(x,y,d+e))-p
    return u.cross(v).dot(w)<0

def strips(n,m,cycle=False):
    return [(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)
            for i in range(m-1) for j in range(n if cycle else n-1)]

def grid(mat,frame,us,vs,d=0,flip=False,lettering=False):
    """Skinned patch. u,v are local parameters, d points out of the shell."""
    verts=[frame(u,v,d) for v in vs for u in us]
    flip ^= mirrored(frame,us[len(us)//2],vs[len(vs)//2],d)
    flip ^= (us[-1]-us[0])*(vs[-1]-vs[0])<0
    uv=None
    if lettering:
        uv=[(i/(len(us)-1),1-j/(len(vs)-1)) for j in range(len(vs)) for i in range(len(us))]
    car.add(mat,verts,strips(len(us),len(vs)),flip,uv)

def panel(mat,frame,u0,u1,v0,v1,d=0,nu=1,nv=1,flip=False):
    grid(mat,frame,seq(u0,u1,nu),seq(v0,v1,nv),d,flip)

def rr(x,y,w,h,r=0,n=4,nu=1,nv=1):
    """Rounded outline CCW. Arc order BR TR TL BL. Equal samples make matching rings."""
    if not r or not n:
        corners=[(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2),(x-w/2,y-h/2)]
        path=[]
        for j,(a,b) in enumerate(corners):
            c,e=corners[(j+1)%4]
            k=nv if j%2==0 else nu
            path.extend((mix(a,c,i/k),mix(b,e,i/k)) for i in range(k))
        return path
    r=min(r,w*.499,h*.499)
    arcs=[]
    for i,(s,t) in enumerate(((1,-1),(1,1),(-1,1),(-1,-1))):
        arcs.append([(x+s*(w/2-r)+r*cos(a),y+t*(h/2-r)+r*sin(a))
                     for a in seq((i-1)*pi/2,i*pi/2,n)])
    path=[]
    for j,arc in enumerate(arcs):
        path.extend(arc)
        a,b=arc[-1]
        c,e=arcs[(j+1)%4][0]
        k=nv if j%2==0 else nu
        path.extend((mix(a,c,i/k),mix(b,e,i/k)) for i in range(1,k))
    return path

def loft(mat,frame,rings,cap=False,reverse=False):
    """Join CCW rings from inboard to outboard. A ring is ([(u,v),...], depth)."""
    n=len(rings[0][0])
    assert all(len(loop)==n for loop,d in rings)
    verts=[frame(u,v,d) for loop,d in rings for u,v in loop]
    x,y = rings[-1][0][0]
    faces=strips(n,len(rings),True)
    if cap:
        faces.append(tuple(reversed(range(n))))
        faces.append(tuple(range(len(verts)-n,len(verts))))
    car.add(mat,verts,faces,mirrored(frame,x,y,rings[-1][1]) ^ reverse)

def slab(mat,f,x,y,d,w,h,depth,r=0,bevel=0,n=4,nu=1,nv=1):
    """Radiused solid with independently eased front/back lips."""
    b=min(bevel,depth*.48,w*.46,h*.46)
    if car.far:
        b=0
        n=1 if r and min(w,h)>.085 else 0
        nu=nv=1
    if b>0 and r<1.08*b:
        r=1.08*b
    curve=[(0,-depth/2),(0,depth/2)]
    if b:
        curve=[(b,-depth/2),(.25*b,-depth/2+.32*b),(0,-depth/2+b),
               (0,depth/2-b),(.25*b,depth/2-.32*b),(b,depth/2)]
    loft(mat,f,[(rr(x,y,w-2*q,h-2*q,max(0,r-q),n,nu,nv),d+z) for q,z in curve],True)

def box(mat,c,size,r=0,n=3):
    x,y,z=c
    w,h,t=size
    slab(mat,front,x,y,z,w,h,t,r,r*.90,n)

def bezel(mat,f,x,y,d,w,h,r,width,depth=0,n=5,nu=1,nv=1):
    if car.far:
        n=1 if r>width else 0
        nu=nv=1
    def loop(q):
        return rr(x,y,w-2*q,h-2*q,max(.0005,r-q),n,nu,nv)
    rings=[(loop(0),d-depth)]
    if depth:
        rings.extend([(loop(.18*width),d), (loop(.8*width),d)])
    rings.append((loop(width),d-depth*.55))
    loft(mat,f,rings)

def tube(mat,points,r,n=8,closed=False):
    pts=[Vector(p) for p in points]
    if closed and (pts[0]-pts[-1]).length<.00001:
        pts=pts[:-1]
    n=min(4,n) if car.far else n
    verts=[]
    for j,p in enumerate(pts):
        t=(pts[(j+1)%len(pts)] if j<len(pts)-1 or closed else p)-(pts[j-1] if j or closed else p)
        t.normalize()
        if not j:
            i=t.orthogonal().normalized()
        else:
            i=(i-t*t.dot(i)).normalized()
        k=t.cross(i)
        for a in range(n):
            angle=a*2*pi/n
            verts.append(p+r*(cos(angle)*i+sin(angle)*k))
    faces=strips(n,len(pts)+int(closed),True)
    if closed:
        faces=[tuple(i%len(verts) for i in f) for f in faces]
    else:
        faces+=[tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))]
    car.add(mat,verts,faces)

def pipe(mat,f,path,r=.004,n=7,d=0,closed=False):
    tube(mat,[f(u,v,d) for u,v in path],r,n,closed)

def spun(mat,f,x,y,profile,n=32,cap=False):
    circles=[(cos(2*pi*i/n),sin(2*pi*i/n)) for i in range(n)]
    loft(mat,f,[([(x+r*a,y+r*b) for a,b in circles],d) for r,d in profile],cap)

def disc(mat,f,x,y,d,r,h,n=32,b=0):
    if car.far:
        b=0
        n=min(n,12)
    profile=[(r,d-h/2),(r,d+h/2)]
    if b:
        profile=[(r-b,d-h/2),(r,d-h/2+b),(r,d+h/2-b),(r-b,d+h/2)]
    spun(mat,f,x,y,profile,n,True)

def label(f,x,y,d,w,h):
    grid('Marking',f,seq(x-w/2,x+w/2,steps(16,6)),seq(y-h/2,y+h/2,steps(6,4)),d,lettering=True)
