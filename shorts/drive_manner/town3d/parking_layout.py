"""Production blocking, world-space anchors and shot recipes for script v3."""

from math import degrees
from mesh import V, ry
import flap
import meter
import parking_print as art


def add(settings):
    def at_meter(p):
        return (V(meter.METER)+ry(meter.YAW)@p).round(6).tolist()
    for bay in settings["bays"]:
        i = bay["id"]
        x,_,z = bay["center"]
        bay["numberSign"] = dict(node=f"Bay_tag_{i}",position=[x,*meter.TAG[1:]],paint=[x,0,7.06])
        bay["lock"] = dict(node=f"Lock_{i}",position=[x,0,z],flap=f"Flap_{i}",
                           pivot=(V(bay["center"])+flap.PIN).round(6).tolist(),axis=[1,0,0],
                           down=0, up=flap.UP)
    settings["coinParking"] = dict(
        operator=art.PARK,
        coordinates="World metres. Flap angles in local radians. Facing yaw in degrees, baked into meshes.",
        delaySeconds=300, yenPerBay=400, minutes=30, fictionalRate=True,
        cue16=[dict(bay=3,start=0,duration=.48),dict(bay=4,start=.57,duration=.48)],
        meter=dict(node="Pay_station",position=meter.METER,yaw=degrees(meter.YAW),
            display=dict(node="Meter_screen",material="Meter LCD",position=at_meter(meter.LCD),
                default="input",states={k:dict(text=v,file=f"parking/screen_{k}.png") for k,v in art.SCREENS.items()})),
        signs=[
            dict(node="Rule_sign",position=meter.RULES,face=(V(meter.RULES)+meter.RULE_FACE).round(6).tolist(),
                 yaw=0,file="parking/rules.png",lines=[art.LOCK,art.ONE,art.BOTH,art.RATE]),
            dict(node="Tariff_sign",position=at_meter(meter.TARIFF),
                 face=at_meter(V(meter.TARIFF)+[0,0,.058]),yaw=degrees(meter.YAW),
                 file="parking/rate.png",lines=[art.RATE,art.LOCK])],
        beginner=dict(file="kei_yellow_beginner.glb",nodes=["Wakaba_Front","Wakaba_Rear"]),
        timer=dict(firstSecond=238,lastSecond=300,file="parking/timer_%03d.png",command="python parking_print.py"))
    settings["blocking"]["turning"]=dict(position=[.63,0,9.44],yaw=-111)
    settings["blocking"]["beginner"]=dict(position=[2.25,0,9.33],yaw=-22)
    cameras = settings["cameras"]
    def shot(key,pos,aim,fov,aspect=(9,16), **kw):
        cameras["lot_"+key]=dict(position=pos,target=aim,verticalFov=fov,aspect=aspect,
            file="lot_"+key+".jpg",**kw)
    def pay(key,p,q,fov,**kw):
        shot(key,at_meter(p),at_meter(q),fov,**kw)
    shot("wide",[-2.7,6.09,16.27],[-.96,.39,4.46],48,(16,9),shadowRadius=13)
    shot("sign",[1.371,1.494,3.28],[1.54,1.547,1.155],52,shadowRadius=2)
    pay("rate",[-.14,1.844,2.36],[0,2.55,-.305],32,aspect=(5,4),shadowRadius=2.4)
    pay("meter",[.524,1.467,2.24],[0,.997,.115],51,shadowRadius=2.8)
    pay("keypad",[-.068,1.19,.996],[0,1.124,.237],64,shadowRadius=1.4,aperture=.0035)
    for k in art.SCREENS:
        pay("screen_"+k, [.067,1.411,.807],meter.LCD,26,aspect=(16,9),near=.018,shadowRadius=1.3,screen=k)
    for name,raised in [("down",[]),("up",[3])]:
        shot("flap_"+name,[-2.117,.628,6.579],[-1.25,.054,4.798],31,(16,9),
             raised=raised,shadowRadius=1.85,aperture=.008)
    for name,raised in [("before",[]),("after",[3,4])]:
        shot("van_"+name,[0,7.52,10.43],[0,.36,4.89],59,van=True,raised=raised,shadowRadius=6)
    for i,x in [(3,-1.25),(4,1.25)]:
        sign=x/abs(x)
        shot("lock_"+str(i),[sign*2.56,.327,5.672],[x*1.14,.12,4.836],30,(16,10),van=True,
             raised=[3] if i==3 else [3,4],shadowRadius=1.5,aperture=.007)
    shot("front",[1.536,1.079,12.787],[1.85,.817,10.39],46,(4,5),kei="beginner",shadowRadius=3.9)
    shot("rear",[3.026,1.221,5.834],[2.809,.83,8.04],47,(4,5),kei="beginner",shadowRadius=3.9)
    shot("turn",[-4.05,2.758,10.36],[.20,.85,8.167],64,van=True,kei="turning",shadowRadius=7)
