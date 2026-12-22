"""Warm porch at the end of a blue garden. The catch runs across cuts in world space."""
from acting import *


def foyer():
    bg=bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value=(.055,.145,.356,1)
    wood=mat("805849",grain=10)
    trim=mat("c4beb2",grain=25)
    brass=mat("9e6946",.28,.78)
    amber=mat("ffbc62",light=6)
    warm=mat("ffab4d",light=1.28)
    # Entrance faces along the walk. Return wall with a lit bay window.
    for i in range(28):
        for x,y,dx,dy in [(3.7,0,.16,10),(2.1,2.53,3.24,.16)]:
            box((x,y,i*.153),(dx,dy,.151),mat("36526a",grain=34),.008)
    for i in range(-26,19):
        box((0,i*.23,-.041),(11,.226,.078),wood,.006)
    for y in (-1.63,1.63):
        for x in (1.93,3.42):
            box((x,y,1.54),(.157,.157,3.1),trim,.008)
            box((x,y,.31),(.215,.215,.63),trim,.012)
            box((x,y,.55),(.26,.26,.07),trim,.01)
        box((3.37,y*.74,1.91),(.23,.25,.45),amber,.03)
        for z in (1.67,2.15):
            box((3.37,y*.74,z),(.29,.32,.073),brass,.01)
        for i in (-1,1):
            rod((3.25,y*.74+i*.113,1.68),(3.25,y*.74+i*.113,2.14),.013,brass)
    box((3.51,0,1.27),(.13,1.4,2.54),"234048",.026)
    for i in (-1,1):
        box((3.39,i*.72,1.28),(.17,.093,2.59),trim,.009)
        box((3.43,i*.32,1.72),(.06,.56,1.18),warm,.025)
        box((3.43,i*.32,.56),(.06,.56,.9),"1b313f",.023)
        for j in range(3):
            box((3.38,i*.32,1.32+.38*j),(.048,.59,.04),trim)
    ball((3.34,.529,1.028),(.09,.067,.067),brass)
    box((1.79,2.38,1.46),(1.99,.12,1.88),warm,.027)
    for i in range(5):
        box((.79+i*.5,2.293,1.46),(.06,.14,1.93),trim,.006)
        box((1.79,2.29,.53+i*.47),(2.09,.12,.06),trim,.008)
    box((1.79,2.24,.5),(2.25,.34,.09),trim,.011)
    for x,y in ((.72,2.03),(2.68,-1.022),(3.12,1.03),(-.92,2.16)):
        cyl((x,y,.214),.204,.438,wood)
        cyl((x,y,.392),.23,.06,brass)
        for j in range(33):
            a=j*2.4
            ball((x+.17*sin(a),y+.17*cos(a),.49+.35*random.random()),(.09,.07,.36),random.choice(["215453","385f3e","7f9951"])).rotation_euler=(.7*cos(a),.73*sin(a),0)
    for j in range(14):
        x=-4+j*.32
        box((x,2.29,.451),(.066,.071,.92),trim,.012)
    box((-2,2.29,.948),(4.54,.14,.098),wood,.022)
    for j in range(31):
        x=j*.28-5
        z=2.08+.19*sin(2*x)
        ball((x,1.961,z),(.044,)*3,amber)
        rod((x,1.961,z),(x+.28,1.961,2.08+.19*sin(2*x+.56)),.004,"352820")
    for j in range(110):
        a=random.uniform(.85,4.3)
        x,y=7*cos(a),7*sin(a)
        z=random.uniform(.3,3.9)
        ball((x,y,z),(1.4,1.4,1.67),random.choice(["0a2c36","112c39","254558"]))
        if j%2: ball((x*.77,y*.77,z),(.085,)*3,random.choice([warm,amber,mat("79d8ff",light=4)]))
    lamp((.95,1.39,2.39),315,"ffa547",1.09,(.04,0,1.39))
    lamp((-1.66,.76,2.51),231,"78baff",1.22,(0,0,1.44))
    lamp((1.95,-1.79,2.29),126,"ffe1ba",1.92,(.24,0,1.46))
    lamp((-1.49,-1.71,1.75),88,"bedbff",2.3,(0,0,1.37))
    lamp((3.34,.32,2.29),221,"ffb55a",1.23,(1.79,0,1.37))


def home(n):
    foyer()
    if n=='porch':
        lamp((-1.93,-1.18,.82),84,"ffb66b",1.71,(-2.9,0,.5))
        m=cast("mike",True)
        def walk(t,u,n):
            gait(m,t-SHOTS['catch'][0],(-.158,.079,0),89,.77,1.13,lean=7)
            up=smooth(u,.15,.81)
            absolute(m,"Head",xyz(19-16*smooth(u,.54,1),-5,-4))
            face(m,t,down=9-12*up,Pain=.32,Relief=.18,Focus=.1,OpenMouth=.11)
            update()
            p=m.location
            cam((p.x+1.39+.32*up,-.62-.14*up,.16+1.48*up),(p.x+.135,p.y,.278+1.247*up),38+23*up,0,.0017,2.4)
        return walk
    if n in ('react','chase'):
        e=cast("emily")
        flow=part(e,"Flow controls").data.shape_keys.key_blocks
        def notice(t,u,n):
            if n=='react':
                e.location=(2.571,-.068,-.035-.074*smooth(u,.76,1))
                e.rotation_euler.z=rad(-71)
                z=smooth(u,0,.38)
                rotate(e,'Spine',xyz(4+8*smooth(u,.73,1)-6*z,3,4-14*z))
                absolute(e,"Head",xyz(11-16*z-5*sin(pi*z),4,-34+19*z))
                e["Tear"]=bool(u>.5)
                e.update_tag()
                face(e,t,-3+14*(1-z),down=-6*z,Blink=.53*(1-z),Smile=.64*smooth(u,.35,.82),OpenMouth=.34*sin(pi*u)**2+.04,Relief=.11*z)
                update()
                p=joint(e,'LeftEye').lerp(joint(e,'RightEye'),.5)
                cam((p.x-1.18+.17*u,p.y-.264,p.z-.009),p+V((0,0,-.065)),68,0,.0006,2.5)
            else:
                v=t-SHOTS['catch'][0]-.15
                gait(e,v,(.148,-.06,0),-90,1.815,.594,True,.38)
                flow['SwayRight'].value=.58+.23*sin(t*10)
                absolute(e,'Head',xyz(-9,2,5))
                face(e,t,down=-6,Smile=.56,OpenMouth=.21)
                cam((e.location.x-.94+.8*u,-3.09+.29*u,1.13-.19*u),(e.location.x-.19,-.05,1.023),37+6*u,0,.003,2.6)
        return notice
    m,e=cast('mike',True),cast('emily')
    rig.embrace(m,e)
    rotate(m,"Neck",xyz(14,6,-24))
    absolute(m,"Head",xyz(17,11,-52))
    rotate(e,"Neck",xyz(8,-7,20))
    absolute(e,"Head",xyz(5,-17,47))
    reach(m,"Left",(.312,-.243,1.385),(.347,.14,1.27),(-.84,-.56,.155),(-.51,.89,0))
    curl(m,"Left",10)
    update()
    end=[capture(r) for r in (m,e)]
    flow=part(e,"Flow controls").data.shape_keys.key_blocks
    a,b=SHOTS['catch']
    def together(t,u,n):
        h=(t-a)/(b-a)
        tuck=smooth(h,.01,.396)
        lift=smooth(h,.37,.81)
        shift=.045*sin(5.03*h)*lift
        settle=.03*sin(pi*lift)-.015*smooth(h,.91,1.36)
        dip=.105*sin(pi*clamp((h-.084)/.642))**2
        for i,r in enumerate((m,e)):
            dt=min(0,t-a-.15)
            if tuck<1:
                gait(r,dt,end[i][0],-90 if i else 86,1.815 if i else .59,.594 if i else 1.06,bool(i),.38*i)
                for side,sg in sides:
                    point(r,side+"Arm",(sg*.69,-.48,-.38))
                    point(r,side+"ForeArm",(-sg*.06,-1,.17))
                blend(r,capture(r),end[i],tuck)
            else:blend(r,end[i],end[i],0)
            r.location.x+=shift
            r.location.z+=tuck*(-dip+.011+settle+i*.085*lift)
            if i:
                flow['SwayRight'].value=.41+.15*sin(10*h)*(1-lift)
                flow['FallForward'].value=.45*sin(tuck*pi)
                for side,sg in sides:rotate(r,side+"Leg",xyz((27+sg*13)*lift))
            else:
                if tuck>.02:
                    update()
                    for side,sg in sides:
                        ankle(m,side,(-.16+.097*sg,.079+.159*sg,.099))
            face(r,t+i,Smile=(.48-.44*lift if i else .22*tuck),CloseEyes=smooth(h,.18+i*.05,.58),Relief=.17*tuck,OpenMouth=.09*(1-tuck))
        if n=='catch':
            a1=-.64+.91*ease(u)
            cam((sin(a1)*3.21,-cos(a1)*3.21,1.18+.19*u),(shift,0,.962+.12*u),47+2*u,0,.001,2.4)
        else:
            z=smooth(h,1,1.64)
            cam((.18-.235*z,-2.44+.2*z,1.61),(shift+.062,-.055,1.496),56+4*z,0,0,2.15)
    return together
