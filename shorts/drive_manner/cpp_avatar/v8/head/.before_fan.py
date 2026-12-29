"""Crown, face-framing locks and the falling mantle, swept as two-sided lenses."""
from mesh import *
from face import surf,profile

# Cross sections from crown to nape. The fall flattens out over the shoulder blades.
capcurve=Curve([
 (9.,1,-2,-1,-3,5),(12,23,-3,30,-36,3),(20,49,-5,61,-65,-1),
 (32,72,-7,86,-87,-4),(48,92,-8,107,-107,-6),(70,111,-9,124,-126,-8),
 (95,126,-9,139,-144,-9),(119,136,-10,149,-159,-9),(145,142,-11,155,-170,-9),
 (170,146,-11,156,-175,-8),(199,147,-11,152,-178,-7),
 (240,145,-13,145,-179,-5),(275,144,-20,134,-181,-4),(310,144,-31,118,-183,-4),
 (375,146,-52,97,-187,-4),(429,152,-77,80,-192,-3),(505,158,-105,30,-199,-2),
 (610,165,-124,-8,-208,-1),(728,171,-128,-30,-215,0),(810,169,-125,-40,-212,0),
 (869,161,-117,-51,-204,0),(912,142,-106,-53,-188,0),(970,90,-96,-55,-129,0)])
def surface(y,a,dist=0):
    r,z0,f,b,x0=capcurve(y)
    sn,cs=sin(a),cos(a)
    return (x0+(r+dist)*sn,y,z0+((f-z0 if cs>0 else z0-b)+dist)*cs)
def wave(t):
    return sin(pi*sat(t))
def lock(name,fn,K,N,mat='Hair',bone='head',reverse=False,ao=1.,line=.68):
    """A sweep with a closed lenticular section. U runs across each face, V goes to the tip."""
    v=(len(PARTS)*.618034)%1
    m=Mesh(name,mat,bone,flip=reverse,line=line,var=v)
    for i in range(K+1):
        t=i/K
        row=[]
        for j in range(N):
            a=2*pi*j/N
            u=-cos(a)
            w=sin(a)
            p=fn(t,u,w)
            shade=(.33+.67*max(0,w)**.66)*(.68+.32*smooth(t*5))
            row.append(m.v(p,((u+1)/2,t),ao*shade))
        if i:m.span(prev,row)
        else:m.cap(row,fn(0,0,0),(.5,0))
        prev=row
    m.cap(row,fn(1,0,0),(.5,1),True)
    # Fair the longitudinal curves, retaining the exact end rings and cross sections.
    path=np.array(m.p[:N]+m.p[N+1:-1]).reshape(K+1,N,3)
    for _ in range(3 if name.startswith(('Comb','Temple','Crown')) else 1):
        path[1:-1]+=.139*(path[:-2]+path[2:]-2*path[1:-1])
    m.p[N+1:-1]=[tuple(p) for p in path[1:].reshape(-1,3)]

    return m
def underlayer():
    m=Mesh('Crown lining','HairInner',ao=.51,line=.38)
    for i in range(14):
        t=i/13
        row=[]
        for j in range(40):
            a=(j/40-.5)*2*pi
            bottom=110+108*smooth((abs(a)-.37)/.89)+84*smooth((abs(a)-1.94)/.67)
            y=10.3+(bottom-10.3)*(1-cos(t*pi/2))
            x,y,z=surface(y,a,-6-39*smooth((y-65)/113)*ga((abs(a)-1.49)/.68))
            z-=21*smooth((y-37)/42)*(1-smooth((abs(a)-.55)/.86))
            row.append(m.v((x,y,z),(j/40,t)))
        if i:m.span(prev,row)
        else:m.cap(row,(3,9.9,-3),(.5,0))
        prev=row
    def lining(t,u,w):
        y=mix(137,736-69*u*u+14*sin(22*u),t)
        a=1.47*u
        return fallpoint(y,a,-17+9*w)
    lock('Nape lining',lining,11,28,mat='HairInner',bone='fall',line=.34,ao=.57,reverse=True)

# The leading edge of the long hair is a continuous spline, shared by all three layers.
fallcurve=Curve([(9,-2),(14,-6),(26,-12),(49,-22),(89,-32),(142,-48),(194,-61),
                 (244,-68),(325,-76),(420,-88),(526,-111),(632,-128),(759,-134),
                 (843,-129),(914,-108),(981,-71)])
def fallpoint(y,a,d):
    r,z0,f,b,x0=capcurve(y)
    z0=fallcurve(y)[0]
    b-=7*smooth((y-37)/126)*(1-smooth((y-347)/215))
    x=x0+(r+d)*sin(a)
    z=z0-(z0-b+d)*cos(a)
    return x,y,z

def lengths():
    # A broken V along the hem. Off-axis locks come slightly forward at their points.
    for layer,count in [(0,13),(1,8),(2,9)]:
        for j in range(count):
            drift=sin(1.4+4.9*j+2.9*layer)
            a0=(j-(count-1)/2)*[2.9,2.78,2.79][layer]/(count-1)
            L=965-67*abs(a0/1.5)**1.3-(1+drift)*18-[0,9,43][layer]
            if layer==0:L=[870,919,890,940,917,954,963,930,948,908,924,893,864][j]
            def at(t,u,w):
                y=mix([9.38,28,112][layer],L,t**[1.59,1.52,1.27][layer])
                end=smooth((t-.765)/.235)
                taper=.003+.997*(1-sat((t-.79)/.21)**2)**.97
                spread=taper
                if layer==1:spread*=.004+.996*smooth(t*6)
                a=a0+[.149,.082,.202][layer]*u*spread
                a+=ga(a0/1.42)*(.044*drift*sin(t*5.)+.029*sin(3.*a0)*sin(pi*t))
                a-=.24*end*(a0/1.53)+.046*end*drift
                d=([.4,5.9*smooth(t*4.3)-1.5,-22][layer]+[6.4,4.6,9][layer]*w*spread)*(.25+.75*smooth((y-9)/82))
                x,y,z=fallpoint(y,a,d)
                return x*(1-.115*end)+end*7*drift,y,z+end*(19+18*sin(j*8.4))
            lock('Fall.%d.%02d'%(layer,j),at,[32,22,17][layer],[6,6,6][layer],bone='fall',reverse=True,ao=[.96,.98,.75][layer])
    # Subordinate pointed locks separate from the thicker curtain above the waist.
    for j in range(9):
        a0=(j-4)*.355+.045
        y0=610+53*cos(j*1.72)
        y1=923-36*abs(a0)+26*sin(4*j+.89)
        def point(t,u,w):
            h=.004+sin(t*pi)**.68
            a=a0+.068*u*h+.087*t*sin(1.7*j)+.048*sin(t*pi)
            y=mix(y0,y1,t)
            x,y,z=fallpoint(y,a,3+t*5+3.7*w*h)
            return x*(1-.16*t**5)+9*t**4*sin(3*j),y,z+34*t**4
        lock('Point.%d'%j,point,10,6,reverse=True,bone='fall',ao=.91)

def comb():
    # Seven naturally curved locks running over the temple into the hair behind the ear.
    for s in (-1,1):
        for i in range(7):
            def tuck(t,u,w):
                layer=(i+.70*u)/6.
                edge=CurveTuck(t)
                z,hi,lo=edge
                y=mix(hi,lo,layer)
                r,sz,f,b=profile(y)
                q=(z-sz)/max(2., f-sz if z>=sz else sz-b)
                x=r*max(.05,1-abs(q)**2.45)**.42
                x+=2.1+4*wave(t)+w*2.1+19*smooth((t-.67)/.33)
                x-=12*ga((z+28)/21)*smooth((y-210)/23)
                return s*x,y,z
            lock('Comb.%d.%d'%(s,i),tuck,14,6,reverse=s>0,ao=.78+.02*i,line=.51)
        def edge(t,u,w):
            y=207+55*t
            x=108-9*t+3*wave(t)
            z=21-22*t+u*(9.4*(1-t**1.5)+.04)+10*t*t*t
            return (s*(x+w*2.8*(1-.98*t)),y,z)
        lock('Temple taper.%d'%s,edge,9,6,reverse=s>0,ao=.80)
        def nape(t,u,w):
            y=206+245*t
            z=-59-41*t-19*t*t-21*u*(1-.96*t*t)
            x=(92+11*wave(t)+(18*u+7*w)*(1-.93*t*t))
            return s*x,y,z
        lock('Behind ear.%d'%s,nape,13,8,reverse=s<0,mat='HairInner',ao=.52,bone='fall')

CurveTuck=Curve([(0,101,82,151),(.17,84,104,180),(.35,57,126,211),(.54,26,146,235),
                 (.62,10,154,239),(.72,-12,164,234),(.84,-39,179,225),(.94,-60,194,235),(1,-82,211,249)])
def bang_surface(x,y):
    rad,zc,f,b,xc=capcurve(y)
    cap=zc+(f-zc)*sqrt(max(.002,1-((x-xc)/rad)**2))
    return mix(cap-8.5,surf(x,y),smooth((y-55)/55))

def bangs():
    # Cut all of the broad locks on common transverse sections. Left and right
    # contours stay in order through the root, then sweep apart at different heights.
    course=Curve([
        (46,  5,  6,  7,  7.65, 8.2, 8.55, 9.6,10.3,11,11.7,12.5,13.4),
        (53,-24,-18,-12, -6,   .5,   3,  11,  16,  20,  24,  29,  34),
        (68,-52,-42,-30,-19,   -9, -6,  14,  21,  31,  40,  48,  56),
        (88,-74,-62,-46,-31,  -16,-11,  16,  26,  40,  54,  63,  70),
        (112,-90,-75,-56,-39, -20,-14,  18,  31,  49,  64,  74,  84),
        (139,-97,-83,-62,-44, -23,-15,  18,  32,  54,  68,  82,  94)])
    # Lower section of each lock, from left to right in the drawing.
    points=[
      [(176,-98,-86),(209,-96,-91),(236,-96,-95.87)],
      [(169,-86,-69),(199,-88,-76),(227,-91,-90.9)],
      [(171,-68,-51),(204,-73,-62),(231,-79,-78.88)],
      [(162,-47,-28),(192,-55,-40),(212,-62,-51),(225,-71,-70.92)],
      [(168,-24,-17),(200,-29,-22),(221,-34,-30),(238,-43,-42.9)],
      [(162,-15,16),(188,-14,12),(210,-16,5),(230,-22,-8),(246,-32,-31.9)],
      [(166,16,31),(199,11,24),(227,-.5,7),(249,-13,-12.9)],
      [(168,31,53),(197,28,47),(221,21,34),(242,7,7.1)],
      [(162,65,74),(187,73,78),(216,78,78.1)],
      [(170,73,87),(204,78,86),(231,78,78.12)],
      [(175,87,97),(206,86,95),(237,87,87.11)]]
    heights=[12.9,9.1,13.0,9.45,12.,9.86,13.02,9.62,12.9,9.28,12.41]
    # Frame subdivisions shared up to the line of the brows.
    stations=[46,49.5,55,63,72,83,96,110,125,139,151,162,173]
    for i,tail in enumerate(points):
        a,b=course(139)[i:i+2]
        lower=Curve([(112,*course(112)[i:i+2]),(139,a,b)]+tail)
        level=heights[i]
        tip=tail[-1][0]
        def blade(t,u,w):
            j=round(t*20)
            y=stations[j] if j<len(stations) else 173+(tip-173)*(1-((20-j)/8)**1.42)
            l,r=course(y)[i:i+2] if y<=139 else lower(y)
            lip=.47*smooth((y-45)/28)*(1-smooth((y-141)/29))
            x=mix(l-lip,r+lip,(u+1)*.5)
            z=bang_surface(x,y)
            width=min((r-l)/(6 if i==4 else 11),1.)
            center=mix(level,8.3,smooth((y-198)/60))
            depth=min(4.12,level-5.35,17.03-level)*width
            shape=math.copysign(abs(w)**1.44,w)
            fall=smooth((y-45)/33)
            return (x,y,z+mix(7.5,center,fall)+depth*shape*(.62+.38*fall))
        lock('Fringe blade.%02d'%i,blade,20,10 if i in (3,5,7) else 8,ao=.90+.10*(i%2))
    # Narrow accents peel away from a broad lock. The edge remains a closed lens.
    wisps=[
      [(58,-24,.17),(93,-61,2.1),(154,-78,2.45),(203,-82,1.64),(235,-91,.065)],
      [(57,-16,.17),(98,-40,1.9),(153,-54,2.15),(194,-64,1.34),(217,-76,.065)],
      [(62,-5,.18),(105,-27,1.93),(152,-35,2.72),(189,-45,1.93),(216,-62,.055)],
      [(63,4,.14),(112,-4,2.4),(162,-7,3.5),(209,-10,2.75),(236,-21,1.28),(248,-29,.075)],
      [(59,12,.14),(105,9,1.75),(150,8,2.39),(192,5,2.37),(221,-5,1.56),(243,-23,.055)],
      [(59,21,.15),(100,32,1.25),(151,37,2.62),(190,31,2.13),(216,22,1.4),(239,3,.06)],
      [(65,34,.11),(111,52,1.36),(154,57,1.69),(197,47,1.1),(226,30,.052)],
      [(60,32,.14),(102,61,1.34),(150,78,2.1),(199,83,1.51),(235,74,.054)]]
    for i,rows in enumerate(wisps):
        path=Curve(rows)
        def fine(t,u,w):
            y=mix(rows[0][0],rows[-1][0],.22*t+.78*(.5-.5*cos(pi*t)))
            xx,r=path(y)
            x=xx+r*u
            h=1.31*min(1,r/1.99)
            center=mix(6.,15.75+.18*sin(i),smooth((y-54)/47))
            center=mix(center,10.1,smooth((y-202)/45))
            return x,y,bang_surface(x,y)+center+h*w
        lock('Fly.%d'%i,fine,17,6,line=.32,ao=.82+.14*(i%2))
    for s in (-1,1):
        # Hair combed over each temple, tucked behind the ear.
        for i in range(6):
            def crown(t,u,w):
                q=i+.72*u
                y0=9.4+33.2*max(0,1-q/5.4)**1.72
                yend=242+i*9
                y=mix(y0,yend,t*t)
                part=mix(3,9,smooth((y0-10)/26))
                a0=math.asin((part-capcurve(y0)[4])/capcurve(y0)[0])
                a1=.932+(.18+.081*(1-smooth((t-.29)/.48)))*q
                a=mix(s*a0,a1,1-(1-t)**3.31)
                a+=(1.0-.134*i)*smooth((t-.595)/.397)
                a+=.16*smooth((t-.74)/.26)
                d=1.3+.4*i+4.6*w-4*(1-smooth(t*7))-11*smooth((t-.72)/.28)
                x,_,z=surface(y,s*a,d)
                y-=min(1.,(y-9)/8)*smooth(t*10)*(3.1*w+2.1)*max(0.,1-t*1.23)
                # Tuck the back end under the longer lengths in a smooth arc.
                blend=smooth((t-.625)/.375)
                k=1-.991*smooth((t-.78)/.22)
                x=mix(x,s*(129-i*.7+k*(3*u+w*2)),blend)
                z=mix(z,-79-i*8-9*k*u,blend)
                return x,y,z
            lock('Temple.%d.%d'%(s,i),crown,19,8,reverse=s<0,bone="fall")
        def tie(t,u,w):
            y=9.22+160*t**1.9
            a=1.38+.40*u+.76*t**.8
            return surface(y,s*a,(1.7+4.22*w)*(.25+.75*wave(t)) - 6*smooth((t-.67)/.33))
        lock('Crown part.%d'%s,tie,13,8,reverse=s<0)
        # This ridge runs right to the crown over the rear edge of the part.
        for i in range(2):
            def ridge(t,u,w):
                y=9.+(247+i*83)*t**1.9
                thin=.005+.995*(1-smooth((t-.69)/.31))
                a=1.674-.16*i+.153*u*thin-.288*t**2+.123*wave(t)
                d=1.1+w*5.2*thin-8*smooth((t-.72)/.28)
                x,y,z=fallpoint(y,s*a,d)
                return x,y,z
            lock('Crown run.%d.%d'%(s,i),ridge,16,6,reverse=s>0,bone="fall")
        def side(name,rows,K,N,thick):
            c=Curve(rows)
            def at(t,u,w):
                y=mix(rows[0][0],rows[-1][0],.5-.5*cos(pi*t))
                x,z,r,q=c(y)
                h=thick*min(1,r/3)
                xx=x+r*u+.46*w*h
                zz=z-q*u+w*h
                if name!='Tress':
                    # Give the concave underside a narrow air gap along the cheek.
                    a,b=0,profile(y)[0]
                    for _ in range(12):
                        mid=(a+b)*.5
                        if surf(mid,y)>zz:a=mid
                        else:b=mid
                    xx+=smooth((y-127)/42)*.5*((b+1.65-xx)+sqrt((b+1.65-xx)**2+1.6))
                return (s*xx,y,zz)
            lock(name+str(s),at,K,N,reverse=s<0)
        off=3.6 if s<0 else 0
        side('Cheek',[(42,10*s,97,1,.5),(49,39,104,12,6),(70,70,112,16,10),(107,90+off,106,17,13),
            (151,100+off,94,13,14),(198,105+off,74,11,13),(230,107+off,59,8,13),(255,104+off,53,6,10),(281,94+off,56,4.2,5),(295,84+off,65,2.1,2.9),(303,73+off,79,.04,.06)],25,10,4)
        side('Wisp',[(96,84+off,101,1,1),(154,93+off,105,4,5),(204,95+off,93,3.7,5),
            (242,96+off,80,2.35,3.6),(270,90+off,76,1.83,2.5),(290,77+off,88,.04,.07)],17,6,1.75)
        side('Thread',[(105,92+off,92,1,1),(165,111+off,74,3.1,3.3),(212,116+off,46,2.6,3),
            (252,111+off,34,1.56,1.9),(283,99+off,34,1.32,1.48),(303,85+off,44,.81,.86),
            (313,73+off,58,.045,.04)],20,6,1.19)
        side('Tress',[(77,77+off,104,1,1),(126,109+off,80,4.2,6),(175,132+off,33,3.3,4),
            (222,149+off,-24,2.6,2.3),(266,155+off,-63,1.96,1.85),(293,154+off,-77,1.6,1.86),
            (323,147+off,-78,1.24,1.3),(342,131+off,-68,.84,.72),(352,110+off,-48,.05,.05)],28,6,1.4)
def loose():
    for s in (-1,1):
        # A narrow lift along the top and a curl over the temple break the silhouette.
        def lift(t,u,w):
            th=.062+.94*wave(t)
            y=10.7+126*t*t
            a=mix(.04,1.34,1-(1-t)**2.4)+.017*u*th
            x,_,z=surface(y,s*a,1.1+8.96*wave(t)+w*th)
            return x,max(9.,y-4.3*wave(t)-.8*w*th),z
        lock('Crown accent.%d'%s,lift,15,4,reverse=s<0,ao=.95,line=.3)
        def arc(t,u,w):
            th=.05+.95*wave(t)
            y=70+t*169
            a=.84+.59*t+.014*u*th
            return surface(y,s*a,-7+17*wave(t)+w*.85*th)
        lock('Temple wisp.%d'%s,arc,13,4,reverse=s<0,ao=.86,line=.3)
        for j in range(2):
            def freer(t,u,w):
                y=mix(257+j*240,883-j*21-7*s,t)
                th=.025+wave(t)**.73
                a=1.447+.09*j+.046*u*th-.06*sin(6*t)+t**4*.07
                x,y,z=fallpoint(y,s*a,-4+(14-2*j)*wave(t)+w*2.6*th)
                return x*(1-t**6*.04),y,z+12*t**3
            lock('Edge.%d.%d'%(s,j),freer,16,6,reverse=s>0,bone='fall',ao=.89)

def seated():
    # The driving rig also addresses the hair with v7's seatDrape expression.
    for m in PARTS:
        if m.bone!='fall':continue
        q=m.p.copy()
        for i,(x,y,z) in enumerate(m.p):
            v=smooth((y-420)/445)
            q[i,0]+=v*(19.+.058*x)
            q[i,2]+=v*(10.-.14*(z+160))
        if np.any(np.abs(q-m.p)>1.e-5):m.shapes['seatDrape']=q

def make_hair():
    underlayer()
    lengths()
    comb()
    bangs()
    loose()
