"""Local face orientation, UV, skin, connected parts, and posed clearance."""
import sys,os
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from sheets import PARTS,make,length,unit
from build import HERE,OUT,BI,BONES,POS,read_glb,weights,seated,world
def inverted(m):
    p=m.p
    x,y,z,w=(p.reshape(-1,3)[m.faces()]).transpose(1,0,2)
    k=m.nu
    u=unit(np.cross(y-x,z-x))
    v=unit(np.cross(z-x,w-x))
    n=-m.n[:-1].reshape(-1,3)
    cos=(n*unit(u+v)).sum(1).reshape(-1,p.shape[1])
    return cos[:,:k],(u*v).sum(1).reshape(-1,p.shape[1])[:,:k]
import json
from build import batch,PARENTS,MERGED

def read(path,adjust=None):
    doc,b=read_glb(path)
    if adjust is not None:b=adjust(doc,b)
    assert [doc['nodes'][j]['name'] for j in doc['skins'][0]['joints']]==[z['name'] for z in BONES]
    def get(index):
        a=doc['accessors'][index]
        v=doc['bufferViews'][a['bufferView']]
        t={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        n={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1,'MAT4':16}[a['type']]
        assert 'byteStride' not in v
        data=np.frombuffer(b,dtype=t,count=a['count']*n,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
        return data/255 if a.get('normalized') else data
    return doc,get

def validate():
    doc,get=read(HERE/'hair.glb')
    assert doc['nodes'][:len(BONES)]==BONES
    assert np.allclose(get(doc['skins'][0]['inverseBindMatrices'])[:,12:15],-POS,atol=2.e-7)
    assert [k['name'] for k in doc['materials']]==['Hair','HairInner']
    count=0
    verts=0
    ids=set()
    active=set()
    high=0
    folds={}
    for mesh in doc['meshes']:
        name=mesh['name']
        prim=mesh['primitives'][0]
        a={key:get(j) for key,j in prim['attributes'].items()}
        P=a['POSITION']
        for col in a.values():assert np.isfinite(col).all()
        assert np.allclose(length(a['NORMAL']),1.)
        ij,w=a['JOINTS_0'],a['WEIGHTS_0']
        assert np.allclose(w.sum(1),1.) and np.min(w)>=0 and np.max(ij)<len(BONES)
        assert not ij[w==0].any()
        active.update(ij[w>0].tolist())
        tri=get(prim['indices']).reshape(-1,3)
        i,j,k=P[tri].transpose(1,0,2)
        assert min(length(np.cross(j-i,k-i)))>0
        assert np.unique(tri).size==len(P)
        count+=len(tri)
        verts+=len(P)
        high=max(high,float(P[:,1].max()))
        if 'targets' in prim:
            assert mesh['extras']['targetNames']==['seatDrape']
            assert np.allclose(get(prim['targets'][0]['POSITION']),seated(P),atol=2.e-7)
        else:assert abs(seated(P)).max()<1.e-7
        lo=0
        faces=[]
        for m in PARTS.values():
            if batch(m)!=name:continue
            expected=world(m.p.reshape(-1,3))
            hi=lo+len(expected)
            assert np.allclose(expected,P[lo:hi],rtol=0,atol=7.e-8)
            assert np.allclose(a['TEXCOORD_0'][lo:hi],m.uv.reshape(-1,2))
            assert (np.diff(m.uv[:,0,1])>0).all()
            assert m.uv.min()==0 and m.uv.max()==1
            assert np.allclose(m.uv[:,0,0],0) and np.allclose(m.uv[:,m.nu,0],1)
            assert np.allclose(m.uv[0,:,1],0) and np.allclose(m.uv[-1,:,1],1)
            faces.append(m.faces()+lo)
            assert np.allclose(np.rint(m.col.reshape(-1,3)*255),a['COLOR_0'][lo:hi,:3]*255)
            assert (a['COLOR_0'][lo:hi,3]==1).all()
            b=a['COLOR_0'][lo:hi,2]
            assert b.min()==b.max() and b[0] not in ids
            ids.add(b[0])
            ji,we=weights(expected)
            assert np.array_equal(ij[lo:hi],ji) and np.allclose(w[lo:hi],we,atol=1.e-7)
            cos,diag=inverted(m)
            if min(cos.min(),diag.min())<0:folds[m.name]=[float(cos.min()),float(diag.min())]
            lo=hi
        assert lo==len(P)
        assert np.array_equal(np.vstack(faces)[:,[0,1,2,0,2,3]].reshape(-1,3),tri)
    assert abs(high-1.657)<1.e-7
    assert {BONES[i]['name'] for i in active}=={'head','HairNape','HairMid','HairEnds','HairTip'}
    stats=json.loads((OUT/'counts.json').read_text())
    assert count==stats['total']['triangulated'] and len(ids)==stats['total']['parts']
    assert 14000<=count//2<=24000 and 0<len(ids)<=200
    ready=dict(vertices=verts,quads=count//2,unique_B=len(ids),height_m=round(high,6),folds=folds)
    print(ready)
    return ready


def rotation(r,axis):
    c,s=np.cos(r),np.sin(r)
    M=np.eye(3)
    i,j=(axis+1)%3,(axis+2)%3
    M[i,i]=M[j,j]=c
    M[i,j]=-s
    M[j,i]=s
    return M

def transform(P,J,W,yaw,arms=False):
    Q=P.copy()
    for key,axis,r in [('head',1,np.deg2rad(yaw)),('leftUpperArm',2,-1.15*arms),('rightUpperArm',2,1.15*arms)]:
        if not r:continue
        root=BI[key]
        ids={root}
        for i in range(len(BONES)):
            if PARENTS.get(i) in ids:ids.add(i)
        f=(W*np.isin(J,list(ids))).sum(1,keepdims=True)
        Q+=f*((P-POS[root])@(rotation(r,axis).T-np.eye(3)))
    return Q

def body_data():
    parts=[]
    doc,get=read(MERGED)
    for mesh in doc['meshes']:
        n=mesh['name']
        if not ('Neck' in n or 'Bodice' in n or n in ['Metal','Gem']):continue
        p=mesh['primitives'][0]
        a={k:get(v) for k,v in p['attributes'].items()}
        parts.append((n,a['POSITION'].astype(float),a['JOINTS_0'],a['WEIGHTS_0'],get(p['indices']).reshape(-1,3)))
    return parts

def samples(yaw):
    points=[]
    names=[]
    for m in PARTS.values():
        if m.p[...,1].max()<186 or m.p[...,1].min()>501:continue
        p=world(m.p.reshape(-1,3))
        p=transform(p,*weights(p),yaw)
        # Sample the diagonal midpoints used by GLB in addition to vertices.
        p=np.vstack([p,p[m.faces()[:,[0,2]]].mean(1)])*1000
        p=p[(p[:,1]>=1190)&(p[:,1]<1472)]
        points.append(p)
        names.extend([m.name]*len(p))
    return np.vstack(points),np.array(names)

def clearance(bodies,yaw,arms):
    from mathutils.bvhtree import BVHTree
    samples_mm,names=samples(yaw)
    info={}
    for name,points,ix,W,faces in bodies:
        p=transform(points,ix,W,yaw,arms)*1000
        v=samples_mm
        sel=((v>=p.min(0)-36)&(v<=p.max(0)+36)).all(1)
        if not sel.any():continue
        tree=BVHTree.FromPolygons(p.tolist(),faces.tolist(),all_triangles=True)
        near={}
        inside={}
        for a,n in zip(v[sel],names[sel]):
            q,normal,index,d=tree.find_nearest(a,35)
            if q is None:continue
            if near.get(n,99)>d:near[n]=d
            # Test through the actual body at the same (x,y).
            # A hit both in front and behind is a candidate penetration.
            if (np.dot(a-q,normal)<0 and tree.ray_cast(a,(0.,0.,1.))[0] is not None and
                    tree.ray_cast(a,(0.,0.,-1.))[0] is not None):
                if d>inside.get(n,(0,))[0]:inside[n]=(round(d,2),np.round(a,2).tolist())
        if near:
            info[name]=dict(minimum_mm=round(min(near.values()),3),inside=inside,
                 locks={n:round(near[n],3) for n in near if n.startswith('Shoulder')})
    return info

def at_height(curve,h):
    return np.stack([np.interp(h,curve[:,1],x) for x in curve.T],-1)

def brush_metrics(side,group):
    """Measure the finished rings, including the recessed centre overlap."""
    import lines as L
    specs=L.CENTRE_TIPS if side=='Middle' else L.TIP_GROUPS[side]
    sizes=[len(g[0]) for g in specs]
    assert sum(sizes)==len(group) and min(sizes)>=2 and max(sizes)<=4
    locks=[group[a:b] for a,b in zip(np.cumsum([0]+sizes),np.cumsum(sizes))]
    tips=np.array([np.vstack([m.p[-1] for m in g]).mean(0) for g in locks])
    breadth=[length(np.ptp(np.vstack([m.p[-1] for m in g]),axis=0)) for g in locks]
    tails=([g[-1][0]-g[1][0] for _,g in specs] if side=='Middle' else [g[2] for g in specs])
    assert max(breadth)<.30 and min(tails)>=18 and max(tails)<=26
    # Measure the taper's actual 3-D length as well as its vertical span.
    arcs=[]
    for locks_in_tip,tip,dy in zip(locks,tips,tails):
        h=np.linspace(tip[1]-dy,tip[1],130)
        centre=np.mean([at_height(m.edge(j),h) for m in locks_in_tip for j in (0,1)],axis=0)
        arcs.append(length(np.diff(centre,axis=0)).sum())
    assert min(arcs)>=18 and max(arcs)<=26
    delta=np.diff(tips[:,1])
    assert np.all(np.diff(tips[:,0])>0) and np.all((abs(delta)>=4)&(abs(delta)<=10))
    if side=='Middle':
        k=len(locks)//2
        assert np.all(delta[:k]>0) and np.all(delta[k:]<0)
        drop=tips[k,1]-tips[[0,-1],1]
        assert np.all((drop>=8)&(drop<=14))
    else:
        assert np.all(delta*(1 if side=='Right' else -1)>0)
        drop=np.array([np.ptp(tips[:,1])])
        assert 18<=drop[0]<=28
    # Follow the slit up from the shorter end in the frontal projection.
    # Widths under a tenth of a millimetre count as closed.
    cuts=[]
    for i,(left,right) in enumerate(zip(locks,locks[1:])):
        end=min(tips[i:i+2,1])
        h=np.arange(end-.05,112.,-.05)
        a=np.maximum.reduce([at_height(m.edge(1),h)[:,0] for m in left])
        b=np.minimum.reduce([at_height(m.edge(0),h)[:,0] for m in right])
        if side=='Middle' and i==1:
            lap=PARTS['Bangs.Lap'].edge(1)
            a=np.maximum(a,np.where(h<=lap[-1,1],at_height(lap,h)[:,0],a))
        stop=np.flatnonzero(b-a<=.1)
        assert len(stop)
        cuts.append(float(round(end-h[stop[0]],2)))
    assert 6<=min(cuts) and max(cuts)<=16, (side,cuts)
    return dict(sizes=sizes,points_xy_mm=tips[:,:2].round(2).tolist(),
                height_difference_mm=drop.round(2).tolist(),taper_y_mm=np.round(tails,2).tolist(),
                taper_arc_mm=np.round(arcs,2).tolist(),cuts_mm=cuts,
                tip_diameter_mm=np.round(breadth,3).tolist())

def fringe():
    # Use the new brow midpoint on the assembled head. Measure the visible
    # strips, excluding the narrow overlap behind the moving central seam.
    doc,get=read(MERGED)
    prim=next(m for m in doc['meshes'] if m['name']=='Brow')['primitives'][0]
    y=get(prim['attributes']['POSITION'])[:,1]*1000
    h=1657.-float((y.max()+y.min())*.5)
    result={'brow_mm':round(h,2)}
    for side in ('Left','Middle','Right'):
        group=[m for m in PARTS.values() if m.name.startswith('Bangs.'+side)]
        a,b=[np.stack([at_height(m.edge(j),h) for m in group]) for j in (0,1)]
        ends=np.array([m.p[-1,:,1].mean() for m in group])
        pitch=length(np.diff((a+b)*.5,axis=0))
        result[side]=dict(strips=len(group),span_x_mm=np.round([a[0,0],b[-1,0]],2).tolist(),
                          width_mm=round(float(b[-1,0]-a[0,0]),2),
                          mean_pitch_mm=round(float(pitch.mean()),2),
                          tips_mm=np.round(ends,2).tolist(),stagger_mm=round(float(np.ptp(ends)),2))
        assert 8<=len(group)<=14
        result[side]['brush']=brush_metrics(side,group)
    assert 35<=result['Middle']['width_mm']<=45
    result['openings_mm']=[round(result[b]['span_x_mm'][0]-result[a]['span_x_mm'][1],2)
                           for a,b in [('Left','Middle'),('Middle','Right')]]
    assert min(result['openings_mm'])>0
    return result

def sideburns():
    # Measure at equal heights on the shared section and along each
    # independent tip. The four V coordinates coincide up to the fork.
    result={}
    for side in ['Left','Right']:
        group=[PARTS['Shoulder.'+side+str(i)] for i in range(4)]
        fine=PARTS['Shoulder.Fine.'+side]
        tips=np.array([m.p[-1,:,1].mean() for m in group])
        start=max(tips)-48
        h=np.arange(157.,start,.5)
        a,b=[np.stack([at_height(m.edge(i),h) for m in group]) for i in (0,1)]
        axis=unit(b[-1]-a[0])
        W=length(b[-1]-a[0])
        overlap=((b[:-1]-a[1:])*axis).sum(2)
        assert overlap.min()>0
        common=group[0].edge(0)[:,1]<=start+.001
        v=group[0].uv[common,0,1]
        assert all(np.array_equal(m.uv[common,0,1],v) for m in group)
        centre=(a[0]+b[-1])*.5
        tip_order=np.argsort(tips)
        end=group[tip_order[-1]].p[-1].mean(0)
        straight=np.interp(h,[h[0],end[1]],[centre[0,0],end[0]])
        bend=np.abs(centre[:,0]-straight).max()
        z=np.arange(165.,fine.edge(0)[-1,1],.5)
        gap=length(at_height((fine.edge(0)+fine.edge(1))*.5,z)-at_height(group[-1].edge(1),z))
        q=result[side]=dict(width_mm={str(y):round(float(np.interp(y,h,W)),2)
                                      for y in [160,180,195,225,240,270]},
                            lateral_bend_mm=round(float(bend),2),
                            centre_xz_mm={str(y):at_height(centre,y)[[0,2]].round(2).tolist()
                                          for y in [165,185,205,225,240,260,280]},
                            companion_mm=round(float(length(fine.edge(0)-fine.edge(1)).max()),2),
                            companion_offset_mm=np.round([gap.min(),gap.max()],2).tolist(),
                            split_mm=round(float(start),2),tips_mm=tips.round(2).tolist(),
                            tip_widths_mm=[round(float(length(m.edge(0)[-1]-m.edge(1)[-1])),3) for m in group])
        assert 6<=bend<=12
        assert all(14<=q['width_mm'][y]<=17 for y in ('160','180','195'))
        assert all(12<=q['width_mm'][y]<=15 for y in ('225','240'))
        assert .8<=q['companion_mm']<=1.5
        assert gap.min()>=2 and gap.max()<=5
        delta=np.diff(np.sort(tips))
        assert np.all((delta>=9.999)&(delta<=20.001))
        assert max(q['tip_widths_mm'])<=.1
    result['difference_mm']=round(abs(max(result['Left']['tips_mm'])-max(result['Right']['tips_mm'])),2)
    assert 20<=result['difference_mm']<=30
    return result

def crossed_faces():
    # Overlaps *between* locks are intentional. Look only for non-adjacent
    # triangle pairs that cross inside an individual component.
    from mathutils.bvhtree import BVHTree
    out={}
    for m in PARTS.values():
        p=m.p.reshape(-1,3)
        f=m.faces()[:,[0,1,2,0,2,3]].reshape(-1,3)
        b=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
        hits=sum(i<j and set(f[i]).isdisjoint(f[j]) for i,j in b.overlap(b))
        if hits:out[m.name]=hits
    return out

def main():
    make()
    stats=validate()
    stats['bangs']=fringe()
    stats['sideburns']=sideburns()
    print(stats['sideburns'])
    for path in (HERE/'.bpy51',HERE/'../body/.work/b51'):
        if (path/'bpy/5.1').is_dir():
            sys.path.insert(0,str(path))
            break
    import bpy
    assert bpy.app.version[:2]==(5,1)
    stats['crossed_faces']=crossed_faces()
    bodies=body_data()
    records={}
    for arms in [False,True]:
        for yaw in (-60,-45,-40,-30,0,30,40,45,60):
            key=('rest' if not arms else 'studio')+str(yaw)
            info=clearance(bodies,yaw,arms)
            records[key]=info
            print(key,'min',min((q['minimum_mm'] for q in info.values()),default=35),
                  [(name,max((x[0],n,x[1]) for n,x in v['inside'].items())) for name,v in info.items() if v['inside']])
            if yaw==0:print([v['locks'] for name,v in info.items() if 'arms' in name])
    stats['posed_clearance']=records
    (OUT/'audit.json').write_text(json.dumps(stats,indent=2)+'\n')
    assert not stats['folds'] and not stats['crossed_faces']
    assert not any(v['inside'] for record in records.values() for v in record.values())

if __name__=='__main__':main()

