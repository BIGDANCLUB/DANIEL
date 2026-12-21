import math
from mesh import *

def edgeY(c,u,back=False):
    z=c.tail if back else c.nose
    if back:return c.belt(z)+(1-u**2.65)*.03
    return c.belt(z)+(-.029 if c.v else .012)*(1-u**2)+(.014 if c.v else .01)*sin(pi*u)**2

def bow(c,s,u,t):
    # Hood with a distinct shoulder ridge, shallow valley and curved shut line.
    start=np.array(c.face(s,u,edgeY(c,u)))
    end=np.array(c.glass(s,u,0))
    x,y,z=mix(start,end,t)
    zs=mix(c.nose,c.a0,t)
    k=c.belt(zs)-mix(c.belt(c.nose),c.belt(c.a0),t)
    y+=k*u**2+(.019 if c.v else .039)*sin(pi*t)**.75*(1-u**5)
    x+=s*(c.x(zs,c.belt(zs))-mix(c.x(c.nose,c.belt(c.nose)),c.x(c.a0,c.belt(c.a0)),t))*u**3
    if c.v:
        k=u-.544-.232*t
        y+=sin(pi*t)*(.027*np.exp(-((k-.062)/.093)**2)-.009*np.exp(-((k+.02)/.089)**2))*(1-ease((u-.91)/.09))
    return x,y,z
def endcaps(c,s,back):
    v=c.v
    U=lin(0,.67,26)+lin(.697,.978,24)+[.987,.994,.998,.9998,1]
    # Nose and hatch are re-sampled in height at feature lines.
    ys=([.205,.27,.36,.46,.52,.56,.59,.63,.82,1.01,1.132] if v else [.198,.26,.345,.46,.515,.558,.595,.706,.826])
    if back:ys=[.204,.254,.32,.39,.47,.53,.556,.59,.69,.827,.916]
    ytop=min(edgeY(c,0,back),edgeY(c,1,back))-.008
    rows=span([c.sill]+[y for y in ys if y<ytop]+[ytop],3)
    patch('Body',rows+[None],U,lambda u,y:c.face(s,u,y if y else edgeY(c,u,back),back))
    z0=c.tail if back else c.nose
    grid('Body',[[(s*(c.x(z0,y)-.0009),y,z0+dz) for dz in [-.005,.005]] for y in lin(c.sill,c.belt(z0),86)])
    if back:
        patch('Body',lin(0,1,6),U,lambda u,t:mix(np.array(c.face(s,u,edgeY(c,u,True),True)),np.array(c.glass(s,u,0,True)),t))
        return
    patch('Body',lin(0,1,21),U,lambda u,t:bow(c,s,u,t))
    pipe('Seal',[bow(c,s,.577+.189*t if v else .68+.185*t,t) for t in lin(0,1,32)],.0031,6)
    for u in ([.894] if v else []):
        pipe('Seal',[bow(c,s,u+.054*t,t) for t in lin(0,1,28)],.0027,6)

def lower(c,s,sliding=False):
    # Continuous body section trimmed around both wheel houses.
    v=c.v
    r=c.R+(.046 if v else .037)
    h,b=c.hinge,c.b
    rear=c.c+.121 if v else -.994
    def lip(w,a,offset=0,d=0):
        q=r+offset
        y=c.R+q*sin(a)
        z=w+q*cos(a)
        return (s*(c.x(z,y)+d),y,z)
    def cut(z):
        k=min(abs(z-w) for w in [c.rw,c.fw])
        return c.sill if k>r+1e-6 else c.R+sqrt(max(0,r*r-k*k))
    def wall(z,y):
        return (s*c.x(z,y),y,z)
    def row(z,door=False):
        base=cut(z)
        if door:base=max(base,c.cut)
        high=c.belt(z)
        # The same number of samples over each section avoids folded slivers
        # at the wheel openings. Evaluate derivatives directly on the surface.
        YS=lin(base,high,56)
        return [wall(z,y) for y in YS]
    def section(zlist,door=False):
        p=np.array([row(z,door) for z in zlist])
        def normal(z,y):
            h=.00025
            dy=(c.x(z,y+h)-c.x(z,y-h))/(2*h)
            dz=(c.x(z+h,y)-c.x(z-h,y))/(2*h)
            return [1,-s*dy,-s*dz]
        normals=unit(np.array([[normal(z,y) for x,y,z in line] for line in p]))
        grid('Body',p,normals=normals)
    def arch(w,lo,hi):
        angles=lin(0,pi,72)
        j=[w+r*cos(a) for a in angles if lo<w+r*cos(a)<hi]
        section([lo]+sorted(j)+[hi])
    section(lin(c.tail,c.rw-r-.00001,8))
    if rear<c.rw+r:
        arch(c.rw,c.rw-r,rear)
        pipe('Seal',[wall(rear,y) for y in lin(cut(rear)+.026,c.belt(rear),40)],.004)
        arch(c.rw,rear,c.rw+r)
    else:
        arch(c.rw,c.rw-r,c.rw+r)
        section(lin(c.rw+r+.00001,rear,7))
    start=max(rear,c.rw+r+.00001)
    section(lin(start,b,21))
    if rear>=c.rw+r:
        pipe('Seal',[wall(rear,y) for y in lin(c.cut,c.belt(rear),34)],.0035)
    else:
        # Sliding door shut line follows the opening above the wheel.
        a=math.acos((rear-c.rw)/(r+.033))
        pipe('Seal',[wall(c.rw+(r+.033)*cos(t),c.R+(r+.033)*sin(t)) for t in lin(a,0,22)]+[wall(c.rw+r+.033,c.cut)],.003)
    section(lin(h,c.fw-r-.00001,5))
    arch(c.fw,c.fw-r,c.fw+r)
    section(lin(c.fw+r+.00001,c.nose,9))
    for w in (c.fw,c.rw):
        def loop(d,offset):
            line=[lip(w,a,offset,d) for a in lin(0,pi,72)]
            z1,z2=line[0][2],line[-1][2]
            def pt(z,y):return (s*(c.x(z,y)+d),y,z)
            return [pt(z1,y) for y in lin(c.sill,c.R,7)[:-1]]+line+[pt(z2,y) for y in lin(c.R,c.sill,7)[1:]]
        grid('Body',[loop(-.045,-.003),loop(-.009,-.004),loop(.001,-.003),loop(.004,.002),loop(.003,.014),loop(.001,.024),loop(.0001,.029)])
        grid('Well',[loop(-.018,.002),loop(-.072,.011),loop(-.203,.028),loop(-.31,.009)])
        cap('Well',loop(-.3,0))
        pipe('Seal',loop(-.013,-.006),.006,7)
    # The sill remains on the car, separate from the door leaf.
    patch('Body',lin(c.sill,c.cut,9),lin(b,h,22),wall)
    za,zb=c.rw+r+.014,c.fw-r-.014
    for m,points in ([('Body',[(.177,-.015),(.183,.008),(.205,.015),(.227,.011),(.246,-.008),(.255,-.022)]),('Chrome',[(.198,.016),(.205,.02),(.211,.02),(.219,.016)])] if v else [('Body',[(.166,-.012),(.185,.003),(.207,-.007)])]):
        grid(m,[[(s*(c.W-.025+d),y+.036*(1-ease((z-za)/.24))+.007*ease((z-zb+.3)/.3),z) for z in lin(za,zb,44)] for y,d in points])
    pipe('Seal',[wall(z,c.cut) for z in lin(za+.018,b,32)],.003)
    # Underfloor returns at both ends of the sill.
    for w,sign in [(c.fw,1),(c.rw,-1)]:
        z1=w+sign*r
        z2=c.nose if sign>0 else c.tail
        ZS=lin(z1,z2,15)
        grid('Well',[[wall(z,c.sill)-s*X*ix for z in ZS] for ix in [0,.01,.26]])
    # Recessed door jamb / threshold and leading body returns.
    for z,direction in [(b,-1),(h,1)]:
        patch('Body',lin(c.cut,c.belt(z),34),[0,.013,.075,.144],lambda d,y:(s*(c.x(z,y)-d),y,z+direction*d*.14))
        pipe('Seal',[(s*(c.x(z,y)-.061),y,z+direction*.017) for y in lin(c.cut,c.belt(z),25)],.011)
    box('Body',(s*(c.W-.095),c.cut-.022,(b+h)/2),(.158,.047,h-b+.062),.014)
    box('Seal',(s*(c.W-.093),c.cut+.009,(b+h)/2),(.083,.021,h-b-.06),.01)
    box('Machine',(s*(c.W-.09),c.cut+.021,(b+h)/2),(.044,.004,(h-b)*.69),.001)
    # Hinge brackets and a small latch striker in the shut face.
    for height in [c.cut+.176,c.belt(c.hinge)-.202]:
        box('Graphite',(s*(c.W-.074),height,c.hinge+.017),(.056,.065,.051),.009,n=2)
        disc('Satin',(s*(c.W-.047),height,c.hinge-.006),Y,.011,.069,14)
    pipe('Machine',[(s*(c.W-.088),c.cut+.495+t,c.b+d) for t,d in [(-.017,-.01),(-.017,.023),(.017,.023),(.017,-.01)]],.004,8)
    # Handle scallops and floating pulls
    def handle(z,leaf):
        y=c.belt(z)-(.114 if v else .119)
        x=c.x(z,y)
        w=.189 if v else .166
        ball('Graphite' if v else 'Body',(s*(x-.009),y,z),(.012,.046,.073),n=32)
        for t in (-1,1):
            box('Chrome' if v or sliding else 'Body',(s*(x+.011),y,z+t*(w/2-.02)),(.035,.027,.035),.011)
        ball('Chrome' if v or sliding else 'Body',(s*(x+.031),y,z),(.015,.017,w/2),power=.54,n=32)
        pipe('Piano' if v else 'Chrome',[(s*(x+.045),y-.003,z+t*w) for t in lin(-.41,.41,10)],.0022,6)
        if leaf:box('Seal',(s*(x+.046),y,z-.056),(.004,.009,.011),.001)
    handle(b-(.137 if v or sliding else .589),False)
    # Fuel flap on passenger side
    if s>0:
        z=-1.986 if v else -1.201
        y=.947 if v else .779
        pipe('Seal',[wall(z+x,y+t) for x,t in rect(.176,.144,.027,6,4)],.0023,6)
    name=part('Door_'+('R' if s<0 else 'L'),(s*(c.W-.052),c.cut,h),'Car',{'degreesOpen':-s*62})
    section(lin(b+.004,h-.004,29),True)
    for z,direction in [(b+.004,1),(h-.004,-1)]:
        patch('Body',lin(c.cut,c.belt(z),36),[0,.006,.021,.081,.106],lambda d,y:(s*(c.x(z,y)-d),y,z+direction*d*.38))
        pipe('Seal',[wall(z,y) for y in lin(c.cut,c.belt(z),44)],.0036,7)
    patch('Body',lin(b+.004,h-.004,22),[0,.107],lambda d,z:(s*(c.x(z,c.cut)-d),c.cut+d*.08,z))
    patch('Seal',lin(b+.004,h-.004,24),[0,.01,.055,.107],lambda d,z:(s*(c.x(z,c.belt(z))-d),c.belt(z)-.016*d,z))
    # Close the inner edge above the door card.
    grid('Trim',[[(s*(c.W-.114),c.belt(z)-d,z) for z in lin(b+.032,h-.03,23)] for d in [.003,.033,.084]])
    pipe('Seal',[wall(z,c.cut+.002) for z in lin(b+.003,h-.003,28)],.0035)
    handle(b+.149,True)
    mirror(c,s)
    return name

def mirror(c,s):
    v=c.v
    z=c.hinge-(.078 if v else .056)
    y=c.belt(z)
    x=c.W+.078
    pipe('Piano',[(s*(c.W-.054),y-.073,z-.01),(s*(c.W+.006),y-.032,z),(s*(c.W+.046),y+.036,z),(s*x,y+.046,z)],[.041,.034,.028,.035],14)
    y+=.102
    w=.243 if v else .209
    h=.152 if v else .146
    p=rect(w,h,.052 if v else .071,10,3)
    def pt(u,t,d):return (s*(x+.026+u),y+t-.034*u,z+d+.205*u)
    # A deep rounded shell with a lower black cap and a wraparound turn signal.
    panel('Piano',p,pt,[(.877,-.066),(.945,-.061),(.996,-.047),(1,-.013),(.991,.012),(.979,.027)])
    grid('Body' if v else 'Roof',[[pt(u*a,t*a,d) for u,t in p] for a,d in [(1.009,-.044),(1.016,-.023),(1.005,.006),(.951,.034),(.819,.056),(.628,.07),(.381,.08),(.181,.083),(.0001,.084)]])
    # The mirror glass faces slightly inwards.
    panel('Seal',p,pt,[(.908,-.067),(.87,-.07),(.836,-.069)])
    panel('Mirror',p,pt,[(.819,-.069),(.806,-.071),(.374,-.0716),(.04,-.0719)])
    def stripe(u,t,d):
        k=2*u/w
        return pt(u,-.025+.007*k+t,.086*sqrt(max(.02,.966-k*k))+d)
    U=lin(-.32*w,.482*w,30)
    grid('Piano',[[stripe(u,t,d) for u in U] for t,d in [(-.033,-.024),(-.024,.001),(-.011,.004),(.003,.005),(.009,-.006)]])
    grid('Chrome',[[stripe(u,t,d) for u in U] for t,d in [(-.014,.003),(-.009,.007),(-.006,.007),(-.003,.006)]])
    pipe('Ribbon',[stripe(u,-.001,.007) for u in U],.0039,6)
    if v:disc('Piano',(s*(x+.023),y-h*.486,z-.002),Y,.017,.014,20)

def canopy(c,s):
    # One parametric skin for each pane, seal and painted surround.
    v=c.v
    L=lin(0,1,18)
    for back in [False,True]:
        mat='Privacy' if back else 'Windshield'
        part(('Backlight' if back else 'Screen')+str(s),parent='Car')
        def pane(u,t,d=0):return c.glass(s,u,t,back,d)
        t0,t1=(.052,.91) if back else (.069,.954)
        def border(t):
            return .947-.048*(1-ease((t-t0)/.094))-.043*ease((t-t1+.083)/.083)
        T=span([t0,t0+.09,t1-.097,t1],8)
        if v and not back:T=sorted(set(T+lin(t0,t1,25)))
        patch(mat,T,lin(0,1,24),lambda u,t:pane(u*border(t),t))
        part('Frame')
        for rows in [lin(0,t0,4),lin(t1,1,3)]:
            patch('Piano',rows,lin(0,1,27),pane)
        patch('Piano',T,lin(0,1,5),lambda u,t:pane(mix(border(t),1,u),t))
        pipe('Seal',[pane(.99,t) for t in lin(0,1,34)],.008)
        pipe('Seal',[pane(u,0) for u in lin(0,1,28)],.01)
        if not back:
            if v:
                # Ceramic mask around the mirror mount, with a graduated dot edge.
                def cutoff(u):return .832+.109*ease((u-.115)/.124)
                patch('Seal',lin(0,1,5),lin(0,.914,79),
                      lambda u,t:pane(u,mix(cutoff(u),.961,t),-.006))
                for i in range(2):
                    for j in range(80):
                        u=(j+.405+i*.5)*.0112
                        t=cutoff(u)-.0048-.0066*i
                        cap('Seal',[pane(u+cos(a)*(.0035-.0014*i),t+sin(a)*(.0022-.0008*i),-.004) for a in lin(0,tau,6)])
                # Gently flared trapezoidal mirror pod. Both halves meet on the centre line.
                patch('Plinth',lin(.825,.973,11),lin(0,1,14),
                      lambda u,t:pane(u*(.117+.071*ease((t-.825)/.148)),t,-.015-.074*(1-u**4)*ease((t-.825)/.054)))
                # Small circular lenses underneath the glass.
                for u in ([.043,.098] if s<0 else [.062]):
                    oval=[pane(u+.015*cos(a),.866+.013*sin(a),-.0025) for a in lin(0,tau,24)]
                    cap('Optical glass',oval)
                    pipe('Graphite',oval,.00145,6)
            # Articulated pantograph blades following the swept glass.
            def wip(u,t,d):return pane(abs(u),t,d) if u>=0 else c.glass(-s,abs(u),t,False,d)
            shift=.084 if s<0 else .047
            def q(u):return shift+.031*(u-.45)**2
            path=lin(.042,.886 if s<0 else .808,25)
            pipe('Seal',[wip(u,q(u),.008) for u in path],.006)
            pipe('Graphite',[wip(u,q(u),.016+.01*sin(pi*i/24)) for i,u in enumerate(path)],.006)
            pipe('Plinth',[wip(u,t,d) for u,t,d in [(-.043,.014,.017),(.01,.025,.036),(.34,shift,.038),(.489,shift,.028)]],[.014,.012,.008,.007])
            disc('Seal',wip(-.04,.018,.026),Y,.023,.022)
    # Roof section with pressed rain channels and a broad central crown.
    def roof(u,t):
        a,b=c.glass(s,u,1,True),c.glass(s,u,1)
        z=mix(c.d1,c.a1,t)
        x,y,_=c.upper(s,z,1)
        lift=(1-u**2.65)*.056
        lift+=.027*(1-u**4)*sin(pi*t)**.75
        lift+=.008*sin(pi*t)*np.exp(-((u-.864)/.043)**2)
        return (u*x,y+lift,mix(a[2],b[2],t))
    patch('Roof',lin(0,1,36),lin(0,1,36),roof)
    pipe('Seal',[roof(.884,t) for t in lin(0,1,44)],.007)
    pipe('Roof',[roof(.897,t) for t in lin(0,1,44)],.005)
    if v:
        for u in [.265,.493,.716]:
            pipe('Body',[np.array(roof(u,t))-.008*Y for t in lin(.062,.688,23)],.012,8)
    # A shallow rolled upper edge. The side of the roof doubles as the header.
    patch('Roof',lin(.953,1,8),lin(0,1,46),lambda u,t:c.upper(s,mix(c.d1,c.a1,u),t))
    pipe('Roof',[c.upper(s,z,.987,-.006) for z in lin(c.d1,c.a1,50)],.014,12)
    # Continuous upper header between roof, A-pillar and windshield.
    for rear in [False,True]:
        def hoodlip(u,t):
            g=np.array(c.glass(s,u,t,rear))
            g[2]+=(-1 if rear else 1)*.007
            return g
        patch('Roof',lin(.949,1,6),lin(0,1,34),hoodlip)
        pipe('Roof',[hoodlip(u,1) for u in lin(0,1,38)],.008,10)
        pipe('Seal',[hoodlip(u,.949) for u in lin(0,1,38)],.0045,8)
    # Interior trim on fixed front uprights.
    pipe('Piano',[np.array(c.glass(s,.994,t))-[s*.024,.02,.018] for t in L],.042,14)
    pipe('Liner',[np.array(c.glass(s,.98,t))-[s*.041,.034,.052] for t in L],.036,14)
    pipe('Trim',[np.array(c.glass(s,.999,t,True))-[s*.043,.026,-.04] for t in L],.052,12)
    # Inner headlining
    grid('Liner',[[np.array(roof(u,t))-.067*Y for u in L] for t in L])
    pipe('Liner',[np.array(c.upper(s,z,.974,-.033))-.021*Y for z in lin(c.d1,c.a1,35)],.048,10)
    # Inner rail closes the end grain of the headliner.
    grid('Liner',[[np.array(c.upper(s,z,.934,-.048))-Y*y for z in lin(c.d1,c.a1,37)] for y in [.014,.038,.052]])
    # B-pillar and rear door post
    for k in (c.b,c.c):
        pipe('Trim',[c.upper(s,k-.054*t,t,-.046) for t in L],.048,12)

def sideglass(c,s,door):
    v=c.v
    def left(t):return mix(c.d0,c.d1,t)
    def post(t):return c.c-.062*t
    def joint(t):return c.b-.049*t
    def edge(t):return mix(c.a0,c.a1,t)
    def doorfront(t):return min(c.hinge-.108*t,edge(t)-.059)
    frame='Frame'
    rows=span([0,.045,.152,.656,.82,.915,.957],6)
    # Fixed triangular quarter light in front of the opening.
    def quarter(t):return max(0,edge(t)-doorfront(t)-.058)
    for j,(a,b) in enumerate([(left,post),(post,joint),(joint,doorfront),(doorfront,edge)]):
        group=door if j==2 else frame
        mat='Privacy' if j<2 else 'Glass'
        def side(u,t,d=0):return c.upper(s,mix(a(t),b(t),u),t,d)
        part(group)
        base,top=.034,.878 if v else .874
        if j==3:top=.451 if v else .412
        def ua(t):
            q=.131 if j==0 else (.054 if j==1 else (.066 if j==2 else .028))
            q+=.068*(1-ease((t-base)/.102))+.062*ease((t-top+.129)/.129)
            if j==3:q=.025+.023*(1-ease((t-base)/.09))
            return q/(b(t)-a(t))
        def ub(t):
            q=.057 if j!=3 else .049
            if j==2:q=.037
            q+=.046*(1-ease((t-base)/.071))+(.114 if j==2 else .052)*ease((t-top+.131)/.131)
            if j==3:q=.053
            return 1-q/(b(t)-a(t))
        T=sorted(set(lin(base,top,25)+[t for t in rows if base<t<top]))
        for p in [lin(0,base,3),sorted(set([top,.956]+[t for t in rows if t>top]))]:
            patch('Piano',p,lin(0,1,14),side)
        patch('Piano',T,lin(0,1,5),lambda u,t:side(u*ua(t),t))
        patch('Piano',T,lin(0,1,5),lambda u,t:side(mix(ub(t),1,u),t))
        for fn in [ua,ub]:
            pipe('Seal',[side(fn(t),t) for t in T],.005,7)
        pipe('Seal',[side(.002,t) for t in rows if v or t<=.876],.005,7)
        part('Pane_'+str(s)+'_'+str(j),parent=group)
        patch(mat,T,lin(0,1,12),lambda u,t:side(mix(ua(t),ub(t),u),t))
        part(group)
        # Upper and lower brightwork track the individual doors.
        if v:
            L=lin(.004,.998,26)
            def rail(t,u,d):
                return side(u,t-(.158*(1-ease(u/.132)) if j==0 else 0)-(.18*ease((u-.841)/.159) if j==2 else 0),d)
            if j!=3:
                grid('Chrome',[[rail(t,u,d) for u in L] for t,d in [(.873,.001),(.88,.006),(.897,.007),(.904,.001)]])
            grid('Chrome',[[side(u,t,d) for u in L] for t,d in [(-.013,.001),(-.004,.012),(.014,.012),(.025,.003)]])
        else:pipe('Seal',[side(u,.009,.004) for u in lin(0,1,18)],.008)
        if j==2:
            for fn in [a,b]:
                pipe('Seal',[c.upper(s,fn(t),t,-.008) for t in rows if v or t<=.876],.014,10)
            pipe('Seal',[side(u,.943 if v else .857,-.006) for u in lin(0,1,19)],.014,9)
    # Quarter glass and roof caps end level with the windscreen.
    part(frame)
    for fn in [edge,left]:
        pipe('Piano',[c.upper(s,fn(t),t,-.008) for t in lin(0,1,28)],.017,9)
    if not v:
        patch('Body',rows,lin(0,1,6),lambda u,t:c.upper(s,left(t)+.099*u,t,.003))
        patch('Roof',lin(.87,.96,9),lin(0,1,56),lambda u,t:c.upper(s,mix(left(t),edge(t),u),t,.007))
        pipe('Roof',[c.upper(s,mix(left(.875),edge(.875),u),.875,.002) for u in lin(0,1,41)],.0094,10)

def exterior(c,sliding=False):
    part('Frame',parent='Car')
    for s in (-1,1):
        part('Frame')
        endcaps(c,s,False)
        endcaps(c,s,True)
        door=lower(c,s,sliding)
        part('Frame')
        canopy(c,s)
        sideglass(c,s,door)
    box('Well',(0,c.sill+.038,0),(2*c.W-.52,.093,2*c.F-.26),.039)
    for s in (-1,1):
        box('Well',(s*(c.W-.18),c.sill+.042,(c.rw+c.fw)/2),(.244,.068,c.fw-c.rw-2*c.R-.044),.025)
