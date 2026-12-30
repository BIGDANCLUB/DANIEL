"""Shared drawing edges -> rounded, interleaved sheets -> editable quad strips."""
import numpy as np
from dataclasses import dataclass
import lines as L
from curves import (smooth, sat, arc, unit, length, mix, vec, ink, depth, parse, read,
                    ray, free, top, screen, shell, normal, simplify, Pchip, Fair, lifted_path)

@dataclass
class Strip:
    name:str
    mat:str
    p:np.ndarray
    n:np.ndarray
    uv:np.ndarray
    col:np.ndarray
    flip:bool
    nu:int
    @property
    def counts(self):
        return (len(self.p)-1)*self.p.shape[1]
    def faces(self):
        n=self.p.shape[1]
        i=np.arange(self.counts)
        j=(i//n)*n+(i+1)%n
        f=np.column_stack([i,i+n,j+n,j])
        if self.flip:f=f[:,::-1]
        # Turn the underside quads by one vertex without changing winding.
        # The triangle diagonals now run in the same physical direction on
        # both sides of a thin strip, including the final tapered interval.
        if self.name not in ('Foundation','Nape'):
            back=f.reshape(-1,n,4)[:,self.nu:]
            back[:]=np.roll(back,1,axis=-1)
        return f
    def edge(self,k):
        return self.p[:,self.nu if k else 0]
    def get(self,t,u):
        # Follow actual surface points. Outside the width keep the edge tangent.
        f=np.interp(t,self.uv[:,0,1],np.arange(len(self.p)))
        i=np.minimum(f.astype(int),len(self.p)-2)
        g=u*self.nu
        j=np.clip(np.floor(g).astype(int),0,self.nu-1)
        def at(array):
            def row(k):
                return mix(array[k,j],array[k,j+1],(g-j)[:,None])
            return mix(row(i),row(i+1),(f-i)[:,None])
        return at(self.p),unit(at(self.n))

PARTS={}
TOL=.35
STROKES=[]
def lin(a,b,n=121):
    return np.linspace(a,b,n)
def soften(n):
    n=n.copy()
    n[1:-1]=.23*(n[2:]+n[:-2])+.54*n[1:-1]
    return unit(n)
def flow(name,p,n,nu,shade):
    # Lift individual roots without cutting into the existing envelope.
    group,part=name.split('.')
    side,i=part[:-1],int(part[-1])
    sgn=1 if side=='Right' else -1
    high,level,opening,bend,tip=L.RELIEF[side][i]
    split=group=='Split'
    centre=(p[:,0]+p[:,nu])*.5
    axis=unit(p[:,nu]-p[:,0])
    y=centre[:,1]
    d=arc(centre)
    crest=high*smooth((d-1)/22)*(1-smooth((d-38)/110))
    f=smooth((y-113)/154)
    relief=level*(1+.42*np.sin((y-opening)*.023+i))
    if split:relief=2.4-relief*.65
    depth=crest+f*relief
    # Preserve the shell in shadow below the long outer layers. Open the
    # edges progressively, with a different release height on each lock.
    spread=smooth((y-opening)/(564-opening))
    end=smooth((y-487)/157)
    scale=1-spread*(.32 if i in (0,2,4) else .23)
    p[:]=centre[:,None]+(p-centre[:,None])*scale[:,None,None]
    surf=unit(n[:,0]+n[:,nu])
    swing=f*(.22*bend*np.sin((y-opening)*.015)+.31*tip*spread*(1-end))
    p+=(axis*swing[:,None]+surf*depth[:,None])[:,None]
    # Keep the separated ends directly under their own parent sections.
    # Arrest lateral drift without changing the height of any terminal row.
    sub=(p[:,0]+p[:,nu])*.5
    anchor=np.array([np.interp(499,y,q) for q in sub.T])
    settle=smooth((y-467)/104)
    p+=(anchor-sub)[:,None,:]*vec([.91,0,.85])*settle[:,None,None]
    if i==0:
        # Meet the last temple row just above and behind the ear.
        join=5.8*np.exp(-((y-149)/29)**2)
        us=np.r_[lin(0,1,nu+1),lin(1,0,p.shape[1]-nu+1)[1:-1]]
        p[...,2]+=join[:,None]*(1-us)**2
    if split:
        x,dy,z=L.SECOND_TIP[side][i]
        release=smooth((y-482)/max(1,y[-1]-482))
        p+=release[:,None,None]*vec([-sgn*x*.19,dy,z*.31])
    # The fine overlap edge is shaded across the width, not painted as a line.
    u=np.linspace(0,1,nu+1)
    valley=np.maximum((1-u)**5,u**5)
    shade[:,:nu+1]*=1-(.23+.19*f[:,None])*valley
    # Let the actual surface normals modulate the wide specular band.
    front=p[:,:nu+1]
    dn=unit(np.cross(np.gradient(front,axis=1),np.gradient(front,axis=0)))
    orig=n[:,:nu+1]
    if np.median((dn*orig).sum(-1))<0:dn=-dn
    n[:,:nu+1]=unit(mix(orig,soften(dn),.34))

def save(name,p,n,nu,reverse,shade,line,inner=False):
    # UV coordinates on both sides are 0..1 across, 0..1 along mean arc length.
    if p[...,1].min()<34 and not name.startswith('Fly.'):
        # Shared, tapered parting across the cap and the roots of the bangs.
        u=screen(p,'S')[...,0]
        h=Pchip(vec(L.PART_INK)[:,0],vec(L.PART_INK)[:,1:])(u)
        loc=(np.interp(u,*vec(L.PART).T[::-1])-L.CAM['F'][0])*L.CAM['F'][2]
        dx=p[...,0]-loc
        p[...,1]+=h[...,0]*np.exp(-(dx/4.4)**2)
        shade=shade*(1-h[...,1]*np.exp(-(dx/2.1)**2))
    if name.startswith(('Drape.','Split.')):flow(name,p,n,nu,shade)
    x,y,z=np.moveaxis(p,-1,0)
    # Clearance for the moving shoulder blades including seatDrape.
    # Use one continuous field on the rear shell and the lining.
    if name.startswith(('Nape','Drape.','Split.')):
        z-=smooth((-z-22)/31)*smooth((y-215)/101)*(1-smooth((y-399)/122))*(
            6.8+6.3*smooth((np.abs(x)-62)/35))*(1-smooth((-z-78)/52))
    tol=TOL
    if name.startswith(('Shoulder.','Fly.')):tol=.105
    elif name.startswith('Trace.'):tol=.047
    elif name.startswith('Bangs.'):tol=.25
    elif name.startswith('Behind.'):tol=.16
    elif name.startswith('Temple.'):tol=.25
    elif name.startswith('Layer.'):tol=.21
    shared=name.startswith(('Shoulder.Left','Shoulder.Right'))
    ids=np.arange(len(p)) if shared else simplify(p,tol)
    if name.startswith('Bangs.'):
        # Retain the final bend when the whole taper fits within tolerance.
        ids=np.union1d(ids,[len(p)-3,len(p)-6] if name.startswith('Bangs.Middle') else [len(p)-3])
    p,n,shade=p[ids],n[ids],shade[ids]
    v=arc((p[:,0]+p[:,nu])*.5)
    v=v/v[-1]
    m=p.shape[1]-nu
    u=np.r_[lin(0,1,nu+1),lin(1,0,m+1)[1:-1]]
    uv=np.stack(np.meshgrid(u,v),-1)
    c=np.zeros_like(p)
    c[...,0]=np.clip(shade,.14,1)
    c[...,1]=line
    # Preserve the golden-step seed. From lock 148 onwards two seeds
    # can round to the same UNORM8 byte, so use the nearest free code.
    code=round(((len(PARTS)+1)*.61803398875%1)*255)
    used={round(obj.col[0,0,2]*255) for obj in PARTS.values()}
    while code in used:code=(code+1)%256
    c[...,2]=code/255
    assert name not in PARTS
    obj=Strip(name,'HairInner' if inner else 'Hair',p,n,uv,c,reverse,nu)
    PARTS[name]=obj
    return obj

def panel(name,A,B,na,nb,edge1,edge2,N,*,support=None,level=0.,ao=1.,line=.44,inner=False,
          roll=.026,thick=2.,coverage=1.,ref=None,rounding=1.,section_only=False):
    """Each row is a cubic patch from A to B, tangent to the guide shell.
    The covering lip is thin, the opposite edge rolls underneath in the valley.
    Curvature depth and overlap fade independently towards a free end."""
    na,nb=unit(na),unit(nb)
    w=B-A
    W=length(w)
    # A finite cross-section even at the very tip.
    tangent=unit(np.gradient(A+B,axis=0))
    d=unit(w)
    raw=unit(np.cross(d,tangent))
    reverse=np.median(np.sum(raw*(na+nb),axis=1))<0
    if reverse:raw=-raw
    def bend(v):
        return unit(v-tangent*(v*tangent).sum(-1,keepdims=True))
    na,nb=bend(na),bend(nb)
    h=smooth(W/7)
    left,right=edge1,edge2
    def lip(e):
        s,peak,under=e
        s=vec(s)+W*0
        overlap=(1.6 if under else .9)*smooth(W/6)*coverage
        valley=s*peak*h
        return overlap,valley*(1. if under else .42),s
    ol,vl,sl=lip(left)
    oh,vh,sr=lip(right)
    full=W+ol+oh
    A=A-d*ol[:,None]
    B=B+d*oh[:,None]
    span=B-A
    def slope(n):
        return (span*n).sum(axis=-1,keepdims=True)*n
    def evalrow(u,back):
        x=u[None,:,None]
        nn=unit(mix(na[:,None],nb[:,None],x))
        crest=4*x*(1-x)
        pos=mix(A[:,None],B[:,None],x)
        if support is None:
            pos+=rounding*x*(1-x)*(x*slope(nb)[:,None]-(1-x)*slope(na)[:,None])
        else:pos+=support(x)
        depth=(1-x)**4*vl[:,None,None]+x**4*vh[:,None,None]
        lift=(vec(level)+np.zeros(len(A)))[:,None,None]
        shape=crest*np.minimum(full*roll,1.45)[:,None,None]
        pos+=nn*(shape-depth+lift)
        if back:
            t=np.minimum(full*.165,thick)[:,None,None]*crest**.74
            pos-=nn*(t+shape)
        return pos,nn
    main,ns=evalrow(lin(0,1,N+1),False)
    # Inside follows the same surface with fewer columns. Side edges meet at
    # a knife-thin fold. No broad cylindrical roll along the overlap.
    # On the steep turn below the ear, align underside columns with the
    # outside to avoid a long internal diagonal emerging through the ridge.
    m=N if name.startswith(('Behind.','Temple.')) else max(2,(N+1)//2)
    bottom,bs=evalrow(lin(1,0,m+1)[1:-1],True)
    p=np.concatenate([main,bottom],1)
    u=lin(0,1,N+1)[None,:]
    valley=sl[:,None]*(1-u)**5+sr[:,None]*u**5
    a=ao*(1-.24*valley)*(.91+.09*smooth(arc((A+B)*.5)[:,None]/36))
    shade=np.c_[a,np.full((len(A),m-1),ao*.66)]
    # Normals follow the broad patch. Some local curvature remains at a deep cut.
    dn=unit(np.cross(np.gradient(main,axis=1),np.gradient(main,axis=0)))
    if reverse:dn=-dn
    n=unit(mix(ns,dn,(.24+.18*valley)[:,:,None]))
    n=soften(n)
    nor=np.concatenate([n,-bs],1)
    if name.startswith(('Drape.','Split.')):
        # A single continuous normal field across every upper sheet, on
        # both sides of a seam. Attenuate towards the ear and lower nape.
        X,Y,Z=np.moveaxis(main,-1,0)
        cap=unit(np.stack([X+2.5,.85*(Y-108.),.69*(Z+7.)],-1))
        alpha=smooth((183-Y)/91)*(.82+.18*smooth((71-Z)/46))
        nor[:,:N+1]=unit(mix(nor[:,:N+1],cap,alpha[...,None]))
    if section_only:return p,nor
    obj=save(name,p,nor,N,reverse,shade,line,inner)
    if ref:
        for k,e in enumerate(ref):
            if e:
                for view,txt in e:STROKES.append((view,txt,obj.edge(k),name))
    return obj

def strand(name,path,ns,width,*,N=3,ao=.88,line=.17):
    """Small free strokes and lifted filaments, with a tapered flat section."""
    tangent=unit(np.gradient(path,axis=0))
    ns=ns-tangent*(tangent*ns).sum(-1,keepdims=True)
    side=unit(np.cross(tangent,ns))
    ns=unit(np.cross(side,tangent))
    e=side*np.maximum(.032,width[:,None])*.5
    return panel(name,path-e,path+e,ns,ns,(0,0,0),(0,0,0),N,roll=.044,
                 ao=ao,line=line,thick=.49,coverage=0,rounding=0)
def edge(key,Y,first):
    _,txt,d,up=L.FRONT[key]
    return ink(txt,Y),d,up if first else 1-up
def forehead(x,y):
    """Blend the crown into a shallower section across the brow and cheeks."""
    c,r=BROW(y).T
    z=c-r*(1-np.sqrt(1-(x/84.)**2))
    p=ray(x/.68+317,y,'F')
    p[:,2]=mix(p[:,2],z,smooth((y-42)/39)) + 2.1*smooth((abs(x)-48)/16)*smooth((y-75)/26)
    return p

def profile_curve(data):
    a=vec(data)
    return Pchip(a[:,0],a[:,1:])
BROW=profile_curve(L.BROW_DEPTH)
FRONT=profile_curve(L.FRINGE)

def tip_rows(points,count):
    """Retain the existing quad budget, concentrating rows along each bend."""
    s=arc(points.mean(axis=1))
    # Keep two samples within the fine end, including its last gentle turn.
    remain=points[-1,0,1]-points[:,0,1]
    rows=[0,abs(remain-11).argmin(),abs(remain-5.6).argmin(),abs(remain-2.3).argmin(),len(s)-1]
    assert len(rows)<=count<=len(s) and np.all(np.diff(rows)>0)
    for _ in range(count-len(rows)):
        best=-1.
        for a,b in zip(rows,rows[1:]):
            if b<=a+1:continue
            u=((s[a+1:b]-s[a])/(s[b]-s[a]))[:,None,None]
            error=length(mix(points[a],points[b],u)-points[a+1:b]).max(1)
            if error.max()>best:
                best=error.max()
                j=a+1+error.argmax()
        rows.append(j)
        rows.sort()
    return np.asarray(rows)

def replace_tip(m,y,A,B,levels,j=0):
    # Reuse the H6 rings, normals and UVs above the taper, and all colour
    # attributes. Preserve V up to the join and measure the last part by arc.
    edge=mix(.13,.59,smooth((y-60)/61))
    lap=m.name=='Bangs.Lap'
    p,n=panel(m.name,A,B,normal(A),normal(B),
              (edge,0 if lap else .51,j%2),(edge,0 if lap else .51,1-j%2),2,
              level=levels,roll=.004 if lap else .036,thick=.22 if lap else .48,
              coverage=0,section_only=True)
    k=np.searchsorted(m.edge(0)[:,1],111)-1
    i=np.searchsorted(y,m.edge(0)[k,1])
    p[i:]+=(m.p[k]-p[i])*(1-smooth((y[i:]-y[i])/10))[:,None,None]
    ids=i+tip_rows(p[i:],len(m.p)-k)
    m.p[k+1:]=p[ids[1:]]
    m.n[k+1:]=n[ids[1:]]
    d=arc((m.edge(0)[k:]+m.edge(1)[k:])*.5)
    m.uv[k:,:,1]=mix(m.uv[k,:,1],1.,(d/d[-1])[:,None])

def brush_tips(side,k):
    """Slide neighbouring strips toward a common tip on the brow surface."""
    count=len(L.BANGS[side])
    start=0
    groups=L.CENTRE_TIPS if side=='Middle' else L.TIP_GROUPS[side]
    for widths,*spec in groups:
        size=len(widths)
        if side=='Middle':
            # For the softest edges a single width multiplier would pull
            # both edges inward at once. Draw the two contours separately.
            points,=spec
            end=points[-1][0]
            y=lin(96,end,217)
            left,right=profile_curve(points)(y).T
            gather=sat((right-left)/(points[1][2]-points[1][1]))
            lip=.76*gather
        else:
            end,tail,focus,flick,power=spec
            y=lin(96,end,217)
            a,b=FRONT(y)[:,k:k+2].T
            sign=-1 if side=='Left' else 1
            def rail(idx):
                f=idx/count
                sweep=sign*2.45*smooth((y-70)/45)
                return a+(b-a)*(f+sweep*f*(1-f)/count)
            left,right=rail(start),rail(start+size)
            t=sat(1-(end-y)/tail)
            gather=.966*(1-t**power)**4.52+.034*(1-t*t)
            aim=mix(left,right,focus)
            drift=-.67 if side=='Left' else .72
            turn=drift*sat((y-112)/(end-112))**1.86+flick*sat(1-(end-y)/15.)**2.31
            left,right=[mix(aim,x,gather)+turn for x in (left,right)]
            lip=1.08*gather
        u=np.r_[0,np.cumsum(widths)]/sum(widths)
        for i in range(size):
            j=start+i
            m=PARTS['Bangs.%s%02d'%(side,j)]
            ridge=L.BANGS[side][j][2]
            lo,hi=mix(left,right,u[i]),mix(left,right,u[i+1])
            # Finite, ordered cross sections even at a subpixel tip.
            centre=(lo+hi)*.5+.027*(i-.5*(size-1))*(1-gather)
            w=.044+hi-lo+lip
            if side=='Middle':
                sign=-1 if j<5 else 1
                centre=sign*np.maximum(sign*centre,.065+w*.5)
            A,B=forehead(centre-w*.5,y),forehead(centre+w*.5,y)
            levels=(ridge+.51*np.sin((y-31)*np.pi/(end-31)))*gather**.56
            replace_tip(m,y,A,B,levels,j)
        start+=size
    assert start==count

def bangs():
    # Preserve the H6 sampling along the entire guide. Simplifying a shorter
    # curve would also move its roots and change its number of rings.
    # brush_tips replaces just the free end after simplification.
    for side,k in [('Left',0),('Middle',2),('Right',4)]:
        tips=L.BANGS[side]
        for j,(end,tail,ridge) in enumerate(tips):
            y=lin(27,end,173)
            a,b=FRONT(y)[:,k:k+2].T
            step=(b-a)/len(tips)
            # Gather a few adjacent tips into a soft brush. Keep the
            # centres in their original order as the edges draw together.
            t=sat((end-y)/tail)
            pinch=smooth((y-129)/22)
            bias=L.TUFTS[side][j]-(j+.5)
            drift={'Middle':-1.43,'Left':-1.65,'Right':1.36}[side]
            bend=sat((y-124)/28)**2.9
            u=j+.5+.24*pinch*bias
            if side!='Middle':
                f=u/len(tips)
                # Shorter intervals in front projection where the surface
                # turns away make the true pitches at the temples more even.
                sweep=(-1 if side=='Left' else 1)*2.45*smooth((y-70)/45)
                u+=sweep*f*(1-f)
            x=a+step*u+drift*bend
            taper=(1-(1-t)**(2.47+.28*np.cos(2.35*j)))**1.92
            factor=1.157+.074*np.cos(j*3.6)
            if side!='Middle':
                step*=1+sweep/len(tips)*(1-2*f)
            if side=='Middle':
                # atan in the production wind field changes branch on x=0.
                # Keep each visible tapered edge on its own side of that
                # meridian. The overlap below spans the moving seam.
                transition=smooth((y-65)/34)
                pitch=-a/5 if j<5 else b/7
                s=(j-4.5)*pitch
                turn,curl,shape=L.BRUSH[j]
                s+=turn*sat((y-116)/35)**2.43+.19*pinch*bias*pitch
                x=mix(x,s,transition)
                step=mix(step,pitch,transition)
                # A soft, slightly offset arc through the last few mm
                # avoids the evenly spaced teeth of a straight taper.
                last=sat((y-130)/(end-130))
                x+=curl*(last**4.1-last*.41)
                if j==5:x+=.75*smooth((y-120)/15)
                if j in (1,2,8,9):x+=.30*(1 if j in (1,8) else -1)*last**1.5
                taper=(1-(1-t)**shape)**2.48
            w=np.maximum(.043,step*factor*taper)
            if side=='Middle' and j in (4,5):
                sign=-1 if j==4 else 1
                x=mix(x,sign*np.maximum(sign*x,.12),transition)
                w=mix(w,np.minimum(w,np.maximum(.043,2*abs(x)-.12)),transition)
            A,B=forehead(x-w*.5,y),forehead(x+w*.5,y)
            edge=mix(.13,.59,smooth((y-60)/61))
            raised=smooth((y-31)/35)
            lift=raised*(ridge+.51*np.sin((y-31)*np.pi/(end-31)))
            panel('Bangs.%s%02d'%(side,j),A,B,normal(A),normal(B),
                  (edge,.51,j%2),(edge,.51,1-j%2),2,
                  level=lift,roll=.036,thick=.48,line=.16,coverage=0)
        # Keep all the upper rings of the H6 drawing.
        brush_tips(side,k)
    # The two bordering edges share a recessed strip of the brow profile.
    y=lin(66,148.8)
    w=4.28*smooth((y-66)/19)*smooth((148.8-y)/13.4)+.025
    x=-.22-1.29*sat((y-124)/25)**3.45
    a,b=forehead(x-w,y),forehead(x+w,y)
    panel('Bangs.Lap',a,b,normal(a),normal(b),(0,0,0),(0,0,0),2,
          level=-.22,thick=.22,roll=.004,coverage=0,line=.08)
    y=lin(96,L.LAP_TIP[-1][0],193)
    a,b=profile_curve(L.LAP_TIP)(y).T
    replace_tip(PARTS['Bangs.Lap'],y,forehead(a-.025,y),forehead(b+.025,y),-.22)
    for side,(outer,centre) in [('Left',(1,2)),('Right',(4,3))]:
        for j,(f,end,w) in enumerate(L.TRACES[side]):
            y=lin(74,end)
            t=lin(0,1)
            u,v=FRONT(y)[:,[outer,centre]].T
            x=mix(u,v,f*smooth((t-.08)/.63))+(1 if side=="Left" else -1)*1.76*np.sin(np.pi*t)**2
            x+=(-1.73 if side=="Left" else 1.31)*t**5
            p=forehead(x,y)
            n=normal(p)
            p+=n*(.16-.94*(1-smooth(t/.4)))[:,None]
            width=w*smooth(t/.36)*(1-t**3.19)
            strand('Trace.%s%d'%(side,j),p,n,width,N=2,ao=.95,line=.07)

def fringe():
    bangs()
    for side,sgn in [('Left',-1),('Right',1)]:
        key,end,txt,s=L.CHEEK[side]
        base=L.FRONT[key][0]
        guide=vec(L.FRAME_DEPTH[side])
        profile=Pchip(guide[:,0],guide[:,1:])
        def lower(txt,k):
            p=vec([v[:2] for v in parse(txt)])
            y=p[:,1]
            q=read(txt,'F',sgn)
            # A second support patch hugs the cheek where it leaves the full cap.
            face_z=(L.CAM['S'][0]-profile(y)[:,k])*L.CAM['S'][2]
            front=np.column_stack([.68*(p[:,0]-317),q[:,1],face_z])
            f=smooth((y-74)/70) if k==0 else smooth((y-121)/94)
            return mix(q,front,f[:,None])
        inside=lower(base+' '+end,1)
        outside=lower(txt,0)
        a,b=Fair(inside,.87),Fair(outside,.87)
        # Keep a shared section from the temple to the
        # collar. Interpolate each strip by height, including the four tips.
        data=vec(L.SHOULDERS[side])
        section=profile_curve(data)
        bounds,hair_width,gap,tips=L.SIDE_SECTIONS[side]
        t=lin(0,.82,32)
        A,B=a(t),b(t)
        NA,NB=normal(A),normal(B)
        span=B-A
        sa=(span*NA).sum(1)[:,None]*NA
        sb=(span*NB).sum(1)[:,None]*NB
        start=max(tips)-48
        shared=mix(A[:,1],B[:,1],.5)
        shared+=(156-shared[-1])*smooth((t-.56)/.26)
        shared=np.r_[shared,lin(156,start,20)[1:]]
        def frame(y):
            # Fair the turn at the side of the neck. Its curvature must
            # also read as a single arc on the far side in three-quarter view.
            radius=10.5*smooth((y-185)/53)*(1-smooth((y-275)/34))
            q=section(y)*.40
            for d,wgt in [(1.,.24),(2.,.06)]:
                q+=wgt*(section(y+d*radius)+section(y-d*radius))
            x,z,w,deg=q.T
            r=np.deg2rad(deg)
            axis=np.stack([sgn*np.cos(r),r*0,-np.sin(r)],1)
            norm=np.stack([sgn*np.sin(r),r*0,np.cos(r)],1)
            return np.stack([sgn*x,y,z],1),axis,norm,w
        def rail(k):
            u=k[:,None]
            # At the left piping the centre settles into the hollow next
            # to the raised trim while the two lips still clear its edges.
            crown=4*u*(1-u)
            relief=.036*W[:,None]*crown
            if side=='Left':
                relief-=1.21*np.exp(-((height[:,None]-310)/11)**2)*crown**4
            p=centre+axis*((u-.5)*W[:,None])+norm*relief
            n=unit(norm+axis*(.26*(u-.5)))
            root=k[0]
            p0=mix(A,B,root)+root*(1-root)*(root*sb-(1-root)*sa)
            if side=='Left':
                p0[:,0]-=2.45*root**3*np.exp(-((p0[:,1]-111)/32.)**2)
            f=blend[:len(t),None]
            p[:len(t)]=mix(p0,p[:len(t)],f)
            n[:len(t)]=unit(mix(mix(NA,NB,root),n[:len(t)],f))
            return p,n
        tracks=[]
        for i,(lo,hi) in enumerate(zip(bounds,bounds[1:])):
            height=np.r_[shared,lin(start,tips[i],9)[1:]]
            fy=height/.68+9
            centre,axis,norm,W=frame(height)
            blend=smooth((height-92)/60)
            # The comb stays parallel. Only the width converges at each end.
            fade=sat((height-start)/(tips[i]-start))**1.47
            mid=(lo+hi)*.5
            p,pn=rail(mix(max(0,lo-.021),mid-.0026,fade))
            q,qn=rail(mix(min(1,hi+.021),mid+.0026,fade))
            valley=mix(.16,.78,blend)
            e1=edge(key,fy,side=='Right') if i==0 else (valley,.63,i%2)
            e2=(ink(s,fy),1.1,0) if i==3 else (valley,.63,1-i%2)
            ref=([('F',base+' '+end)] if i==0 else None,[('F',txt)] if i==3 else None)
            obj=panel('Shoulder.'+side+str(i),p,q,pn,qn,e1,e2,3,
                      level=(.48+.19*(i%2))*smooth(height/37)*(1-blend)+
                            (.14,.33,.05,.26)[i]*blend*(1-fade),
                      roll=.055,thick=.75,ao=[.87,1.,.92,.85][i],line=.2,
                      coverage=.83*(1-blend),ref=ref)
            tracks.append(obj)
        # Identical V on the shared section keeps vertex motion coherent.
        v=arc(.5*(tracks[0].edge(0)+tracks[-1].edge(1)))
        split=len(shared)-1
        longest=tracks[np.argmax(tips)]
        full=arc(.5*(longest.edge(0)+longest.edge(1)))
        ratio=full[split]/full[-1]
        for obj in tracks:
            u=arc(.5*(obj.edge(0)+obj.edge(1)))
            s=ratio
            obj.uv[:split,:,1]=(s*v[:split]/v[split])[:,None]
            obj.uv[split:,:,1]=mix(s,1.,(u[split:]-u[split])/(u[-1]-u[split]))[:,None]
        # One fine companion follows the last track, including its taper.
        y=lin(116,tips[-1]-2)
        c,u,n,w=frame(y)
        fade=sat((y-start)/(tips[-1]-start))**1.47
        dist=w*(.5-(1-bounds[-2])*.5*fade)+mix(-3.,gap,smooth((y-116)/42))
        p=c+u*dist[:,None]
        w=hair_width*smooth((y-116)/41)*(1-lin(0,1)**3.6)
        strand('Shoulder.Fine.'+side,p,n,w,N=2,ao=.87,line=.075)

def behind_ear(side,sgn):
    # Bury the ends in the side drape. The front edge comes down behind
    # the pendant and covers the bottom of the face surface in profile.
    data=vec(L.BEHIND)
    y=lin(data[0,0],data[-1,0])
    x,front,back=Pchip(data[:,0],data[:,1:])(y).T
    def rail(k):
        z=mix(front,back,k)
        across=back-front
        rise=7.6*smooth((y-158)/46)*(1-smooth((y-250)/55))
        xx=x+(.36*k+.048*4*k*(1-k))*(-across)+rise*k
        p=np.stack([sgn*xx,y,z],1)
        n=unit(np.stack([y*0+sgn,y*0,y*0+.36+.19*(1-2*k)+rise/np.maximum(8,-across)],1))
        return p,n
    for i,(lo,hi) in enumerate([(0,.353),(.28,.758),(.682,1.)]):
        a,na=rail(lo)
        b,nb=rail(hi)
        panel('Behind.'+side+str(i),a,b,na,nb,(.35,.87,1),(.49,1.2,0),
              4,ao=.84+i*.04,line=.2,roll=.04,thick=1.52,coverage=.81)

    # An inset layer behind the earring overlaps the outer lock in profile.
    data=vec(L.UNDER_EAR)
    y=lin(data[0,0],data[-1,0])
    x,a,b=Pchip(data[:,0],data[:,1:])(y).T
    def inner(k):
        z=mix(a,b,k)
        slope=smooth((-z-16)/20)
        p=np.stack([sgn*(x+13*k*slope),y,z],1)
        n=unit(np.stack([y*0+sgn,y*0,.57*slope],1))
        return p,n
    for i,(lo,hi) in enumerate([(0,.47),(.43,1.)]):
        a0,n0=inner(lo)
        a1,n1=inner(hi)
        panel('Behind.Inset.'+side+str(i),a0,a1,n0,n1,(.53,.6,0),(.44,.6,1),
              4,ao=.72,line=.16,roll=.014,thick=.95,coverage=.36)

def side_of_head(p):
    # The temple follows the skull more closely than the outer curtain.
    x,y,z=p.T
    return unit(np.stack([x,(y-111)*.69,(z+8)*.78],-1))
def temple(txt,sign):
    u,v=vec(parse(txt)).T
    z=(L.CAM['S'][0]-u)*L.CAM['S'][2]
    y=depth(v,'S')
    # The contour at the ear falls from the full shell towards the hairline.
    cx,cz,r,f,b=shell(y)
    r0=vec([29,53,67,77,80,78,74,69,58,48])
    radius=np.interp(y,[17,40,56,81,110,129,148,169,194,211],r0)
    skull=radius*np.sqrt(np.maximum(.12,1.-((z+1)/105)**2))+3.9+3.85*smooth((z-2)/25)
    outer=cx*sign+r*np.sqrt(np.maximum(.03,1.-((z-cz)/np.where(z>cz,f,b))**2))
    x=mix(skull,outer-3,smooth((-z-14)/37))
    return np.stack([x*sign,y,z],-1)

def temple_panels(side,sgn,guide):
    strokes=L.TEMPLES[side]
    t=lin(0,1)
    # The projection on the side drawing is monotone until the ear. Match
    # rows by depth here, not by relative arc length of the four boundaries.
    edge_txt,division=L.HAIRLINE[side]
    tt=lin(0,.61,701)
    q=guide(tt)
    x=screen(q,'S')[:,0]
    te=np.interp(788,x,tt)
    edge0=L.ROOT_SLANT[side][-1]
    upper=guide((edge0+(1-edge0)*t)*te)
    cheek=PARTS['Shoulder.'+side+'3']
    # Reparameterise the temporal fan on just the upper part of the new lock.
    reach0=114 if sgn<0 else 116
    ratio=np.interp(reach0,cheek.edge(1)[:,1],cheek.uv[:,0,1])/L.BEGIN[side][0]
    rails=[]
    for i,k in enumerate(division[:-1]):
        reach=L.BEGIN[side][i]
        a0=cheek.get(np.array([ratio*reach]),np.ones(1))[0][0]
        start=L.ROOT_SLANT[side][i]
        cap=guide((start+(1.-start)*t)*te)
        # Fan the lines out of the deep edge of the fringe. They meet the
        # same long panel before the ear rather than ending on the surface.
        root=screen(a0,'S')[0]
        u=lin(root,788)
        src=[]
        for txt in [edge_txt,*L.ARCH[side][1:]]:
            f=Fair(temple(txt,sgn),.57)
            src.append(f(np.interp(u,screen(f(t),'S')[:,0],t)))
        v=k*3
        j=int(v)
        src.append(cap)
        low=mix(src[j],src[j+1],v-j)
        xyz=mix(src[0],cap,k)
        p=low.copy()
        p[:,1]=mix(low[:,1],xyz[:,1],.13+.45*k)
        p[:,0]=mix(low[:,0],cap[:,0],smooth((u-732)/22)*(.04+.83*k))
        p[:,2]=mix((762-u)*1.613,cap[:,2],k*.58)
        p+=(a0-p[0]-vec([sgn*1.4,0,-1.25]))*(1-smooth(t/.55))[:,None]
        # Keep the separation regular as the band turns behind the ear.
        p=mix(p,xyz,smooth((u-772)/15)[:,None])
        p[:,0]-=sgn*.65*(1-k)*smooth((u-780)/7)
        p[:,2]+=2.8*smooth((u-774)/13)*(1-.63*k)
        p[:,0]+=sgn*(4.1-3.3*k)*np.exp(-((u-748.)/14.)**2)*smooth(t*14)
        rails.append(Fair(p[::10],.94)(t))
    # Follow the hidden section of the temple from the crown. The first
    # fan of rows sits below the outside edge of the fringe, the last meets
    # the exposed section at its measured cheek tangent.
    t0,rg,inside=L.BURY[side]
    r=lin(0,1,51)
    crest=guide((rg+(edge0-rg)*r)*te)
    rails.append(np.vstack([crest[:-1],upper]))
    r=np.r_[lin(0,1,51)[:-1],1.+t]
    border=cheek.get(ratio*mix(t0,L.BEGIN[side][0],sat(r)),np.ones_like(r))[0]
    border-=side_of_head(border)*inside
    bottom=np.vstack([border[:50],rails[0]])
    # Interpolate on a plane perpendicular to the flow at the roots.
    # A depth difference in the covered section keeps all rows in order.
    crown_edge=rails[-1]
    z0=crown_edge[:,2]+4.7+10.2*smooth(r)
    bottom[:,2]+=10.5*np.exp(-((r-.83)/.175)**2)
    bottom[:,2]=mix(z0,bottom[:,2],smooth((r-.41)/.79))
    bottom[:,1]=mix(crown_edge[:,1]+6.+29.*r,bottom[:,1],smooth((r-.39)/.54))
    for i,k in enumerate(division[:-1]):
        orig=np.vstack([np.repeat(rails[i][:1],50,axis=0),rails[i]])
        fan=mix(bottom,crown_edge,k)
        # The section from temple to fringe wraps over the skull. Correct
        # for the distance between the chord and the rounded support.
        sag=length(bottom-crown_edge)**2/206.*k*(1-k)*smooth((r-.52)/.41)
        fan[:,0]-=sgn*(1-k)*10.8*smooth((r-.12)/.28)*(1.-smooth((r-.49)/.29))
        sag-=3.48*(1-k)*np.exp(-((r-.86)/.29)**2)
        fan+=side_of_head(fan)*sag[:,None]
        xyz=mix(fan,orig,smooth((r-1.01)/.3)[:,None])
        rails[i]=Fair(xyz[::5],.38)(lin(0,1,len(r)))
    rails[-1]=Fair(crown_edge[::5],.18)(lin(0,1,len(r)))
    u=screen(rails[0],'S')[:,0]
    # Keep the buried end behind the ear even at full tip movement.
    for k,p in zip(division,rails):
        p[:,2]-=1.53*k*smooth((u-761.)/20.)

    for i,s in enumerate(L.TUCK_INK):
        a,b=rails[i:i+2]
        sa=ink(s,screen(a,'S')[:,1])
        sb=ink(L.TUCK_INK[i+1] if i<6 else L.FALL[side][0][2],screen(b,'S')[:,1])
        ref=[('S',strokes[j][0]) for j,k in enumerate([0,3,5]) if i==k and sgn>0]
        panel('Temple.'+side+str(i),a,b,side_of_head(a),side_of_head(b),
              (sa,1.87,0),(sb,1.9,1),3,level=-.34-.41*(i/6)**3,ao=.71+.021*i,line=.17,
              coverage=.83-.58*smooth((u-769)/16),rounding=.55,ref=(ref,None))
    behind_ear(side,sgn)

def crown(data,sgn,i):
    face,rear,_,_,_=data
    p=read(face,'F',sgn)
    # Resolve the grazing rays on the crown using the plan view as they
    # rotate past the parting. Each side has its own traced control polygon.
    for j,(x,y,w) in enumerate(parse(face)):
        q=top(x,w)
        f=smooth((27-p[j,1])/22)
        p[j]=mix(p[j],q,f)
    p[0]=top(*L.PART[i])
    p[0,0]+=sgn*(.51 if i==5 else -.27 if i<5 else 0.)
    b=read(rear,'B',sgn,True)
    if i<=3:
        # Correct the round section with the measured back/side section.
        # The hair flattens behind the ears and again at the shoulder blades.
        q=vec(parse(rear))
        wall=vec(L.WALL)
        w=Pchip(wall[:,0],wall[:,1:])(b[:,1])
        target=np.stack([(1252.5-q[:,0])*1.638,(762.-q[:,2])*1.613],1)
        b[:,[0,2]]=mix(b[:,[0,2]],target,w)

    return Fair(np.vstack([p,b]))
def ending(tip):
    u,v,w=tip
    return vec([(L.CAM['B'][0]-u)*L.CAM['B'][2],depth(v,'B'),(L.CAM['S'][0]-w)*L.CAM['S'][2]])
def descend(curve,y):
    t=lin(0,1,601)
    p=curve(t)
    i=np.argmax(p[:,1]>100)
    join=np.interp(175,p[i:,1],t[i:])
    return curve(np.where(y<175,join*y/175,np.interp(y,p[i:,1],t[i:])))

def drape(side,sgn,middle):
    data=L.FALL[side]+[L.FALL['Middle']]
    rails=[crown(d,sgn,i) for i,d in enumerate(data[:-1])]+[middle]
    temple_panels(side,sgn,rails[0])
    Y=np.r_[lin(0,190,118),lin(190,depth(327,'B'),79)[1:]]
    rows=[descend(q,Y) for q in rails]
    for i,(tip,forks,ncols) in enumerate(L.ENDS[side]):
        name='Drape.'+side+str(i)
        a,b=rows[i:i+2]
        na,nb=normal(a),normal(b)
        tail=ending(tip)
        last=depth(327,'B')
        # Taper the last section toward the drawn tip. The final alignment
        # with the parent is applied once per main section by flow().
        t=lin(0,1,65)[1:]
        def terminal(p,goal):
            vel=(p[-1]-p[-6])/(p[-1,1]-p[-6,1])*vec([.18,1,.23])
            h=(goal[1]-p[-1,1])*t
            m=p[-1]+vel*h[:,None]
            shift=goal-(p[-1]+vel*(goal[1]-p[-1,1]))
            m+=t[:,None]**(2.14*L.OPEN[side][i]/.2)*shift
            return np.vstack([p,m])
        off=unit(b[-1]-a[-1])*.072
        A=terminal(a,tail-off)
        B=terminal(b,tail+off)
        NA=np.vstack([na,mix(na[-1],unit(na[-1]+nb[-1]),t[:,None])])
        NB=np.vstack([nb,mix(nb[-1],unit(na[-1]+nb[-1]),t[:,None])])
        e=[]
        ref=[]
        for k,q in enumerate([A,B]):
            front,rear,s,peak,under=data[i+k]
            val=ink(s,screen(q,'B')[:,1])
            if i+k==6:under=sgn>0
            e.append((val,peak,under if k==0 else 1-under))
            f=[('B',rear)]
            if i+k<3 and sgn>0:f.append(('S',rear))
            if i+k<2:f.append(('F',front))
            ref.append(f)
        level=.32*np.sin((i+1)*4.39)*smooth(A[:,1]/40)
        coverage=(1.-smooth((A[:,1]-last-22)/52))*smooth((arc(A)+1.7)/13.)
        cut=None
        if (side,i) in L.GROOVE:
            pixels,strength=L.GROOVE[side,i]
            bx=screen(A,'B')
            by=screen(B,'B')
            u,v=vec(parse(pixels)).T
            # A second drawing ray determines the split along this section.
            k=np.interp(bx[:,1],v,u)-bx[:,0]
            ratio=sat(k/np.where(np.abs(by[:,0]-bx[:,0])>.01,by[:,0]-bx[:,0],.01))
            ratio=np.clip(ratio,.23,.78)
            ratio=mix(.46,ratio,smooth((bx[:,1]-v[0]+21)/40)*(1-smooth((bx[:,1]-324)/39)))
            kernel=np.hanning(23)
            cut=np.convolve(np.pad(ratio,11,mode='edge'),kernel/kernel.sum(),'valid')
            k=cut[:,None]
            span=B-A
            C=mix(A,B,k)+k*(1-k)*(k*(span*NB).sum(1)[:,None]*NB-(1-k)*(span*NA).sum(1)[:,None]*NA)
            cn=unit(mix(NA,NB,k))
            valley=ink(strength,bx[:,1])
            e0=(valley,3.02,0)
            e1=(valley,3.02,1)
            n=5 if i==3 else 4
            obj=panel(name,A,C,NA,cn,e[0],e0,n,level=level,roll=.026,
                      thick=2.7,ao=.99,coverage=coverage,ref=(ref[0],[('B',pixels)]))
            extra=panel('Split.'+side+str(i),C,B,cn,NB,e1,e[1],n,level=level-.057*smooth((A[:,1]-last-46)/48)-(.062+.026*sgn)*(1.-smooth(arc(A)/18.)),
                        roll=.024,thick=2.55,ao=.91,coverage=coverage,ref=(None,ref[1]))
        else:
            obj=panel(name,A,B,NA,NB,*e,ncols-3,level=level,roll=.023,
                      thick=3.2,ao=.96,coverage=coverage,ref=ref)
        for j,(u,v,w,dv) in enumerate(forks):
            goal=ending((u,v,w))
            # Draw the roots on the parent before the release, then continue
            # its tangent. These branches have their own length and width.
            f=(j+.72)/(len(forks)+.38)
            y0=depth(v-dv,'B')
            parent=obj
            if cut is not None:
                frac=cut[len(Y)-1]
                if f>=frac:
                    parent=extra
                    f=(f-frac)/(1-frac)
                else:f/=frac
            V=parent.uv[:,0,1]
            root=np.interp(y0,parent.p[:,0,1],V)
            t=lin(0,1)
            c,cn=parent.get(np.minimum(.998,root+(1-root)*t),np.full_like(t,f))
            u0=c[0]
            delta=goal-u0
            run=delta[1]*t
            p=u0+np.stack([0.*run,run,0.*run],1)
            # Retain a little of the initial tangent. It fades before the
            # last third, so individual points fall parallel at the hem.
            vel=(c[10]-c[0])/max(1.,c[10,1]-c[0,1])
            sideways=(delta*.14+np.clip(vel*delta[1],-4,4)*.31)*vec([1.,0.,1.])
            p+=sideways*smooth(t/.82)[:,None]
            p+=cn*(2.1*smooth(t/.53)-.81*(1-t)**6)[:,None]
            width=L.FORK_WIDTH[side][i][j]
            w=width*(.035+smooth(t*3.7))*(1-t**(1.48+.071*width))
            # Start well inside the parent, at the nape. The exposed end
            # then has almost the same V (and sway) as the hair underneath.
            y_begin=np.interp(187,parent.p[:,0,1],V)
            uv=lin(y_begin,root,23)[:-1]
            g,n=parent.get(uv,np.full_like(uv,f))
            g-=n*(.81+2.1*smooth((root-uv)/.12))[:,None]
            p=np.vstack([g,p])
            cn=np.vstack([n,cn])
            w=np.r_[np.full(len(g),w[0]),w]
            strand('End.'+side+str(i)+'.'+str(j),p,cn,w,
                   N=3,ao=.85+.08*(j%2),line=.27)

def layers():
    t=lin(0,1)
    for side in ('Left','Right'):
        for j,(i,start,end,a,b,width,lift,sweep) in enumerate(L.OVERLAY[side]):
            obj=PARTS['Drape.'+side+str(i)]
            phase=((j+1)*.37+(.43 if side=='Right' else 0))%1
            p,n=lifted_path(obj,t,start,end,a,b,.62*lift,.17*sweep,phase,False)
            w=width*smooth(t*3.6)*(1-t**(1.68+.84*phase))
            strand('Layer.'+side+str(j),p,n,w,N=4 if width>=5 else 3,
                   ao=.84+.13*phase,line=.18 if width<5 else .26)
        for j,(key,start,span,a,b,width,lift,sweep) in enumerate(L.FLY[side]):
            parent='Drape.'+side+key[1:]
            obj=PARTS[parent]
            run=arc((obj.edge(0)+obj.edge(1))*.5)[-1]
            end=min(.994,start+span/run)
            phase=((j+2)*.39+(.44 if side=='Right' else 0))%1
            if j<11:
                lift*=.67 if j%3!=2 else .85
                width*=.8
            # Half remain close to the underlying surface, the others
            # lift a few millimetres into the silhouette.
            lift*=.19 if j%2 else .72
            p,n=lifted_path(obj,t,start,end,a,b,lift,sweep*.33,phase,True)
            # The pole stays rounded even where a loose hair arches over it.
            p[:,1]+=.63*np.logaddexp(0.,(.12-p[:,1])/.63)
            envelope=np.sin(np.pi*t)**(.87+.44*phase)*(1+.33*(1-2*t))
            w=width*envelope/envelope.max()
            strand('Fly.%02d.%s'%(j,parent),p,n,w,N=2,ao=.89+.09*phase,line=.055)

def under():
    # One continuous visible inner surface over the nape and shoulder blades.
    t=lin(0,1,162)
    arr=vec(L.LINING)
    y=mix(arr[0,0],arr[-1,0],t)
    width,edge,back=Pchip(arr[:,0],arr[:,1:])(y).T
    a=lin(-1,1,L.LINING_COLS+1)[None,:]
    w=width[:,None]
    x=w*np.sin(a*1.46)
    z=mix(edge[:,None],back[:,None],np.cos(a*1.46))
    release=smooth((t[:,None]-.665)/.335)
    y=y[:,None]+release*(vec(L.LINING_HEM)-arr[-1,0])
    z-=9*release
    p=np.stack([x,y,z],-1)
    n=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
    b=p[:,1:-1][:,::-1]-n[:,1:-1][:,::-1]*2.1
    p=np.concatenate([p,b],1)
    ns=np.concatenate([n,-n[:,1:-1][:,::-1]],1)
    save('Nape',p,ns,L.LINING_COLS,False,np.full(p.shape[:2],.69),.24,True)
    # Subsurface at the crown and the two temple transitions. Radially
    # shrink the *continuous* shell, so openings never expose the scalp.
    a=lin(-np.pi,np.pi,27)[None,:]
    end=88+48*smooth((np.abs(a)-.52)/.89)+72*smooth((np.abs(a)-1.92)/.76)
    y=.08+end*(1.-np.cos(t[:,None]*np.pi/2))
    cx,cz,r,f,b=shell(y)
    x=cx+r*np.sin(a)
    z=cz+np.where(np.cos(a)>0,f,b)*np.cos(a)
    p=np.stack([x,y,z],-1)
    ns=normal(p)
    p-=ns*(4.7*smooth((y-40)/30)*(1-smooth((abs(a)-.65)/.24))+3.75+1.4*smooth(y/28)+20*smooth((y-15)/52)*smooth((abs(a)-.62)/.39)*(1-smooth((abs(a)-1.67)/.52)))[:,:,None]
    # A closed 360-degree band with the texture seam on the back.
    p=p[:,:-1]
    ns=ns[:,:-1]
    save('Foundation',p,ns,13,False,np.full(p.shape[:2],.6),.12,True)

def make():
    PARTS.clear()
    STROKES.clear()
    Fair.maximum=0.
    fringe()
    middle=crown(L.FALL['Middle'],1,6)
    drape('Left',-1,middle)
    drape('Right',1,middle)
    layers()
    under()
    t=lin(0,1)
    A,B=[Fair(free(edge),.14)(t) for edge in L.START]
    panel('Parting',A,B,normal(A),normal(B),(.29,1.9,1),(.27,1.9,1),
          5,level=-1.94,roll=.03,thick=1.3,line=.03,coverage=0,ao=.39,inner=True)
    origin=min(m.p[...,1].min() for m in PARTS.values())
    for m in PARTS.values():
        m.p[...,1]-=origin
        # Tuck the rear surface in gently at the nape, including the lining
        # and the buried portions of each strand. Clear the shoulder strap.
        x,h,z=np.moveaxis(m.p,-1,0)
        zone=smooth((-z-17)/24)*smooth((np.abs(x)-69)/30)
        x-=np.sign(x)*11.5*zone*smooth((h-146)/80)*(1-smooth((h-258)/83))
    return PARTS
if __name__=='__main__':
    import collections
    g=collections.defaultdict(list)
    for p in make().values():
        g[p.name.split('.')[0]].append(p.counts)
        if length(p.p).max()>850:print('overshoot',p.name)
    print('max',Fair.maximum)
    for name,ns in g.items():print(name,len(ns),sum(ns),min(ns),max(ns))
    print('Total',len(PARTS),sum(z.counts for z in PARTS.values()))
