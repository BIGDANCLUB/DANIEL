"""Independent read-back checks and posed mesh diagnostics. Units in mm except for UV."""
import sys
from pathlib import Path
from build import model
from rig import *
from blender_file import counts,bpy

from mathutils.bvhtree import BVHTree
class Tree:
    def __init__(self,p,mode):
        self.p=p
        self.q=posed(p,mode)
        self.f=p.faces()
        self.b=BVHTree.FromPolygons(self.q,self.f,all_triangles=True)
    def contact(self,other=None):
        if other is None:other=self
        hits=self.b.overlap(other.b)
        if other is self:
            hits=[(i,j) for i,j in hits if i<j and not set(self.f[i])&set(self.f[j])]
        return np.asarray(hits,dtype=int).reshape(-1,2)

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

def readback(doc):
    """Read every exported corner (including UV seam splits) and compare it to the cage."""
    from export import groups,channel
    buf=(ROOT/'body.glb').read_bytes()
    bin_start=struct.unpack_from('<I',buf,12)[0]+28
    # Match the packed PNGs byte-for-byte, including their atlas resolution.
    import io
    from PIL import Image
    packed=[image.packed_file.data for image in bpy.data.images if image.packed_file]
    assert all('uri' not in r for r in doc['buffers']+doc['images'])
    resolutions=Counter()
    for image in doc['images']:
        v=doc['bufferViews'][image['bufferView']]
        start=bin_start+v.get('byteOffset',0)
        raw=buf[start:start+v['byteLength']]
        assert raw==(ROOT/'textures'/(image['name']+'.png')).read_bytes() and raw in packed
        with Image.open(io.BytesIO(raw)) as tex:
            n=4096 if image['name'].startswith(('Yarn_','Twill_')) else 2048
            assert tex.size==(n,n) and tex.format=='PNG'
            resolutions[n]+=1
            tex.verify()
    def data(i):
        a=doc['accessors'][i]
        v=doc['bufferViews'][a['bufferView']]
        k={'VEC3':3,'VEC4':4,'SCALAR':1,'VEC2':2,'MAT4':16}[a['type']]
        dtype={5126:'<f4',5121:'u1',5123:'<u2'}[a['componentType']]
        return np.frombuffer(buf,dtype,count=a['count']*k,offset=bin_start+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape((-1,k))
    assert resolutions=={4096:6,2048:6}
    ib=data(doc['skins'][0]['inverseBindMatrices'])
    assert np.allclose(ib[:,12:15],-J/1000,atol=2e-7)
    assert len(doc['meshes'])==len(groups())
    max_error=0.;max_weight=0.
    for ((section,mat),ps),mesh in zip(groups().items(),doc['meshes']):
        prim=mesh['primitives'][0]
        assert doc['materials'][prim['material']]['name']==mat
        obj=bpy.data.objects[section+' - '+mat]
        assert np.allclose(obj.matrix_world,np.eye(4))
        attrs={k:data(i) for k,i in prim['attributes'].items()}
        idx=data(prim['indices']).ravel()
        N=attrs['NORMAL']
        assert np.max(abs(np.linalg.norm(N,axis=1)-1))<1e-5
        if 'TANGENT' in attrs:assert np.max(abs((attrs['TANGENT'][:,:3]*N).sum(1)))<2e-5
        assert np.all((attrs['TEXCOORD_0']>=0)&(attrs['TEXCOORD_0']<=1))
        count=0;iv=0
        uv=np.empty(len(obj.data.loops)*2,dtype='f')
        obj.data.uv_layers[0].data.foreach_get('uv',uv)
        uv=uv.reshape(-1,2);uv[:,1]=1-uv[:,1]
        ordered=np.array([j for poly in obj.data.polygons for k in range(1,poly.loop_total-1)
                            for j in (poly.loop_start,poly.loop_start+k,poly.loop_start+k+1)])
        assert np.allclose(uv[ordered],attrs['TEXCOORD_0'][idx],atol=1e-6)
        c=np.array([v.co[:] for v in obj.data.vertices])
        blend=c[:,[0,2,1]]*[1000,1000,-1000]
        shape_keys=mesh.get('extras',{}).get('targetNames',[])
        for p in ps:
            n=len(p.p)
            original=p.faces().ravel();j=idx[count:count+len(original)]
            count+=len(original)
            max_error=max(max_error,np.max(abs(attrs['POSITION'][j]*1000-blend[iv:iv+n][original])))
            assert np.array_equal(attrs['COLOR_0'][j],np.rint(channel(p)[original]*255))
            for k,name in enumerate(shape_keys):
                d=data(prim['targets'][k]['POSITION'])[j]
                keys=obj.data.shape_keys.key_blocks[name].data
                dest=np.asarray([keys[i].co[:] for i in range(iv,iv+n)])[:,[0,2,1]]*[1000,1000,-1000]
                max_error=max(max_error,np.max(abs((attrs['POSITION'][j]+d)*1000-dest[original])))
            w=np.array([[*row.values(),*([0.]*(4-len(row)))] for row in p.w])[original]
            boneset=np.array([[*row,*([0]*(4-len(row)))] for row in p.w])[original]
            assert np.array_equal(boneset,attrs['JOINTS_0'][j])
            max_weight=max(max_weight,np.max(abs(w-attrs['WEIGHTS_0'][j])))
            for v,weights in enumerate(p.w):
                groups_on_vertex=obj.data.vertices[iv+v].groups
                bw={obj.vertex_groups[g.group].name:g.weight for g in groups_on_vertex}
                assert len(bw)==len(weights)
                max_weight=max(max_weight,max(abs(bw[names[b]]-t) for b,t in weights.items()))
            iv+=n
        assert iv==len(obj.data.vertices) and count==len(idx)
    assert max_error<.001 and max_weight<1e-6,(max_error,max_weight)
    return dict(maxPositionOrShapeDeltaMm=round(float(max_error),7),maxWeightDelta=float(max_weight),
                uvCornersMatch=True,colorsMatch=True,identicalPackedPng2048=resolutions[2048],
                identicalPackedPng4096=resolutions[4096])

def glb_check():
    doc=readjson(ROOT/'body.glb')
    assert doc['nodes'][:84]==bones and doc['skins'][0]['joints']==list(range(84))
    ntri=sum(doc['accessors'][p['indices']]['count']//3 for m in doc['meshes'] for p in m['primitives'])
    keys=sorted({k for m in doc['meshes'] for k in m['extras'].get('targetNames',[])})
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'body.blend'),load_ui=False)
    report=counts()
    assert report==json.loads((OUT/'counts.json').read_text())
    assert report['total']['parts']==221 and report['total']['quads']<=45000
    assert (ROOT/'body.glb').stat().st_size<=25000000
    assert ntri==report['total']['triangulated'] and keys==report['shapeKeys']
    assert len(doc['images'])==report['packedImages']==12
    return {'comparison':readback(doc),'bindNodesIdenticalToV7':True,'glbTriangles':ntri,'blendReopened':True,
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
    sweep=(('rest','raise',20),('T','bend',20),('rest','chair',20),('chair','drive',20),('T','drive',20))
    matrices().update(matrices(sweep))
    report['transitions']={}
    for f,t,n in sweep:
        issues={}
        for j in range(1,n):
            intersections=check_pose(f'{f}/{t}/{j}/{n}')['intersections']
            if intersections:issues[j]=intersections
        report['transitions'][f+' to '+t]={'samples':n-1,'intersections':issues}
        print(f,'to',t,'samples',n-1,'failed',len(issues))
    (OUT/'checks.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    if report['uvOverlaps'] or report['duplicateHalfEdges'] or any(d['intersections'] for d in [*report['poses'].values(),*report['transitions'].values()]):sys.exit(1)
