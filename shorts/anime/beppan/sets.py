"""街路・国境・建物・室内。遠景はまとめて一つのメッシュにする。"""
from math import sin,cos,pi,tau,radians,exp
import random
import kit as K
from stage import box,cyl,ball,light,loft,grid,line,ring,mesh,sky,Batch,mat
from motion import Actor

def dust(nf,x=0,y=0,spread=6):
    rr=random.Random(73)
    for j in range(4):
        p=K.empty((x-1,y,0))
        b=Batch()
        for i in range(160):
            a=rr.uniform(-spread,spread)
            d=rr.uniform(-spread,spread)
            z=rr.random()**2*3
            r=rr.uniform(.001,.008)
            b.box((a,d,z),(r*1.5,r,r),rr.choice(["lime","canvas","oak"]))
        b.build("dust",p)
        for f in range(1,nf+8,8):
            K.key_loc(p,f,(x-1+f*(.024+j*.008),y+.14*sin(f*.09+j),.1*sin(f*.13+j)))

def desert(nf,dusk=False):
    sky(dusk)
    rr=random.Random(6)
    rows=[]
    for j in range(156):
        y=j*.6-26
        row=[]
        for i in range(135):
            x=i*.63-42
            w=K.smooth(max((abs(x)-2)/12,(y-5)/16))
            z=w*(1.7*sin(x*.31+y*.24)+.42*cos(x*.1-y*.54)+2.3)+rr.uniform(-.041,.028)*(.18+w)
            row.append((x,y,z-.014))
        rows.append(row)
    grid(None,rows,"sand")
    b=Batch()
    for i in range(900):
        x,y=rr.uniform(-6,6),rr.uniform(-7,12)
        r=rr.uniform(.014,.12)*(.32 if abs(x)<1.5 else 1)
        b.cone((x,y,-.016),r,.41*r,r*.59,rr.choice(["mud","khaki","lime","sand"]),5)
    b.build("gravel")
    for j in range(3):
        rows=[[],[]]
        for i in range(280):
            t=i*tau/280
            r=55+25*j+rr.uniform(-1,1)
            h=7+4*j+sin(11*t+j)*3+cos(26*t)*1.6+rr.uniform(0,2)
            rows[0].append((r*sin(t),r*cos(t),-6))
            rows[1].append((r*sin(t),r*cos(t),h))
        grid(None,rows,"mud",True)
    dust(nf)
    if dusk:
        ball(None,(3.1,37,6.8),(2.5,2.5,2.5),"lamp",n=64)
        light((0,5,4),(0,1,1),650,"ffb660",3)

def cloth(p,w,h,m,seed=0):
    rows=[]
    for j in range(17):
        u=j/16
        row=[]
        for i in range(60):
            t=i/59
            sag=sin(pi*t)
            row.append(((t-.5)*w,.1*sag+.045*sin(45*t+u+seed)+.022*sin(t*86-u*2),
                        u*h-.073*w*sag+.045*sin(t*12+seed)))
        rows.append(row)
    return grid(p,rows,m)
def house(b,x,y,w,d,h,m,rr):
    front=y-d/2
    b.box((x,y,h/2),(w,d,h),m)
    for s in (-1,1):
        b.box((x+s*(w-.19)/2,y,h+.17),(.22,d,.34),m)
        b.box((x,y+s*(d-.19)/2,h+.17),(w,.21,.34),m)
    b.box((x,front-.021,h-.31),(w+.12,.23,.15),"mud")
    door=x+rr.uniform(-.19,.19)*w
    b.box((door,front-.08,1.07),(1.12,.17,2.14),"walnut")
    b.box((door,front-.17,2.2),(1.36,.27,.18),"wood")
    for i in range(int(w/.52)):
        b.box((x-w*.47+.52*i,front-.21,h-.22),(.16,.58,.15),"walnut")
    for j in range(round(h/3)):
        for k in range(int(w/1.65)):
            a=x-w*.5+1+k*1.65
            if j==0 and abs(a-door)<1.35:continue
            z=1.7+j*2.65
            b.box((a,front-.01,z),(.82,.053,1.06),"ink")
            b.box((a,front-.06,z-.55),(1.04,.2,.12),"lime")
            for off in (-.3,-.1,.1,.3):
                b.box((a+off,front-.07,z),(.032,.041,1.05),"wood")
    if rr.random()<.5:b.box((x+.6,y,h+.5),(1.5,1.3,1),m)
def town(nf,aerial=False):
    desert(nf)
    rr=random.Random(87)
    b=Batch()
    for j in range(-3,6):
        for i in range(-5,6):
            if abs(i)<1 and j<2:continue
            x,y=i*6.8+rr.uniform(-.4,.4),j*6.6+rr.uniform(-.6,.6)
            house(b,x,y,rr.uniform(4.5,6),rr.uniform(4.3,6),rr.choice([3.1,3.5,5.9,6.3]),rr.choice(["clay","mud","lime","sand"]),rr)
    house(b,0,8,6.4,5.4,4.2,"mud",rr)
    for s in (-1,1):
        c=K.empty((s*2.47,3.03,.06))
        cloth(c,2.55,3.22,"coal",s)
        cloth(K.empty((s*2.47,2.96,2.79)),2.59,.38,"wine")
        for x in (s*1.23,s*3.73):b.box((x,3,1.74),(.094,.11,3.48),"walnut")
        b.box((s*1.27,4.83,1.58),(.22,3.6,3.16),"clay")
    b.box((0,5.11,1.47),(2.5,.1,2.94),"black")
    b.box((0,4.35,3.225),(3,3,.13),"wood")
    cloth(K.empty((0,3.01,3.03)),2.5,.55,"wine")
    # 市場の張り布、果物、架線
    for s in (-1,1):
        for j in range(3):
            p=K.empty((s*3.24,1-j*3.3,0))
            p.rotation_euler.z=s*pi/2
            for h in (-1.42,1.42):cyl(p,(h,-.82,0),.038,2.4,"wood")
            for k in range(7):
                m=("wine" if j!=1 else "teal") if k%2==0 else "canvas"
                box(p,((k-3)*.42,0,2.43),(.422,2.33,.042),m,0,(.17,0,0))
                box(p,((k-3)*.42,-1.136,2.13),(.425,.05,.257),m)
            box(p,(0,-.31,.48),(2.69,.89,.96),"wood",.018)
            for a in range(3):
                box(p,((a-1)*.86,-.32,.996),(.82,.76,.105),"oak",.011)
                if not aerial:
                    for k in range(30):
                        ball(p,((a-1)*.86+rr.uniform(-.33,.33),rr.uniform(-.62,-.06),rr.uniform(1.04,1.16)),(.075,)*3,("wine","moss","d88119")[a],n=8)
    for j in range(6):
        line(None,[(i,2*j-1,3.92+j*.11+.052*i*i+.16*sin(j+i*.44)) for i in range(-6,7)],.011,"ink")
    b.build("bazaar")
    for x,y,yaw in ((-.86,3.6,13),(.83,3.82,-24)):
        Actor("masked",x,y,yaw,detail=False)

def flag(p):
    cloth(p,1.56,1.05,"white")
    ball(p,(0,-.024,.403),(.31,.027,.31),"red",n=42)
def barracks():
    box(None,(0,0,-.09),(80,80,.18),"concrete")
    b=Batch()
    for y in (3.5,14):
        b.box((0,y+2,2.5),(20,4,5),"plaster")
        for x in range(-9,10,2):
            for z in (1.7,3.9):
                if z<3 and abs(x)<2:continue
                b.box((x,y-.07,z),(1.61,.16,1.25),"glass")
                for u in (-.78,0,.78):b.box((x+u,y-.18,z),(.048,.09,1.31),"steel")
                b.box((x,y-.18,z-.64),(1.76,.22,.12),"white")
        for z in (.21,2.83,5):b.box((0,y-.2,z),(20.3,.61,.14),"concrete")
    b.build("base")
    box(None,(0,3.26,1.32),(2.55,.44,2.64),"steel",.02)
    for s in (-1,1):
        box(None,(s*.605,3.032,1.28),(1.19,.08,2.54),"slate",.016)
        box(None,(s*.092,2.935,1.03),(.033,.09,.38),"chrome",.01)
        for j in range(5):box(None,(s*.61,2.98,.32+.05*j),(.81,.03,.021),"ink")

def border(nf,opening=False):
    desert(nf)
    b=Batch()
    for s in (-1,1):
        x=s*2.15
        b.box((x,.5,1.92),(.53,.64,3.84),"concrete")
        b.box((s*5,.53,.58),(5.36,.38,1.16),"mud")
        for i in range(18):
            b.box((s*(2.43+i*.31),.5,1.87),(.034,.034,1.71),"steel")
        for z in (1.19,2.56):b.box((s*4.9,.5,z),(5.44,.09,.06),"steel")
        for j in range(7):b.box((x,.15,.2+j*.35),(.5,.036,.17),"white" if j%2 else "wine")
    b.box((0,.5,3.64),(5.57,1.12,.51),"ink")
    for s in (-1,1):
        b.box((s*1.22,.5,.012),(.095,55,.021),"canvas")
    b.build("checkpoint")
    box(None,(-2.84,-.59,1.36),(1.8,1.83,2.72),"lime")
    box(None,(-1.91,-.59,1.85),(.076,1.59,.78),"glass")
    box(None,(-1.64,.04,.65),(.34,.42,1.3),"steel",.025)
    cyl(None,(-1.64,.04,1.3),.116,.16,"signal" if not opening else "ice")
    p=K.empty((-1.64,0,1.14))
    box(p,(1.7,0,0),(3.44,.115,.167),"white",.016)
    for k in range(7):box(p,(.26+k*.47,0,0),(.239,.118,.17),"red")
    return p

def city(night=True):
    rr=random.Random(12)
    b=Batch()
    for j in range(3):
        for i in range(-6,7):
            h=rr.uniform(6,19)
            x,y=i*3.6,6+j*4
            b.box((x,y,h/2-4),(3.45,3.66,h),"ink" if night else "slate")
            for a in range(int(h/1.15)):
                for k in range(4):
                    m=rr.choice(["lamp","glass","neon","glass","ink"]) if night else "glass"
                    b.box((x-1.19+.79*k,y-1.84,a*1.15-3),(.56,.02,.64),m)
    b.build("skyline")
def room(home=False):
    box(None,(0,0,-.055),(10,11,.11),"wood" if home else "slate")
    box(None,(0,2.5,1.5),(8,.18,3),"b99773" if home else "teal")
    for s in (-1,1):box(None,(s*3,0,1.5),(.12,6,3),"walnut" if home else "slate")
    if home:
        for k in range(14):box(None,(-2.8+k*.44,2.39,1.35),(.023,.054,2.7),"oak")
        for j in range(4):
            box(None,(-1.37,2.14,.37+j*.42),(1.68,.42,.043),"walnut")
            for i in range(6):
                cyl(None,(-2+i*.23,2.07,.4+j*.42),.08,.19+.06*sin(i*j),"pearl" if i%2 else "teal",.042)
        box(None,(1.27,2.3,1.52),(1.12,.08,.88),"walnut")
        box(None,(1.27,2.245,1.52),(1.01,.035,.76),"canvas")
        ball(None,(1.41,2.208,1.63),(.19,.01,.19),"wine")
        cyl(None,(0,0,2.12),.006,1,"black")
        cyl(None,(0,0,1.883),.3,.257,"wine",.068)
        cyl(None,(0,0,1.879),.292,.009,"lamp")
        light((0,-.47,1.87),(0,.1,.8),62,"ffd091",.79)
        light((1.4,1.5,1.66),(0,0,1),96,"ffad5c",1)
    else:
        box(None,(0,2.36,1.66),(4.9,.037,2.32),"screen")
        for i in range(-5,6):
            box(None,(i*.46,2.3,1.66),(.037,.062,2.34),"steel")
        for i in range(15):box(None,(0,2.19,.74+.14*i),(5,.038,.052),"concrete",0,(.38,0,0))
        light((-1.6,-2,2.53),(0,0,1),114,"ffe3cf",1.3)
        light((.81,1.54,2.49),(0,0,1),193,"c2ecff",1.51)

def desk(c=(0,0,.72),w=1.8,d=.88,m="wood"):
    x,y,z=c
    box(None,c,(w,d,.071),m,.011)
    for s in (-1,1):box(None,(x+s*(w*.5-.085),y,z/2),(.088,d-.13,z),"walnut" if m=="wood" else "steel",.008)
def chair(a):
    p=a.root
    box(p,(0,.155,1.189),(.46,.094,.71),"leather",.041)
    box(p,(0,-.08,.751),(.462,.46,.09),"leather",.04)
    for s in (-1,1):
        for k in (-1,1):cyl(p,(s*.2,k*.165-.08,.33),.015,.4,"steel")
