"""Loop UVs for the .blend and identical seam splits for the indexed glTF draw calls."""
from mesh import *
from collections import defaultdict

def face_charts(m):
    strips={}
    for i,loop in enumerate(m.topology.values()):
        n=len(loop[0])
        for j,row in enumerate(loop[RIM:]):
            for k,vid in enumerate(row):
                strips[vid]=[.032+.928*k/n,.738+i*.012+j*.008/RETURN]
    for f in m.f:
        if len(f)==3:
            ps=m.p[list(f)]
            top=ps[0,1]<100
            uv=(ps[:,[0,2]]-(0,-16 if top else 104.1))*(.002 if top else .012)
            uv+=[.815 if top else .92,.87]
            yield uv
        elif all(idx in strips for idx in f):
            uv=np.array([strips[idx] for idx in f])
            if np.ptp(uv[:,0])>.75:uv[uv[:,0]<.1,0]+=.928
            yield uv
        else:
            uv=m.uv[list(f)]
            if max(uv[:,0])>.67:
                mask=uv[:,0]<.66
                uv[mask,0]=np.where(uv[mask,0]<.33,.975,.675)
            yield uv

def wrap(a,axis,loop=1.):
    if np.ptp(a[:,axis])>.5*loop:
        a[a[:,axis]<loop*.5,axis]+=loop
def regular(m):
    nm=m.name
    for f in m.f:
        uv=m.uv[list(f)].copy()
        if nm=='Neck':wrap(uv,0,.47)
        if nm.startswith('Ear.'):
            if np.ptp(uv[:,0])>.05:uv[uv[:,0]>.644,0]-=.078
        if nm=='Crown lining':
            if len(f)==4:wrap(uv,0)
            else:
                uv[np.argmax([m.p[i,1]<10 for i in f])]=[.5,0]
                cap=np.argmin([m.p[i,1] for i in f])
                rim=np.delete(uv,cap,axis=0)
                wrap(rim,0)
                uv[:]=np.insert(rim,cap,[rim[:,0].mean(),0],axis=0)
            uv[:,1]=.003+.997*uv[:,1]
            if len(f)==3:uv[cap,1]=0.
        elif m.mat.startswith('Hair'):
            if len(f)==3:
                j=0 if m.flip else 2
                # Top cap: third index is the pole. Bottom cap: second index is the pole.
                if uv[0,1]>.5:j=1
                uv[j,1]=.001 if uv[j,1]==0 else .999
        if nm.startswith('Spark.'):uv=.42*uv+(.555,.29)
        if nm.startswith('Dew.'):uv=.48*uv+(.015,.26)
        if nm.startswith('White.'):uv[:,1]=.025+.864*(uv[:,1]*45+5)/53.
        yield uv

def rolled(m):
    # Stroke, crown of a tooth, spherical stud, ring, and bezel.
    nm=m.name
    both=nm.startswith(('Link','Bezel'))
    lathe=nm.startswith(('Stud','Cabochon','Pin','Prong','Setting','Tongue'))
    idx=int(nm.split('.')[-1]) if nm.startswith('Incisor') else 0
    degree=np.bincount(np.concatenate(m.f))
    for f in m.f:
        uv=m.uv[list(f)].copy()
        if nm.startswith('Incisor'):uv[:,0]=uv[:,0]*8-idx
        if lathe:uv=uv[:,::-1]
        if len(f)==3:
            pole=np.argmax(degree[list(f)]) if max(degree[list(f)])>4 else None
            # Pole is the vertex not belonging to a body quad, also on four-sided stems.
            for i,vid in enumerate(f):
                if vid in m.poles:pole=i
            assert pole is not None
            rest=np.delete(uv,pole,axis=0)
            wrap(rest,1)
            side=1. if rest[0,0]>.5 else 0.
            rest[:,0]=rest[:,0]*.9375+.03125
            uv=np.insert(rest,pole,[side,rest[:,1].mean()],axis=0)
        else:
            wrap(uv,1)
            if both:wrap(uv,0)
            else:uv[:,0]=uv[:,0]*.9375+.03125
        yield uv

def facets(m):
    # Each cut has an independent chart. The table and pavilion meet along an
    # unbroken girdle, so hard shading does not split the editable mesh.
    for i,face in enumerate(m.f):
        j,k=i%8,i//8
        patch=np.array([[0.,0.],[0.,1.],[1.,1.],[1.,0.]] if len(face)==4 else [[0.,0.],[1.,0.],[.5,1.]])
        yield ((patch*.88+.06+[j,k])/[8,6])

def layout():
    stacks=defaultdict(list)
    for m in PARTS:
        if m.name=='Face':
            m.charts=list(face_charts(m))
        elif m.mat in ('Lash','LidLine','Metal','Gem','Brow','Teeth','Tongue') or m.name.startswith('Tear film'):
            stacks[m.mat].append(m)
        else:
            m.charts=list(regular(m))
    for mat,objects in stacks.items():
        cols=math.ceil(math.sqrt(len(objects)))
        rows=math.ceil(len(objects)/cols)
        for i,m in enumerate(objects):
            m.poles=set(range(len(m.p)))-{k for f in m.f if len(f)==4 for k in f}
            m.charts=[]
            for uv in (facets(m) if m.name.startswith('Sapphire') else rolled(m)):
                uv=(.017+.966*uv+[i%cols,i//cols])/(cols,rows)
                if mat=='EyeWhite':uv[:,1]=.904+.085*uv[:,1]
                m.charts.append(uv)
    for m in PARTS:
        assert len(m.charts)==len(m.f)
        q=np.concatenate(m.charts)
        assert np.min(q)>-1.e-6 and np.max(q)<1.000001,(m.name,q.min(),q.max())

def indexed(group):
    """Each UV seam duplicates only draw vertices. Control vertices remain welded."""
    index={}
    remap=[]
    uv=[]
    quads=[]
    single=[]
    wire=set()
    start=0
    for m in group:
        for q,tex in zip(m.f,m.charts):
            face=[]
            for j,(u,v) in zip(q,tex):
                k=(j+start,round(float(u),8),round(float(v),8))
                if k not in index:
                    index[k]=len(remap)
                    remap.append(j+start)
                    uv.append((u,v))
                face.append(index[k])
            for a,b in zip(face,face[1:]+face[:1]):
                wire.add((min(a,b),max(a,b)))
            a,b,c=face[:3]
            if len(face)==4:quads.extend(((a,b,c),(a,c,face[3])))
            else:single.append((a,b,c))
        start+=len(m.p)
    # Consecutive triples of a quad share its diagonal. Keep unrelated cap fans separate.
    for i in range(2):quads+=single[i::2]
    return np.array(remap),np.array(uv),np.array(quads),np.array(sorted(wire))
