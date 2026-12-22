"""Cycles stills of the final embrace, using only appended copies of the film rigs."""
from pathlib import Path
import sys, os

OUT=Path(__file__).resolve().parent
WORK=OUT.parents[2]/"_work/mike/channel"
WORK.mkdir(exist_ok=True)
sys.dont_write_bytecode=True
os.environ.update(PYTHONDONTWRITEBYTECODE="1",TMPDIR=str(WORK),XDG_CACHE_HOME=str(WORK/"cache"),OPENBLAS_NUM_THREADS="1")
if os.nice(0)<15:
    os.nice(15-os.nice(0))
sys.path.insert(0,str(OUT.parent/"bus"))
import stage
stage.THREADS=2
os.environ["OMP_NUM_THREADS"]="2"
from acting import bpy, V, cam, lamp, reset, render, rad, sin, cos, cast, part, joint, update, rig, np
from home import wardrobe, foyer
from embrace6 import posture,hair
from fabric6 import Contact

def eyes(r):
    return joint(r,"LeftEye").lerp(joint(r,"RightEye"),.5)

def couple(scene,icon,full):
    m,e=cast("mike",True),cast("emily")
    wardrobe(e,True)
    for r in [m,e]:
        rig.lite(r, not full)
    contact=Contact(m,e)
    flow=hair(e)
    for o in e.children:
        keys=getattr(o.data,"shape_keys",None)
        if keys and "Wake" in keys.key_blocks:
            keys.key_blocks["Wake"].value=0
    flow["Drape"].value=1
    flow["FallForward"].value=.045
    posture(m,e,1.0324,1,.72)
    for r in [m,e]:
        k=part(r,"Skin").data.shape_keys.key_blocks
        k["Smile"].value=.20
        k["Relief"].value=.40
        k["CloseEyes"].value=1
        k["OpenMouth"].slider_min=-.2
        k["OpenMouth"].value=-.085
    contact.solve(1)
    at=eyes(m).lerp(eyes(e),.5)
    at.z-=.014 if icon else .012
    at.x+=.003
    az=rad(12)
    dist=1.36 if icon else 3.25
    height=.377 if icon else 1.529
    cam(at+V((sin(az),-cos(az),.04 if icon else -.042))*dist,at,36*dist/height,shake=0)
    scene.camera.data.sensor_fit="VERTICAL"
    scene.camera.data.sensor_height=36
    def soft(offset,power,h,size):
        lamp(at+V(offset),power,h,size,at)
    soft((.76,.49,.34),72,"ffa044",.86)
    soft((-.96,.26,.38),32,"ffad56",1.12)
    soft((-.72,-1.18,.36),91,"ffe2c7",1.28)
    soft((.74,-1.18,.08),38,"ffe9d6",1.19)
    scene.world.node_tree.nodes["Background"].inputs[0].default_value=(.063,.074,.100,1)
    scene.view_settings.exposure=-.93
    scene.render.film_transparent=True
    update()
    return e

def porch():
    from stage import box,mat
    foyer()
    for o in bpy.context.scene.objects:
        if abs(o.location.x-1.93)<.001 and abs(o.location.y-1.63)<.001:
            o.location.x+=.64
    trim=mat("b5b6bd",grain=14)
    box((2.91,.27,3.255),(1.8,4.3,.28),"324052",.02)
    box((2.1,2.42,3.35),(4.05,.8,.29),"273445",.016)
    box((2.1,2.02,3.38),(4.14,.115,.173),trim,.009)
    box((2.02,.27,3.265),(.10,4.36,.164),trim,.009)
    for o in bpy.context.scene.objects:
        if o.location.z>3.46 and (abs(o.location.y-2.53)<.001 or abs(o.location.x-3.7)<.001):
            o.hide_render=True
    lamp((.86,1.72,1.84),21,"ffad47",.39)
    cam((-1.34,-3.27,1.37),(-.23,1.7,1.67),24,shake=0)

def draw(name,full):
    s=reset(True)
    s.render.threads=2
    s.render.use_persistent_data=False
    if name=="porch":
        porch()
    else:
        couple(s,name=="icon",full)
    w,h,n={"icon":(800,800,40),"hug":(1312,1440,32),"porch":(2048,1152,12)}[name]
    scale=1 if full else (.65 if name=="icon" else .5)
    s.render.resolution_x=round(w*scale)
    s.render.resolution_y=round(h*scale)
    s.cycles.samples=n if full else 4
    s.cycles.use_denoising=True
    s.cycles.denoising_prefilter="ACCURATE"
    s.cycles.use_adaptive_sampling=full
    s.cycles.adaptive_threshold=.023
    s.cycles.adaptive_min_samples=7
    s.cycles.max_bounces=3 if full else 1
    s.cycles.sample_clamp_indirect=3
    s.render.image_settings.file_format="PNG"
    s.render.image_settings.color_mode="RGBA" if s.render.film_transparent else "RGB"
    s.render.image_settings.color_depth="8"
    path=WORK/(("art_" if full else "test_")+name+".png")
    print(path,s.cycles.samples,"samples",s.render.threads,"threads",flush=True)
    print(name,round(render(path),1),"seconds",flush=True)

if __name__=="__main__":
    assert sys.argv[1] in ("rough","final")
    for name in sys.argv[2:]:
        draw(name,sys.argv[1]=="final")
