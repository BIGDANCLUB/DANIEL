"""第4話。python3 film.py 場面名 出力先 [step [first last]]"""
import os,sys,time
from math import sin,cos,tau,pi,radians
sys.dont_write_bytecode=True
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path[:0]=[os.path.join(HERE,".."),os.path.join(HERE,"..","..","howto")]
import kit as K
from kit import bpy,fr
from atimeline import Timeline
from mathutils import Vector
from motion import Actor
import stage as S
from stage import box, ball, cyl, line, light

TL=Timeline(HERE)
SC=None

def at(i):
    return SC["lines"][i]["t"]

def view(target,height,angle=0,pitch=4,lens=55):
    a,b=map(radians,(angle,pitch))
    return tuple(Vector(target)+height*lens/36*Vector((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))),target,lens

def camera(start,end,*keys,stop=5.6):
    path=[(0,*start),*keys,((SC["nf"]-1)/30,*end)]
    cuts=[b[0] for a,b in zip(path,path[1:]) if b[0]-a[0]<.05]
    cam=K.campath(path,SC["nf"],cuts=cuts)
    if stop:
        cam.data.dof.use_dof=True
        cam.data.dof.aperture_fstop=stop
        for t,pos,target,lens in path:
            cam.data.dof.focus_distance=(Vector(pos)-Vector(target)).length
            cam.data.dof.keyframe_insert("focus_distance",frame=fr(t))
    return cam

def reset(info):
    global SC
    K.W.reset()
    K._MESH.clear()
    SC=info

def build(name):
    reset(TL.scene(name))
    SCENES[name](SC["nf"])

def portrait(kind,full):
    reset(dict(name=kind+("_full" if full else "_face"),nf=1))
    a=Actor(kind)
    a.look(1,-7,-1,gaze=.26)
    box(None,(0,1.2,1),(8,.1,6),"slate")
    box(None,(0,0,-.05),(9,9,.1),"concrete")
    light((-1.32,-1.62,2.45),(0,0,1.39),135,"ffe2c1",1.17)
    light((1,.74,2.19),(0,0,1.46),155,"b5dfff",.86)
    S.fill(.24)
    v=view((0,-.07 if not full else 0,(.91 if full else 1.565)*a.scale),(2.11 if full else .52)*a.scale,15 if full else 7,2,70)
    camera(v,v,stop=9)

def render(out,step=2,first=None,last=None,checks=False):
    os.makedirs(out,exist_ok=True)
    nf=SC["nf"]
    sc=bpy.context.scene
    K.W.render_setup(os.path.join(out,"f_####.png"),1,nf,res=K.RES,samples=int(os.getenv("SAMPLES","3")))
    sc.render.threads_mode="FIXED"
    sc.render.threads=4
    sc.render.compositor_device="CPU"
    sc.cycles.max_bounces=0
    sc.cycles.use_adaptive_sampling=False
    sc.cycles.denoising_prefilter="FAST"
    sc.cycles.sample_clamp_direct=7
    sc.render.use_persistent_data=True
    sc.render.image_settings.color_mode="RGB"
    sc.render.image_settings.compression=20
    sc.view_settings.exposure=0
    if checks:
        sc.render.resolution_percentage=int(os.getenv("SIZE","100"))
        frames=[1,nf//2+1,nf] if nf>1 else [1]
    else:
        frames=list(range(first or 1,(last or nf)+1,step))
        if (last or nf)==nf and frames[-1]!=nf:frames.append(nf)
    for i,f in enumerate(frames):
        fn=SC['name']+"_"+"abc"[i]+".png" if checks else f"f_{f:04d}.png"
        dest=os.path.abspath(os.path.join(out,fn))
        if not checks and os.path.isfile(dest):continue
        start=time.monotonic()
        sc.frame_set(f)
        sc.render.filepath=dest
        bpy.ops.render.render(write_still=True)
        print("frame",fn,round(time.monotonic()-start,2),flush=True)
