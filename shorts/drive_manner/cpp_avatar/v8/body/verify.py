"""Independent read-back checks and posed mesh diagnostics. Units in mm except for UV."""
import sys
from inspect_mesh import Tree, BVHTree
from build import model
from rig import *
from blender_file import counts,bpy

def uv_check(p):
    # Separating-axis test on pairs of UV triangles whose bounding boxes overlap.
    # Work per chart in the unscaled tile. The atlas packer also checks tile borders.
    tri=np.array([[uv[0],uv[i],uv[i+1]] for uv in p.uv for i in range(1,len(uv)-1)])
    lo=tri.min(1);hi=tri.max(1)
    if np.any(lo<-1e-8) or np.any(hi>1+1e-8):raise ValueError(('UV outside',p.name,lo.min(),hi.max()))
    a,b,c=tri.transpose(1,0,2)
    d=b-a;e=c-a
    area=d[:,0]*e[:,1]-d[:,1]*e[:,0]
    if np.any(abs(area)<1e-11):raise ValueError(('UV area',p.name,np.flatnonzero(abs(area)<1e-11)))
    order=np.argsort(lo[:,0])
    x=lo[order,0]
    last=x.searchsorted(hi[:,0]-1e-11)
    pairs=[]
    for j,k in enumerate(order):
        q=order[j+1:last[k]]
        q=q[(hi[q,1]>lo[k,1]+1e-10)&(lo[q,1]<hi[k,1]-1e-10)]
        pairs.extend((k,r) for r in q)
    if not pairs:return []
    pairs=np.asarray(pairs)
    A,B=tri[pairs].transpose(1,0,2,3)
    T=np.concatenate([A,B],axis=1)
    P=T-np.roll(T.reshape(-1,2,3,2),1,axis=2).reshape(-1,6,2)
    ax=P[:,:,::-1]*[-1,1]
    def extent(pts):
        pts=np.einsum('nic,njc->nij',ax,pts)
        return pts.min(2),pts.max(2)
    l,h=extent(A);v,w=extent(B)
    hit=np.all(np.minimum(h,w)-np.maximum(l,v)>1.e-11,axis=1)
    return pairs[hit].tolist()

def geometry():
    tiles=set();overlaps={};bad_edges={}
    for p in parts:
        if p.tile not in tiles:
            hit=uv_check(p)
            if hit:overlaps[p.tile]=hit
        tiles.add(p.tile)
        edges=Counter((a,b) for f in p.f for a,b in zip(f,f[1:]+f[:1]))
        bad=[(a,b) for (a,b),q in edges.items() if q>1]
        if bad:bad_edges[p.name]=len(bad)
    return {'tiles':len(tiles),'uvOverlaps':{k:len(v) for k,v in overlaps.items()},'duplicateHalfEdges':bad_edges}

def steering_wheel():
    spec=settings()['spec']
    center=(np.array(spec['steering_center'])-spec['driver_hip'])*1000+J[0]
    axis=np.array(spec['steering_axis']);X=np.array([1,0,0]);Y=np.cross(axis,X)
    # Match the dimensions of the car, tessellate more finely than the preview.
    n=384;m=64
    u=np.arange(n)*tau/n;v=np.arange(m)*tau/m
    r=np.outer(np.cos(u),X)+np.outer(np.sin(u),Y)
    xyz=center+r[:,None,:]*(spec['steering_radius']*1000+16.8*np.cos(v)[None,:,None])+16.8*np.outer(np.sin(v),axis)
    I=np.arange(n*m).reshape(n,m)
    K=np.roll(I,-1,axis=0)
    A,B,C,D=[g.ravel() for g in (I,K,np.roll(K,-1,axis=1),np.roll(I,-1,axis=1))]
    return BVHTree.FromPolygons(xyz.reshape(-1,3),np.concatenate([np.c_[A,B,C],np.c_[C,D,A]]),all_triangles=True)

def check_pose(mode):
    D=[Tree(p,mode) for p in parts]
    arms=[p for p in D if p.p.tile=='arm']
    legs=[p for p in D if p.p.tile=='leg']
    nails=[p for p in D if p.p.mat=='Nail']
    main=[p for p in D if p.p.tile.startswith(('Bodice','Skirt /','Vamp','Turned'))]
    outer,lining=[p for p in main if p.p.tile.startswith('Skirt /')]
    contacts={}
    def inspect(o,other=None):
        hit=o.contact(other)
        if len(hit):contacts[o.p.name+' | '+(other.p.name if other else 'self')]=len(hit)
    for obj in D:inspect(obj)
    for obj in arms+legs:
        for other in main+nails:inspect(obj,other)
    for l in legs:
        for a in arms:inspect(l,a)
    inspect(*arms);inspect(*legs);inspect(outer,lining)
    report={'intersections':contacts}
    if mode=='drive':
        rim=steering_wheel()
        for obj in D:
            hit=rim.overlap(obj.b)
            if hit:contacts[obj.p.name+' | rim']=len(hit)
        report['nearestHandVertexToRimMm']={o.p.name[0]:round(float(torus(o.q).min()),4) for o in arms}
    return report

def glb_check():
    doc=readjson(ROOT/'body.glb')
    assert doc['nodes'][:84]==bones and doc['skins'][0]['joints']==list(range(84))
    ntri=sum(doc['accessors'][p['indices']]['count']//3 for m in doc['meshes'] for p in m['primitives'])
    keys=sorted({k for m in doc['meshes'] for k in m['extras'].get('targetNames',[])})
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'body.blend'),load_ui=False)
    report=counts()
    assert report==json.loads((OUT/'counts.json').read_text())
    assert ntri==report['total']['triangulated'] and keys==report['shapeKeys']
    assert len(doc['images'])==report['packedImages']==12
    return {'bindNodesIdenticalToV7':True,'glbTriangles':ntri,'blendReopened':True,
        'bytes':(ROOT/'body.glb').stat().st_size,'allTexturesPacked':True}

if __name__=='__main__':
    model()
    report=geometry()
    print(report)
    report.update(glb_check())
    report['wristToMiddleTipMm']=round(max(p[0]-J[9,0] for p in parts[0].p),4)
    report['poses']={}
    for mode in ['T','rest','raise','bend','chair','drive','spoon']:
        report['poses'][mode]=check_pose(mode)
        print(mode,report['poses'][mode])
    (OUT/'checks.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    if report['uvOverlaps'] or report['duplicateHalfEdges'] or any(d['intersections'] for d in report['poses'].values()):sys.exit(1)
