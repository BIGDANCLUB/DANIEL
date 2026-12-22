"""Render the channel artwork in independent Cycles passes, one at a time."""
from pathlib import Path
import os, sys

ROOT_DIR = Path(__file__).resolve().parents[3]
TMP = ROOT_DIR / "_work/mike/channel"
TMP.mkdir(exist_ok=True)
sys.dont_write_bytecode = True
os.environ.update(PYTHONDONTWRITEBYTECODE="1", TMPDIR=str(TMP),
                  XDG_CACHE_HOME=str(TMP / "cache"), OPENBLAS_NUM_THREADS="1")
if os.nice(0) < 15:
    os.nice(15 - os.nice(0))
sys.path.insert(0, str(ROOT_DIR / "shorts/mike/bus"))
import stage
stage.THREADS = 2
os.environ["OMP_NUM_THREADS"] = "2"
from acting import (V, bpy, cam, reset, render, cast, rad, rig, joint, face,
                    xyz, absolute, rotate, reach, curl, gait, lamp, update, SHOTS, part)
from home import wardrobe, run_in
from embrace6 import embrace

# Width, height, vertical coverage in metres at eye level, camera distance,
# minimum target samples for a full-quality portrait.
FRAMES = {
    "icon_A": (800,800,.32,1.04,32),
    "icon_B": (800,800,.423,1.29,30),
    "icon_C": (800,800,.599,1.56,28),
    "walk": (880,1440,1.885,3.31,22),
    "wait": (816,1440,2.10,3.55,22),
    "hug": (1232,1440,1.65,3.25,24),
    "hero": (1104,1440,1.50,2.76,28),
}
def centre(r):
    return joint(r,"LeftEye").lerp(joint(r,"RightEye"),.5)

def portrait(name, full):
    couple = name in ("hug","icon_B")
    hot = name in ("icon_C","hero","walk","icon_A")
    if name!="wait":
        m = cast("mike", True)
        rig.lite(m,not full)
    if couple or name=="wait":
        e = cast("emily")
        rig.lite(e,not full)
        wardrobe(e,couple)
    if couple:
        embrace(m,e,run_in)(SHOTS["hug"][1]-.12,.96,"hug")
        at=centre(m).lerp(centre(e),.5)
        at.z-=.021 if name=="icon_B" else .024
        az=rad(12)
        tilt=.048
    elif name=="wait":
        e.rotation_euler.z=rad(-39)
        rotate(e,"Spine2",xyz(-2,2,-6))
        absolute(e,"Head",xyz(-4,-4,-5))
        face(e,0,look=-8,down=-4,Smile=.35,Relief=.13,JoyTears=.28,OpenMouth=.035)
        at=centre(e)
        at.z+=.023
        az=0
        tilt=-.028
    else:
        if name=="icon_A":
            m.rotation_euler.z=rad(-19)
            absolute(m,"Head",xyz(1,4,35))
            face(m,0,look=-11,down=-1,Smile=.55,Focus=.14,OpenMouth=0)
        if name=="icon_C":
            rotate(m,"LeftShoulder",xyz(0,-4,-15))
            reach(m,"Left",(.058,-.242,1.471),(.36,-.26,1.13),
                  (-.98,-.025,.17),(.1,1,-.05))
            curl(m,"Left",6)
            for f,a in zip(["Index","Middle","Ring","Pinky"],[5,0,-4,-7]):
                rotate(m,"LeftHand"+f+"1",xyz(a,5))
            for j in (1,2,3):
                rig.point(m,"LeftHandThumb"+str(j),(-.66,.095,.81 if j==1 else .48))
            m.rotation_euler.z=rad(-7)
            absolute(m,"Head",xyz(4,-3,-3))
            face(m,0,look=9,down=-4,Focus=.51,Smile=.27,OpenMouth=0)
        if name=="walk":
            gait(m,0,(0,0,0),61,1.21,1.18,phase=.125)
            absolute(m,"Head",xyz(-2,-1,-14))
            rig.point(m,"RightHand",(-.07,-.43,-1))
            curl(m,"Right",25)
            for j in (1,2,3):
                rig.point(m,"RightHandThumb"+str(j),(.17,-.82,-.65*j))
            face(m,0,look=7,down=3,Relief=.25,Smile=.37,OpenMouth=.01)
        if name=="hero":
            gait(m,0,(0,0,0),-4,1.34,1.12,phase=.55)
            absolute(m,"Head",xyz(6,1,4))
            face(m,0,down=-5,Focus=.85,OpenMouth=0)
            reach(m,"Left",(.292,-.411,1.135),(.32,-.04,1.15),
                  (-.27,-.71,-.76),(-1,.15,.17))
            curl(m,"Left",61)
            for j in (1,2,3):
                rig.point(m,"LeftHandThumb"+str(j),(-.79,-.47,-.37*j))
        at=centre(m)
        at.z-=dict(icon_A=.017,icon_C=.136,walk=.021,hero=.005)[name]
        az=0
        tilt=dict(icon_A=.011,icon_C=-.02,walk=-.06,hero=-.119)[name]
    update()
    from math import sin,cos
    _,_,height,dist,_=FRAMES[name]
    cam(at+V((sin(az),-cos(az),tilt))*dist,at,36*dist/height,shake=0)
    sc=bpy.context.scene
    sc.camera.data.sensor_fit="VERTICAL"
    sc.camera.data.sensor_height=36
    # Warm doorway key, cool sky fill, separate fire and porch practicals.
    def soft(delta,power,h,size):
        lamp(at+V(delta),power,h,size,at)
    if hot:
        soft((-.85,.52,.24),175 if name!="hero" else 340,"ff650e",.67)
        soft((1.05,.36,.41),126 if name!="hero" else 280,
             "ff9a38" if name in ("hero","icon_A") else "91aaff",.72)
        soft((.71,-1.15,.74),95 if name!="hero" else 63,"ffe2c7",1.06)
        soft((-.87,-1.04,.21),27,"9dcfff",1.34)
        soft((-.08,-1.55,.097),8,"ffecd9",.46)
    else:
        soft((.76,.49,.34),196,"ff9e37",.75)
        soft((-.96,.26,.58),130,"9ecaff",1.12)
        soft((-.72,-1.18,.56),104,"ffe1c1",1.15)
        soft((.74,-1.18,.11),41,"ffe5ce",1.19)
    sc.world.node_tree.nodes["Background"].inputs[0].default_value=(.058,.087,.158,1)
    sc.view_settings.exposure = -1.07 if name!="hero" else -.84
    sc.render.film_transparent=True

def draw(name, full):
    sc=reset(True)
    sc.render.threads=2
    sc.render.use_persistent_data=False
    if name in FRAMES:
        portrait(name,full)
        w,h,_,_,samples=FRAMES[name]
    else:
        from sets import environment
        w,h,samples=environment(name)
    scale=1 if full else .375
    sc.render.resolution_x=round(w*scale)
    sc.render.resolution_y=round(h*scale)
    sc.cycles.samples=samples if full else 3
    sc.cycles.use_denoising=True
    sc.cycles.denoising_prefilter="ACCURATE"
    sc.cycles.use_adaptive_sampling=full
    sc.cycles.adaptive_threshold=.028
    sc.cycles.adaptive_min_samples=6
    sc.cycles.max_bounces=3 if full else 1
    sc.cycles.sample_clamp_indirect=3
    sc.render.image_settings.file_format="PNG"
    sc.render.image_settings.color_mode="RGBA" if sc.render.film_transparent else "RGB"
    sc.render.image_settings.color_depth="8"
    out=TMP/(("final_" if full else "rough_")+name+".png")
    print("Starting",out,sc.cycles.samples,"samples",sc.render.threads,"threads",flush=True)
    print(name,round(render(out),1),"seconds",flush=True)

if __name__=="__main__":
    assert sys.argv[1] in ("rough","final")
    for key in sys.argv[2:] or [*FRAMES,"road","door","garden"]:
        draw(key,sys.argv[1]=="final")
