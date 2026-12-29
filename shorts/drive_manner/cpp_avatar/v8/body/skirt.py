"""Cut, close, press and drape a single flared skirt and its lining."""
from mesh import *
from functools import lru_cache
N=14
COLS=26
# Height measured from the seam allowance just inside the waistband.
SK=[(0,78,102,-41),(12,84,105,-46),(38,99,112,-63),(86,120,121,-84),(143,137,132,-101),
    (230,157,148,-121),(400,197,178,-156),(580,239,209,-199),(672,261,224,-222)]
# Waist to hem: top and underside (y,z) for the driver's seated pose.
LAP=[(0,78,1062,102,1062,-41),(16,88,1049,111,1046,-51),
     (45,105,1039,139,1017,-72),(91,124,1039,185,969,-92),
     (130,138,1044,222,930,-94),(178,149,1046,270,889,-72),
     (245,157,1047,333,876,-1),(335,165,1054,420,871,108),
     (380,169,1057,463,871,155),(410,173,1052,491,871,190),
     (447,178,1032,522,870,237),(490,186,993,545,869,282),
     (544,198,943,569,858,316),(600,204,886,594,832,342),
     (672,207,814,618,766,346)]

@lru_cache(512)
def cross_section(d):
    return profile(SK,d),profile(LAP,d)

def weight(d,a):
    # Angular neighbours and the two levels of their pendulums (four weights at most).
    w={};u=(a*8/tau)%8;i=int(u)
    level=sstep(201,500,d)
    for sector,t in [(i,1-u+i),((i+1)%8,u-i)]:
        j=57+sector*2
        if d<200:
            s=sstep(10,149,d)
            w[j]=s*t;w[0]=w.get(0,0)+(1-s)*t
        else:
            w[j]=(1-level)*t;w[j+1]=level*t
    return w

def location(k,t):
    # The thread is pinched at the waist. Each valley fans out at a different rate.
    b=tau*k/N
    q=(.165+.049*sin(b*3+.91)+.021*cos(b*5))*(.615+.385*t)
    # The pressed darts are closer at the waist and gather into uneven fans.
    wind=.101*sin(b*3+3.5*t)+.102*cos(b*5-2.4*t)+.049*sin(2*b-2*t)
    c=k+wind+lerp(-.124,.070,t)+.131*sin(6*b+.33)*(.86-.21*t)
    return c,q

@lru_cache(1024)
def lip(d,k):
    t=d/672
    l,ql=location(k,t);r,qr=location(k+1,t)
    shoulder=.19+.075*sin(k*tau*5/N+1.01)
    lo,hi=l+ql,r-qr
    # Round off both lips with three tangent changes before the broad crest.
    off=[l,l+.29*ql,l+.64*ql,lo,lerp(lo,hi,.092),lerp(lo,hi,shoulder),
         lerp(lo,hi,.394),lerp(lo,hi,.607),lerp(lo,hi,.809),lerp(lo,hi,.921),
         hi,r-.64*qr,r-.29*qr,r]
    valley=[1,.929,.653,.351,.18,.080,.010,.013,.067,.164,.318,.668,.929,1]
    # Evaluate the same fold between the original stops, keeping the angular
    # coordinate monotonic even on the narrow side of a compressed pleat.
    samples=[]
    for i in range(13):
        a,b=off[i],off[i+1]
        slopes=[]
        for j in (i,i+1):
            if j==0 or j==13:
                slopes.append(0.)
            else:
                l=(valley[j]-valley[j-1])/(off[j]-off[j-1])
                r=(valley[j+1]-valley[j])/(off[j+1]-off[j])
                slopes.append(2*l*r/(l+r) if l*r>0 else 0.)
        mid=(valley[i]+valley[i+1])*.5+(b-a)*(slopes[0]-slopes[1])/8
        samples.extend([(tau*a/N,valley[i]),(tau*(a+b)/(2*N),mid)])
    return samples

def dart(d,k,i):
    return lip(d,k)[i]

def press_angle(d,a):
    # Ease each pressed dart out below the hip. As the hem releases, adjacent
    # sections carry different phase and amplitude through a shallow S curve.
    phase=1.02*sin(3*a+.17)+.64*cos(5*a-.47)
    wave=sin((d-409)*.0208+phase)
    return a+sstep(276,579,d)*(.036*wave+.012*sin(a*3+d*.0105))

def shape(d,a,depth,offset=0,up=0):
    (r,f,b),(rx,yf,zf,yb,zb)=cross_section(d)
    t=d/672
    width=1+(.102*sin(a*5+1.2)+.084*cos(a*3-.7))*(.57+.52*t)
    dent=(1.80+5.7*(1-exp(-max(d-6,0)/45))+.033*d+14.1*t*t)*width*depth + offset
    c,s=cos(a),sin(a)
    undulation=t**1.48*(5.1*sin(a*4+.38)+3.5*sin(7*a+t))+1.1*sin(5*a+1.25*t)
    hang=4*t*(1-t)
    undulation+=hang*(2.4*sin(3*a+6*t)+1.44*sin(6*a-3.1*t))
    phi=press_angle(d,a)
    release=sstep(294,680,d)
    # The fabric opens more at the centre front than on the bias at the side.
    span=24.6+16*s*s+4.3*(1-c)+4.8*sin(4*a)*sin(2*a+.6)+3.5*sin(7*a)
    fold=lerp(dent,span*depth+offset,release)
    billow=undulation+release*(3.6*sin(3*a+.018*d)+2.1*cos(a*6-.023*d))
    x=sin(phi)*(r-fold+billow)
    z=(f+b)/2+cos(phi)*((f-b)/2-fold+billow)
    hem=14+18*s*s+(7+4*sin(3*a+.8))*depth+4.8*sin(6*a+1.4)+2.8*cos(3*a-.8)+5*c
    y=1062-d+hem*t**2.45+up-hang*(1-depth)*(.92+4.5*sin(2*a+2.6*t))
    p=np.array([x,y,z])
    # Flatten over both knees and release the pressed folds down each side.
    stretch=sstep(40,221,d)
    k=lerp(c,np.sign(c)*abs(c)**.59,stretch)
    rise=(yf-yb)*.5;run=(zf-zb)*.5
    h=max(1,hypot(rise,run))
    relief=lerp(1.,.14+.47*abs(s)**1.45,stretch)
    deep=dent*relief
    drop=1-.976*abs(s)**3*stretch
    ps=np.array([s*(rx-deep+undulation*.72),
        (yf+yb)*.5+(rise-deep*drop*rise/h)*k-(14+33*t)*abs(s)**3*stretch,
        (zf+zb)*.5+(run-deep*drop*run/h)*k])
    ps[1]+= (6*sin(5*a)*t**2-6*exp(-(s/.25)**2)*max(0,c))*stretch+up
    # Let the two knees lift the forward folds as they reach the turn.
    knee=exp(-((d-434)/87)**2)*exp(-((abs(s)-.49)/.38)**2)*max(0,c)
    ps[1]+=knee*10.8
    ps[2]+=t**3*6*sin(3*a)+knee*14.5
    ps=lerp(p,ps,sstep(0,16,d))
    return p,ps

def add(part,d,a,depth,offset=0,up=0,ao=None):
    p,ps=shape(d,a,depth,offset,up)
    if ao is None:ao=1-(depth**.77)*(.28+.51*sstep(9,256,d))-.25*sstep(27,7,d)
    idx=part.v(p,weight(d,a),ao)
    part.morph['seatDrape'][idx]=ps-p
    return idx

def skirt():
    obj=Part('Skirt / pressed pleats','Skirt','Skirt',.40)
    rows=[];vs=[]
    stations=[0,10,22,58,100,139,174,222,302,372,415,452,490,532,570,607,640,665,670,672]
    stations=sorted(stations+[(a+b)*.5 for a,b in zip(stations,stations[1:])])
    for d in stations:
        row=[]
        for k in range(N):
            for i in range(COLS):
                a,depth=dart(d,k,i)
                row.append(add(obj,d,a,depth))
        rows.append(row);vs.append(1.-d/682)
    # The hem turns in and runs back up 6 mm. Keep a rounded edge at its fold.
    wrapped=np.array(obj.p)+np.array(list(obj.morph['seatDrape'].values()))
    around=wrapped[rows[-1]]
    down=around-wrapped[rows[-7]]
    # Retain the original contact normals at the old hem vertices. A centred
    # stencil spanning two new edges gives the same result on the finer grid.
    across=np.roll(around,-2,axis=0)-around
    inside_n=np.cross(across,down)
    inside_n/=np.linalg.norm(inside_n,axis=1,keepdims=True)
    inside_n+=np.roll(inside_n,2,axis=0)
    inside_n/=np.linalg.norm(inside_n,axis=1,keepdims=True)
    outer_rows=rows.copy()
    for q,(inset,stn) in enumerate([(1.03,-1),(1.77,-3),(1.73,-5)]):
        row=[]
        d=stations[stn]
        for j,src in enumerate(outer_rows[stn]):
            a,depth=dart(d,j//COLS,j%COLS)
            phi=press_angle(d,a)
            inside=np.array([sin(phi),0,cos(phi)])
            pad=inset*inside
            p=obj.p[src]-pad
            v=obj.v(p,obj.w[src],.66-.23*depth)
            row.append(v)
            obj.morph["seatDrape"][v]=obj.morph["seatDrape"][src]+pad+inside_n[j]*inset*.46
        rows.append(row);vs.append((8,6,0)[q]/682)
    obj.grid(rows,flip=True,vs=vs)
    obj.fabric_grid=np.asarray(rows)
    obj.drop=np.array(stations+[673,675,680])
    # A half lining follows the skirt across the lap and finishes above the hem.
    lining=Part('Skirt / inner facing','SkirtInner','Skirt',.30)
    rows=[]
    for d in [473,516,550,585,615,641,650]:
        row=[]
        for i in range(N*6):
            a=tau*i/(N*6)
            valley=1.25+.10*cos(a*14)
            p,ps=shape(d,a,valley,6)
            # Keep the lining inside even where the seated folds are flattened.
            ps-=np.array([sin(a)*3,cos(a)*2,cos(a)*6])
            v=lining.v(p,weight(d,a),.64)
            lining.morph['seatDrape'][v]=ps-p
            row.append(v)
        rows.append(row)
    lining.grid(rows)
    lining.fabric_grid=np.asarray(rows)
    for k in range(N):
        # A small bar tack anchoring both lips of each gather.
        tack=Part('Pleat tack %02d'%k,'Skirt','Skirt',.21)
        rows=[]
        for d in [22,22.9,23.8]:
            c,q=location(k,d/672)
            a=tau*c/N
            row=[]
            for x in [-2.7,-2.35,-1,1,2.35,2.7]:
                off=x/(tau*90)*tau
                row.append(add(tack,d,a+off,.074,-.92+(.14 if d!=22.9 else 0)+1.4*sstep(2.35,2.7,abs(x)),0,.79))
            rows.append(row)
        tack.grid(rows,ring=False,flip=True)

def carry_lap():
    """Lift the front cloth with the advancing knees even at half seatDrape."""
    from rig import correct,posed
    for p in parts:
        if p.tile not in ('Skirt / pressed pleats','Skirt / inner facing'):continue
        target=posed(p,'chair')
        for i,(x,y,z) in enumerate(p.p):
            front=(z-16)/hypot(x,z-16)
            pull=.223*sstep(.10,.80,front)*sstep(148,363,1062-y)
            if pull<1e-6:continue
            side=sstep(-41,41,x)
            # Three cloth weights in each sector triangle. At the midline,
            # keep only the centre chain to leave both thighs in the blend.
            anchors=p.w[i]
            if 0 in anchors:
                cloth=anchors
            else:
                ylevel=sum(v for b,v in anchors.items() if b%2==0)
                sector=1 if x>0 else 7
                amount=sum(v for b,v in anchors.items() if b in (57+2*sector,58+2*sector))
                if 57 in anchors or 58 in anchors:
                    amount*=sstep(41,89,abs(x))
                    i0,i1=57,57+2*sector
                else:
                    amount=1-amount
                    i0,i1=57+2*sector,57+2*(2 if x>0 else 6)
                j=max(0,ylevel+amount-1)
                cloth={i0:1-amount-ylevel+j,i0+1:ylevel-j,i1:amount-j,i1+1:j}
            w={k:t*(1-pull) for k,t in cloth.items()}
            w[25]=pull*side;w[49]=pull*(1-side)
            p.w[i]=wt(w)
        # Keep the same seam and fold at full flexion. Only the arc in between changes.
        correct(p,'chair','seatDrape',np.arange(len(p.p)),target)
        if p.tile=='Skirt / pressed pleats':
            # Every original row remains, including all three hem returns.
            g=p.fabric_grid
            p.retain_bounds(np.vstack((g[:-3:2,::2],g[-3:,::2])))
