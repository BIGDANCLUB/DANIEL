"""単位は m。+Z が上、正面は -Y。kabe2 のシェーダーと建物の一括メッシュを共用。"""
from math import sin, cos, pi, tau, radians
import kit as K
from kit import bpy
from kabe2.landscape import Shader, Batch as BaseBatch
from mathutils import Vector

COLORS = dict(
    navy="202e46", coal="1a1d23", midnight="192235", tie="192d51", lapel="2a3a55",
    white="ecede6", pearl="cacec6", black="101116", ox="281e1d", hair="171313",
    olive="505238", camo="606143", khaki="928163", slate="45545f", red="ae1920",
    wine="6b1821", gold="e1ae54", chrome="9da8ae", brass="976239", steel="303c44",
    leather="211f21", wood="84482b", oak="be8051", walnut="44261e", ink="263138",
    sand="c99157", clay="b17249", mud="99603e", lime="dbb184", canvas="f0d8a2",
    plaster="8f928e", glass="243945", concrete="6f7371", pine="495334", moss="858352",
    teal="1a4146", green="627660", bank="a2a990", paper="e2daca", ash="57534f",
)
GLOW=dict(signal=("ff0903",6),lamp=("ffd084",6),neon=("67c7ff",4),hot=("ff5803",5),
          flame=("ffb320",8),screen=("9bcadd",1.25),ice=("c9f3ff",5),ember=("ff2200",2))
def rgb(code):
    return tuple((v/255)**2.2 for v in bytes.fromhex(COLORS.get(code,code)))

def mat(m):
    if not isinstance(m,str):return m
    name="ep4."+m
    if name in bpy.data.materials:return bpy.data.materials[name]
    if m in GLOW:
        code,power=GLOW[m]
        return K.mat(name,rgb(code),emit=rgb(code),emit_strength=power)
    metal=m in ("chrome","gold","brass","steel")
    gloss=metal or m in ("ox","glass","leather")
    c=rgb(m)
    obj=K.mat(name,c,.29 if gloss else .69)
    s=Shader(obj)
    if metal:s.bs.inputs['Metallic'].default_value=.71
    timber=m in ("wood","oak","walnut")
    if timber or m in ("clay","mud","lime","sand","concrete","plaster","camo","hair","canvas","navy","midnight","coal","leather"):
        p=s.node("TexCoord").outputs["Object"]
        if timber:p=s.scale(p,(.45,9,7))
        if m=="hair":p=s.scale(p,(12,1,4))
        tex=s.noise(p,14 if m=="camo" else 2.8 if timber or m in ("sand","clay","mud","lime") else 24,4)
        if m=="camo":
            stops=[(v,rgb(h)) for v,h in zip((.32,.399,.44,.52,.57,.62),("20251d","39372a","535533","757445","363d27","99855c"))]
        else:
            var=.68 if timber or m in ("sand","lime","clay","mud","hair") else .29
            stops=[(.28,tuple(x*(1-var) for x in c)),(.72,tuple(x*(1+var) for x in c))]
        s.link(s.ramp(tex,stops),s.bs.inputs[0])
        grain=s.noise(p,125 if timber or m in ("sand","clay","mud","lime","plaster","concrete") else 480,2)
        bp=s.node("Bump")
        bp.inputs["Strength"].default_value=.27
        bp.inputs["Distance"].default_value=.0025 if not timber else .0005
        s.link(grain,bp.inputs["Height"])
        s.link(bp.outputs[0],s.bs.inputs["Normal"])
    return obj

class Batch(BaseBatch):
    def add(self,verts,faces,m):
        super().add(verts,faces,mat(m))

def box(p,c,d,m,b=0,r=(0,0,0)):
    return K.obj(K.box_mesh(*d,b),mat(m),p,c,r)
def ball(p,c,d,m,r=(0,0,0),n=20):
    return K.obj(K.ellip_mesh(*d,n,n//2),mat(m),p,c,r)
def cyl(p,c,rad,h,m,top=None,r=(0,0,0),n=32):
    return K.obj(K.cyl_mesh(rad,rad if top is None else top,h,n),mat(m),p,c,r)
def line(p,pts,w,m,loop=False):
    o=K.poly_curve(pts,w,mat(m),cyclic=loop)
    o.parent=p
    o.data.bevel_resolution=1
    return o
def ring(p,c,rad,w,m):
    x,y,z=c
    return line(p,[(x+rad*cos(i*tau/48),y+rad*sin(i*tau/48),z) for i in range(48)],w,m,True)
def mesh(p,vs,fs,m,smooth=True,sub=0):
    me=bpy.data.meshes.new("surface")
    me.from_pydata(vs,[],fs)
    me.materials.append(None)
    me.update()
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(fs))
    o=K.obj(me,mat(m),p)
    if sub:
        mod=o.modifiers.new("smooth","SUBSURF")
        mod.render_levels=sub
    return o
def grid(p,rows,m,loop=False,sub=0):
    n=len(rows[0])
    return mesh(p,[v for row in rows for v in row],
        [(i+j,i+(j+1)%n,i+(j+1)%n+n,i+j+n) for i in range(0,n*(len(rows)-1),n) for j in range(n if loop else n-1)],m,True,sub)
def loft(p,profile,m,wave=0,n=32,sub=1):
    rows=[]
    for z,a,b,*extra in profile:
        x,y=extra or (0,0)
        row=[]
        for i in range(n):
            t=tau*i/n
            q=1+wave*(sin(7*t+z*5)+.6*cos(t*11-4*z)+.54*sin(3*t+z*33))
            row.append((x+a*sin(t)*q,y-b*cos(t)*q,z))
        rows.append(row)
    return grid(p,rows,m,True,sub)
def light(c,aim,power,color="ffffff",size=1,kind="AREA",angle=48):
    d=bpy.data.lights.new("light",kind)
    d.energy=power
    d.color=rgb(color)
    if kind=="AREA":d.shape="DISK"; d.size=size
    if kind=="SUN":d.angle=radians(size)
    if kind=="SPOT":d.spot_size=radians(angle);d.spot_blend=.67;d.shadow_soft_size=size
    o=bpy.data.objects.new("light",d)
    bpy.context.collection.objects.link(o)
    o.location=c
    K.W.aim(o,aim)
    return o
def sky(dusk=False):
    world=bpy.data.worlds.new("horizon")
    bpy.context.scene.world=world
    world.use_nodes=True
    world.cycles.sampling_method="NONE"
    s=Shader(world)
    bg=s.tree.nodes["Background"]
    z=s.node("SeparateXYZ",s.node("TexCoord").outputs["Generated"]).outputs[2]
    col=("ff9c45","be4c27","412c48") if dusk else ("ffddab","92abb2","3c6589")
    s.link(s.ramp(z,[(h,rgb(c)) for h,c in zip((.015,.19,.52),col)]),bg.inputs[0])
    bg.inputs[1].default_value=2.2
    light((4,9,1.6) if dusk else (-6,3,6),(0,0,0),7 if dusk else 5.1,"ff8b42" if dusk else "ffdaab",3,"SUN")
def fill(ambient=.16,fog=0,dusk=False):
    """拡散の反射は短いAOと環境色で近似。遠景を砂塵の色に溶かす。"""
    for m in bpy.data.materials:
        if not m.node_tree:continue
        m.cycles.emission_sampling='NONE'
        s=Shader(m)
        b=s.bs
        if not b or b.inputs["Emission Strength"].default_value:continue
        color=b.inputs[0]
        base=color.links[0].from_socket if color.links else tuple(color.default_value)
        ao=s.node("AmbientOcclusion",samples=1)
        ao.inputs["Distance"].default_value=.26
        f=s.node("MapRange",ao.outputs["AO"],0.,1.,ambient*.19,ambient).outputs[0]
        bounce=s.mix(s.mix(base,(.74,.85,1.05,1)),f)
        if fog:
            d=s.node("CameraData").outputs["View Distance"]
            fade=s.node("MapRange",d,fog*.045,fog,0.,.96).outputs[0]
            s.link(s.mix(base,(0,0,0,1),fade,"MIX"),color)
            bounce=s.mix(bounce,(1.25,.41,.14,1) if dusk else (.94,.68,.44,1),fade,"MIX")
        s.link(bounce,b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value=1
        b.inputs["Specular IOR Level"].default_value=.29
