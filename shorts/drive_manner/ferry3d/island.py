"""こはく枝島. Radial coast with a flat cut for the south quay."""
from build import *
R=Random(274)
def coast(a):
    return 69+5*np.sin(a*3+.3)+3*np.cos(a*7)+2.4*np.sin(a*13)+np.sin(a*28)

def height(x,z):
    r=np.hypot(x,z)/coast(np.arctan2(x,z))
    hill=2.2+19*np.exp(-((x+15)/27)**2-((z-24)/25)**2)+11*np.exp(-((x-38)/23)**2-((z-6)/32)**2)+2*np.cos(.18*x+.08*z)*np.sin(z*.17)
    return np.where(r> .89,(1-r)*22-1.21,np.maximum(-.28,np.minimum((.9-r)*99,hill*np.clip((z+29)/23,0,1)+.03*np.sin(z))))

def land():
    photo("Grass","gravel_floor_03",768,3.7)
    with node("Hill"):
        t,r=np.meshgrid(np.linspace(0,tau,189),np.linspace(.001,1.08,94))
        x,z=coast(t)*r*np.sin(t),coast(t)*r*np.cos(t)
        y=height(x,z)
        c=rgb("97bb5e")*(.87+.22*np.sin(x*.41)*np.cos(z*.3)+.19*np.sin(x*.8+z*.84)+.11*np.sin(t*35))[...,None]
        c=np.where((r>.87)[...,None],rgb("dbbd89")*1.55,c*1.64)
        surface("Grass",np.stack([x,y,z],2),c=c,rev=True)
        for i in range(325):
            a=i*2.4
            r=coast(a)*R.uniform(.873,1.005)
            if abs(r*sin(a))<12 and cos(a)<0:continue
            with pose((r*sin(a),-1.7,r*cos(a)),ry(a)):
                ell("Clay",0,0,0,R.uniform(.68,3.44),R.uniform(.46,3.24),R.uniform(.63,2.45),7,4,R.choice(["827572","72605b","6d6c61","a39885"]))
        for j in range(6):
            y=.93+1.51*j;z=-24+j*3
            x=23+.85*j
            w=23-j*1.21
            box(D,x,y-2.36,z,w,4.72,3.57,.141,"998977")
            box("Grass",x,y+.017,z,w,.13,3.31,c="a7925b")
            for i in range(4):
                box("Leaf",x,y+.247,z-1.2+.76*i,w-.46,.36,.468,.127,["b1bf47","4f8534","8eac39"][j%3])
                for k in range(11):
                    ell("Leaf",x+(k-5)*w/12,y+.449,z-1.2+.76*i,w/18,.227,.26,7,4,R.choice(["b3bc4b","85a53b","71972f"]))
        # A narrow road following the cut below the village.
        t,u=np.meshgrid(np.linspace(-1,1,11),np.linspace(0,1,162))
        a=3.8*u
        x=2.6*t+np.where(u<.4,-u*12.5,-5-32*np.sin((u-.4)*3.9))
        z=np.where(u<.4,-49+u*68,-21.8+u*48-19.2)
        y=height(x,z)+.159
        surface(D,np.stack([x,y,z],2),c="e0ca9e",rev=True)

def pine():
    trunk="634436"
    tube("Clay",[(0,-.82,0),(.16,1.45,0),(-.25,3,.14),(0,4.69,0)],[.23,.191,.14,.054],8,trunk)
    for i in range(13):
        a=i*2.4
        w=1.33*(1-(i/13)**3)
        h=2.15+i*.22
        x=w*sin(a);z=w*cos(a)
        rod((0,h-.62,0),(x,h,z),.075,trunk,"Clay",6)
        for j in range(3):
            ell("Leaf",x+.422*sin(j*2.1),h+R.random()*.357,z+.45*cos(j*2.1),R.uniform(.66,1.14),R.uniform(.38,.72),R.uniform(.69,1.054),8,4,R.choice(["315d38","3e743e","498244","568640","6b943c"]))

def green():
    with node("Woods"):
        pos=[]
        for i in range(450):
            x=R.uniform(-63,63);z=R.uniform(-52,60)
            if (z<-27 and -17<x<17) or (-32<z<-7 and x>6 and x<43) or (abs(x-46)<9 and abs(z+17)<10):continue
            if -53<x<8 and -34<z<15:continue
            h=height(x,z)
            if h<-.3 or any((x-xx)**2+(z-zz)**2<17 for xx,_,zz,_ in pos):continue
            pos.append((x,h-.25,z,R.random()*tau))
        for i in range(3):
            def make():
                with pose(scale=1+.24*i):pine()
            instances("Pine"+str(i),pos[i::3],make)
        for x,z in [(9,-49),(-12,-51),(-10,-44),(6,-33),(-15,-37),(-24,-28),(-31,-26)]:
            with pose((x,0,z),ry(x)):pine()

def cottage(x,z,a,hue):
    with pose((x,height(x,z),z),ry(a)):
        box(D,0,-1.89,0,7.33,4.4,5.53)
        box(E,0,1.98,0,7,3.21,5.41,c="fff3d6")
        box(W,0,.769,-2.741,7,.89,.169)
        for u in [-2.2,2.2]:
            box(W,u,1.99,-2.763,2.05,1.51,.161)
            box(G,u,1.99,-2.846,1.92,1.38,.041)
            for v in [-.63,0,.63]:box(W,u+v,1.99,-2.876,.061,1.4,.061)
        box(W,0,1.41,-2.789,1.46,2.22,.218)
        for u in np.arange(-.5,.6,.2):box(G,u,1.89,-2.911,.104,1,.018)
        for s in sides:
            box(G,3.522*s,1.92,0,.083,1.327,2.92)
            with pose((0,4.231,1.594*s),rx(s*.435)):
                box(P,0,0,0,8.37,.224,3.661,c=hue)
                for i in range(28):box(E,-4+i*.294,.145,0,.085,.074,3.68,c=hue)
            quad("Livery",(s*3.49,3.56,-3),(s*3.49,3.56,3),(s*3.49,4.99,.012),(s*3.49,4.99,-.012),"fff2cc")
        rod((-4.197,5.066,0),(4.197,5.066,0),.17,hue)
        box(P,2.26,3.635,-.96,1.12,1.6,1,c=ivory)
        cyl(N,2.26,4.83,-.96,.171,1.2)
        for j in range(5):box(D,0,.062*j,-3.8+j*.214,1.9,.14+j*.071,.214)

def tower():
    with node("Lighthouse",(46,height(46,-17),-17)):
        cyl(D,0,-1,0,4.7,3,26)
        for j in range(4):
            r=2.76-.34*j
            lathe(E,0,0,0,[(r,.5+4*j),(r-.34,4.5+4*j)],32,red if j%2 else ivory)
            for i in range(3):
                with pose(r=ry(i*tau/3)):box(G,0,2+j*4,r-.11,.56,1.15,.23)
        cyl(P,0,16.57,0,2.43,.246,28,navy)
        torus(P,0,17.68,0,2.32,.063,32,6,ivory)
        for i in range(16):
            with pose(r=ry(i*tau/16)):cyl(P,0,17.12,2.32,.04,1.13,6,ivory)
        cyl("Light",0,18.1,0,1.274,2.67,14)
        for i in range(8):
            with pose(r=ry(i*tau/8)):box(K,0,18.18,1.266,.147,2.78,.18)
        lathe(E,0,0,0,[(1.83,19.38),(1.83,19.66),(.23,21.05),(0,21.157)],24,red)
        cyl(K,0,21.54,0,.072,1.19,10)

def office():
    art("Sailings",1080,904,"fff4d2",[(.5,.114,126,"本土行き",navy),(.5,.31,90,"次の便",teal),(.5,.491,146,"あさって 9:00",red),(.5,.72,74,"日 なし ／ 月 なし",navy),(.5,.865,76,"火 9:00   凪かご港へ",navy)],teal)
    art("Island",1450,226,navy,[(.5,.45,138,"こはく枝島   船の窓口",ivory)])
    art("Next",908,146,teal,[(.5,.47,74,"この船は 沖つぼみ島へ →",ivory)])
    with node("Office",(-5.75,0,-48)):
        box(D,0,.062,0,5.78,.124,3.97)
        box("Plaster",0,1.54,1.76,5.39,3.08,.216)
        for s in sides:
            box("Plaster",2.61*s,1.533,0,.182,3.067,3.61)
            box(G,2.72*s,1.721,0,.055,1.23,2.41)
            with pose((0,3.46,s*1.168),rx(.299*s)):
                box(P,0,0,0,6.46,.19,2.53,c="b4492d")
                for i in range(32):box(E,-3.12+.201*i,.093,0,.068,.102,2.57,c="cf5732")
            box(W,2.613*s,1.56,-1.771,.162,3.1,.213)
            quad("Livery",(s*2.64,3,-2),(s*2.64,3,2),(s*2.64,3.86,.021),(s*2.64,3.86,-.021),ivory)
            rod((s*2.72,.036,-2.55),(s*2.72,3.16,-2.55),.071,teal)
        box(W,0,1.55,-1.787,.22,3.1,.211)
        box("Plaster",1.339,1.549,-1.74,2.46,3.098,.172)
        box("Plaster",-1.332,2.695,-1.74,2.465,.79,.172)
        box(W,0,.55,-1.817,5.24,.95,.151)
        for i in range(38):box(P,-2.498+i*.135,.57,-1.902,.12,.939,.053,c="267f79")
        box(W,-1.302,1.026,-1.84,2.63,.092,.827,.021)
        box(W,0,2.32,-1.843,5.41,.133,.196)
        board("Island",0,2.86,-2.56,4.59,.714)
        board("Next",1.31,.734,-2.011,2.18,.351)
        with node("Timetable",(1.315,1.668,-2.014)):
            board("Sailings",0,0,0,2.205,1.846*.73,c=teal)
        box(P,0,2.563,-2.215,6.079,.12,1.394,c=teal)
        for j in range(17):box("Cotton",-2.86+j*.357,2.437,-2.861,.356,.2,.05,c=teal if j%2 else ivory)
        box(W,-.3,1.12,1.25,4.271,.08,.66)
        for j in range(13): box("Paper",.291+.093*j,1.36,1.21,.09,.4,.31,c=R.choice([navy,red,"d3b971",ivory]))
        pot(-2.313,1.075,-1.88,.733,32,teal,True)
        pot(2.28,0,-2.278,1.91,34,"bf5f43",True)
        buoy(-2.586,1.689,-2.052)
        for j in range(3):
            box(P,-3.71,.213+j*.432,-1.26,1.24,.42,.91,.027,["3c8584","e3ae39","347884"][j])
            for i in range(7):box(K,-4.174+.152*i,.258+j*.432,-1.731,.058,.126,.017)
        cyl("Light",-1.26,2.598,-1.18,.243,.17)
    with node("Meadow",(-2.33,0,-52.21)):
        ell("Grass",0,-.106,0,1.92,.187,1.69,30,10,"a8ce70")
        for i in range(790):
            t=i*2.4;r=R.random()**.54
            x=r*1.557*sin(t);z=r*1.35*cos(t)
            y=.079-.073*r*r;h=R.uniform(.048,.191)
            for j in range(3):
                a=j*2.1
                quad("Leaf",(x-.022,y-.04,z),(x+.022,y-.04,z+.024),(x+.01+.08*sin(a),y+h,z+.081*cos(a)),(x+.08*sin(a),y+h,z+.081*cos(a)),R.choice(["647e2f","8dab35","a6c04b","658a31"]))
            if i%29==0:ell(E,x,y+h,z,.035,.031,.037,7,4,gold if i%2 else ivory)

def harbor():
    with node("Jetty"):
        pier(-4.2,4.2,-73,34)
        pier(-12,10,-50,12)
        for s in sides:
            for z in [-88,-75,-62]:bollard(3.52*s,z)
            for i in range(12):box(E,s*2.879,.004,-88+i*2.73,.086,.007,1.426,c=ivory)
        for x in [.194,3.394]:box(E,x,.005,-51,.104,.009,6.374,c=ivory)
        box(E,1.794,.005,-47.816,3.3,.009,.105,c=ivory)
        for s in sides:
            with pose((s*9,-2.23,-67),ry(.151*s)):
                lathe(P,0,0,0,[(.63,-.42),(1.09,.53),(1.31,1.18),(1.19,1.22),(1.025,.69),(0,.43)],22,ivory,warp=lambda p:p*[1,1,3.21])
                box(E,0,1.46,-.596,1.66,1.82,2.03,c=teal)
                box(G,0,2.12,-.596,1.72,.673,2.088)
                box(P,0,2.53,-.596,2,.183,2.392)
                cyl(N,0,3.29,-.836,.055,3.33)
                for j in range(5):ell(E,s*1.194,.973,-1.4+j*.675,.218,.29,.207,c=orange)
                rod((0,1.2,3),(s*-5.37,2.35,5),.032,m="Rope")
        for i in range(17):
            u=-14-1.6*i
            box(D,u,-1,-59-.52*i,2.7,2,4,.26)
            if i%4==0:bollard(u,-59-.52*i)
if __name__=="__main__":
    setup()
    photo("Plaster","white_plaster_02",512,2.3)
    land()
    green()
    for i,(x,z) in enumerate([(-15,-25),(-26,-21),(-38,-16),(-42,-5),(-13,-10),(6,-18),(13,-32),(23,-32)]):
        cottage(x,z,R.uniform(-.45,.45),["bb4e34","3f5362","467381","cf683b"][i%4])
    tower()
    office()
    harbor()
    scene("island")
