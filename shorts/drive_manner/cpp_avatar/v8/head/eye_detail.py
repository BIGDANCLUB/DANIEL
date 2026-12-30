"""B's lids. Landmarks are in the original stills, before compositing or crop."""
from math import cos, hypot, pi, sin, exp
from functools import lru_cache
from mesh import RIM, mix, sat, smooth, Curve
from expression import CHEEKS, closed, eyebrow, eyelid, state_of


# Trace from nose to temple. Columns are source x, underside of the upper
# ink, and lower rim. At the nasal fade the second line follows the edge
# of the sclera. Don't trace the bright reflection in the iris as skin.
# Right side of the image, upper left portrait of orig_faces.png.
DRAWING = [
    (348,240.8,240.8),(350,239.3,247.6),(353,237.0,251.2),
    (357,234.7,253.4),(361,233.05,254.2),(365,231.94,254.65),
    (370,231.02,254.92),(375,230.65,255.0),(378,230.58,255.02),
    (382,230.66,254.97),(386,231.07,254.5),(390,231.73,253.47),
    (394,232.65,251.0),(397,233.67,247.1),(399,234.42,242.8),
    (401,235.58,235.58)]
# Same side in m6_24.jpg. The other eye in the same frame supplies the
# short part behind the outer lock of hair.
FILM = [
    (396,360.9,360.9),(399,358.6,375.6),(403,355.68,384.0),
    (407,353.42,387.6),(412,351.21,390.53),(417,350.08,391.96),
    (422,349.55,392.45),(427,349.38,392.7),(432,349.81,392.42),
    (437,351.0,391.63),(442,352.95,389.87),(447,355.23,386.97),
    (452,358.58,382.95),(456,362.86,375.8),(458,366.9,366.9)]

WIDTH = 61*.92
MEDIAL = 56.5-WIDTH/2
OUTER = MEDIAL+WIDTH
TOP = 228.87
HEIGHT = 25.435*1.08
IRIS_WIDTH = 31.25
IRIS_HEIGHT = 1.25*IRIS_WIDTH
IRIS_BOTTOM = 15.30
INNER_TIP = 3.60
WING = 7.40


def register(rows, crown):
    curve=Curve(rows)
    # The frames have different tilt and proportions. Fix the two canthi and
    # the broad crown independently, then scale the height at the pupil.
    left,right=rows[0][0],rows[-1][0]
    shift=Curve([(0,left),(.424,crown),(1,right)])
    top,bottom=curve(crown)
    def sample(u):
        return tuple((v-top)/(bottom-top) for v in curve(shift(u)[0]))
    return sample


still=register(DRAWING,378.)
film=register(FILM,427.)


@lru_cache(maxsize=2048)
def trace(u):
    u=sat(u)
    a,b=still(u)
    c,d=film(u)
    # Keep the sketch's quiet, flat lower edge and the softer video corner.
    def combine(v,w,weight):
        return (mix(v,w,weight)+(.425-mix(still(0.)[0],film(0.)[0],weight))*(1.-u)**4
                +(.422-mix(still(1.)[0],film(1.)[0],weight))*u**4)
    upper=combine(a,c,.42)
    # Ease the underside over the pupil, with a long fall toward the temple.
    upper-=.0042*(1.-smooth(abs(u-.434)/.33))*smooth(abs(u-.434)/.18)
    lower=combine(b,d,.32)
    # The lower nasal contour is almost unpainted in both stills. Continue
    # the shallow return seen in eye.png instead of cutting a square notch.
    lower-=.173*(1.-exp(-22*u))*(1.-smooth(u/.378))
    return TOP+HEIGHT*upper,TOP+HEIGHT*lower


def overlap(u):
    return 1.24*max(0.,sin(pi*u))**.75


@lru_cache(maxsize=16384)
def offset(u,top,pose):
    # The chart and the deformation controls stay on F1. Move the registered
    # rim and its support rings only after the UVs have been recorded.
    if closed(pose) or pose=='relaxed':
        return 0.
    y=trace(u)[0 if top else 1]
    if pose=='surprised' and top:
        y+=.97*max(0.,sin(pi*u))**.74
    return y-(overlap(u) if top else 0.)-eyelid(u,top,'')[1]


def shade_offset(x,pose):
    """Distance from the registered cast shadow to the moving upper lid."""
    u=sat((x-MEDIAL)/WIDTH)
    neutral=trace(u)[0]
    target=eyelid(u,True,pose)[1]+offset(u,True,pose)+overlap(u)
    return neutral,target-neutral


def seat(m,state):
    if m.mat=='Iris':
        m.p[:,2]-={'relaxed':2.46,'lookUp':.68,'lookLeft':.55,'lookRight':.55}.get(state,0.)
    if m.name.startswith('White.'):
        m.p[:,2]-=5.69 if state=='relaxed' else 2.10


def conform(skin,state,depth):
    """Move the opening without moving its centre, outer orbit or face UVs."""
    for side in (-1,1):
        pose=state_of(state,side)
        rings=skin.topology['eye',side]
        for j in range(len(rings[0])):
            t=j/len(rings[0])
            u=.5-.5*cos(2*pi*t)
            dx=side*(WIDTH-61)*(u-.5)
            dy=offset(u,t<=.5,pose)
            for k in range(7,len(rings)):
                i=rings[k][j]
                x,y,z=skin.p[i]
                w=smooth((k-6)/(RIM-8))
                xx,yy=x+dx*w,y+dy*w
                # A shorter lid has a steeper closed tangent. Follow it on
                # both sides of the medial support rings, up to the seam.
                if k<RIM and u<.11 and pose in ('blink','sad'):
                    slope=.0113 if pose=='blink' else .088
                    yy-=slope*(RIM-k)*smooth((k-11)/4)*(1.-smooth(u/.11))
                skin.p[i]=xx,yy,z+depth(xx,yy)-depth(x,y)
                # look expands the back faces by COLOR_0.g. Suppress this
                # second outline, especially across the unlined inner corner.
                if k>=12:
                    ao,line,var=skin.colors[i]
                    skin.colors[i]=ao,line*(1.-smooth((k-12)/3)),var


# Lower edge of the band is the trace. Thickness is independent of the
# socket opening. The coordinate extends past the two skin seams.
INK=Curve([(-INNER_TIP/WIDTH,.026),(.0,1.72),(.081,2.81),(.22,4.29),
           (.38,5.35),(.59,5.91),(.75,5.72),(.92,5.26),(1.,4.43),(1+WING/WIDTH,.025)])

# temple to pupil. Root, horizontal reach, rise, base width and curl.
UP=[(.912,9.64,1.41,3.55,.96),
    (.855,8.17,3.74,3.41,1.78),
    (.798,5.67,1.78,1.88,.84),
    (.674,4.38,4.32,2.62,1.01),
    (.543,1.71,2.48,1.43,.65)]
DOWN=[(.507,.62,2.23,1.12),(.566,1.13,1.37,.91),
      (.635,1.22,2.09,1.06),(.683,1.41,1.04,.83),
      (.779,1.91,1.04,.83)]


def draw(stroke,s,side,pose):
    shut=closed(pose)
    blink=pose=='blink'
    relaxed=pose=='relaxed'
    warm=pose in CHEEKS
    def lid(u,top):
        return eyelid(u,top,pose)[1]+offset(u,top,pose)
    def xv(u):
        return MEDIAL+WIDTH*u
    def ink(u):
        w=INK(u)[0]
        if shut:w*=.85
        if relaxed:w*=.87
        if warm:w*=1.-.035*sin(pi*sat(u))
        return w
    @lru_cache(maxsize=512)
    def edge(u):
        v=sat(u)
        w=ink(v)
        if shut:
            h=w*.47
        else:
            h=overlap(v)
        return lid(v,True)+h
    pivot=.843 if shut else .889
    reach=1.+WING/WIDTH-pivot
    def middle(u):
        return edge(u)-.5*ink(u)
    def band(u):
        w=ink(u)
        y=edge(u)
        if u<0.:
            # Only the tip of the upper brush crosses the medial seam.
            t=-u*WIDTH/INNER_TIP
            if shut:
                return middle(0.)+t*(-1.19 if blink else 1.23)-.5*w,w
            y+=t*(1.18 if relaxed else 3.22)
        if u>pivot:
            # Join the terminal stroke on a common tangent. The downward
            # sweep of the blink and the smile arch have opposite tangents.
            t=sat((u-pivot)/reach)
            start=middle(pivot)
            tangent=(middle(pivot+.002)-middle(pivot-.002))*reach/.004
            last=lid(1.,True)+(-.95 if blink else .45 if shut else .14)
            end=-.99 if blink else 1.32 if shut else 1.14
            mid=mix(start,last,smooth(t))+t*(1.-t)*mix(tangent,-end,t)
            y=mid+.5*w
        return y-w,w
    length=WIDTH+INNER_TIP+WING
    def upper(v):
        u=(length*v-INNER_TIP)/WIDTH
        top,w=band(u)
        return xv(u),top+.5*w,0.,w,2.43
    stroke('Upper.'+side,'Lash',s,upper,64,8,.71,line=.26)

    def crease(u):
        # A slightly wider radius than the ink below it. Filter out the tiny
        # slope changes of the individual tracing marks in the pencil line.
        y=sum(band(u+d*.031)[0]*weight for d,weight in
              ((-3,1),(-2,6),(-1,15),(0,20),(1,15),(2,6),(3,1)))/64
        space=3.22+2.26*sin(pi*sat((u-.113)/.901))**.81
        return y-space*(.67 if relaxed else .77 if shut else 1.)
    def fold(t):
        u=.162+.823*t
        return xv(u),crease(u),0.,.022+.715*sin(pi*t)**.86,1.46
    # Back the same line at its widest point with the second rolled section.
    def support(t):
        u=.462+.447*t
        return xv(u),crease(u),0.,.02+.39*sin(pi*t)**.76,1.22
    stroke('Fold short.'+side,'LidLine',s,support,46,4,.14,line=.14)
    def corner(v):
        u=(2+v)/3
        taper=v**5
        w=(.022+.34*sin(v*pi*.68)+3.74*taper)*(.23 if shut else 1.)
        return xv(u)+.026*w,lid(u,False)-(.26 if shut else 1.86)*taper,w*.96,w*.64,2.21
    stroke('Lower edge.'+side,'Lash',s,corner,24,6,.25,line=.14)
    stroke('Fold.'+side,'LidLine',s,fold,41,4,.19,line=.14)

    def brow(u):
        x,y,w=eyebrow(u,pose,s)
        return x,y,0.,w,1.41
    stroke('Brow.'+side,'Brow',s,brow,46,6,.27,line=.19)
    for j in range(3):
        def arc(u):
            t=.018*j+(.68+.095*j)*u
            x,y,w=eyebrow(t,pose,s)
            return x-.42*(1-u),y+(.34-j*.34)*w-.13*(1-u),0.,.021+.30*sin(pi*u)**.88,1.56
        stroke('Brow stroke.%s.%d'%(side,j),'Brow',s,arc,15,4,.10,line=.12)

    def tuft(j):
        # The second section of each tuft nestles under its root. This keeps
        # the old UV islands and produces one thick base and one fine point.
        root,reach,rise,width,curl=UP[j%len(UP)]
        under=j>=len(UP)
        top,w=band(root)
        if relaxed:rise*=.79
        if blink:
            rise*=-.62 if root<.74 else -.75
            reach*=.88
            curl*=-.69
        if shut and j%len(UP)==4:
            rise,reach,curl=-.43,1.8,0.
        start=top+(.54*w if blink else min(.50*w,.57*width))
        end=(top+w if blink else top)-rise
        if shut and j%len(UP)==4:end=top+w*.52
        def path(t):
            return xv(root)+reach*t, mix(start,end,t)+curl*sin(pi*t)
        def strand(t):
            f=t*.68 if under else t
            x,y=path(f)
            dx=reach
            dy=end-start+curl*pi*cos(pi*f)
            k=(.024+width*(1.-f)**1.3)/hypot(dx,dy)
            if under:k*=.76*(1.-.92*t)
            return x,y,-dy*k,dx*k,1.63+2.48*f**2.36-(.63 if under else 0.)-(1.18 if shut and j%5==4 else 0.)
        return strand

    def lining(start):
        def inner(t):
            u=start+.236*t
            top,w=band(u)
            return xv(u),top+.48*w,0.,.024+.58*w*sin(t*pi)**.64,1.75
        return inner

    for j in range(12):
        n,k=(23,6) if j<2 else (13,6) if j<7 else (7,4)
        fn=tuft(j) if j<10 else lining(.265 if j==10 else .753)
        stroke('Silk lash.%s.%02d'%(side,j),'Lash',s,fn,n,k,.28 if j<5 else .13,line=.1)
    for j in range(8):
        root,dx,dy,w=DOWN[j%5]
        def lower(t):
            f=t if j<5 else t*.63
            reach=f*(.22 if shut else 1.)
            x=xv(root)+dx*reach-.27*sin(pi*reach)
            y=lid(root,False)+dy*reach-(.37 if shut else .08)
            k=(.024+1.29*w*(1.-t)**1.12)/hypot(dx,dy)
            if j>=5:k*=.65
            return x,y,-dy*k,dx*k,1.44+.34*smooth(f/.48)+.25*f-(.32 if j>=5 else 0.)
        stroke('Lower lash.%s.%02d'%(side,j),'LidLine',s,lower,7,4,.15,line=.12)

    def tear(t):
        u=.092+.28*t
        return xv(u),lid(u,False)-.16,0.,.026+.105*sin(pi*t),-.38
    stroke('Tear film.'+side,'EyeWhite',s,tear,13,4,.09,line=.12)


def anchor_lights(parts):
    """Follow the exact drawn triangles, including their tilt at grazing angles.

    The UVs and in-plane coordinates of both disks are independent of the iris
    tessellation. Recover depth by barycentric interpolation at every pose.
    The same weights remain valid as gaze and expression deltas are added.
    """
    import numpy as np
    for side in ('.L','.R'):
        iris = next(m for m in parts if m.name=='Iris'+side)
        triangles = [f[:3] for f in iris.f]+[(f[0],f[2],f[3]) for f in iris.f if len(f)==4]
        tri = iris.p[triangles]
        lo,hi = tri.min(1),tri.max(1)
        for m in parts:
            if m.mat!='EyeShine' or not m.name.endswith(side):
                continue
            p = m.p
            select = (lo[:,:2]<=p[:,:2].max(0)) & (hi[:,:2]>=p[:,:2].min(0))
            a,b,c = tri[select.all(1)].transpose(1,0,2)
            b,c = b-a,c-a
            d = p[:,None,:]-a
            def det(u,v):
                return u[...,0]*v[...,1]-u[...,1]*v[...,0]
            area = det(b,c)
            u,v = det(d,c)/area,det(b,d)/area
            inside = (u>=-1.e-8)&(v>=-1.e-8)&(u+v<=1.+1.e-8)
            assert inside.any(1).all(), m.name
            z = a[:,2]+b[:,2]*u+c[:,2]*v
            p[:,2] = z[np.arange(len(p)),inside.argmax(1)]+.13
