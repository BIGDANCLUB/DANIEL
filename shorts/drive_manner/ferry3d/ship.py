"""みなと丸. The outside edge of the car deck is the origin."""
from build import *

def paint():
    art("Stern",1536,224,navy,[(.5,.455,173,"み な と 丸",ivory)])
    art("Line",2048,264,ivory,[(.5,.45,143,"波 し ら べ フ ェ リ ー",navy)])
    art("Exit",640,180,"08895e",[(.5,.45,117,"← 非常口",ivory)],ivory,em="ffffff",glow=.65)
    art("Gate",896,180,gold,[(.5,.44,108,"高さ制限  4.2 m",navy)])
    art("Stairs",700,186,teal,[(.5,.45,126,"↓  車両甲板",ivory)])
    art("Lobby",920,158,navy,[(.5,.45,92,"展望デッキ   3 F",ivory)])
    for i in [1,2,3]:
        art("Bay"+str(i),256,264,navy,[(.5,.44,196,str(i),ivory)],ivory)
    mat("Deck",rough=.56)
    # Anti-slip lozenges and per-panel ageing
    a=np.random.default_rng(271)
    im=Image.new("RGB",(512,512),"#337360")
    d=ImageDraw.Draw(im)
    for i in range(24):
        for j in range(24):
            x=(i+.5)*512/24;y=(j+.5)*512/24
            s=1-2*((i+j)%2)
            d.line([x-6,y+6*s+1,x+6,y-6*s+1],"#215547",4)
            d.line([x-6,y+6*s-1,x+6,y-6*s-1],"#649885",3)
    ink("Grip",Image.fromarray(np.clip(np.array(im)+a.normal(0,7,(512,512,1)),0,255).astype('uint8')),tile=1.6,rough=.55)

def rail(x,y,z,w,a=0,wood=False):
    with pose((x,y,z),ry(a)):
        for u in np.linspace(-w/2,w/2,int(w/1.42)+2):
            cyl(P,u,.54,0,.033,1.08,7,ivory)
            cyl(N,u,.046,0,.059,.088,7)
        for h in [.22,.49,.76,1.06]:
            rod((-w/2,h,0),(w/2,h,0),.034 if h>1 else .017,ivory)
        if wood:box(W,0,1.096,0,w,.065,.105,.024)

def hull():
    # Fair the bow and flare above the waterline.
    sections=V([(0,9.7),(2,10),(12,10.1),(72,10.1),(81,9.98),(86,9.45),(91,8.1),(96,6.25),(100,3.95),(103,1.55),(104,.08)])
    def belt(h,k):
        z,r=sections.T
        return np.stack([r*k,h+z*0,z-(1-k)*np.maximum(0,z-83)],1)
    with node("Hull"):
        for y0,y1,k,l,c in [(-6,-4,.65,.87,"972935"),(-4,-2.28,.87,.96,"bc422e"),(-2.28,1.7,.96,1,navy),(1.7,1.98,1,1,teal),(1.98,2.1,1,1,ivory),(2.1,6,1,1,ivory),(6,6.32,1,1,navy)]:
            a,b=belt(y0,k),belt(y1,l)
            for s in sides:
                surface("Livery",V([a,b])*[s,1,1],c=c,rev=s>0)
            if y1<=1.7:
                w=9.7
                for u,v in ([(-w,w)] if y1<0 else [(-w,-3.65),(3.65,w)]):
                    quad("Livery",(v*k,y0,0),(u*k,y0,0),(u*l,y1,0),(v*l,y1,0),c)
        for h,k,c in [(-6,.65,navy),(6.32,1,ivory)]:
            p=belt(h,k);surface("Livery",[p,p*[-1,1,1]],c=c,rev=h>0)
        box(P,0,-1.27,0.16,7.4,2.54,.32,c=navy)
        for s in sides:
            box(P,s*6.675,3.025,.125,6.05,6.05,.25,c=ivory)
            box(E,s*6.675,1.19,-.013,6.05,1.39,.036,c=navy)
            box(E,s*6.675,2,-.013,6.05,.144,.038,c=teal)
            with pose((s*6.6,3.89,-.03),ry(pi)):
                for u in [-1.53,0,1.53]:
                    disc(K,u,0,0,.493,.09,n=24)
                    disc(G,u,0,.066,.395,.044)
                    ring(N,u,0,.047,.45,.033)
                for u in [-1.85,1.85]:box(B,u,-3.14,.094,.38,3.15,.31,.1)
                for i in range(9):
                    box(E,-1.2+i*.3,-1.07,0,.16,.13,.1,c=gold)
            for z in np.arange(5,83,2.5):
                with pose((s*(10+.1*min(1,(z-2)/10)),3.8,z),ry(s*pi/2)):
                    disc(K,0,0,0,.456,.104,n=16)
                    disc(G,0,0,.056,.373,.025,n=16)
            for z in [5,24,51,73]:
                box(B,s*10.13,.18,z,.28,.42,10,.096)
            for z in (32,66):
                board("Line",s*10.19,5.12,z,16,1.74,s*pi/2,ivory)
            board("Stern",s*9.5,3.75,85.1,6.3,1.12,s*1.39)
            with pose((s*6.12,3.73,96.5),ry(s*1.07)):
                disc(K,0,0,.16,.68,.36)
                ring(N,0,0,.34,.64,.07)
                rod((0,0,.41),(0,-1.87,.41),.144,m=K)
                tube(K,[(-.94,-1,.41),(-.66,-1.64,.41),(0,-2,.41),(.66,-1.64,.41),(.94,-1,.41)],.143)
            for i in range(6,len(sections)-1):
                z,x=sections[i];zz,xx=sections[i+1]
                rail(s*(x+xx)*.494,6.32,(z+zz)/2,np.hypot(zz-z,xx-x),atan2(z-zz,s*(xx-x)))
        box(E,0,6.19,.12,19.4,.38,.24,c=navy)
        board("Gate",0,6.27,-.06,3.04,.51)
        for s in sides:
            box(K,3.75*s,3,-.09,.2,6,.2)
            for j in range(17):box(E,3.75*s,.2+j*.35,-.2,.205,.19,.025,c=gold)
            box(K,s*4.24,3.09,-.175,.42,1.15,.35,.05)
            for i,m in enumerate(["Ruby",E]):
                disc(m,s*4.24,3.35-.52*i,-.364,.154,.119,"25d487" if i else 1)
        for x in [-3,3]:
            cyl(P,x,6.8,93,.47,.96,14,navy)
        cyl(P,0,10.08,99,.094,7.6)
        for x in [-4,4]:rod((x,6.32,97),(0,13.6,99),.02,m=K)

def ramp():
    with node("Ramp"):
        box(P,0,-.133,-3,7.31,.25,6,.035,navy)
        box("Grip",0,-.008,-3,7.1,.016,6)
        for i in range(19):
            box(N,0,.006,-.18-.31*i,6.42,.012,.063)
        for s in sides:
            for i in range(12):
                box(P,3.45*s,.077,-.25-.5*i,.35,.16,.498,c=gold if i%2 else "232533")
            box(E,s*2.8,.008,-3,.136,.013,5.99,c=gold)
        for x in range(-3,4):
            box(P,x,-.32,-3,.143,.16,5.92,c="294b6c")
        for z in [-1.35,-4.65]:box(P,0,-.336,z,7.28,.17,.23,c=navy)
        with pose((0,-.44,-3),rx(-pi/2)):
            board("Stern",0,0,0,6,1.34)
        for x in np.arange(-3,3.4,.75):
            rod((x-.29,-.069,0),(x+.29,-.069,0),.087,m=N)
    extras["Ramp"]={"open":-np.arcsin(.07),"closed":pi/2}

def horn(x,y,z,a):
    with pose((x,y,z),ry(a)@rx(.36)):
        box(K,0,.108,-.22,.078,.39,.12)
        with pose(r=rx(pi/2)):
            lathe(P,0,0,0,[(0,-.42),(.129,-.42),(.15,-.36),(.133,-.158),(.116,-.09),(.146,.02),(.23,.108),(.31,.157),(.31,.176),(.29,.179),(.211,.131),(.115,.04),(.077,-.1),(0,-.115)],36,"ced9d4")
        ring(K,0,0,.168,.305,.012)
        disc(K,0,0,-.044,.081,.074)
        disc(P,0,0,.044,.054,.153,"a5afac")
        for i in range(4):
            with pose(r=rz(i*pi/2)): rod((.077,0,-.041),(.24,0,.145),.009,m=N)

def deck():
    with node("CarDeck"):
        box("Grip",0,-.104,42,19.4,.208,84)
        box(P,0,5.76,42,19.45,.48,84,c="b8c3bb")
        box(P,0,2.7,83,19.72,5.6,.35,c=ivory)
        box(E,0,1,82.786,19.75,1.98,.092,c=teal)
        for x in [-5.1,-1.7,1.7,5.1]:
            box(E,x,.003,42,.115,.005,79,c=ivory)
            for z in range(4,82,3):
                u=x+np.sign(x)*.184
                cyl(K,u,.006,z,.124,.012,10)
                torus(N,u,.02,z,.092,.016,10,5)
                rod((u-.07,.03,z),(u+.07,.03,z),.02,m=N)
        for i,x in enumerate([-3.4,0,3.4]):
            board("Bay"+str(i+1),x,3.21,82.78,1.65,1.7)
        for s in sides:
            box(P,9.61*s,2.7,41.5,.31,5.6,82.9,c="d1dad4")
            box(E,9.42*s,.76,41.5,.14,1.52,82.9,c=teal)
            box(E,9.33*s,.18,41.5,.16,.36,82.9,c=navy)
            for x in [6,7.5]:
                box(E,x*s,.004,41,.127,.007,81,c=gold)
            for z in np.arange(1,82,1.5):box(P,6.75*s,.004,z,1.4,.007,.232,c="c3b873")
            for z in [6,31,58,80]:
                with pose((8.81*s,0,z),ry(-s*pi/2)):
                    box(P,0,1.29,-.36,2.45,2.58,.73,.035,navy)
                    box(P,0,1.17,.02,1.43,2.34,.084,.04,ivory)
                    box(G,0,1.69,.065,.729,.61,.032)
                    rod((-.48,1.06,.136),(.48,1.06,.136),.036,m=N)
                    board("Exit",0,2.85,.026,1.45,.44,0)
                    box(E,1.62,.81,-.24,.714,1.42,.62,.042,red)
                    ring(E,1.62,.94,.079,.218,.022,ivory)
            for j,(x,c) in enumerate([(7.6,red),(7.02,"5087a2"),(8.27,gold),(5.84,ivory),(2.98,"889ca7")]):
                rod((s*x,4.79,.3),(s*x,4.79,82.8),.102 if j!=1 else .159,c)
                for z in range(1,81,5):
                    rod((x*s,4.79,z),(x*s,4.79,z+.127),.183 if j==1 else .144,m=N)
            for z in range(2,82,5):
                u=8.94*s
                box(P,u,2.58,z,.24,5.16,.55,c=ivory)
                box(P,9.16*s,2.58,z,.54,5.16,.18,c=ivory)
                beam(P,(u,3.29,z),(7.2*s,5.34,z),.43,.16,c=ivory)
                for j in range(7):
                    box(P,s*8.799,.154+.299*j,z,.079,.301,.56,c=[gold,"1e2730"][j%2])
            for x in [1.84,5]:
                for z in range(3,82,5):
                    box(K,x*s,5.029,z,.47,.152,2.05)
                    box("Light",x*s,4.932,z,.365,.063,1.88)
                    box(N,x*s,4.897,z,.039,.021,1.91)
        for z in range(2,82,5):
            box(P,0,5.3,z,18,.529,.151,c=ivory)
            box(P,0,5.036,z,18,.102,.376,c=ivory)
            box(P,0,4.52,z,17.6,.083,.157,c="879d9a")
        with node("Speaker",(-2.25,4.17,12)):
            rod((0,.28,-.21),(0,.984,-.21),.047,m=K)
            horn(0,0,0,.19)
        for z in [27,52,72]:horn(2.8,4.2,z,pi)

def boat(s,z):
    with pose((s*9.46,11.42,z)):
        for k in sides:
            beam(P,(-1.8*s,-2,2.3*k),(-1.69*s,1.81,2.3*k),.33)
            beam(P,(-1.69*s,1.81,2.3*k),(.1*s,2.19,2.3*k),.25,.43)
            rod((0,0,2.3*k),(0,2.18,2.3*k),.043,m=K)
        for y,r,h,c in [(-.3,1.25,.82,orange),(.18,1.22,.82,ivory),(.46,1.07,.69,orange)]:
            ell(E,0,y,0,r,h,r*2.97,28,10,c)
        for v in np.arange(-2,2.01,.74):box(G,.976*s,.51,v,.11,.43,.61,.043)
        for k in sides:rod((1.2*k,.023,-2),(1.2*k,.023,2),.07,m=B)

def hotel():
    with node("Passenger"):
        for j,(y,w,z0,z1) in enumerate([(6.31,17,.98,83),(9.61,15.45,15,81),(12.91,14,36,79),(16.21,16.6,67,79)]):
            z=(z1+z0)/2
            box(P,0,y+1.58,z,w,3.17,z1-z0,.14,ivory)
            box(E,0,y+1.78,z,w+.07,1.58,z1-z0+.065,.03,navy if j!=3 else teal)
            box(P,0,y+3.19,z,w+1.87,.26,z1-z0+1.86,.096,ivory)
            for s in sides:
                for zz in np.arange(z0+1.52,z1-1,2.28):
                    box(G,s*(w*.5+.048),y+1.78,zz,.075,1.296,1.98,c="76a6b5")
                for x in np.arange(-w/2+1.45,w/2-.9,2.23):
                    box(G,x,y+1.78,z+s*((z1-z0)/2+.048),1.98,1.296,.075,c="81a7b6")
                if j<3:
                    rail(s*(w/2+.72),y+3.315,z,z1-z0+1.42,pi/2)
                if j in [1,2,3]:rail(0,y+3.315,z+s*((z1-z0)*.5+.71),w+1.44)
                if j==3:
                    box(P,s*8.2,y+1.22,75,3.75,1.86,8,.14,ivory)
                    box(G,s*8.2,y+2.31,75,3.7,1.18,7.87,.05)
                    box(E,s*8.2,y+2.98,75,3.94,.2,8.07,.05,navy)
        for s in sides:
            rail(s*9.67,6.32,43,85,pi/2)
            for z in [32,41,57,66]:boat(s,z)
            for j in range(7):
                z=19+1.51*j
                rod((s*8.67,10,z-.58),(s*8.67,10,z+.58),.423,ivory)
                rod((s*8.67,10,z-.09),(s*8.67,10,z+.09),.439,orange)
        board("Stern",0,8.06,.827,10.6,1.844)
        for side in sides:
            for j in range(9):
                box(N,6.84*side,7.33+j*.165,.816,2.18,.079,.22)
            cyl(P,side*4.22,18.48,48,1.756,5.01,28,navy)
            for h,c in [(17.71,teal),(18.32,ivory),(18.93,orange),(20.96,"19222d")]:
                cyl(P,side*4.22,h,48,1.782,.61,28,c)
            for z in [47.26,48.74]:
                cyl(K,side*4.22,21.39,z,.652,.79)
                torus(N,side*4.22,21.789,z,.64,.045)
            cyl(P,side*4,20.24,71,.63,1.57)
            ell(E,side*4,21.49,71,1.09,1.19,1.09,c=ivory)
        for z,h,y in [(75,8,19.5),(20,6.6,13)]:
            cyl(P,0,y+h*.5,z,.16,h)
            for s in sides:
                beam(P,(2*s,y,z),(0,y+h*.76,z),.124)
                rod((4*s,y,z-2),(0,y+h,z),.022,m=K)
            for i in range(3):
                box(P,0,y+h-1-i*1.4,z,3.2+i*.47,.143,.31,c=ivory)
                for s in sides:cyl(E,s*(1.49+i*.231),y+h-.61-i*1.4,z,.032,.82)
            cyl("Ruby",0,y+h,z,.111,.25)
            box(P,0,y+h-2,z+.65,3.82,.376,.42,.074,ivory)

def sun():
    with node("SunDeck",(0,9.63,0)):
        for i in range(57):
            box(W,0,.045,.436+.245*i,18.23,.09,.241,c=.85+.12*sin(i*39))
        rail(0,.09,.41,18.34,wood=True)
        for s in sides:
            buoy(s*3.96,.728,.528,0)
            buoy(s*8.98,.728,7.42,-s*pi/2)
            for z in [5.3,9.63]:
                with pose((s*5.62,.09,z)):
                    for k in sides:
                        box(P,k*1,.21,0,.13,.42,.618,.038,navy)
                        beam(P,(k,.12,.11),(k,.97,.362),.076,c=navy)
                    for i in range(5):
                        box(W,0,.43,.113*i-.235,2.54,.066,.101,.016)
                        box(W,0,.555+.102*i,.196+.032*i,2.54,.084,.069,.014)
        cyl(N,-7.89,1.898,1.5,.049,3.64)
        t,v=np.meshgrid(np.linspace(0,1,24),np.linspace(0,1,9))
        p=np.stack([-7.89+1.48*t,3.539-.899*v-.21*t+.049*np.sin(9*t+v),1.5+t*(.157*np.sin(12*t+v)-.45)],2)
        surface("Livery",p,c=np.where((v<.5)[...,None],rgb(orange),rgb(teal)))
        ell(E,-7.89,3.76,1.5,.072,.072,.072,c=gold)
        with pose((0,.09,12.91)):
            box(E,0,1.355,0,4.27,2.71,3.75,.093,ivory)
            box(E,0,2.71,0,4.55,.214,4.25,.049,teal)
            box(K,0,1.098,-1.884,2.56,2.196,.05)
            for s in sides:
                box(P,s*1.25,1.16,-2.076,.147,2.33,.5,c=teal)
                beam(N,(s,1.1,-2.67),(s,.46,-1.946),.075)
            for i in range(4):
                box(P,0,.094*i,-2.44+i*.14,2.09,.076,.195,c="879799")
            board("Stairs",0,2.401,-1.987,1.92,.451)
        with node("StairSpeaker",(1.748,2.191,10.782)):
            horn(0,0,0,pi)
        board("Lobby",4.86,2.09,14.81,4.213,.776)

if __name__=="__main__":
    setup()
    paint()
    hull()
    ramp()
    deck()
    hotel()
    sun()
    scene("ship")
