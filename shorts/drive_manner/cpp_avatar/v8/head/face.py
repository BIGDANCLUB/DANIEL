"""Connected quad skin. Eye/lip perimeters below replace windows of the skull lattice."""
from mesh import *
from expression import *
import eye_detail

# y, silhouette radius, depth at the temple, frontal plane, rear of the cranium
profile=Curve([
 (22,1,-17,-16,-18),(25,22,-17,12,-44),(32,40,-17,42,-68),(45,61,-15,71,-96),
 (65,80,-12,95,-119),(92,97,-8,117,-136),(118,108,-5,132,-144),
 (146,115,-3,141,-149),(175,117,-2,144,-152),(197,116,-1,141,-150),
 (211,114,0,137,-147),(228,110,2,132,-141),(242,108,4,130,-134),
 (260,104,6,131,-122),(273,98.5,8,133,-112),(285,91.2,10,134,-100),
 (296,85.45,13,135,-90),(306,81.35,15,135.6,-80),(314,77.35,17.8,136,-71),
 (320,73.45,20.8,134.1,-63),(326,69.45,24.3,132.1,-55),
 (332,65,29.8,129.98,-44),(337,59.99,35.8,125.96,-34.6),
 (342,54.28,42.8,122.03,-23.2),(346,49.23,50.2,120.01,-11.94),
 (350,43.8,58.8,119.1,.6),(356,35.26,71.1,119.26,20.2),
 (360,29.1,80,119.10,35.3),(364,22.55,88.3,118.4,52),
 (366,19.10,92.3,117.61,61.5),(369,13.56,98.1,115.91,76.8),
 (370.25,11.04,100.35,114.51,83.95),(371.8,7.29,102.6,112.01,93.27),
 (372.6,4.20,103.68,109.22,98.6),(372.9,2.10,104.01,106.67,101.48),
 (373,0,104.1,104.1,104.1)])

def chin_variant(m):
    if not SOFT:return
    # Ease the lower jaw up without shifting the lower lip or the dental arcade.
    # Stretch the last arc in x, then fade it into the same ramus as A.
    x,y,z=m.p.T
    u=np.clip((y-333.)/40.,0.,1.)
    v=np.clip((y-320.)/30,0.,1.)
    if m.name!='Neck':
        r=np.array([max(11.04,profile(float(y[i]))[0]) for i in range(len(y))])
        m.p[:,0]*=1.+(2.2/r)*v*v*(3.-2.*v)
    m.p[:,1]-=(.0025/S)*u*u*(3-2*u)*np.clip((410.-y)/37.,0.,1.)

_guide_nose=Curve([(190,0,22),(224,1.2,17),(242,3,14),(254,6,12),(266,12,11),(274,19,11),
 (278,23,11.3),(282,22,11.6),(287,18,12.2),(295,10,13),(301,3.5,14),(308,0,16)])
# A rounder tip seen in profile. Let the bridge spread into the medial orbit,
# then narrow towards the tip before the alae meet the cheek.
nose=Curve([(190,0,22),(224,1.15,18),(242,2.45,15.8),(254,5.4,14.2),
            (264,10.4,12.9),(271,15.49,12.15),(275,18.64,11.7),
            (277.5,20.05,11.55),(280,20.53,11.57),(282.5,20.08,11.78),
            (285,18.67,12.14),(289,15.36,12.55),(295,8.55,13.55),
            (301,2.32,14.35),(308,0,16)])
def cheek(x,y):
    # In millimetres, the malar pad has its high point under the pupil.
    r=abs(x)
    falloff=smooth((y-249)/18)*smooth((355-y)/27)*smooth(r/24)
    return falloff*(1.46*ga((r-55)/32)*ga((y-278)/26)
                   +.71*ga((r-43)/31)*ga((y-315)/23))

def _surface(x,y,guide):
    r,side,f,b=profile(y)
    q=min(1.,abs(x)/max(.001,r))
    k=.5-.143*ga((y-240)/75)
    z=side+(f-side)*max(0.,1-q*q)**k
    n,w=(_guide_nose if guide else nose)(y)
    eye=ga((abs(x)-56)/36)*ga((y-241)/18)
    forehead=19.45*ga((y-144)/55)*ga(x/103)*(1-smooth((q-.79)/.21))
    if guide:
        lip=(3.2*ga((y-320)/4.8)+2.2*ga((y-330)/4)-1.4*ga((y-325)/1.4))*ga(x/18)
        return z+forehead+n*ga(x/w)-5*eye+lip+2.5*ga((abs(x)-54)/27)*ga((y-277)/18)
    lip=(1.96*ga((y-320.2)/4.85)+2.69*ga((y-330)/4.44)-.9*ga((y-325)/1.8))*ga(x/18)
    pad=2.5*ga((abs(x)-54)/29)*ga((y-277)/20)+cheek(x,y)/(1000*S)
    wing=1.03*ga((abs(x)-9)/5.5)*ga((y-292)/6.2)
    return z+forehead+n*ga(x/w)-5*eye+lip+(pad+wing)*(1-smooth((q-.82)/.18))

def surf(x,y):
    """Unchanged S1 fitting surface for the fringe and side locks."""
    return _surface(x,y,guide=True)

@lru_cache(maxsize=98304)
def skin_depth(x,y):
    """F1 keeps the existing scalp and forehead through the brow line."""
    return _surface(x,y,guide=y<=220)

def fairing(m):
    """Diffuse the corners of the sockets into the brow, bridge and jaw loops.
    Relax the chart plane, keeping the aperture, rolled rim and silhouette fixed.
    """
    adj=[set() for _ in m.p]
    for f in m.f:
        for a,b in zip(f,f[1:]+f[:1]):
            adj[a].add(b)
            adj[b].add(a)
    q=np.array(m.p)
    w=np.zeros(len(q))
    shell={i for rings in m.topology.values() for i in rings[0]}
    for a in (1.,1.,1.,.98,.89,.74,.59,.425,.26,.135,.045):
        w[list(shell)]=a
        shell={j for i in shell for j in adj[i] if w[j]==0.}
    for i in w.nonzero()[0]:
        x,y,z=q[i]
        w[i]*=smooth((.984-abs(x)/profile(y)[0])/.09)*smooth((361-y)/14.)
        if y<293:w[i]*=1.-smooth((y-191)/36)*smooth((294-y)/15)*(1.-smooth(abs(x)/11))
        if z<8:w[i]=0.
    selected=w.nonzero()[0]
    src,dst=np.array([(i,j) for i in selected for j in adj[i]]).T
    den=np.maximum(np.bincount(src,minlength=len(q)),1.)
    xy=q[:,:2].copy()
    for _ in range(36):
        for j in range(2):
            mean=np.bincount(src,weights=xy[dst,j],minlength=len(q))/den
            xy[:,j]+=.62*w*(mean-xy[:,j])
    return [(int(i),*(xy[i]-q[i,:2])) for i in selected]

_flow=None
def blend_loops(m):
    global _flow
    if _flow is None:_flow=fairing(m)
    for i,dx,dy in _flow:
        a,b,h=m.p[i]
        x,y=a+dx,b+dy
        m.p[i]=(x,y,h+skin_depth(x,y)-skin_depth(a,b))
        m.uv[i]=(.33+x/384,y/512)

def rest_lips(m):
    """Lift the lips after registration, leaving the UVs and jaw at their guide positions."""
    loops=m.topology['mouth',1]
    count=len(loops[0])
    for j in range(count):
        u=.5-.5*cos(2*pi*j/count)
        top=j<=count//2
        lift=lip(u,top)[1]-lip(u,top,None)[1]
        for k in range(6,len(loops)):
            i=loops[k][j]
            x,y,z=m.p[i]
            w=smooth((k-5)/(RIM-5))*smooth((11.-abs(y-324.))/6)
            yy=y+w*lift
            m.p[i]=(x,yy,z+(skin_depth(x,yy)-skin_depth(x,y)))

# Common parameter along a radial section. Sample the roll more closely
# than the transition into the cheek. The lip and lid have separate profiles.
SECTIONS=(.083,.165,.247,.329,.411,.493,.573,.649,.719,.783,.84,.888,.927,.958,.982,1.)
ROLL=Curve([(0,0,1,0,0),(.40,0,1,0,0),(.65,-.09,.98,.08,.18),
            (.77,.17,.98,.22,.52),(.86,.71,.993,.49,.79),
            (.926,1.23,1,.55,.87),(.96,1.39,1,.42,.7),(.983,1.30,1,.30,.51),
            (1.,.95,.99,.1,.34),(1.25,.37,.953,-.28,.13),(1.5,-.42,.89,-.75,0),
            (1.75,-1.52,.83,-1.36,0),(2.,-2.8,.8,-2.,0)])

def make_face(state=''):
    m=Mesh('Face','FaceSkin',line=.84)
    # Rear seam and the skin front are unwrapped separately for painting.
    h=48
    k=16
    n=2*(h+k)
    rows=[24,27,32,39,48,58,69,81,94,106,118,130,142,152,161,169,176,182,188,193,
          198,203,208,213,218,222,226,230,234,238,242,246,250,254,258,262,266,
          269,271.5,273.6,275.25,276.6,277.8,278.9,279.95,281,282.1,283.25,
          284.5,285.9,287.4,289,290.7,292.5,
          294.5,296.4,298.2,300,302.4,304.8,307.2,309.6,312,314,316,318,320,
          321.7,323.35,325,326.65,328.3,330,332,334,336,338,340,342.5,345,347.5,350,
          351.7,353.4,355,356.5,358,359.5,361,362.5,364,365.3,366.4,367.4,368.25,
          369,369.68,370.25,370.76,371.17,371.52,371.8,372.06,372.27,372.46,372.63,
          372.82,372.96]
    holes=[(-34,-4,193,281,'eye',-1),(4,34,193,281,'eye',1),(-21,21,300,350,'mouth',1)]
    def inside(i,y):
        return any(a<i<b and c<y<d for a,b,c,d,_,_ in holes)
    def skinvert(x,y,z,ao=1.,line=.84):
        return m.v((x,y,z),(.33+x/384,y/512),ao,line)
    ids={}
    for j,y in enumerate(rows):
        r,side,f,b=profile(y)
        for i in range(-h-k,h+k):
            if inside(i,y):continue
            if abs(i)<=h:
                # More meridians across the bridge and alae. Keep the temple
                # radius and the centre of the ear insertion unchanged.
                t=i/h
                a=t*(1.-.24*ga(t/.12)*smooth((y-207)/45)*smooth((319-y)/20))
                x=r*sin(.5*pi*a)
                ids[i,j]=skinvert(x,y,skin_depth(x,y))
            else:
                a=.5*pi*(abs(i)-h)/k
                x=r*cos(a)*(-1 if i<0 else 1)
                z=side+(b-side)*sin(a)
                ids[i,j]=m.v((x,y,z),(.675+.30*((i-h)%n)/(2*k),y/512),.89)
            if j==0 or i==h+k-1:continue
        if j:
            for i in range(-h-k,h+k):
                if inside(i+.5,(y+rows[j-1])/2):continue
                ii=i+1 if i<h+k-1 else -h-k
                m.face(ids[i,j-1],ids[i,j],ids[ii,j],ids[ii,j-1])
    m.cap([ids[i,0] for i in range(-h-k,h+k)],(0,22,-17))
    m.cap([ids[i,len(rows)-1] for i in range(-h-k,h+k)],(0,373,104.1),(.33,373/512),True)
    for a,b,ya,yb,feature,side in holes:
        c,d=rows.index(ya),rows.index(yb)
        mid=(c+d)//2
        boundary=([(a,j) for j in range(mid,c,-1)]+[(i,c) for i in range(a,b)]
                  +[(b,j) for j in range(c,d)]+[(i,d) for i in range(b,a,-1)]+[(a,j) for j in range(d,mid,-1)])
        if side<0:boundary=[(a+b-i,j) for i,j in boundary]
        outer=[ids[ij] for ij in boundary]
        num=len(outer)
        eye=feature=='eye'
        prev=outer
        m.topology=getattr(m,"topology",{})
        m.topology[feature,side]=[outer]
        for l in range(1,RIM+RETURN+1):
            inner=max(0.,(l-RIM)/RETURN)
            q=SECTIONS[min(l,RIM)-1]
            thick,shade,volume,roll=ROLL(q+inner)
            row=[]
            for j,idx in enumerate(outer):
                t=2*pi*j/num
                u=(1-cos(t))*.5
                top=j<=num//2
                x0,y0,_=m.p[idx]
                x0*=side
                if eye:
                    x1,y1=eyelid(u,top,state,side,rim_only=True)
                    xc,yc=54-39*cos(t),240-30*sin(t)
                    at=state_of(state,side)
                    corner=eyelid(0 if u<.5 else 1,True,at)[1]
                    lift=0.
                    if at=='blink':
                        # Match the slope of the closed upper lid at its two ends.
                        lift=-(pi*7.15-3.48)*11/61-.054 if u<.5 else -2.38
                    if at=='sad' and u<.5:
                        # The narrower eye in A has a shallower medial tangent.
                        lift=-1.8 if SOFT else -5.
                    if at in SMILE_ARCH:
                        # Align the tangents of the last support ring with the
                        # canthi, allowing for the taper towards the temple.
                        lift=(pi*SMILE_ARCH[at]+(-.45 if u<.5 else .45))*(11 if u<.5 else 6.5)/61
                    yc+=(corner-240+lift)*cos(t)**4
                else:
                    # Fit every non-speaking rest shape to the original chart.
                    pose=state if state in MOUTH else None
                    x1,y1=lip(u,top,pose)
                    xc,yc=-32*cos(t),325-18.9*sin(t)
                    radius,corner,a0,b0,*_=mouth_pose(pose)
                    shift=(corner-.5*(a0+b0))*2*(32-radius)/radius
                    if state in ('smile','closedSmile'):
                        shift*=1.5
                    else:
                        shift=max(-6,min(6,shift))
                    yc+=(corner-325+shift)*cos(t)**4
                x=mix(x0,x1,q)+2*q*(1-q)*(xc-.5*(x1+x0))
                y=mix(y0,y1,q)+2*q*(1-q)*(yc-.5*(y1+y0))
                if inner:
                    x=mix(x1,xc,inner**1.5*.046)
                    y=mix(y1,yc,inner**1.5*.042)
                if not eye and state in ('smile','closedSmile') and not top:
                    # Roll a little more of the lower lip into the light.
                    y+=roll*sin(t)**2
                z=skin_depth(x,y)
                if eye:
                    dz=thick
                    # The rolled rim gets thinner as it enters either canthus.
                    dz*=1.-.64*smooth((abs(x-51)-4.)/19)
                    ao=shade
                else:
                    depth=smooth((b0-a0-1)/10.)
                    dz=volume+1.06*inner**1.35*depth
                    # Two low peaks in the upper vermilion, one broad cushion below.
                    crest=.4*ga((abs(x)-5.25)/4.25) if top else .74*ga(x/10.7)
                    dz+=crest*roll*sin(t)**2
                    # Round the lip into its contact line in profile. Roll
                    # the middle in, and retain volume towards the corners.
                    seal=(1.-depth)*smooth((q-.89)/.11)
                    dz+=seal*(.93*ga((abs(x)-10.2)/5.8)-.57*ga(x/6.3))
                    if inner:
                        y+=(1 if top else -1)*.23*seal*sin(pi*inner)*sin(t)**2
                    if state in ('smile','closedSmile'):
                        # Draw the corners slightly back into the cheeks.
                        dz-=1.7*ga((abs(x)-radius)/5.7)*ga((y-corner)/5.5)
                        if not top:dz+=.92*roll*sin(t)**2
                    ao=1.-.16*smooth(inner*1.8)
                row.append(skinvert(x*side,y,z+dz,ao,.22))
            if side==1:m.span(prev,row)
            else:m.span(row,prev)
            m.topology[feature,side].append(row)
            prev=row
    blend_loops(m)
    if SOFT:eye_detail.conform(m,state,skin_depth)
    if state not in MOUTH:rest_lips(m)
    # Flatten the patch under the ear, letting the concha project beyond its insertion.
    for i,(x,y,z) in enumerate(m.p):
        if abs(x)<=39:continue
        r=abs(x)
        temple=.056*smooth((r-68)/17)*ga((y-253)/32)*ga((z+8)/45)
        # The cheek turns outward as well as forward. Fill in the shallow
        # concavity between the zygoma and the corner of the mouth.
        pad=1.84*ga((y-294)/14.8)+.64*ga((y-307)/14.)
        pad*=smooth((r-39)/45)*smooth((z+12)/42)*smooth((y-256)/21)*smooth((329-y)/17)
        m.p[i]=(x*(1-temple)+math.copysign(pad,x),y,z)
    neck=Mesh('Neck','FaceSkin','neck',line=.64)
    crv=Curve([(290,51,57,-15),(327,48,53,-12),(354,44,48,-11),
               (377,42.6,46.5,-12),(407,42.7,46,-14),(434,43.5,47,-14),(457,46,49,-14)])
    levels=[291,305,318,329,338,344,349,352,354.5,356,357.5,359,360,361,362,363.5,366,
            369,373,378,384,391,399,409,420,433,(Y0-1.352)/S]
    throat=Curve([(291,0),(335,0),(351,24),(357,21.3),(359,16.3),(361,9.6),
                  (363,5.8),(366,2.2),(371,.5),(379,0)])
    for i,y in enumerate(levels):
        r,d,zc=crv(y)
        row=[]
        for j in range(72):
            a=2*pi*j/72-pi
            x,z=r*sin(a),zc+d*cos(a)+throat(y)[0]*max(0.,cos(a))**4
            row.append(neck.v((x,y,z),(.02+.47*j/72,.779+.2*i/(len(levels)-1)),.8+.19*smooth((y-348)/53)))
        if i:neck.span(prev,row)
        prev=row

    return m

def stroke(name,mat,s,fn,n=24,k=6,depth=.35,**kw):
    """Tapered brush strokes with a rounded underside and a consistent closing edge."""
    m=Mesh(name,mat,flip=s<0,**kw)
    for i in range(n+1):
        u=i/n
        x,y,dx,dy,z=fn(u)
        seat=1.
        if mat=='Lash' or name.startswith(('Lower.','Lower lash.','Tear film.')):
            seat=1.-.66*smooth((abs(x-51)-4.)/19.)
            z*=seat
        row=[]
        for j in range(k):
            a,b=unitcircle(j,k)
            xx=x-.5*a*dx
            yy=y-.5*a*dy
            h=skin_depth(xx,yy)+z+depth*sqrt(seat)*b*min(1.,math.hypot(dx,dy)*.85)
            row.append(m.v((xx*s,yy,h),(u,j/k)))
        if i:m.span(row,prev)
        else:m.cap(row,(x*s,y,skin_depth(x,y)+z),(0,.5),True)
        prev=row
    m.cap(row,(x*s,y,skin_depth(x,y)+z),(1,.5))
    return m

GAZE_RANGE=1.5/S
EYE_DEPTH=31.5
PIVOT_X=53.1
PUPIL_X=PIVOT_X*GAZE_RANGE/(GAZE_RANGE+EYE_DEPTH)
PUPIL_Y=242.18

def orbital_plane(m):
    # Flatten the eye surface locally. The lid, linework and iris share a depth
    # field to keep the opening continuous in profile and while blinking.
    x,y,z=m.p.T
    if y.min()>270 or y.max()<214:return
    def ramp(t):
        t=np.clip(t,0.,1.)
        return t*t*(3.-2.*t)
    r=np.abs(x)
    k=ramp((r-18)/18)*ramp((90-r)/21)*ramp((y-220)/11)*ramp((271-y)/15)*ramp((z-59)/27)
    z+=k*(.155*(r-PUPIL_X)-.88*(1-np.exp(-((y-PUPIL_Y)/13.)**2)))

def eyes(state=''):
    def inset(x):
        return 1.-.68*smooth((abs(x-51.)-3.)/20)
    for s,side in [(-1,'R'),(1,'L')]:
        e=state_of(state,s)
        shut=closed(e)
        warm=e in CHEEKS
        m=Mesh('White.'+side,'EyeWhite',flip=s<0,line=.15)
        # A gently curved backplate. The rim is behind both inner rings of the lid.
        for i in range(37):
            x=19+74*i/36
            row=[]
            if SOFT:line,shift=eye_detail.shade_offset(x,e)
            for j in range(23):
                base=213+53*j/22
                # Carry the upper shadow with the blink and keep coverage at
                # the lower rim. The chart remains fixed in drawing space.
                y=base+shift*sat((266.-base)/(266.-line)) if SOFT else base
                # A linear blend of the two ends of a blink cuts across
                # the bowed socket. Reserve depth for the intermediate frames.
                z=skin_depth(x,y)-4.42*inset(x)-(.55 if shut else 0)
                if SOFT:z-=.224*abs(shift)
                row.append(m.v((x*s,y,z),((x-19)/74,(base-218)/45)))
            if i:m.span(row,prev,False)
            prev=row
        gazeX={'lookLeft':6.84,'lookRight':-6.84}.get(e,0.)
        gazeY={'lookUp':-5.82,'lookDown':4.3,'angry':2.45,'sad':2.44,'worried':.58,'surprised':1.38,'relaxed':11.65}.get(e,0.)
        scale={'surprised':.947,'scream':.85,'notice':.978,'worried':.923,'relaxed':.919}.get(e,1.)
        if SOFT:
            # In the two lower portraits the iris still meets the lower lid
            # as the upper lid opens. Reserve white below for a full scream.
            gazeY+={'worried':.79,'surprised':1.17,'notice':1.29,'scream':1.57}.get(e,0.)
            if e=='surprised':scale=.974
        def disk(name,mat,dx,dy,rx,ry,dep,n,k,indent,shear=0.):
            m=Mesh(name+'.'+side,mat,flip=s<0,line=.12)
            # Sight rays from the two optical centres meet 1.5 m forward.
            cx=PUPIL_X+s*(dx*scale+gazeX)
            cy=PUPIL_Y+dy*scale+gazeY
            if shut:dep-=1.23
            for i in range(k,0,-1):
                v=i/k
                row=[]
                for j in range(n):
                    a,b=unitcircle(j,n)
                    x=cx+rx*a*v*scale
                    radius=ry
                    if SOFT and mat=='Iris':
                        radius=(20.15+(ry-20.15)*(b*v)**4 if b<0 else eye_detail.IRIS_BOTTOM)
                    y=cy+(radius*b+shear*a*s)*v*scale
                    z=skin_depth(x,y)+inset(x)*(dep+indent*v*v)
                    row.append(m.v((s*x,y,z),(.5+.5*v*a,.5+.5*v*b)))
                if i<k:m.span(prev,row)
                prev=row
            m.cap(prev,(s*cx,cy,skin_depth(cx,cy)+inset(cx)*dep),flip=True)
        rx=.5*eye_detail.IRIS_WIDTH if SOFT else 16.77
        above=eye_detail.IRIS_HEIGHT-eye_detail.IRIS_BOTTOM if SOFT else 20.2
        disk('Iris','Iris',0,0,rx,above,-3.41,64,10,1.25)
        if SOFT:
            # dx and shear live in screen coordinates, including on the left mesh.
            disk('Dew','EyeShine',-3.93,-7.03,1.48,1.34,-2.39,40,2,0,-.19)
            disk('Spark','EyeShine',7.03,-5.74,.96,.85,-2.38,24,2,0,.11)
            eye_detail.draw(stroke,s,side,e)
            continue
        disk('Dew','EyeShine',-7.13,-3.3 if e=='relaxed' else -6.16,4.66,3.46,-1.59,40,2,0,-.66)
        disk('Spark','EyeShine',11.71,5.49,2.59,.89,-1.43,24,2,0,.34)

        def upper(u):
            x,y=eyelid(u,True,e)
            w=.075+6.74*(sin(pi*u*.672)**.83)*(.72+.28*smooth((u-.4)/.377))
            w+=.74*sin(pi*sat(u/.82))**2
            w*=1-(.936*smooth((u-.845)/.155) if shut else .48*smooth((u-.86)/.14))
            w*=.8
            if shut:w*=.92
            if warm:w*=1.-.055*sin(pi*u)
            return x,y-(.16 if shut else .221)*w,-.27*min(w,4.)*(1-u),w,2.24
        stroke('Upper.'+side,'Lash',s,upper,64,8,.74,line=.28)
        def lower(u):
            x,y=eyelid(u,False,e)
            return x,y+.05,.035,.08+(.73 if not shut else .38)*sat(1.41*u)**.75,1.7
        stroke('Lower.'+side,'LidLine',s,lower,46,4,.18,line=.16)
        def corner(v):
            u=.75+.25*v
            x,y=eyelid(u,False,e)
            if shut:return x,y,.48*v+.005,.04+v**1.5*.27,2.
            dx,dy=rake(v)
            if warm:dx*=1.-.2*smooth(v)
            return x+.3*dx,y+.19*dy-1.16*v**7,dx,dy,2.18
        rake=Curve([(0,.045,.03),(.36,.47,.33),(.64,1.31,.9),
                    (.85,2.11,1.19),(.95,2.63,1.05),(1.,2.54,.73)])
        stroke('Lower edge.'+side,'Lash',s,corner,24,6,.25,line=.14)
        def fold(u):
            x=27+58*u
            a=eyelid(u,True,e)[1]
            b=eyelid(u,True)[1]
            y=235-14.9*sin(pi*.87*u)**.80-1.8*u+(a-b)*.68
            if e=='relaxed':y=242.15-5.71*sin(pi*.9*u)**.64-3.47*u
            if shut:y=a-7.55-.65*sin(pi*u)
            return x,y,.0,.075+(.78 if not shut else .69)*sin(pi*u)**.6,1.19
        stroke('Fold.'+side,'LidLine',s,fold,41,4,.22,line=.15)
        def brow(u):
            x,y,w=eyebrow(u,e,s)
            return x,y,.035,w,1.39
        stroke('Brow.'+side,'Brow',s,brow,46,6,.27,line=.19)
        # Fine ends of the brow and the upward flicks separate at grazing angles.
        for j in range(3):
            def arc(u):
                t=.022*j+(.68+.095*j)*u
                x,y,w=eyebrow(t,e,s)
                return x-.71*(1-u),y+(.61-j*.55)*w*.65-.29*(1-u),0,.02+.38*sin(pi*u)**.82,1.55
            stroke('Brow stroke.%s.%d'%(side,j),'Brow',s,arc,15,4,.1,line=.12)
        # Duration-independent control points measured from the upper lid.
        for j,(root,length,rise,width,bend) in enumerate([
              (.758,22.72,5.8,6.39,1.77),(.862,13.5,1.04,3.51,1.95),
              (.81,10.16,-6.74,2.25,2.13),(.678,7.0,-7.8,1.65,1.56),
              (.542,5.64,-6.99,1.12,1.39),(.285,4.4,-4.37,.79,.99),(.909,8.8,-1.68,1.08,1.3)]):
            def flick(u):
                x,y,_,w,z=upper(root)
                reach=length
                if shut:
                    if j<=1:
                        # Match the contact tangent to the closed lid before
                        # curling away. A blink and an arched smile bend in
                        # opposite directions at the temple.
                        reach*=.92 if warm else .96
                        slope=(upper(root+.002)[1]-upper(root-.002)[1])/.004
                        end=upper(1.)[1]+(-1.1 if warm else .25)-1.45*j
                        out=-4.1 if warm else -5.1
                        h=mix(y,end,smooth(u))+u*(1-u)*(slope*reach/61*(1-u)-out*u)
                        ww=.033+min(.78*w,.58*width)*(1.-u**1.65)**1.35
                        return x+reach*u,h,-ww*(end-y)/reach*.5,ww,z+.31
                    reach*=.76
                    rise2=-.55
                    bend2=.38
                    y+=.12
                else:
                    rise2=rise
                    bend2=bend
                    if warm:
                        # Follow the round of the lid before the short lash tip.
                        rise2+=.98 if j in (0,1,6) else .51
                        bend2*=.83
                        reach*=.87
                    if e=='relaxed':
                        rise2=-3.98 if j==0 else rise*.65
                        bend2=.64
                    if j==0:
                        # Carry the main tuft on the rim, then let it turn
                        # up gradually past the canthus. Follow every pose.
                        f=(87-x)/reach
                        fall=upper(1.)[1]-y-.24
                        rise2=(fall-bend2*sin(pi*f))/f
                        # A continuous outward curl into the fine tip.
                        y-=(1.64+max(0.,rise2)*.20)*sat((u-f)/(1-f))**1.77
                ww=.033+.8*width*(1-u**(1.72 if j==0 and not shut else 1.))**1.12*(.84 if shut else 1)
                return x+reach*u,y+rise2*u+bend2*sin(pi*u),-ww*rise2/max(8.,reach)*.52,ww,z+.31
            stroke('Silk lash.%s.%02d'%(side,j),'Lash',s,flick,23 if j<2 else 13,6,.34,line=.1)
        for j,r in enumerate([.232,.29,.39,.47,.535,.596,.66,.69,.74,.78,.819,.878,.926]):
            x0,y0=eyelid(r,False,e)
            length=(1.27+1.48*r+.86*sin(j*2.72))*(.57 if shut else 1.)
            dx=length*(r*1.55-.66)
            dy=length*sqrt(max(.01,1-(r*.8)**2))
            if j>10:dx*=1.6
            def tip(u):
                w=(.03+(.35+r*.14+.11*sin(6.94*j))*(1-u)**1.26)
                # Tangent rotates as the lower lashes curl down and outward.
                return (x0+dx*u+.18*sin(pi*u),y0+dy*u-.31*sin(pi*u),-w,w*dx/max(dy,1),1.86)
            stroke('Lower lash.%s.%02d'%(side,j),'Lash' if j>7 else 'LidLine',s,tip,7,4,.15,line=.12)
        def tear(t):
            x,y=eyelid(.046+.37*t,False,e)
            return x,y+.76,0,.04+.24*sin(pi*t),1.87
        stroke('Tear film.'+side,'EyeWhite',s,tear,13,4,.09,line=.12)
    stroke('Nose','LidLine',1,lambda u:(1.22+.18*sin(u*pi),292.45+5.91*u,-.78*sin(pi*u)**.7-.06,0,.65),16,4,.13,line=.12)

def mouth(skin,state=''):
    """The lining originates at the inside lip, then widens into the oral cavity."""
    r,corner,yt,yb,bow,teeth,tongue=mouth_pose(state)
    mid=.5*(yt+yb)
    m=Mesh('Mouth','MouthIn',line=.1)
    loop=skin.topology['mouth',1][-1]
    for i,(swell,depth) in enumerate([(0.,0),(.11,1.4),(.24,4.9),(.24,9.2),(.1,13.),(-.31,17.5),(-.72,21.8)]):
        row=[]
        for j,index in enumerate(loop):
            x,y,z=skin.p[index]
            a,b=unitcircle(j,len(loop))
            h=smooth(depth/4)
            xx=x*(1+swell)
            # Ring traversal starts at the left commissure. Its first half is
            # the upper lip, where positive b must lead upwards into the vault.
            yy=y+(y-mid)*swell-6*b*h*(swell+1)
            if i==0:zz=z
            else:
                # Different depth stops on each section avoid pinching the
                # floor of the mouth where it lies close to the lower jaw.
                zz=min(z-depth*1.41,skin_depth(xx,yy)-2.25-.69*depth,
                       m.p[prev[j]][2]-2.08,136.-1.8*depth)
            row.append(m.v((xx,yy,zz),(.5-.5*a*(1-i/7),.5+.5*b*(1-i/7)),.91-.23*h))
        if i:m.span(prev,row)
        prev=row
    m.cap(prev,(0,mid,min(m.p[k][2] for k in prev)-6.3),flip=True)
    # Eight overlapping crowns make a continuous bright upper arc.
    for j in range(8):
        m=Mesh('Incisor.%02d'%j,'Teeth',line=.11)
        col=(j-3.5)/4
        w=r*.86/4.
        def pt(t,a,b):
            u=(j-4+t)*.25*.86
            x=u*r
            upper=lip(.5+.5*u,True,state)[1]
            bite=upper+teeth*(1-.48*u*u)-.24
            if teeth<.65:bite-=1.64
            y=bite-3.35+3.35*a-.16*abs(2*t-1)**4-.26*(j in (0,7))
            z=min(132.4-3.8*u*u+1.42*b-.15*abs(2*t-1)**4,skin_depth(x,y)-3.18+.74*b)
            return x,y,z
        for i in range(5):
            u=mix(-.018,1.018,i/4)
            row=[]
            for k in range(8):
                a,b=unitcircle(k,8)
                row.append(m.v(pt(u,-math.copysign(abs(a)**.43,a),math.copysign(abs(b)**.65,b)),((j+i/4)/8,k/8)))
            if i:m.span(row,prev)
            else:m.cap(row,pt(u,0,0),flip=True)
            prev=row
        m.cap(row,pt(u,0,0))
    m=Mesh('Tongue','Tongue',line=.14)
    # Cup the tongue at the midline, hold it behind the lower lip with the jaw.
    ytip=yb-tongue*(yb-yt)+(2.9 if tongue==0 else 0.)
    ry=4.4+tongue*(yb-yt)*.89
    center=ytip+ry
    for i in range(1,15):
        angle=pi*i/15
        row=[]
        for j in range(24):
            a,b=unitcircle(j,24)
            x=sin(angle)*b*r*(1.11 if state=='worried' else .962)
            y=center-ry*cos(angle)+.32*ga(x/3.)*max(a,0.)*sin(angle)
            if state=='openSmile':
                x*=1.09
                y-=.215*ry*(1.+cos(angle))*sin(angle)**2
            z=min(124.5,skin_depth(x,y)-8.4)+sin(angle)*a*5.15
            row.append(m.v((x,y,z),(j/24,i/15),.65+.34*smooth((i-1)/6)))
        if i>1:m.span(prev,row)
        else:m.cap(row,(0,ytip,min(124.5,skin_depth(0,ytip)-8.4)),(.5,0))
        prev=row
    m.cap(row,(0,center+ry,min(124.5,skin_depth(0,center+ry)-8.4)),(.5,1),True)

def articulate(m,state):
    # The lower lip follows the jaw. The upper teeth and the nose stay fixed.
    angle={'scream':.12,'openSmile':.043,'aa':.023,'oh':.018,'delight':.031,
           'surprised':.016,'ee':.009,'happy':.008}.get(state,0.)
    if angle and m.name in ('Face','Mouth','Tongue'):
        x,y,z=m.p.T
        w=np.clip((y-315.)/25.,0.,1.)
        side=np.clip((z+25)/100,0.,1.)
        th=angle*w*w*(3-2*w)*side*side*(3.-2*side)
        dy,dz=y-271,z+22
        m.p[:,1]=271+np.cos(th)*dy+np.sin(th)*dz
        m.p[:,2]=-22+np.cos(th)*dz-np.sin(th)*dy

def frame(state=''):
    start=len(PARTS)
    skin=make_face(state)
    eyes(state)
    mouth(skin,state)
    for m in PARTS[start:]:
        m.to_numpy()
        if m is skin and state in CHEEKS:
            # Carry the soft part of each cheek up and forward with the smile.
            # Keep the bridge, canthi, temples and jaw clear of this movement.
            x,y,z=m.p.T
            r=np.abs(x)
            def ramp(t):
                t=np.clip(t,0.,1.)
                return t*t*(3.-2.*t)
            weight=CHEEKS[state]*np.exp(-((r-56)/30)**2-((y-278)/20)**2)
            weight*=ramp((y-256)/12)*ramp((314-y)/14)*ramp((r-14)/18)*ramp((90-r)/18)*ramp((z-55)/32)
            x+=.48*np.sign(x)*weight
            y-=2.25*weight
            z+=1.15*weight
        orbital_plane(m)
        if SOFT:
            eye_detail.seat(m,state)
        if m.name in ('Face','Mouth','Tongue','Neck'):chin_variant(m)
        articulate(m,state)
    if SOFT:eye_detail.anchor_lights(PARTS[start:])
    return PARTS[start:]

def lid_contact(rest,pose):
    """Move both sides of the hidden lid seam in depth together.

    The open socket slopes in opposite directions above and below the pupil.
    Sampling those slopes independently would pull the two rims apart in Z
    under an additive blink, burying the crease under the upper lid.
    """
    for side in (-1,1):
        loops=np.asarray(rest.topology['eye',side])
        half=loops.shape[1]//2
        for k,row in enumerate(loops[7:],7):
            upper,lower=row[1:half],row[:half:-1]
            dz=pose.p[lower,2]-rest.p[lower,2]
            pose.p[upper,2]=mix(pose.p[upper,2],rest.p[upper,2]+dz,smooth((k-6)/6))

def sculpt(keys=KEYS):
    global _flow
    _flow=None
    base=frame()
    for state in keys:
        branch=frame(state)
        if state in CHEEKS and not closed(state):
            lid_contact(base[0],branch[0])
        del PARTS[-len(branch):]
        assert len(base)==len(branch)
        for m,target in zip(base,branch):
            assert m.name==target.name and m.f==target.f,m.name
            if np.max(np.abs(m.p-target.p))>1.e-7:
                m.shapes[state]=target.p
    return base[0]
