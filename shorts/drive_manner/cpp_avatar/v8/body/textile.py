"""Yarn and wool. All relief is specified in the physical plane of the fabric."""
import numpy as np
import cv2
from cloth_uv import KNIT, WOOL, KNIT_SIZE, WOOL_SIZE, LINING_SIZE
from mesh import parts

TAU=np.float32(2*np.pi)
def cos1(t):
    return np.cos(TAU*t)
def gauss(t):
    return np.exp(-t*t)
def ramp(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def plane(w,h):
    return np.arange(w,dtype='f')[None,:]+.5,np.arange(h,dtype='f')[:,None]+.5
def repeat(a,w,h):
    return np.tile(a,(1+h//a.shape[0],1+w//a.shape[1]))[:h,:w]

def fuzz(w,h,scale,rng):
    # Short loose ends in three directions, with a slight bow and tapered tips.
    strokes=np.zeros((h,w),np.float32)
    res=np.array(scale,dtype=np.float32)
    r=.05*res.mean()
    for j in range(int(w*h/(res.prod()*1.85))):
        mid=rng.uniform([0,0],[w,h])
        phi=rng.uniform(-.75,.75) if j%3 else rng.uniform(-2.2,2.2)
        d=np.array([np.sin(phi),np.cos(phi)])
        offset=np.array([d[1],-d[0]])*rng.uniform(-.17,.17)
        half=rng.uniform(.15,.72)
        t=np.linspace(-1,1,9)[:,None]
        curve=np.round(mid+(d*half*t+offset*(t*t-.5))*res).astype('i4')
        for a,b in zip(curve,curve[1:]):
            cv2.line(strokes,a,b,float(rng.uniform(.46,1.)),max(1,int(r*2)-1))
    return cv2.GaussianBlur(strokes,(3,3),.6)

def stitch(sx,sy,trim=False):
    """Face loop made from two bent, plied legs. At the head of each loop the
    next yarn passes over it. Shading follows the contact, not a dotted grid."""
    ss=5
    nx,ny=7,9
    w,h=nx*sx,ny*sy
    rng=np.random.default_rng(3011+sx+sy)
    X,Y=plane(w*ss,h*ss)
    X=X/(sx*ss);Y=Y/(sy*ss)
    # Subtle variation of row height, wale tension and thread diameter.
    x=X+.024*cos1(X*2/nx+Y*2/ny)+.013*cos1(X*3/nx-Y*4/ny)
    y=Y+.060*cos1(X*2/nx+Y/ny)+.034*cos1(X*3/nx-Y*4/ny)
    lx=x-np.floor(x+.5)
    side=np.sign(lx)
    ax=np.abs(lx)
    tension=1+.079*cos1(3*X/nx+2*Y/ny)+.051*cos1(X/nx-4*Y/ny)
    tension+=.03*cos1(X/nx-Y*6/ny)
    # Follow the yarn in its own coordinates. Use overlapping, tapered heads
    # so the sharp end of a V is set into the shoulders of the previous course.
    t=y-.12
    height=np.full_like(x,-.29)
    twist=np.zeros_like(x)
    glint=np.zeros_like(x)
    for j in (-1,0,1):
        f=t-np.floor(t)+j
        bend=np.clip(f,0,1)
        center=.065+.359*bend+.028*np.sin(TAU*bend-.45)
        center+=side*.024*cos1(x*2/nx+y*3/ny)
        dx=(ax-center)*2.2
        radius=(.288+.105*np.sin(np.pi*bend))*tension
        radius*=1-.43*ramp((f-.69)/.52)-.20*ramp((.12-f)/.34)
        distance=np.hypot(dx/radius,(f-bend)/.22)
        foot=ramp((f+.15)/.41)
        end=ramp((f-.68)/.5)
        rounded=np.sqrt(np.maximum(.0001,1.06-distance**2))
        crown=.263*rounded-.029*(1-foot)-.089*end-.077*np.maximum(distance-1,0)
        # Two plies spiral across each leg. The twist changes handedness
        # in these coordinates when the strand returns around the next loop.
        # Model the fronts of the two strands as a pair of small cylinders
        # winding round the larger yarn rather than a straight-line hatch.
        slope=np.arcsin(np.clip(dx/radius,-1,1))
        arg=3.35*f+side*(.42*slope+.16*dx)-.23*side+.16*cos1(Y/ny+X/nx)
        ply=cos1(arg)+.38*cos1(2*arg+.09)+.25*cos1(9*f+side*dx*5.5)
        ply+=.41*cos1(2.91*f+side*dx*1.11+cos1(X/nx-Y*4/ny))
        top=crown+.020*ply*rounded
        # A narrow shoulder runs down each leg, falling away beside the other
        # ply. Overlap shadows turn with the loop at its foot.
        sparkle=gauss((dx/radius+.31+.11*cos1(arg))/.29)
        bounce=.14*sparkle+.084*gauss((dx/radius-.33)/.23)-.088*gauss((dx/radius-.08)/.27)
        bounce+=.073*side*gauss((bend-.58)/.32)-.073*gauss((bend-.11)/.21)
        glint=np.where(top>height,(bounce-.025)*rounded,glint)
        twist=np.where(top>height,ply*rounded,twist)
        height=np.maximum(height,top)
    # A finer strand shows through the small holes at the crossover.
    under=-.052+.052*cos1(y+.23*cos1(x))
    height=np.maximum(under,height)
    hq=height
    depth=ramp((.225-hq)/.26)
    halo=gauss((ax-.254)/.158)
    L=1.107-.349*depth+.092*twist+.030*cos1(y*3/ny-x*3/nx)+.046*(halo-.5)+glint
    L-=.062*gauss((ax-.5)/.044)+.044*gauss(ax/.033)
    F=fuzz(w*ss,h*ss,(sx*ss/2.2,sy*ss/1.7),rng)
    L+=.37*F
    # Shade the crossover under the next stitch, leaving a fine soft catch
    # on the crown. A few darker fibres drift through the ply.
    L-=.060*gauss((ax-.476)/.060)*gauss((y-np.rint(y))/.26)
    L+=.019*cos1(x*3/nx+y*2/ny)*halo+.026*gauss((hq-.231)/.048)
    if trim:L=1+(L-1)*1.29
    Z=(hq+.015*F)*(.33 if trim else .276)
    R=(.756 if trim else .772)+depth*.105-.052*twist+.045*F-.114*glint
    # Integrate each texel, including the subpixel nap. Differentiate the
    # high resolution surface before filtering to preserve the slanted plies.
    dy,dx=np.gradient(Z)
    def down(a):
        return cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
    return tuple(map(down,[L,-dx*ss*sx/2.2,-dy*ss*sy/1.7,R]))

def pack(col,L,x,y,R):
    from surface import byte,albedo
    f=127/np.sqrt(1+x*x+y*y)
    normal=byte(np.stack((128+f*x,128+f*y,128+f),axis=2)+.5)
    rough=np.empty_like(normal)
    rough[...,0]=255
    rough[...,1]=byte(np.round(R*66)*255/66)
    rough[...,2]=0
    colour=albedo(col,L)
    if col.startswith('b'):
        # In the brightest fine fibres the light is less saturated.
        catch=byte(22*ramp((L-1.035)/.298))
        colour[...,1]+=catch
        colour[...,2]+=catch
    return colour,normal,rough

def distance(size,paths,scale):
    # Anti-aliased distance to a stitch line, in mm. Resample to isotropic
    # space before the distance transform, including the atlas gutters.
    w,h=size
    k=scale[1]/scale[0]
    canvas=np.ones((h,round(w*k)),np.uint8)
    for p in paths:
        pts=np.rint(p*[k,1]-.5).astype(np.int32)
        cv2.polylines(canvas,[pts],False,0,1)
    d=cv2.distanceTransform(canvas,cv2.DIST_L2,5)
    return cv2.resize(d,(w,h),interpolation=cv2.INTER_LINEAR)/np.float32(scale[1])

def bodice():
    w,h=KNIT_SIZE
    L,X,Y,R=[repeat(q,w,h) for q in stitch(17,9)]
    obj=next(p for p in parts if p.tile=='Bodice / rib knit')
    edges=[q[:,i] for q in obj.charts for i in (0,-1)]
    d=distance((w,h),edges,KNIT)
    groove=.097*gauss(d/4.38)+.057*gauss(d/1.03)
    # The row of recessed stitches at the bottom of the rib is partly
    # obscured. Fade just the tips where two cut edges meet, within 0.8 mm.
    purl=ramp(1-d/.8)
    L+=.65*purl*(.996-L)
    X*=1-.48*purl
    Y*=1-.48*purl
    L=(np.round(L*48)-np.round(groove*48))/48
    return pack('b12537',L,X,Y,R)

def stand(a):
    # The stand flares by nearly a quarter. Split at every seventh valley
    # to keep the stitches the same size from top to bottom.
    from cloth_uv import flatten,corners
    obj=next(p for p in parts if p.tile=='Collar / stand')
    ring=np.asarray(obj.p)[obj.fabric_grid]
    pieces=ring[:,(np.arange(8)[:,None]*42+np.arange(43))%336].swapaxes(0,1)
    sx,sy=16,13
    scale=np.array([sx/2.2,sy/1.7])
    charts=flatten(pieces,grain=.025,steps=36)*scale
    w,h=310,332
    x,y=plane(w,h)
    L,X,Y,R=[repeat(t,4*w,2*h) for t in stitch(sx,sy)]
    for k,q in enumerate(charts):
        margin=([w,h]-q.max(axis=(0,1)))/2
        assert margin.min()>10
        q+=margin
        # Track the actual valleys along their curved paths in the atlas.
        # Extend the end intervals into the mip gutters on both sides.
        grooves=np.stack([np.interp(y[:,0],s[:,1],s[:,0]) for s in q[:,::6].swapaxes(0,1)],axis=1)
        u=np.empty((h,w),np.float32)
        for row,edges in zip(u,grooves):
            knots=np.r_[4*edges[0]-3*edges[1],edges,4*edges[-1]-3*edges[-2]]
            row[:]=np.interp(x[0],knots,np.r_[-3,np.arange(8),10])
        bottom,top=[np.interp(x,edge[:,0],edge[:,1]) for edge in (q[0],q[-1])]
        v=((y-bottom)/(top-bottom)).astype('f')
        end=.16*ramp((.301-v)/.102)+.205*ramp((v-.793)/.085)
        shadow=.137*(.5+.5*cos1(u))**1.75
        seam=ramp(1-np.minimum(abs(u),abs(u-7))*7)
        offx,offy=w*(k%4),h*(k//4)
        rect=np.s_[offy:offy+h,offx:offx+w]
        L[rect]+=.51*seam*(.996-L[rect])
        # Quantise the slow shadows separately from the thread. Adjacent
        # stitches can then share their fine relief and compress together.
        dark=shadow+end-shadow*end
        L[rect]=(np.round(L[rect]*50)-np.round(dark*50))/50
        dy,dx=np.gradient(u)
        assert dx.min()>0
        tilt=-.091*np.sin(TAU*u)
        X[rect]+=.045*np.round(tilt/.045)
        Y[rect]+=.032*np.round(tilt*(dy/dx)*(scale[1]/scale[0])/.032)
        q+=[offx,offy]
    obj.uv=(corners(charts)/[4*w,2*h]).tolist()
    a.put(obj.tile,2810,1926,4*w,2*h,pack('b62839',L,X,Y,R),pad=4)

def binding(w,h,n,m,cord=False):
    # Knit the band in the frame of its centre line.
    sx,sy=w//n,h//m
    assert w==sx*n and h==sy*m
    L,X,Y,R=[repeat(q,w,h) for q in stitch(sx,sy,True)]
    x,y=plane(w,h)
    # A continuous rolled cord with a pair of fine diagonal windings.
    u=x/sx
    v=y/sy
    wraps=u+v*.78+.035*cos1(3*u/n)
    raised=.5+.5*cos1(wraps)
    winding=cos1(2*wraps+.056*cos1(u))+.37*cos1(4*wraps)
    strength=.93 if cord else .53
    ribs=cos1(u)
    L=1+(L-1)*.85+strength*(.355*(raised-.5)+.108*winding)+(.078 if cord else .14)*ribs
    X+=strength*.24*np.sin(TAU*wraps)
    Y+=strength*.19*np.sin(TAU*wraps)
    R-=strength*.052*raised
    col='222b4b'
    return L,X,Y,R,col

def yarn_maps(a):
    # The front and back share a repeating stitch field. Place the bindings
    # in the unoccupied region alongside the narrower back panel.
    W,H=KNIT_SIZE
    fields=bodice()
    for tile,x,width,start,end in [('front',16,W,0,1876),('back',16,2740,1876,H)]:
        a.put(tile,x,16+start,width,end-start,[t[start:end,:width] for t in fields],pad=0)
    stand(a)
    for tile,y,n,m,sx,sy,cord in [
       ('Collar / folded binding',2632,116,19,20,15,False),
       ('Collar / welt',3270,140,9,17,15,True)]:
        w,h=n*sx,m*sy
        L,X,Y,R,col=binding(w,h,n,m,cord)
        # Keep U around the neck and V along the knit on both halves. Copy the
        # adjacent wales into each gutter for continuous mipmaps at the split.
        obj=next(p for p in parts if p.tile==tile)
        mid=w//2
        for face in obj.uv:
            offset=1 if sum(u for u,v in face)>2 else 0
            for j,(u,v) in enumerate(face):
                face[j]=(2*u-offset,(v*h+offset*(h+32))/(2*h+32))
        pixels=pack(col,L,X,Y,R)
        for k in range(2):
            columns=(np.arange(-14,mid+14)+k*mid)%w
            wrapped=[np.pad(im[:,columns],((14,14),(0,0),(0,0)),mode='edge') for im in pixels]
            a.put(tile+str(k),2806,y+k*(h+32)-14,mid+28,h+28,wrapped,pad=1)
        a.rect[tile]=(2820,y,mid,2*h+32)
    L,X,Y,R,col=binding(196*20,14*13,196,14,True)
    a.put('Armscye',16,3900,196*20,14*13,pack(col,L,X,Y,R),pad=12)
    a.rect['Bodice / rib knit']=(16,16,W,H)

def gabardine(w,h):
    # Warp crosses two picks, then ducks under the next pair. One line every
    # .9 mm, with its own level and short fibres drifting along its length.
    rng=np.random.default_rng(2912)
    count=33
    nw,nh=4*count,11*count//3
    ss=4
    x,y=plane(nw*ss,nh*ss)
    x=x/(4*ss)
    y=y*3/(11*ss)
    drift=.031*cos1(x*7/count-y*3/count)+.026*cos1(y*9/count+x*11/count)
    p=x-y+drift
    index=np.int32(np.floor(p+.5))%count
    wool=rng.uniform(-1,1,size=count).astype('f')[index]
    twill=cos1(p)+.19*cos1(2*p-.10)
    # The fibre streaks include small, independent turns off the diagonal.
    slub=cos1(p*8/count+x*3/count)*cos1(p*14/count-y*7/count)
    crosses=cos1(x+y+.13*cos1(p))*.6+cos1(2*x+drift)*.4
    nap=rng.standard_normal(size=p.shape,dtype=np.float32)
    # Individual wool fibres intermittently cover the tips of the floats.
    tuft=cos1(p*16/count+x*8/count)*cos1(p*7/count-y*12/count)
    L=1+(.085+.031*wool+.03*tuft)*twill+.044*wool+.054*slub+.044*crosses+.084*nap
    height=.014*twill+.006*crosses+.004*wool+.002*slub+.002*nap
    R=.757-.047*twill+.023*crosses+.019*slub
    dy,dx=np.gradient(height)
    def down(q):
        return repeat(cv2.resize(q,(nw,nh),interpolation=cv2.INTER_AREA),w,h)
    return tuple(map(down,[L,-dx*ss*WOOL[0],-dy*ss*WOOL[1],R]))

def hemstitch(obj,w,h):
    # Stitch at the top of the return. Walk in real 3D arc length so a thread
    # is 3 mm even on a steep face, through a valley or at the side of the skirt.
    stitch=np.zeros((h,w),np.uint8)
    seam=np.zeros_like(stitch)
    pos=np.array(obj.p)[obj.fabric_grid[np.flatnonzero(obj.drop==665)[0]]]
    for k,q in enumerate(obj.charts):
        path=q[len(obj.drop)-1-np.flatnonzero(obj.drop==665)[0]]
        P=pos[(k*26+np.arange(27))%len(pos)]
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
        cv2.polylines(seam,[np.rint(path-.5).astype('i4')],False,255,2,cv2.LINE_AA)
        count=int(s[-1]/3.66)
        for start in (np.arange(count)+.5)*s[-1]/count:
            t=np.linspace(start-1.5,start+1.5,5)
            curve=np.stack([np.interp(t,s,coord) for coord in path.T],axis=-1)
            curve[:,1]+=.22*np.sin(np.linspace(0,np.pi,5))
            cv2.polylines(stitch,[np.rint(16*(curve-.5)).astype('i4')],False,255,1,cv2.LINE_AA,4)
    return stitch.astype('f')/255,cv2.GaussianBlur(seam,(5,5),.78).astype('f')/255

def ripples(obj,w,h):
    # Work in the eased pleat frames so the folds trail the moving knee.
    # Heights never move the physical hem, the shell or its seatDrape target.
    z=np.zeros((h,w),np.float32)
    for k,q in enumerate(obj.charts):
        # Limit the evaluation to the chart and taper out before the turn.
        lo=np.floor(q.min((0,1))).astype(int)
        hi=np.ceil(q.max((0,1))).astype(int)
        a,b=lo
        c,d=hi
        u,v=plane(c-a,d-b)
        t=(v+b)/WOOL[1]
        order=np.argsort(q[:,13,1])
        def column(i):
            return np.interp(v+b,q[order,13,1],q[order,i,0]).astype('f')
        center=column(13)
        span=column(26)-column(0)
        x=(u+a-center)/WOOL[0]
        y=(t-q[3,13,1]/WOOL[1]).astype('f')
        p=k*2.39
        side=np.minimum(u+a-column(0),column(26)-u-a)/WOOL[0]
        edge=ramp(side/12)*ramp((y-5)/27)
        spring=span/np.float32(WOOL[0])
        height=0.
        for j,loc in enumerate([-.29,.05,.285]):
            ph=p+2.41*j
            centerline=spring*(loc+.096*np.sin(.013*y+ph)) + 3.6*np.sin(.029*y+.7*ph)
            dx=x-centerline
            yy=y-86-58*np.sin(ph)-dx*.84
            width=4.1+1.35*np.cos(.016*y+ph)+.015*np.maximum(y,0)
            height+=(-.54+.18*np.cos(ph))*gauss(dx/width)*gauss(yy/134)
            height+=.245*gauss((dx-1.54*width)/(width*1.53))*gauss(yy/173)
        z[b:d,a:c]=edge*height
    return z

def skirt_face():
    w,h=WOOL_SIZE
    obj=next(p for p in parts if p.tile=='Skirt / pressed pleats')
    L,X,Y,R=gabardine(w,h)
    valleys=[q[:,i] for q in obj.charts for i in (0,-1)]
    lips=[q[:,i] for q in obj.charts for i in (7,-8)]
    waist=[q[-1] for q in obj.charts]
    inside=distance((w,h),valleys,WOOL)
    lip=distance((w,h),lips,WOOL)
    tuck=distance((w,h),waist,WOOL)
    thread,line=hemstitch(obj,w,h)
    shine=.124*gauss(lip/.59)+.046*gauss(lip/1.64)
    shade=.22*gauss(inside/12)+.105*gauss(inside/3.1)+.24*gauss(tuck/17)
    L=(np.round(42*L)+np.round(42*(shine-shade)))/42+.69*thread-.315*line
    Z=.072*thread-.046*line+.04*gauss(lip/.8)
    del inside,lip,tuck,shine,shade
    Z+=1.7*ripples(obj,w,h)
    dy,dx=np.gradient(Z)
    X-=dx*WOOL[0]
    Y-=dy*WOOL[1]
    R-=.07*thread
    return pack('343956',L,X,Y,R)

def wool_maps(a):
    a.put('Skirt / pressed pleats',14,14,*WOOL_SIZE,skirt_face(),pad=12)
    w,h=LINING_SIZE
    L,X,Y,R=gabardine(w,h)
    a.put('Skirt / inner facing',3454,14,w,h,pack('22273f',.65+.35*L,.42*X,.42*Y,.22+.85*R),pad=12)
    u,v=plane(60,90)
    path=v/90*4+.26*cos1(u/60)
    fibre=cos1(path)
    twist=cos1(u/60*12-path)
    L=.88+.187*fibre+.086*twist
    a0=pack('353b58',L,.11*twist,.19*np.sin(TAU*path),.78-.05*fibre)
    for k in range(14):
        a.put('Pleat tack %02d'%k,3460+k%7*84,3850+k//7*110,60,90,a0)
