"""Read the finished GLB and measure cloth sampling in surface space."""
import json
import struct
from pathlib import Path

import numpy as np
from mesh import ROOT, OUT, readjson

def meshes(path):
    buf=path.read_bytes()
    n=struct.unpack_from('<I',buf,12)[0]
    gltf=json.loads(buf[20:20+n])
    def read(i):
        a=gltf['accessors'][i]
        view=gltf['bufferViews'][a['bufferView']]
        dtype=np.dtype({5123:'<u2',5126:'<f4',5121:'u1'}[a['componentType']])
        v=np.frombuffer(buf,dtype,view['byteLength']//dtype.itemsize,28+n+view['byteOffset'])
        return v.reshape(a['count'],-1)
    for mesh in gltf['meshes']:
        p=mesh['primitives'][0]
        index=read(p['indices']).reshape(-1,3)
        data={key:read(idx) for key,idx in p['attributes'].items()}
        names=mesh['extras'].get('targetNames',[])
        shapes={k:read(t['POSITION']) for k,t in zip(names,p.get('targets',[]))}
        yield mesh['name'],(data,index,shapes)

def gradient(pos,uv,tri):
    # Orthonormal coordinates (along the first edge, in the face) in mm.
    A,B,C=pos[tri].transpose(1,0,2)
    D,E,F=uv[tri].transpose(1,0,2)
    u,v=B-A,C-A
    U,V=E-D,F-D
    x=np.linalg.norm(u,axis=1,keepdims=True)
    z=np.sum(v*u/x,axis=1,keepdims=True)
    y=np.linalg.norm(v-z*u/x,axis=1,keepdims=True)
    return np.stack([U/x,(V-z*U/x)/y],axis=1),(x*y).ravel()/2

def quantiles(q,area):
    order=np.argsort(q)
    c=np.cumsum(area[order])
    return np.round(np.interp([.05,.5,.95],c/c[-1],q[order]),4).tolist()

def contrast(geo,path):
    # Compare the same courses across each rib under uniform illumination.
    # The luma window averages out the dark lines within a V. COLOR_0 R is
    # applied in linear light with the studio's full indirect AO multiplier.
    from PIL import Image
    import cv2
    cv2.setNumThreads(1)
    with Image.open(path) as image:
        luma=np.array(image.convert('L'),dtype=np.float32)
    report={}
    for section,rows,n,div,window in [('Bodice',45,12,8,(17,35)),('Neckband',6,56,6,(15,35))]:
        attr,tri,_=geo['Body / '+section+' / Knit']
        ids=tri.reshape(-1,rows,n,div,2,3)
        samples=np.stack([ids[:,:,:,0,1,[0,2]],ids[:,:,:,div//2,1,[0,2]],
                          ids[:,:,:,div-1,0,[1,2]]],axis=-2)
        uv=attr['TEXCOORD_0'][samples].mean(-2)
        ao=attr['COLOR_0'][samples][...,0].mean(-1)/255
        x,y=np.int32(uv*4096).transpose(4,0,1,2,3)
        brightness=cv2.blur(luma,window)[y,x]*(.15+.85*ao)**(1/2.2)
        drop=1-brightness[...,[0,2]]/brightness[...,1:2]
        assert np.max(drop)<=.25
        report[section]=dict(windowPx=window,samples=drop.size,
            medianDrop=round(float(np.median(drop)),4),maxDrop=round(float(drop.max()),4))
    return report

def surface_stats(folder,geo):
    # Sample the packed metallic-roughness and normal maps at GLB triangle
    # centroids, in the same image coordinates used by the studio.
    import cv2
    cv2.setNumThreads(1)
    result={}
    for tile,mats in [('Yarn',('Knit','Trim')),('Twill',('Skirt','SkirtInner')),('Hide',('Belt',))]:
        orm=cv2.imread(str(folder/(tile+'_orm.png')))
        norm=cv2.imread(str(folder/(tile+'_normal.png')))
        assert orm.shape==norm.shape
        for name,(attr,tri,_) in geo.items():
            if name.split(' / ')[-1] not in mats:continue
            uv=attr['TEXCOORD_0'].astype('f8')*orm.shape[0]
            _,area=gradient(attr['POSITION'].astype('f8')*1000,uv,tri)
            u,v=np.int32(uv[tri].mean(axis=1)).T
            # OpenCV reads BGR, so the last two channels are Y and X.
            xy=norm[v,u,1:].astype('f8')/127.5-1
            result[name]=dict(roughnessMedian=quantiles(orm[v,u,1]/255,area)[1],
                normalXYRms=round(float(np.sqrt(np.average((xy*xy).sum(1),weights=area))),4))
    return result

def metrics(geo):
    from types import SimpleNamespace
    from verify import uv_check
    data={}
    atlas={'Yarn':[], 'Twill':[]}
    for name,(attr,tri,_) in geo.items():
        mat=name.split(' / ')[-1]
        belt=name.startswith('Body / Belt /')
        if not belt and mat not in ('Knit','Trim','Skirt','SkirtInner'):continue
        uv=attr['TEXCOORD_0'].astype('f8')
        J,area=gradient(attr['POSITION'].astype('f8')*1000,uv*(2048 if belt else 4096),tri)
        density=np.linalg.svd(J,compute_uv=False)[:,-1]*10
        info=dict(minPixelsPerCm=round(float(density.min()),4),triangles=len(tri))
        assert density.min()>=25,(name,info)
        data[name]=info
        if belt:continue
        cloth='Yarn' if mat in ('Knit','Trim') else 'Twill'
        # The second armhole is the mirrored copy and shares a texture chart.
        check=tri[:len(tri)//2] if name=='Body / Bodice / Trim' else tri
        atlas[cloth].extend(uv[check])
        steps={'Body / Bodice / Knit':(17,9),'Body / Neckband / Knit':(16,13),
               'Body / Bodice / Trim':(20,13)}
        if name in steps:
            width,height=steps[name]
            info['walePitchMm']=quantiles(width/np.linalg.norm(J[:,:,0],axis=1),area)
            info['coursePitchMm']=quantiles(height/np.linalg.norm(J[:,:,1],axis=1),area)
        if mat=='Skirt':
            # Exclude the 14 tiny bar tacks following the outer shell.
            count=14*26*41*2
            assert len(tri)==count+14*10*2
            G=J[:count]
            phase=G@np.array([1/4,3/11]) # GLB V points down in the image
            info['twillPitchMm']=quantiles(1/np.linalg.norm(phase,axis=1),area[:count])
            along=np.stack([-phase[:,1],phase[:,0]],axis=1)
            # The physical U axis is perpendicular to the V gradient.
            U=np.stack([-G[:,1,1],G[:,0,1]],axis=1)
            cosine=abs((U*along).sum(1))/(np.linalg.norm(U,axis=1)*np.linalg.norm(along,axis=1))
            info['twillDegreesFromU']=quantiles(np.degrees(np.arccos(np.clip(cosine,0,1))),area[:count])
    hits={k:len(uv_check(SimpleNamespace(uv=uv,name=k))) for k,uv in atlas.items()}
    assert not any(hits.values()),hits
    assert len(data)==8
    return dict(triangleMeasurements=data,overlapPairsByAtlas=hits,areaPercentiles=[5,50,95])

def compare(new,model,oldpath):
    """UV splits can create multiple copies of a vertex. Match on base pose,
    weights and position morphs, ignoring normals and texture seams."""
    doc=readjson(model)
    refdoc=readjson(oldpath)
    assert doc['nodes']==refdoc['nodes']
    materials=[m['name'] for m in doc['materials']]
    assert materials==[m['name'] for m in refdoc['materials']]
    old=dict(meshes(oldpath))
    assert old.keys()==new.keys()
    def signatures(attr,morph):
        return set(zip(*(map(bytes,a) for a in [attr['POSITION'],attr['JOINTS_0'],
                       attr['WEIGHTS_0'],*morph.values()])))
    missing={}
    total=0
    bounds={}
    for name,(a,_,changes) in old.items():
        b,_,new_changes=new[name]
        assert list(changes)==list(new_changes)
        for key in ('base',*changes):
            x=a['POSITION']+changes.get(key,0)
            y=b['POSITION']+new_changes.get(key,0)
            error=np.r_[x.min(0)-y.min(0),x.max(0)-y.max(0)]
            bounds[key]=max(bounds.get(key,0.),float(abs(error).max())*1000)
        ref=signatures(a,changes)
        total+=len(ref)
        diff=ref-signatures(b,new_changes)
        if diff:missing[name]=len(diff)
    assert not missing,missing
    assert not any(bounds.values()),bounds
    return dict(reference='R3',nodesIdentical=True,materialNamesIdentical=materials,
                distinctControlVertices=total,missingPositionsWeightsOrShapeDeltas=missing,
                maxMeshBoundsDifferenceMmBeforeSkinning=bounds)

if __name__=='__main__':
    import sys
    model=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'body.glb'
    geo=dict(meshes(model))
    report=metrics(geo)
    folder='trial' if model.parent.name=='.work' else 'textures'
    report['ribLumaIncludingVertexOcclusion']=contrast(geo,model.parent/folder/'Yarn_color.png')
    report['areaWeightedMaterialSamples']=surface_stats(model.parent/folder,geo)
    if len(sys.argv)>2:report['controlVertices']=compare(geo,model,Path(sys.argv[2]))
    text=json.dumps(report,indent=2)+'\n'
    print(text)
    if model.resolve()==ROOT/'body.glb':
        (OUT/'cloth_metrics.json').write_text(text)
