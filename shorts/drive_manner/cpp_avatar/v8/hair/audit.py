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

def sideburns():
    # Measurements in generated millimetres, after origin correction. Measure
    # edge-to-edge along the actual 3-D cross section, independent of view.
    result={}
    for side in ['Left','Right']:
        group=[PARTS['Shoulder.'+side+str(i)] for i in range(4)]
        fine=PARTS['Shoulder.Fine.'+side]
        inside=group[0].edge(0)
        outside=group[-1].edge(1)
        y=.5*(inside[:,1]+outside[:,1])
        v=group[0].uv[:,0,1]
        assert all(np.array_equal(obj.uv[:,0,1],v) for obj in group)
        W=length(outside-inside)
        u=unit(outside-inside)
        overlap=np.array([((a.edge(1)-b.edge(0))*u).sum(1) for a,b in zip(group,group[1:])])
        assert overlap[:,y>=156].min()>0
        assert (np.diff(W[y>=156])<0).all()
        z=np.arange(165.,y[-1]-18)
        def sample(p):
            return np.stack([np.interp(z,p[:,1],v) for v in p.T],1)
        fine_centre=sample((fine.edge(0)+fine.edge(1))*.5)
        gap=length(fine_centre-sample(outside))
        q=result[side]=dict(width_mm={str(h):round(float(np.interp(h,y,W)),2)
                                      for h in [160,180,195,225,240,270,310]},
                            companion_mm=round(float(length(fine.edge(0)-fine.edge(1)).max()),2),
                            companion_offset_mm=[round(float(gap.min()),2),round(float(gap.max()),2)],
                            tip_mm=round(float(y[-1]),2),tip_width_mm=round(float(W[-1]),2))
        assert all(14<=q['width_mm'][h]<=18 for h in ('160','180','195'))
        assert all(12<=q['width_mm'][h]<=15 for h in ('225','240'))
        assert .8<=q['companion_mm']<=1.5
        assert all(2<=gap<=6 for gap in q['companion_offset_mm'])
    result['difference_mm']=round(abs(result['Left']['tip_mm']-result['Right']['tip_mm']),2)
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

