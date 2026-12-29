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
    for i in range(12):
        t=i/11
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
    lock('Nape lining',lining,9,26,mat='HairInner',bone='fall',line=.34,ao=.57,reverse=True)
    # A short hairline follows the forehead up to the parting, under the fringe.
    # Its lower edge recedes at both open windows of the fringe.
    m=Mesh('Forehead lining','HairInner',ao=.49,line=.23)
    for j in range(9):
        t=j/8
        row=[]
        for i in range(21):
            u=(i-10)/10
            end=133+29*smooth((abs(u)-.66)/.34)+15*ga((u-.05)/.31)
            y=mix(41,end,t)
            left,right=hairline(y)
            x=mix(left,right,.5+.5*u)
            z=bang_surface(x,y)+3.28
            row.append(m.v((x,y,z),((u+1)/2,t)))
        if j:m.span(prev,row,False)
        prev=row

hairline=Curve([(41,-10,15),(61,-48,46),(86,-79,72),(110,-93,87),(156,-99,98)])

# The leading edge of the long hair is a continuous spline, shared by all three layers.
fallcurve=Curve([(9,-2),(14,-6),(26,-12),(49,-22),(89,-32),(142,-48),(194,-61),
                 (244,-68),(325,-76),(420,-88),(526,-111),(632,-128),(759,-134),
                 (843,-129),(914,-108),(981,-71)])
nape=Curve([(9,0),(96,.012),(150,.06),(210,.136),(239,.21),(269,.294),(302,.361),
            (327,.38),(382,.356),(455,.291),(527,.221),(635,.11),(763,.05),(877,0)])
def fallpoint(y,a,d,outer=False):
    r,z0,f,b,x0=capcurve(y)
    z0=fallcurve(y)[0]
    b-=7*smooth((y-37)/126)*(1-smooth((y-347)/215))
    x=x0+(r+d)*sin(a)
    if not outer:
        x*=1.-nape(y)[0]*(.68+.32*abs(sin(a)))
    z=z0-(z0-b+d)*cos(a)
    return x,y,z

CurveEdge=Curve([(119,15),(201,31),(235,29),(262,24),(292,27),(332,39),(378,48),(448,52),(586,42),(756,25)])
def lengths():
    # Unequal panels meet along the entire back of the head. The middle panel
    # is the longest. Off-centre points curl inwards at the waist.
    div=[-1.56,-1.295,-1.067,-.86,-.58,-.39,-.158,.18,.405,.707,.88,1.117,1.311,1.56]
    low=[881,907,919,928,941,939,948,937,943,927,915,906,877]
    tips=[-124,-99,-82,-67,-41,-24,-1,16,37,58,75,96,124]
    ribbons=[(-1.38,.064),(-.95,.045),(-.628,.096),(-.27,.056),(.162,.067),(.57,.046),(.89,.113),(1.265,.073)]
    for layer,count in [(0,13),(1,8),(2,9)]:
        for j in range(count):
            drift=sin(1.4+4.9*j+2.9*layer)
            angle=(j-(count-1)/2)*2.79/(count-1)
            if layer==0:
                a0=.5*(div[j]+div[j+1])
                width=(div[j+1]-div[j])*.5+.026
                L=low[j]
                tip=tips[j]
            else:
                a0,width=ribbons[j] if layer==1 else (angle,.209)
                L=944-43*abs(a0/1.5)**2.08-(1+drift)*9-[0,10,31][layer]
                tip=a0*76+drift*7
            def at(t,u,w):
                y=mix([10.,28,111][layer],L,t**[1.59,1.52,1.27][layer])
                end=sat((t-.74)/.26)**2.03
                spread=.003+.997*(1-sat((t-.789)/.211)**2.45)**.923
                if layer==1:spread*=.004+.996*smooth(t*4)
                a=a0+width*u*spread
                a+=ga(a0/1.42)*(.029*drift*sin(t*4.8)+.032*sin(3*a0)*sin(pi*t))
                d=([.4,8.9*smooth(t*4.3)-1.79,-19][layer]+[6.44,3.97,9.][layer]*w*spread)*(.25+.75*smooth((y-9)/82))
                x,y,z=fallpoint(y,a,d,outer=layer==0 and j in (0,12))
                if layer==0 and j in (0,12):
                    side=1 if j==12 else -1
                    sweep=side*u
                    widen=smooth((y-164)/92)*(1-smooth((y-630)/231))
                    edge=CurveEdge(y)[0]
                    x-=side*edge*widen*(.51-.49*sweep)
                    z+=widen*(8.*sweep+10)
                # Shift the centre of the point but retain a finite section at t=1.
                tx=fallpoint(L,a0+.029*drift*sin(4.8)*ga(a0/1.42),[.4,7.11,-19][layer])[0]
                return x+(tip-tx)*end,y,z+end*(17+16*sin(j*8.4))
            lock('Fall.%d.%02d'%(layer,j),at,[31,21,13][layer],6,bone='fall',reverse=True,ao=[.96,.96,.75][layer])
    # The temple locks and the inner nape turn at different rates. Two curved
    # panels span that change of direction on each side, under the longer locks.
    for s in (-1,1):
        for layer in range(2):
            def return_lock(t,u,w):
                y=mix(78+25*layer,900-layer*17+3*s,t**1.34)
                r,_,_,rear,xc=capcurve(y)
                z0=fallcurve(y)[0]
                h=nape(y)[0]
                opening=smooth((y-111)/139)
                end=sat((t-.75)/.25)
                taper=.004+.996*(1-end**2.3)*smooth(t*7.8)
                q=(.24+.52*layer+.318*u*taper)
                z=mix(.69*rear+.31*z0,z0+4,q)
                z-=w*5.7*taper
                base=(r-2)*(1.-h)*.729
                x=mix(base,r-3,1.-(1.-q)**2)
                x+=w*6.4*taper-26*(1-opening)-5*layer
                x-=end**2*(29+8*layer)
                return s*x+xc,y,z+end**2*24
            lock('Side fall.%d.%d'%(s,layer),return_lock,24,6,reverse=s>0,bone='fall',ao=.87+.06*layer)
    # A few narrow layers extend across the wider locks without flattening them.
    for j in range(8):
        a0=(j-3.5)*.395+.016
        y0=487+124*cos(j*1.72)
        y1=933-28*abs(a0)**1.8+7*sin(4*j+.89)
        def point(t,u,w):
            h=.004+sin(t*pi)**.78
            a=a0+(.046+.021*cos(j*2.1))*u*h+.061*t*sin(1.71*j)+.035*sin(t*pi)
            y=mix(y0,y1,t)
            x,y,z=fallpoint(y,a,2+t*5+3.7*w*h)
            return x*(1-.24*t**5)+7*t**4*sin(3*j),y,z+30*t**4
        lock('Point.%d'%j,point,10,6,reverse=True,bone='fall',ao=.87+.11*(j%2))

def temple_skin(y,z):
    r,sz,_,b=profile(y)
    if z>sz:
        lo=0
        hi=r
        for _ in range(13):
            mid=(lo+hi)*.5
            if surf(mid,y)>z:lo=mid
            else:hi=mid
        x=hi
    else:
        x=r*sqrt(max(.03,1.-((z-sz)/(sz-b))**2))
    return x*(1-.056*ga((y-253)/32)*ga((z+8)/45))

def comb():
    # Seven naturally curved locks running over the temple into the hair behind the ear.
    for s in (-1,1):
        for i in range(7):
            def tuck(t,u,w):
                layer=(i+.70*u)/6.
                edge=CurveTuck(t)
                z,hi,lo=edge
                y=mix(hi,lo,layer)
                x=temple_skin(y,z)
                clearance=3.05+.66*wave(t)+1.52*w
                x+=clearance-10*smooth((t-.84)/.16)
                x-=5.4*ga((z+27)/21)*smooth((y-210)/23)
                return s*x,y,z
            lock('Comb.%d.%d'%(s,i),tuck,14,6,reverse=s>0,ao=.64+.038*i,line=.29)
        for strand in range(2):
            def edge(t,u,w):
                y=219+(34-6*strand)*t
                h=(1-t**1.74)*1.33+.044
                z=18+4.3*strand-9*t-1.8*wave(t)+h*u
                x=temple_skin(y,z)+1.8+wave(t)
                return (s*(x+w*h*.53),y,z)
            lock('Temple taper.%d.%d'%(s,strand),edge,7,4,reverse=s>0,ao=.78,line=.21)
        def nape(t,u,w):
            y=161+309*t
            h=smooth((y-161)/80)*(1-smooth((y-384)/86))
            inner=74+30*ga((y-285)/49)
            outer=117+6*h
            x=mix((outer+inner)*.5,mix(inner,outer,.5+.5*u),.04+.96*h)
            z=-57-20*u-58*t-10*t*t
            return s*(x+(7*w)*(.16+.84*h)),y,z
        lock('Behind ear.%d'%s,nape,13,8,reverse=s<0,mat='HairInner',ao=.52,bone='fall')

CurveTuck=Curve([(0,101,82,151),(.17,84,104,180),(.35,57,126,211),(.54,26,146,233),
                 (.62,10,154,237),(.72,-12,164,234),(.84,-39,179,225),(.94,-60,194,235),(1,-82,211,249)])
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
        (68,-48,-38,-28,-18,   -9, -6,  14,  21,  31,  40,  48,  55),
        (88,-66,-54,-42,-30,  -16,-11,  16,  26,  40,  54,  63,  70),
        (112,-80,-68,-54,-39, -20,-14,  18,  31,  49,  64,  74,  84),
        (139,-92,-79,-62,-44, -23,-15,  18,  32,  54,  68,  82,  94)])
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
    # Six aligned paths from the part to the hollow behind the ear. The three
    # columns are lateral run, height and depth. Interpolate across the part first.
    span=(0,.085,.19,.32,.44,.56,.68,.8,.9,1.)
    fan_table=[
        (-.65, 0,50,106, 21,43,108, 47,50,110, 72,69,112, 90,99,107, 102,131,90, 111,164,57, 115,192,10, 117,221,-40, 114,247,-74),
        (0,    0,44,100, 23,37,101, 49,43,102, 76,61,102, 95,87,96, 110,118,80, 122,149,51, 129,180,9, 126,211,-42, 120,246,-81),
        (1,    0,34,87, 24,27,88, 50,33,89, 79,50,86, 99,75,77, 118,105,61, 130,138,34, 134,174,-4, 130,210,-58, 120,252,-91),
        (2,    0,26,70, 25,20,72, 52,26,73, 82,41,67, 105,65,56, 122,96,40, 135,130,14, 139,170,-22, 133,209,-69, 119,258,-101),
        (3,    0,20,51, 25,16,53, 53,21,51, 84,36,46, 109,59,34, 126,88,12, 137,126,-14, 141,167,-44, 133,208,-84, 118,264,-111),
        (4,    0,16,29, 26,13.7,30, 54,18.4,28, 85,33,22, 109,55,9, 127,84,-13, 139,122,-36, 141,166,-66, 132,209,-99, 117,270,-121),
        (5,    0,14,6, 26,12.8,7, 54,17.9,4, 84,32,-4, 108,53,-20, 126,81,-40, 138,120,-60, 139,166,-84, 129,212,-112, 116,276,-131),
        (5.67, 0,14,-12, 26,13.6,-11, 53,19,-15, 83,33,-24, 106,54,-38, 122,81,-56, 133,120,-75, 134,166,-98, 126,212,-131, 113,281,-145)]
    cross=Curve(fan_table)
    @lru_cache(None)
    def rail(v):
        return Curve([(t,*p) for t,p in zip(span,np.array(cross(v)).reshape(-1,3))])
    def fan(s,t,q,h):
        x,y,z=rail(q)(t)
        root=mix(10,3,smooth((q+.5)/5.8))
        x=s*x+mix(root,-6.,1-(1-t)**4)
        if s>0:x+=7.84*ga((t-.684)/.246)*(1.-smooth((q-1.)/2.6))
        n=norm(np.array((x+5,.9*(y-155),z+7)))
        return tuple(np.array([x,y,z])+h*n)
    for s in (-1,1):
        for i in range(6):
            def crown(t,u,w):
                taper=.006+.994*(1-smooth((t-.79)/.21))
                q=i+u*.547*taper
                h=(w*(4.21+.71*(i%2))+.49*(i%2))*(.22+.78*smooth(t*11))
                h*=(1-.21*smooth((q-3.3)/1.8))
                x,y,z=fan(s,t,q,h*taper)
                tuck=smooth((t-.748)/.252)
                return x-s*(11+4.8*i)*tuck,y,z+tuck*(4+2*i)
            m=lock('Temple.%d.%d'%(s,i),crown,20,8,reverse=s<0,bone="fall",ao=.96)
            m.colors=[(a*(.49+.51*smooth(v*6)),l,rnd) for (a,l,rnd),(_,v) in zip(m.colors,m.uv)]
        # Short secondary layers fan over the back, with both ends hidden in the fall.
        for i in range(2):
            def ridge(t,u,w):
                y=21+34*i+(273+21*i)*t**1.5
                spread=.007+.993*wave(t)**.68
                a=1.22-.151*i+.073*u*spread+.035*wave(t)
                d=-5+12*smooth(t*3.3)-11*smooth((t-.6)/.4)+2.7*w*spread
                return fallpoint(y,s*a,d)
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
        # One broad cheek lock is lofted between the outer fringe contour and
        # the lower crown rail. This closes the crescent beside the parting.
        blade=next(m for m in PARTS if m.name==('Fringe blade.00' if s<0 else 'Fringe blade.10'))
        guide=np.array(blade.p[:8]+blade.p[9:-1]).reshape(-1,8,3)[:,0 if s<0 else 4]
        stations=[]
        for i in range(12):
            a=guide[i].copy()
            a+=(s*.29,.25,-1.28)
            b=np.array(fan(s,.05*i,-.485,-.69))
            b[0]+=s*.93
            stations.append((i,*a,*b))
        for j,y,ix,iz,bx,by,bz in [
            (12,174,99,98,116,155,65),(13,188,99,94,117,175,60),
            (14,202,99,89,117,194,57),(15,217,99,81,116,214,52),
            (16,232,99,73,114,232,47),(17,245,98,67,112,245,44),
            (18,257,98,62,109,257,44),(19,268,96,60,105,268,46),
            (20,278,92,60,100,278,49),(21,287,88,63,94,287,55),
            (22,295,82,69,86,295,63),(23,300,77,75,79,300,72),
            (24,304,73,79,73.1,304,78.89)]:
            stations.append((j,s*(ix+off),y,iz,s*(bx+off),by,bz))
        boundary=Curve(stations)
        def cheek(t,u,w):
            a,b=np.asarray(boundary(t*24)).reshape(2,3)
            x,y,z=mix(a,b,(1+u)/2)
            delta=4.2*w*min(1,np.linalg.norm(b-a)/12)
            xx=s*x+.67*delta
            z+=.82*delta
            y-=.87*delta*(1-smooth(t*2.55))
            if y>=145:
                l=0
                r=profile(y)[0]
                for _ in range(12):
                    v=(l+r)*.5
                    if surf(v,y)>z:l=v
                    else:r=v
                xx+=smooth((y-145)/27)*.5*(r+1.98-xx+math.hypot(r+1.98-xx,1))
            return (s*xx,y,z)
        lock('Cheek%d'%s,cheek,24,10,reverse=s<0)
        side('Wisp',[(96,84+off,101,1,1),(154,93+off,105,4,5),(204,95+off,93,3.7,5),
            (242,96+off,80,2.35,3.6),(270,90+off,76,1.83,2.5),(290,77+off,88,.04,.07)],17,6,1.75)
        side('Thread',[(105,92+off,92,1,1),(165,111+off,74,3.1,3.3),(212,116+off,46,2.6,3),
            (252,111+off,34,1.56,1.9),(283,99+off,34,1.32,1.48),(303,85+off,44,.81,.86),
            (313,73+off,58,.045,.04)],20,6,1.19)
        side('Tress',[(116,92+off,56,.42,.42),(154,122+off,2,1.95,2.1),
            (188,138+off,-43,1.6,1.85),(216,147+off,-67,1.42,1.53),
            (264,151+off,-73-s*2,1.18,1.27),(311,151+off,-76-s*3,.96,1.09),
            (355-s*6,148+off,-82,.65,.85),(388-s*14,142+off,-93,.15,.21)],23,6,.77)
def filaments():
    # A short blade leaves the edge of each principal fringe. The arc length
    # is measured on the swept surface, rather than on the front projection.
    for index,sgn in enumerate((-1,-1,1,1,-1,1,-1,1,1,-1,1)):
        m=next(h for h in PARTS if h.name=='Fringe blade.%02d'%index)
        n=sum(len(f)==3 for f in m.f)//2
        strip=np.array(m.p[:n]+m.p[n+1:-1]).reshape(-1,n,3)
        edge=strip[:,0 if sgn<0 else n//2]
        path=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(edge,axis=0),axis=1))]
        length=31.7+5.9*sin(index*3.96)
        # Roots sit just inside the lock and the tips stop short of the eye.
        end=path[-1]-(1.2+3.5*math.cos(1.63*index)**2)
        line=Curve([(s,*v) for s,v in zip(path,edge)])
        offset=1.53+.68*abs(cos(4.13*index))
        def thread(t,u,w):
            a,b,z=line(end-length*(1-t))
            radius=.036+(.51+.086*cos(3.67*index))*(1-t)**.77
            x=a+sgn*(offset*wave(.78*t)-.97*(1-t)**3)+radius*u
            gap=z-surf(a,b)
            depth=min(16.1,max(5.28,gap+.48+.77*wave(t)))
            return x,b,surf(x,b)+depth+.75*w*radius
        lock('Fringe rim.%02d'%index,thread,8,4,line=.16,ao=.85)

def loose():
    for s in (-1,1):
        # A narrow lift along the top and a curl over the temple break the silhouette.
        for j in range(2):
            def freer(t,u,w):
                y=mix(257+j*240,883-j*21-7*s,t)
                th=.025+wave(t)**.73
                a=1.447+.09*j+.046*u*th-.06*sin(6*t)+t**4*.07
                x,y,z=fallpoint(y,s*a,-4+(14-2*j)*wave(t)+w*2.6*th,True)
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
    filaments()
    locks=[m for m in PARTS if m.mat.startswith('Hair')]
    # Bring the shallow part into one round crown. Keep the height of the
    # forehead and the root-to-tip clearance unchanged below the first arc.
    for m in locks:
        def seam(x,y,z):
            raise_part=7.61*(1-ga((x-4)/41))*ga((x-3)/126)*ga((y-12)/59)
            cut=1.28*ga((x-5.)/5.)*ga((y-11.)/28.)
            return x,y+raise_part+cut,z
        m.p=[seam(*v) for v in m.p]
    crown=min(y for m in locks for x,y,z in m.p)
    correction=9-crown
    for m in locks:
        m.p=[(x,y+correction*(1-smooth((y-crown)/40)),z) for x,y,z in m.p]
