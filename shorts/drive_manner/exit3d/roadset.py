"""Yukihadai, +Z outbound. All dimensions in metres. No shared files are patched."""
import assets
import road
import landscape as land
from common import (S, V, Y, np, pi, ry, rz, sin, cos, tau, rgb, unit, mix, box, beam, cyl, mat,
                    node, noise, panel, pic, pose, quad, surface, tube, Image, ImageDraw, ImageFont, Random)

rng = Random(701)
blocks = range(-5, 6)
repeat = {}
Z0, Z1 = -2376, 2376


def smooth(t):
    t = np.clip(t, 0, 1)
    return t*t*(3 - 2*t)


def bend(z):
    # Quadratic departure, then a straight continuation. Tangent at both joins.
    u = np.clip(z, 0, 60)
    return u*u/220 + np.maximum(z-60, 0)*(6/11)


def width(z):
    return 3.5*smooth((z+360)/60)*smooth((700-z)/70)


def gap(z):
    return np.where(z <= 285, bend(z), bend(570-z))


def outer(z):
    return 3.5 + gap(z) + width(z)


def heights(a,b,step=2):
    return np.linspace(b,a,1+int(np.ceil((b-a)/step)))


def roadbed(a, b, edges, coords, step=4):
    z = heights(a,b,step)
    def stack(fs):
        return np.column_stack([f(z) if callable(f) else z*0+f for f in fs])
    x, u = stack(edges), stack(coords)
    assert np.min(np.diff(x)) >= -1e-6
    zz = np.broadcast_to(z[:,None], x.shape)
    surface("Asphalt", np.stack([x, x*0, zz],2),np.stack([(u+4.75)/11.5,zz/40],2),
            norm=Y,uv2=np.stack([x/2.36,zz/2.36],2))


def paint(a,b,x,w=.18,step=2):
    z = heights(a,b,step)
    mid = x(z) if callable(x) else z*0+x
    xx = np.column_stack([mid-w/2,mid+w/2])
    zz = np.broadcast_to(z[:,None],xx.shape)
    surface("Paint",np.stack([xx,xx*0+.003,zz],2),np.stack([xx,zz],2)/2.36,norm=Y)


def patch(pts):
    p = V([[x,.0033,z] for x,z in pts])
    if np.cross(p[1]-p[0],p[-1]-p[0])[1]<0:
        p=p[::-1]
    quad("Paint",*p,norm=Y,uv=p[:,[0,2]]/2.36)


def pave():
    road.pavement()
    # Keep the opposing asphalt only. Sample up to 3.36 on the original
    # diffuse map so its old continuous +3.50 edge cannot bleed into the exit.
    del S.objects["Road","Asphalt"]
    with node("Main"):
        roadbed(-216,216,[-4.75,3.36],[-4.75,3.36])
        with pose((-9.5,0,0),ry(pi)):
            roadbed(-216,216,[-4.75,6.75],[-4.75,6.75])
    for (group,m),chunks in S.objects.items():
        if group=="Maintenance":
            for p,*_ in chunks:
                if p[:,0].min()>3.38:
                    p[:,0]+=outer(p[:,2])-3.5
    # Shoulder and exit tracks have independent UVs. The shoulder never
    # doubles as a traffic lane. The island top covers the widening centre.
    shoulder=lambda z:outer(z)+3.4
    rim=lambda z:3.5+gap(z)
    with node("Ordinary"):
        for a,b in [(Z0,-360),(700,Z1)]:
            roadbed(a,b,[3.36,6.9],[3.63,6.75],20)
    for i,(a,b) in enumerate([(-360,-300),(-300,0),(0,30),(30,170),(170,285),
                               (285,540),(540,570),(570,630),(630,700)]):
        with node("ExitPaving"+str(i)):
            if a<30 or a>=540:
                roadbed(a,b,[3.36,rim],[3.64,6.26],1)
            else:
                roadbed(a,b,[3.36,5.41],[3.64,6.45])
                roadbed(a,b,[lambda z:rim(z)-1.61,rim],[5.2,6.45],1)
            roadbed(a,b,[rim,outer],[-3.36,lambda z:-3.36+width(z)*.921],1)
            roadbed(a,b,[outer,shoulder],[3.7,6.75],1)
    # Detailed, speckled thermoplastic separate from moving edges.
    r=np.random.default_rng(412)
    flakes=noise(r,512,1024,1.82)+.4*noise(r,512,1024,6)
    w=np.where(flakes<-1.96,114,213+12*flakes+r.normal(0,7,flakes.shape))
    mat("Paint",rough=.8,diff=pic("Ceramic beads",np.stack([w,w,w*.96],2)),
        nor="Chippings",strength=.44,ao=0,cast=False)
    with node("VergeLine"):
        paint(Z0,-360,3.5,step=24)
        paint(700,Z1,3.5,step=24)
        paint(-360,285,outer,step=1)
        paint(285,700,outer,step=1)
    with node("ExitDashes"):
        for z in range(-358,0,4):
            paint(z,z+1.93,3.5,.255)
        for z in range(571,699,4):
            paint(z,z+1.91,3.5,.255)
    with node("DiagonalStripes"):
        paint(0,570,3.5)
        paint(0,285,rim,step=1)
        paint(285,570,rim,step=1)
        for z in np.arange(6,29.4,2.1):
            x=3.50+bend(z)-.065
            q=z-.63*(x-3.56)
            for f in (lambda v:v,lambda v:570-v):
                patch([(3.56,f(q)),(x,f(z)),(x,f(z+.54)),(3.56,f(q+.54))])
    with node("TurnArrows"):
        for z in (-279,-244,-196,-148,-100,-52,-12,577,600,622,642):
            s=1 if z<0 else -1
            for shape in [[(-.51,-2.4),(-.14,-2.4),(-.14,-.86),(-.51,-.80)],
                          [(-.51,-.80),(-.14,-.86),(.64,1.14),(.29,1.3)],
                          [(-.54,.94),(.52,.85),(.98,2.73),(.22,1.54)],
                          [(.22,1.54),(.98,2.73),(.90,.22),(.56,.99)]]:
                patch([(5.25+s*x,z+q) for x,q in shape])


def embankment():
    road.barriers()
    land.leaves()
    # Folded W-beam, reflector studs and median from highway3d. Reuse the
    # concrete median and opposing side as 432 m modules.
    for key in ("Main","Divider","OppositeRail"):
        repeat[key]=[(0,i*432) for i in blocks if i]
    # Separate one straight 432 m rail segment, omit existing acoustic wall.
    rail=[]
    for key,chunks in list(S.objects.items()):
        if key[0]!="Rail": continue
        S.objects.pop(key)
        good=[item for item in chunks if item[0][:,0].max()<7]
        if good:
            for p,*_ in good: p += V([.17,0,-864])
            rail.append((key,good))
    S.pivots["Rail"]=V([0,0,-864])
    S.objects.update(rail)
    repeat["Rail"]=[(0,k*432+864) for k in [-5,-4,-3,3,4,5]]
    # A verge under the full length, raised at the outer kerb. Include a
    # shallow drainage cut and the service road on the restaurant side.
    with node("Ground"):
        for a,b in [(Z0,-650),(-650,388),(388,890),(890,1330),(1330,Z1)]:
            for side in (1,-1):
                x=V([3,9,12,25,37,62,125,235,400,720])
                z=heights(a,b,9)
                xx,zz=np.meshgrid(x,z)
                yy=-.16-.99*smooth((xx-12)/15)+.52*np.sin(.096*xx+.026*zz)*smooth((xx-20)/38)
                if a<890 and b>-650 and side==1: yy-=.2
                xx=xx if side==1 else -9.5-xx
                surface("Grass",np.stack([xx,yy,zz],2),uv=np.stack([xx,zz],2)/4.3,rev=side<0,c=.94)
    # Slender service rails along the moving shoulders and on the island.
    edge=lambda z:outer(z)+3.12
    for j,(a,b) in enumerate([(-1080,-360),(-360,-80),(-80,120),(120,285),(285,536),
                               (536,700),(700,1080)]):
        with node("ExitRail"+str(j)):
            guard(a,b,edge,1,True)
    with node("Nose"):
        for a,b in [(29,285),(285,541)]:
            for s,f in [(1,lambda z:5.+0*z),(-1,lambda z:2.15+gap(z))]:
                guard(a,b,f,s,False)
            z=heights(a,b,1)
            x=np.stack([0*z+5.01,2.16+gap(z)],1)
            zz=np.broadcast_to(z[:,None],x.shape)
            surface("Grass",np.stack([x,x*0+.095,zz],2),uv=np.stack([x,zz],2)/3.58,
                    c=V([.83,.88,.76]))
        mat("Lemon","ffb310",.37,.16,em="ffa219",glow=.1)
        mat("Back","151e23",.39)
        for z in (29,541):
            mid=3.56+gap(z)/2
            box("Cast concrete",mid,.085,z,1.32,.17,.51,.045)
            for dx,dz in [(0,1.16),(-.395,.38),(.395,.38)]:
                a=mid+dx
                b=z-dz*(1 if z==29 else -1)
                cyl("Lemon",a,.46,b,.34,.92,24,b=.025)
                for y in (.19,.67):
                    cyl("Back",a,y,b,.344,.186,20)
                cyl("Base",a,.936,b,.27,.035,18)
            for x in [mid-.23,mid+.23]:
                cyl("Post",x,.88,z+.03,.04,1.76)
            box("Steel",mid,1.56,z,.87,.95,.06,.025)
            box("Lemon",mid,1.56,z-.036,.836,.916,.02)
            for j in (-1,1):
                for i in (-1,1):
                    beam("Back",(mid+j*.061,1.55+i*.295,z-.049),(mid+j*.35,1.55,z-.049),.084,.021)
        for z in np.arange(37,114,9):
            x=2.26+gap(z)
            with pose((x,0,z),ry(.39)):
                cyl("Post",0,.87,0,.055,1.74,9)
                box("Lemon",0,1.58,-.075,.62,.92,.045,.02)
                for s in (-1,1):
                    beam("Back",(.182,1.58,-.104),(-.124,1.58+.36*s,-.104),.127,.02)


def guard(a,b,xx,s,outside):
    stations=np.linspace(a,b,round((b-a)/4)+1)
    z=heights(a,b,1.5)
    # Kerb and turned lips of the pressed metal.
    for material,profile in [
        ("Cast concrete",[(-.01,.001),(-.01,.104),(.318,.104),(.318,.001)]),
        ("Galvanised",[(.125,.39),(.012,.447),(0,.481),(.084,.551),(.084,.59),
                        (0,.658),(.01,.701),(.12,.746)])]:
        x=xx(z)[:,None]+V([p[0] for p in profile])*s
        zz=np.broadcast_to(z[:,None],x.shape)
        y=np.broadcast_to(V([p[1] for p in profile]),x.shape)
        surf=np.stack([x,y,zz],2)
        surface(material,surf,rev=s<0)
    for j,zz in enumerate(stations[:-1]):
        x=xx(zz)
        cyl("Post",x+.20*s,.459,zz,.07,.76,8)
        box("Post",x+.127*s,.56,zz,.123,.263,.089)
        if -70<=zz<=72 or 993<=zz<=1160:
            for dy in (.47,.672):
                tube("Bolt",[(x-.016*s,dy,zz),(x+.016*s,dy,zz)],.024,8)
            cyl("Enamel",x+.2*s,.836,zz,.069,.023,12)
        if j%4==0:
            cyl("Post",x+.20*s,.94,zz,.024,.47,8)
            for m,r,d in [("Enamel",.104,.036),("Reflector",.08,.04)]:
                tube(m,[(x+.20*s,1.17,zz-d),(x+.20*s,1.17,zz+d)],r,12)
    if outside:
        x=xx(z)[:,None]+V([.27,.39,1.8,2.6,4.7,6.8,11.8])
        zz=np.broadcast_to(z[:,None],x.shape)
        y=np.broadcast_to(V([-.022,.019,.004,.001,-.28,-.65,-1.7]),x.shape)
        c=np.broadcast_to(V([.4,.56,.84,.96,.98,.84,.79])[None,:,None],(*x.shape,3))
        surface("Grass",np.stack([x,y,zz],2),uv=np.stack([x,zz],2)/3.86,c=c)


def lettering():
    # Original graphics, drawing the numerals in framed exit-number panels.
    ink="#f8fff9"
    font_file="/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
    def base(w,h):
        nonlocal draw,im
        im=Image.new("RGB",(w,h),"#006641")
        draw=ImageDraw.Draw(im)
        draw.rounded_rectangle((13,13,w-14,h-14),radius=39,outline=ink,width=12)
    def text(x,y,word,size,anchor="mm"):
        f=ImageFont.truetype(font_file,size,index=0)
        a,b,c,d=draw.textbbox((0,0),word,font=f)
        left={"mm":-(a+c)/2,"lm":-a,"rm":-c}[anchor]
        draw.text((x+left,y-(b+d)/2),word,font=f,fill=ink)
    def number(x,y,n,scale=1):
        a,b=135*scale,108*scale
        draw.rounded_rectangle((x-a,y-b,x+a,y+b),radius=16,outline=ink,width=10)
        text(x,y,str(n),round(185*scale))
    def board(key):
        mat(key,rough=.42,diff=pic(key,im,quality=99),em="ffffff",glow=.17)
    im=draw=None
    base(1836,1164)
    for i,(n,jp,en,km) in enumerate([(9,"雪葉原","Yukihara",12),
                                       (10,"花灯野","Hanabino",23),
                                       (None,"海灯市","Umiakari",84)]):
        y=160+i*370
        if n: number(221,y+47,n)
        text(760,y," ".join(jp),190)
        text(754,y+159,en,91)
        text(1490,y+41,str(km),215,"rm")
        text(1530,y+79,"km",124,"lm")
        if i<2: draw.line((46,y+232,1789,y+232),fill=ink,width=6)
    board("Distances")
    for suffix,capital in [("",""),("500","500m"),("1000","1km"),("2000","2km")]:
        base(1800,800)
        number(567,254,8,1.06)
        text(1187,223,"雪 葉 台",204)
        text(1186,433,"Yukihadai",104)
        if not suffix:
            text(827,628,"出口  EXIT",149)
            draw.polygon([(92,136),(358,136),(358,209),(222,209),(418,410),
                          (360,469),(166,266),(166,399),(92,399)],fill=ink)
        elif suffix=="2000":
            text(888,630,"2km",159)
        else:
            text(563,621,"出口  EXIT",133)
            text(1394,619,capital,153)
        board("Exit"+suffix)


def furniture():
    lettering()
    mat("Bulb","faf9e8",.32,.36)
    mat("Optics","acb8bc",.23,.52)
    for z in (-2000,-1000,-500,0,1000):
        distance=z==1000
        name="Distances" if distance else "Exit"+(str(-z) if z else "")
        with node("Board"+name,(0,0,z)):
            x,y,w,h=(10.55,5.3,6.95,4.41) if distance else ((6.53 if not z else 3.19),6.84,6.48,2.88)
            for post in ([x-2.15,x+2.15] if distance else [10.83 if not z else 7.48]):
                cyl("Cast concrete",post,.12,0,.46,.96,14)
                cyl("Post",post,(y+1.16)*.5,0,.166,y+1.16,18)
                cyl("Base",post,.59,0,.193,.62)
                for v in (y-1,y+1):
                    cyl("Steel",post,v,0,.191,.353,14)
            left=x-w*.5+.13
            right=x+w*.5-.13 if distance else post+.13
            for yy in (y-1,y+1):
                tube("Post",[(left,yy,0),(right,yy,0)],.103,14)
            for j,a in enumerate(np.linspace(left,right,10)[:-1]):
                s=(-1)**j
                tube("Post",[(a,y-s,0),(a+(right-left)/9,y+s,0)],.043,8)
            box("Post",x,y,-.28,w+.055,h+.055,.116,.026)
            with pose((x,y,-.342),ry(pi)):
                panel(name,0,0,.001,w,h)
            for u in np.linspace(x-w*.5+.19,x+w*.5-.19,6):
                box("Steel",u,y,-.152,.097,h-.072,.145)
                for yy in (y-1,y+1):
                    box("Base",u,yy,.074,.14,.254,.12,.013)
    with node("Lights"):
        for z in range(-202,212,48):
            for x,d in [(-16.6,pi),(-4.75,pi)]:
                with pose((x,0,z+(23 if d else 0)),ry(d)):
                    if x<-10:
                        cyl("Cast concrete",0,.04,0,.24,.82,9)
                    cyl("Base",0,1.14,0,.189,.91,10)
                    tube("Post",[(0,.3,0),(0,8.79,0),(-.05,9.11,0),(-.19,9.4,0),
                                 (-.53,9.59,0),(-1.27,9.74,0),(-2.96,10,0)],
                         [.129,.08,.079,.074,.066,.059,.049],10)
                    with pose((-3.25,10,0),rz(-.062)):
                        box("Post",0,0,0,1.02,.164,.443,.062)
                        box("Optics",-.09,-.08,0,.71,.057,.37,.019)
                        for k in range(5): box("Bulb",k*.123-.34,-.112,0,.109,.008,.302)
    repeat["Lights"]=repeat["Main"]
    # Short auxiliary lighting on the bend, outside the shoulder.
    with node("RampLights"):
        for z in (-266,-224,-182,-140,-98,-56,-14,25,62,101,140,179,218,257,527,566,605,644,683,722,761,800):
            x=outer(z)+3.66
            cyl("Base",x,.41,z,.172,.83,10)
            tube("Post",[(x,0,z),(x,7.49,z),(x-.06,7.93,z),(x-.32,8.21,z),(x-2.32,8.56,z)],
                 [.118,.068,.062,.057,.052],9)
            box("Post",x-2.62,8.56,z,.83,.156,.41,.05)
            box("Optics",x-2.73,8.48,z,.62,.044,.33,.015)


def valley():
    # The ridge should be beside the road. Leave a distant pass along +Z.
    land.skyline()
    for (n,m),chunks in S.objects.items():
        if n!="Horizon": continue
        for p,*_ in chunks:
            if m=="Ridges":
                p[:,2]*=5.4
            elif p[:,0].mean()>0:
                p[:,0]+=122
    distant=[(0,i*432) for i in blocks if i]
    # Repeated suburban blocks have no road-level crossings.
    for key,chunks in list(S.objects.items()):
        if key[0]=="Horizon" and key[1]!="Ridges":
            S.objects["Buildings",key[1]]=S.objects.pop(key)
    S.parents["Buildings"]="World"
    S.pivots["Buildings"]=V([0,0,0])
    repeat["Buildings"]=distant
    with node("OppositeTrees"):
        for i in range(326):
            x=rng.uniform(-63,-24)
            land.tree(x,-1.7,rng.uniform(-216,216),rng.uniform(5,14),i%15==0)
    repeat["OppositeTrees"]=distant
    with node("Orchard"):
        for i in range(185):
            land.tree(rng.uniform(18,70),-1.53,rng.uniform(-216,216),rng.uniform(4.8,13.6),i%16==0)
    # Move the actual mesh near -864 and keep the near split clear.
    for (k,m),chunks in S.objects.items():
        if k=="Orchard":
            for p,*_ in chunks: p[:,2]-=864
    S.pivots["Orchard"]=V([0,0,-864])
    repeat["Orchard"]=[(0,864+i*432) for i in (-5,-4,-3,4,5)]
    for j,(a,b) in enumerate([(-648,-330),(-330,-90),(-90,120),(120,285),(285,590),
                                (590,865),(865,1053),(1053,1156),(1156,1512)]):
        with node("Grove"+str(j)):
            for _ in range(round((b-a)*1.31)):
                z=rng.uniform(a,b)
                # Unobstructed view across the access road to the restaurant.
                x=rng.uniform(49,96) if 1052<z<1155 else outer(z)+rng.uniform(10.5,62)
                h=rng.uniform(4,13)
                land.tree(x,-1.62,z,h,abs(z)<350 and x<outer(z)+19 or j>=6 and x<21)
            for _ in range(round((b-a)*.43)):
                z=rng.uniform(a,b)
                if 51<z<519:
                    r=gap(z)
                    if r>20:
                        land.tree(rng.uniform(11,r-5),-.4,z,rng.uniform(4,9),z<92)
            for _ in range(round((b-a)*(6 if -330<=a<120 or j>5 else .42))):
                z=rng.uniform(a,b)
                x=outer(z)+rng.uniform(3.46,6.47)
                h=rng.uniform(.105,.41)
                with pose((x,-.043,z),ry(pi*rng.random())):
                    for t in [0,pi/2,pi,pi*1.5]:
                        with pose(r=ry(t)):
                            quad("Tall grass",(-h,0,0),(h,0,0),(h,h,.052),(-h,h,.052),c=.85,norm=Y)
    # Sparse country blocks with awnings and ridgeline roof trim behind the fields.
    with node("LowRise"):
        for j in range(29):
            x=rng.choice([59,81,112])+rng.uniform(-3,6)
            z=-211+14.9*j
            h=rng.choice([4.2,6.43,8.68])
            with pose((x,-1.34,z),ry(-pi*.5)):
                box("Town",0,h/2,0,10,h,9,c=rng.choice(["ede1cd","cdbea9","9b9991"]))
                box("Distant roof",0,h,0,10.85,.42,10.2)
                box("Inlets",0,h-1.77,4.51,8,1.42,.05)
                for t in np.linspace(-3.3,3.3,6): box("Town",t,h-1.77,4.55,.18,1.42,.1)
    for (k,m),chunks in S.objects.items():
        if k=="LowRise":
            for p,*_ in chunks: p[:,2]+=1080
    S.pivots["LowRise"]=V([0,0,1080])
    repeat["LowRise"]=[(0,k*432) for k in [-7,-6,-5,-4,-3,1,2]]


def restaurant():
    # Front faces the local parallel road, not the motorway. Broad overhangs,
    # wooden battens, fabric blinds, ceramic roof trim, lanterns and exhausts.
    mat("Cedar","734530",.71)
    mat("Charred","392528",.63)
    mat("Noren","9d1c22",.89,both=True)
    mat("Lantern","ee4e23",.57,em="fb4518",glow=.37)
    mat("Warm","ffdfa1",.55,em="ff9d32",glow=.41)
    mat("Teahouse","efe0be",.79)
    mat("Pane","2b3838",.154,.37,coat=.66)
    mat("Asphalt yard","726f6d",.9,nor="Chippings",tile=2.36,strength=.49)
    # Three hand-drawn trails of smoke, no writing or brand.
    im=Image.new("RGB",(960,960),"#9c1416")
    d=ImageDraw.Draw(im)
    d.ellipse([22,22,938,938],outline="#ffdfa1",width=19)
    for u,h in ((295,493),(480,624),(665,493)):
        pts=[]
        for side in [-1,1]:
            for t in np.linspace(0,1,150)[::side]:
                xx=u+51*sin(t*2*pi-.6)+side*48*sin(pi*t)**.75
                pts.append((xx,521+h*(.5-t)))
        d.polygon(pts,fill="#fff1c9")
    mat("Smoke",diff=pic("Smoke",im,98),em="ffffff",glow=.28,rough=.51)
    with node("AccessRoad"):
        box("Asphalt yard",15.4,-.12,1100,7.2,.26,132)
        for z in range(1036,1165,9):
            box("Enamel",15.4,.017,z,.13,.011,4)
        for x in [12.18,18.58]:
            box("Enamel",x,.021,1100,.113,.009,132)
        box("Asphalt yard",32.8,-.76,1101,27.65,1.54,48)
        for z in range(1081,1124,3):
            if 1091<=z<=1108: continue
            box("Enamel",23,.02,z,5.22,.012,.104)
            box("Cast concrete",24.9,.072,z+1.34,.19,.141,1.58,.021)
        for z in [1079,1086,1117,1124]:
            land.tree(27,.01,z,7.44,True)
    with node("Yakiniku",(35,0,1103),ry(-pi/2)):
        box("Cast concrete",0,.186,0,20.4,.37,14.54,.046)
        box("Teahouse",0,2.71,0,19.74,4.91,12.8,.038)
        box("Charred",0,.72,0,19.86,1.15,12.98)
        for s in [-1,1]:
            for x in [2.85,5.8,8.49]:
                box("Cedar",x*s,2.38,6.49,2.59,2.62,.23,.047)
                box("Pane",x*s,2.38,6.62,2.35,2.34,.052)
                for q in range(-4,5):
                    box("Cedar",x*s+q*.259,2.38,6.675,.041,2.39,.051)
            box("Pane",s*.633,1.548,6.46,1.22,2.51,.116)
            box("Warm",s*.114,1.51,6.54,.064,.82,.07)
            for u in range(9):
                box("Charred",s*9.93,2.6,u*1.47-5.8,.18,4.95,.162)
        for j in range(-6,7):
            x=j*1.526
            box("Cedar",x,2.3,7.31,.157,3.96,.157,.021)
            box("Cast concrete",x,.28,7.31,.28,.56,.28)
            if j%2==0:
                tube("Charred",[(x,4.2,7.64),(x,3.34,7.64)],.025,7)
                cyl("Lantern",x,3.02,7.64,.247,.78,18,b=.099)
                for dy in (-.408,.408): cyl("Charred",x,3.02+dy,7.64,.16,.084,16)
        for j in range(-2,3):
            box("Noren",j*.52,3.135,7.094,.49,.993,.026,.007)
            box("Teahouse",j*.52,2.748,7.118,.49,.022,.012)
        for y in (3.92,4.21,5.06):
            box("Charred",0,y,0,21.17,.195,15.36)
        for s in (-1,1):
            with pose((0,6.23,s*3.99),rz(0)):
                from common import rx
                with pose(r=rx(s*.258)):
                    box("Distant roof",0,0,0,21.34,.241,8.46)
                    for x in np.arange(-10.58,10.59,.34):
                        tube("Inlets",[(x,.12,-4.24),(x,.12,4.24)],.068,7)
        for x in (-7,-4,1,5,7):
            cyl("Galvanised",x,7.48,-.56,.29,2.09,12)
            cyl("Base",x,8.36,-.56,.325,.29,12)
            cyl("Steel",x,8.59,-.56,.418,.14,12)
    with node("SmokeSign",(21.3,0,1100),ry(-1.88)):
        cyl("Cast concrete",0,.46,0,.54,.94)
        cyl("Charred",0,3.29,0,.249,6.53,14)
        for z in [-.24,.24]:
            tube("Charred",[(0,7.82,z-.11),(0,7.82,z+.11)],2.375,64)
            s=1 if z>0 else -1
            with pose((0,7.82,s*.37),ry(pi if s<0 else 0)):
                for a,b in zip(np.linspace(0,tau,65),np.linspace(0,tau,65)[1:]):
                    def point(t,r):
                        return [r*cos(t),r*sin(t),0]
                    vv=V([point(a,.001),point(a,2.304),point(b,2.304),point(b,.001)])
                    quad("Smoke",*vv,uv=.5+vv[:,:2]*[.216,-.216])
        box("Charred",0,7.82,0,.46,4.28,.48)


def build():
    pave()
    embankment()
    furniture()
    valley()
    restaurant()
    assets.save("exit",{
        "units":"metre", "travel":"+Z","up":"+Y","left":"+X",
        "main":[1.75,-1.75],"exitX":5.25,"laneWidth":3.5,
        "shoulder":[7,10.1],"taper":[-360,-300],"gore":[0,29],
        "mergeEnd":700,"boards":[-2000,-1000,-500,0,1000],"smoke":1100,
        "ramp":[[z,float(5.25+bend(z))] for z in range(286)],
    },repeats=repeat)


if __name__=="__main__":
    build()
