"""Pavement-level inserts. All positions are in metres, angles in radians."""
from set_bus import *
from acting import *


def light_street():
    for x,y,c in [(-7,3,"ffae43"),(7,8,"38dfff"),(-8,-5,"7ae4ff"),(8,-4,"ff7634"),(-6,18,"ffa76a")]:
        lamp((x,y,4),1520,c,3,(0,y-1,1))
        o=obj(None,(x,y,3.8))
        o.rotation_euler.z=-math.copysign(1.17,x)
        box((0,0,0),(3.6,.19,1.21),seal,.077,o)
        for j in (-1,1):
            box((0,-.106,.531*j),(3.54,.034,.047),led(c,7),.01,o)
        for k in range(-2,3):
            for i in (-1,1):
                box((k*.632,-.109,.187*i),(.47,.03,.142),led(c,4),.011,o).rotation_euler.y=.64*i
        rod((0,0,-3.81),(0,0,-.4),.063,chrome(),o)
    lamp((1.6,8,7.4),3890,"9feaff",4,(0,0,1.63))
    lamp((-1,-8,6.2),2460,"9bd5ff",5,(0,-2,.61))
    for j in range(38):
        x=random.uniform(-5.7,5.7)
        y=random.uniform(-11,21)
        ball((x,y,.001),(random.uniform(.28,1.7),random.uniform(.7,3.3),.009),mat("293344",.08,.51,grain=5))


def skid(n,bus,axles,fire):
    drops=[]
    spray=n=="wheel"
    if spray:
        lamp((.5,4.55,2.8),540,"b1e9ff",2.3,(1,4,0),bus)
    if n in ("roll","engine","wheel"):
        for k in range(380 if spray else 296):
            material=random.choice([led("c8eeff",1.32),chrome(),led("6ac2e2",.63)]) if spray else random.choice([led("ffbb22",11),led("ff6b11",9),chrome(),led("a6d7ff",2.2)])
            if spray:
                o=ball((0,0,0),(.014,.016,random.uniform(.018,.113)),material,bus)
            else:
                o=box((0,0,0),(random.uniform(.008,.042),.009,random.uniform(.031,.267)),material)
            v=V((random.uniform(.4,3.7) if spray else random.uniform(-4.6,6.4),random.uniform(2.6,11),random.uniform(.26,5.8)))
            drops.append((o,random.random(),random.uniform(-5.73,5.31),v))
    impact=when(4,"slams")
    stop=when(4,"flames")
    def move(t,u,n):
        x=y=yaw=angle=compress=0
        dt=t-impact
        if n=="curve":
            y=18-12.8*u
            x=-.008*y**2-1.73
            yaw=math.atan(.016*y)
            angle=.009+.018*sin(7*u)
            compress=.044*sin(7*u)
            cam((-.37,-5.73-1.26*u,.29+.21*u),(x+1.1,y-5.42,1.5),53-15*u,-5+6*u,.005)
        if n=="wheel":
            y=6-11.8*u
            x=-2.081+1.72*u*u
            yaw=.14-.37*ease(u)
            angle=.028*ease(u)+.013*cos(8*u)
            compress=.077*smooth(u,.17,.54)-.055*smooth(u,.54,.88)
            rot=xyz(0,0,math.degrees(yaw))
            cam(V((x,y,0))+rot@V((3.91-.74*u,1.39+1.67*u,.29)),V((x,y,0))+rot@V((1.37,3.24,.74)),30,6-10*u,.01)
        if n=="roll":
            f=clamp((t-SHOTS[n][0])/(impact-SHOTS[n][0]))
            # Linger at tipping point, then accelerate onto the offside.
            angle=.199+.475*(1-(1-f)**2.35)+.897*f**4.18
            if dt>=0:angle=pi/2-.114*abs(sin(16*dt))*math.exp(-6.1*dt)
            compress=.082*(1-f)
            y=15.2-6.5*f-4*max(0,dt)
            x=1.21-1.76*f
            yaw=-.29+.31*f
            shake=.007+(.098*math.exp(-8*dt) if dt>=0 else 0)
            cam((-4.36,-4.91+.27*u,.225-.1*f),(x-1.52*f-1.38*(1-f),y-5.05,1.471),34+1.1*f,-8+10*f,shake)
        if n=="engine":
            f=clamp((t-SHOTS[n][0])/(stop-SHOTS[n][0]))
            y=8.1*(1-f)**2
            x=-.65*(1-f)
            yaw=-.076*sin(f*pi)
            angle=pi/2-.069*sin(11*f)*math.exp(-3*f)-.097*sin(13*max(0,t-stop+.12))*math.exp(-3*max(0,t-stop+.12))
            # The running gear sweeps by the lens, then pan to the rear grille.
            p=smooth(f,.04,.98)
            cam((4.36-.74*p-1.89*u,9.11+3.55*p,.345+.83*p+.964*u),(-.81-.67*p,y+1.94+3.71*p,1.12+.57*p+.53*u),22+8*p+2*u,7-9*u,.004+.026*(1-f))
            for fn in fire: fn(t,.004+smooth(t,stop-.25,stop+1.18))
        bus.location=(x,y,abs(sin(angle))*1.364-compress)
        bus.rotation_euler=(0,-angle,yaw)
        axles.location.z=compress
        for wheel in axles.children:
            if wheel.type=="EMPTY":wheel.rotation_euler.x=-.94*y
        for o,seed,dy,v in drops:
            if spray:
                age=(.61*seed+t)%.535
                o.location=V((1.296,3.21,.023))+v*age
                o.hide_render=False
            else:
                age=(seed*.69+dt)%.613
                o.location=V((x-(.33 if n=="engine" else 2.47)+dy*.12,y+dy,.043))+age*v
                o.hide_render=dt<-.037 or t>stop-.4+.73*seed
            o.location.z=max(.023,o.location.z-6*age*age)
            o.rotation_euler=(v-V((0,0,12*age))).to_track_quat('Z','Y').to_euler()
    return move


def assist(n,people,fire):
    m,w,*extra=people
    def move(t,u,n):
        for fn in fire: fn(t)
        sec=t-SHOTS["aid"][0]
        mid=V((-5.36,-4.41,.021))
        axis=V((.788,-.616,0))
        fwd=V((-.616,-.788,0))
        for j,r in enumerate((m,w)):
            gait(r,sec,mid+axis*(.277 if j else -.277),-38,1.31,.858,False,j*.143,5+j*7)
            absolute(r,"Head",xyz(13+j*6,(-1)**j*9,34-41*smooth(u,.08,.73) if not j else -14))
            face(r,t,Focus=.72,Pain=.25+j*.23,down=6)
        update()
        arm=joint(w,"LeftArm")
        reach(m,"Left",arm+V((.008,.014,.039)),joint(w,"Spine2")-fwd*.261+V((0,0,.12)),fwd+V((0,0,-.25)),-axis)
        shoulder=joint(m,"RightArm")
        reach(w,"Right",shoulder+V((0,0,.036)),joint(m,"Neck")-fwd*.163,fwd-V((0,0,.68)),axis)
        if extra:gait(extra[0],sec,(-4.7,-2.36,0),-42,1.61,.71,True)
        if n=="aid":
            center=mid+fwd*sec*1.31
            cam(center+fwd*(3.29-.56*u)+axis*.32+V((0,0,1.43)),center+V((0,0,1.247)),37,-1+u,.008,4)
        else:
            cam((-11.6-2.2*u,-15.54-1.2*u,1.53+.77*u),(-4.63-1.43*u,-3.63-1.32*u,2.19),26+2*u,-2+3*u)
    return move
