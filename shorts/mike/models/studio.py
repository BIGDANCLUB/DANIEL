"""Blender building blocks. Objects are built in metres, applied transforms."""
from body import *
import bpy,time
from mathutils import Vector,Matrix
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from math import sin,cos,pi,radians

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.temporary_directory=str(TMP)
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.render.threads_mode='FIXED'
    s.render.threads=2
    s.cycles.max_bounces=3
    s.cycles.diffuse_bounces=1
    s.cycles.glossy_bounces=2
    s.cycles.transparent_max_bounces=8
    s.cycles.use_denoising=True
    s.cycles.use_adaptive_sampling=False
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='JPEG'
    s.render.image_settings.quality=96
    s.view_settings.view_transform='Standard'
    s.view_settings.look='None'
    s.view_settings.exposure=-.455
    s.cycles_curves.shape='THICK'
    s.cycles_curves.subdivisions=1
    s.world=bpy.data.worlds.new('Fill')
    s.world.use_nodes=True
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.43,.44,.46,1)
    return s

def link(data,name):
    o=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(o)
    return o

def aim(o,point):
    o.rotation_euler=(Vector(point)-o.location).to_track_quat('-Z','Y').to_euler()

def studio(evening=False):
    cam=link(bpy.data.cameras.new('Lens'),'Lens')
    bpy.context.scene.camera=cam
    cam.data.type='ORTHO'
    def area(name,p,w,size,color,target=(0,0,1.3)):
        d=bpy.data.lights.new(name,'AREA')
        o=link(d,name)
        o.location=p
        d.energy=w
        d.shape='DISK'
        d.size=size
        d.color=color
        aim(o,target)
    area('Window',(-1.7,-2.1,3.45),115,2.95,(1,.984,.962))
    area('Book light',(2,-2,1.85),78,2.8,(.97,.986,1))
    area('Edge',(1.15,.95,2.8),117,2.4,(1,.98,.95))
    if evening:
        area('Sunset',(-1,1,2.4),360,1,(1,.43,.16))
        bpy.context.scene.world.color=(.2,.15,.21)
    return cam

def view(cam,z,span,angle=0,y=-.04,x=0,pitch=0):
    p=Vector((x,y,z))
    r=radians(angle)
    cam.location=p+Vector((-sin(r),-cos(r),math.tan(radians(pitch))))*4
    cam.data.ortho_scale=span
    aim(cam,p)
def render(path,w=480,h=480,samples=4):
    # Only resume gallery frames in the isolated staging directory. A regular
    # rebuild always renders anew, including shots whose camera has changed.
    if OUT.parent==TMP and path.exists() and path.name.startswith(('motion_','mike','emily')) and path.suffix=='.jpg':
        from PIL import Image
        newest=max(p.stat().st_mtime for p in [*OUT.glob('*.blend'),*Path(__file__).parent.glob('*.py')] if p.name!='studio.py')
        if path.stat().st_mtime>=newest:
            try:
                with Image.open(path) as old:
                    old.load()
                    if old.size==(w,h):return 0
            except OSError:pass
    s=bpy.context.scene
    s.render.resolution_x=w;s.render.resolution_y=h
    s.cycles.samples=samples
    s.render.filepath=str(path)
    t=time.monotonic()
    # A stopped caller can leave a renderer finishing its last frame.
    # Serialize across independent invocations sharing this work directory.
    import fcntl
    with (TMP/'.cycles.lock').open('a') as guard:
        fcntl.flock(guard,fcntl.LOCK_EX)
        bpy.ops.render.render(write_still=True)
    dt=time.monotonic()-t
    print('FRAME',path.name,round(dt,3),flush=True)
    return dt

def rgb(color):
    if isinstance(color,str):
        return tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))
    return tuple(color)
def mat(label,col,rough=.48,metal=0,texture=None,cut=False,bump=0):
    m=bpy.data.materials.new(label)
    m.use_nodes=True
    c=rgb(col)+(1,)
    m.diffuse_color=c
    nt=m.node_tree
    p=nt.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=c
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if texture:
        tex=nt.nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(str(texture),check_existing=True)
        tex.location=(-760,100)
        if cut:
            nt.links.new(tex.outputs['Alpha'],p.inputs['Alpha'])
        else:
            mix=nt.nodes.new('ShaderNodeMixRGB')
            mix.blend_type='MULTIPLY'
            mix.location=(-410,120)
            mix.inputs[0].default_value=1
            mix.inputs[2].default_value=c
            nt.links.new(tex.outputs[0],mix.inputs[1])
            nt.links.new(mix.outputs[0],p.inputs['Base Color'])
    if bump:
        tc=nt.nodes.new('ShaderNodeTexCoord')
        tc.location=(-960,-340)
        noise=nt.nodes.new('ShaderNodeTexNoise')
        noise.location=(-690,-340)
        noise.inputs['Scale'].default_value=1150
        noise.inputs['Detail'].default_value=2
        nt.links.new(tc.outputs['Object'],noise.inputs[0])
        b=nt.nodes.new('ShaderNodeBump')
        b.location=(-390,-330)
        b.inputs['Strength'].default_value=bump
        b.inputs['Distance'].default_value=.00024
        nt.links.new(noise.outputs[0],b.inputs['Height'])
        nt.links.new(b.outputs[0],p.inputs['Normal'])
    return m
def param(m,k,v):
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs[k].default_value=v
    return m

def geo(name,v,f,m,uv=None,sub=0,bind='Head',smooth=True):
    me=bpy.data.meshes.new(name)
    me.from_pydata((np.asarray(v)*.01).tolist(),[],list(f))
    me.update()
    o=link(me,name)
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    if uv is not None:
        u=me.uv_layers.new(name='UVMap')
        u.data.foreach_set('uv',np.asarray(uv,'f').ravel())
    me.materials.append(m)
    if sub:
        mod=o.modifiers.new('Finish','SUBSURF')
        mod.levels=mod.render_levels=sub
    if isinstance(bind,str):
        o.vertex_groups.new(name=bind).add(list(range(len(v))),1,'REPLACE')
    elif bind is not None:
        for i,k in enumerate(weights):
            w=np.round(bind[:,i]*255).astype(int)
            if np.any(w):
                g=o.vertex_groups.new(name=k)
                for val in np.unique(w[w>0]):g.add(np.where(w==val)[0].tolist(),val/255,'REPLACE')
    return o
def grids(n,m,wrap=True):
    t=np.arange(n*m).reshape(n,m)
    if wrap:t=np.column_stack([t,t[:,0]])
    return np.stack([t[:-1,:-1],t[:-1,1:],t[1:,1:],t[1:,:-1]],2).reshape(-1,4)
def grid(name,v,m,wrap=True,flip=False,**kw):
    p=np.asarray(v)
    f=grids(*p.shape[:2],wrap)
    return geo(name,p.reshape(-1,3),f[:,::-1] if flip else f,m,**kw)
def ball(name,c,r,m,bind='Head',n=16,basis=None):
    t=np.linspace(-pi/2+.005,pi/2-.005,n//2+1)[:,None]
    a=np.arange(n)*2*pi/n
    v=np.stack(np.broadcast_arrays(np.cos(t)*np.cos(a),np.cos(t)*np.sin(a),np.sin(t)),2)*r
    if basis is not None:v=v@np.asarray(basis)
    return grid(name,v+c,m,bind=bind)
def norm(a):
    return a/np.maximum(1e-9,np.linalg.norm(a,axis=-1,keepdims=True))
def sweep(p,r,n=8,axis=None):
    p=np.asarray(p)
    t=norm(np.gradient(p,axis=0))
    if axis is None:
        axis=np.eye(3)[np.argmin(np.max(abs(t),axis=0))]
    u=norm(np.cross(t,axis)); b=np.cross(t,u)
    a=np.arange(n)[:,None]*2*pi/n
    return p[:,None]+np.broadcast_to(r,(len(p),))[:,None,None]*(u[:,None]*np.cos(a)+b[:,None]*np.sin(a))
def tube(name,p,r,m,bind='Head',n=8,**kw):
    return grid(name,sweep(p,r,n),m,bind=bind,**kw)
def spline(p,n):
    return CubicSpline(np.linspace(0,1,len(p)),p)(np.linspace(0,1,n))

class Actor:
    def __init__(self,name):
        self.name=name
        self.main=name in ('emily','mike')
        self.fem=name in ('emily','npc_woman','npc_b')
        self.v=body(name)
        self.eye=loc(self.v,'helper-l-eye')
        self.w=np.zeros((len(self.v),len(weights)))
        for i,w in enumerate(weights.values()):
            self.w[w[:,0].astype(int),i]=w[:,1]
        self.tree=cKDTree(self.v[:N])
        self.delta={}
    def near(self,v,k=5):
        d,i=self.tree.query(np.array(v).reshape(-1,3),k=k)
        w=1/(d**2+.06)
        return (self.w[i]*w[:,:,None]).sum(1)/w.sum(1)[:,None]

class Bundle:
    """Combine many tapered strokes into one mesh with a shared material."""
    def __init__(self):
        self.v=[];self.f=[];self.size=0;self.uv=[]
    def add(self,v,uv=None,wrap=True):
        v=np.asarray(v)
        f=grids(*v.shape[:2],wrap)
        self.v.append(v.reshape(-1,3))
        if uv is not None:self.uv.append(uv.reshape(-1,2)[f])
        self.f.append(f+self.size)
        self.size+=v.size//3
    def create(self,label,m,**kw):
        return geo(label,np.vstack(self.v),np.vstack(self.f),m,np.vstack(self.uv) if self.uv else None,**kw)
