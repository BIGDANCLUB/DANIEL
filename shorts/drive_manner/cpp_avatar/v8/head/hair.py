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
def bangs():
    # Each row gives y, the two contours in the drawing, and the stand-off from the forehead.
    def fringe(name,keys,depth=4.,K=18,N=8,ao=1.):
        curve=Curve(keys)
        def at(t,u,w):
            y=mix(keys[0][0],keys[-1][0],.12*t+.88*(.5-.5*cos(pi*t)))
            l,r,d=curve(y)
            d+=1.6*ga((y-166)/42)*ga((l+r)/129)
            x=mix(l,r,.5+.5*u)
            if name.startswith('Fly') or name=='Falling left':
                d+=1.17*wave(t)
            if name in ('Part left','Sweep left','Part right'):
                d-=1.85*ga((y-127)/58)
            rad,zc,f,b,xc=capcurve(y)
            cap=zc+(f-zc)*sqrt(max(.002,1-((x-xc)/rad)**2))
            # Round the hair together with its underlying forehead, keeping the base close.
            base=surf(x,y)
            z=mix(cap-9,base,smooth((y-55)/61))
            thick=.89*depth*min(1.,(r-l)/10.)*(.4+.6*smooth(t*5))
            # Keep both sides of a lock inside the forehead envelope.
            gap=z+d-base
            layer={'Fringe main':10.,'Fringe arc':11.,'Fringe split':10.25,'Fringe ribbon':15.95,
                   'Part offset':14.95,'Part left':9.68,'Sweep left':13.49,'Part right':9.82,
                   'Fringe far':13.55,'Falling left':13.9,'Fringe left edge':13.2,'Thread right':14.31,
                   'Separation':15.14}.get(name,15.7)
            level=smooth((y-62)/51)*(1-smooth((y-182)/65))
            gap=mix(gap,layer,level)
            gap=mix(gap,min(max(gap,5.18+thick),17.23-thick),smooth((y-83)/25))
            return (x,y,base+gap+thick*w)
        return lock(name,at,K,N,ao=ao)
    # Central bang fans towards the inner corner on the viewer's left.
    fringe('Fringe main',[(47,6,11,9),(58,-6,17,12),(85,-17,24,13),(121,-22,25,12),(157,-23,22,12),(192,-17,14,12),(215,-18,3,13),(233,-23,-11,12),(245,-31,-30.85,9)],5.)
    fringe('Fringe split',[(51,7,11,10),(80,13,29,10),(121,19,35,11),(164,16,32,12),(199,9,24,11),(227,-.5,8,10),(249,-12.3,-12,8)],3.1)
    fringe('Fringe arc',[(48,9,11,9),(72,23,38,10),(102,32,50,10),(143,35,55,11),(175,35,53,12),(201,31,46,13),(222,23,35,12),(242,9,9.2,8)],3.8)
    fringe('Fringe ribbon',[(52,7,10,10),(85,26,32,13),(136,34,39,15),(180,30,36,15),(209,23,27,13),(227,12,14.2,12),(234,5,5.1,10)],1.4,18,6)
    fringe('Part left',[(47,6,10,9),(58,-28,0,10),(85,-57,-15,11),(119,-86,-20,10),(149,-90,-26,11),(181,-88,-59,12),(205,-87,-73,11),(218,-88,-82,9),(230,-90,-89.8,7)],4.8)
    fringe('Sweep left',[(49,4,9,10),(69,-24,-4,13),(102,-45,-14,14),(148,-54,-26,13),(190,-56,-40,12),(213,-64,-50,10),(226,-72,-65,8),(230,-76,-75.8,7)],3.6)
    fringe('Falling left',[(74,-9,-6,12),(118,-23,-13,14),(155,-23,-17,14),(188,-27,-20,14),(219,-34,-29,13),(237,-41,-40.8,8)],1.7,16,6)
    fringe('Part right',[(47,9,13,9),(61,22,52,10),(92,39,69,10),(122,53,81,11),(152,67,87,11),(183,76,91,10),(208,80,87,8),(232,79,79.2,7)],4.5)
    fringe('Thread right',[(78,41,43,11),(109,58,63,13),(150,74,79,13),(191,82,85,12),(221,81,83,10),(236,76,76.2,8)],1.5,16,6)
    fringe('Separation',[(88,5,7,14),(149,8,12,14),(187,4,10,15),(211,-3,2,15),(232,-14,-12,13),(245,-27,-26.9,9)],1.6,16,6)
    fringe('Part offset',[(47,5,9,11),(64,-12,1,15.5),(113,-15,4,16.8),(153,-17,2,16),(187,-17,-1,15),(219,-22,-12,15),(242,-33,-32.86,11)],2.45,20,8)
    fringe('Fringe far',[(51,13,17,9),(73,39,58,12),(115,64,86,14),(160,83,95,14),(201,88,94,11),(230,88,88.1,9)],3.4,18,8)
    fringe('Fringe left edge',[(49,1,5,11),(74,-57,-36,11),(112,-88,-68,11),(161,-98,-83,10),(204,-94,-86,9),(235,-95,-94.9,8)],3.1,18,8)
    # Narrow blades break the silhouette, sharing roots and parting near the points.
    fringe('Fly A',[(108,-31,-29,14),(152,-36,-31,14),(189,-49,-45,14),(212,-59,-56,13),(221,-67,-66.92,10)],1.35,13,6)
    fringe('Fly B',[(91,-58,-57,12),(133,-69,-65,14),(177,-75,-71,14),(205,-80,-78,12),(223,-90,-89.91,8)],1.3,14,6)
    fringe('Fly C',[(94,12,12.6,14),(155,18,21,16),(196,11,15,15),(230,-4,-2,11),(242,-16,-15.91,9)],1.2,14,6)
    fringe('Fly D',[(92,36,37,13),(137,43,48,14),(185,43,46,14),(217,31,33,11),(236,14,14.1,10)],1.45,13,6)
    fringe('Fly E',[(86,50,51,13),(145,68,72,15),(176,75,78,14),(214,76,78,12),(229,72,72.1,9)],1.1,13,6)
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
