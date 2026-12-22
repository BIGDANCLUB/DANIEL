"""描画用 GLB と入力を突き合わせて、棟単位の属性と外形の重複を再検査。"""
from tokaido_city import *
from collections import defaultdict
from review_tokaido import DEST

def mesh(slug,stats):
    g,b=split_glb((GEO/(slug+'.glb')).read_bytes())
    def buf(k,w):
        a=g['accessors'][k]
        v=g['bufferViews'][a['bufferView']]
        return np.frombuffer(b,dtype='<f4' if a['componentType']==5126 else '<u4',count=v['byteLength']//4,offset=v['byteOffset']).reshape(-1,w)
    p,n,attr,f=buf(0,3),buf(1,3),buf(2,2),buf(3,3)
    assert len(p)==stats['vertices'] and np.isfinite(p).all()
    seeds=(np.arange(stats['buildings'])*2654435761%4294967296/4294967296).astype('f')
    assert len(set(seeds))==stats['buildings']
    order=seeds.argsort()
    ids=order[np.searchsorted(seeds[order],attr[:,1])]
    assert np.all(seeds[ids]==attr[:,1])
    assert np.all(ids[f]==ids[f[:,0],None])
    mn=np.full(len(seeds),np.inf);mx=-mn
    np.minimum.at(mn,ids,attr[:,0]);np.maximum.at(mx,ids,attr[:,0])
    assert (mn==mx).all()
    # 外壁上端の頂点をもとの外周順に復元。三角形ごとに同一の色・高さの種を持つ。
    edge=f[np.abs(n[f[:,0],1])<.001]
    pair=p[edge]
    vertical=(pair[:,1,1]==pair[:,2,1])&(pair[:,2,1]>pair[:,0,1])&np.all(pair[:,0][:,[0,2]]==pair[:,2][:,[0,2]],axis=1)
    upper=edge[vertical]
    sideIds=ids[upper[:,0]]
    assert np.all(sideIds[1:]>=sideIds[:-1])
    threshold=stats['osm']
    bounds=np.r_[0,np.bincount(sideIds,minlength=len(seeds)).cumsum()]
    used=np.zeros((10800,10800),'B')
    failures=[]
    for i,(a,c) in enumerate(zip(bounds,bounds[1:])):
        if a==c:continue
        xy=p[upper[a:c,2]][:,[0,2]]
        poly=np.rint((xy.astype(float)+1350.)*4).astype('i').clip(0,10799)
        if i<threshold:
            cv2.fillPoly(used,[poly],1)
            continue
        x,y,w,h=cv2.boundingRect(poly)
        inside=cv2.fillPoly(np.zeros((h,w),'B'),[poly-np.array([x,y],dtype="i")],1)
        interior=cv2.erode(inside,np.ones((3,3),'B'),borderType=cv2.BORDER_CONSTANT,borderValue=0)
        count=int((interior&used[y:y+h,x:x+w]).sum())
        if count:failures.append([int(i),count])
    # 無壁舎だけは外周の高さ方向が 32 cm の薄い屋根。
    thick=pair[vertical,1,1]-pair[vertical,0,1]
    tin=np.unique(sideIds[(sideIds>=threshold)&(abs(thick-.32)<.002)])
    assert len(tin)==sum(c for k,c in stats['vector']['kinds'].items() if k.startswith('311'))
    return dict(cpuVertices=len(p),triangles=len(f),canopies=len(tin),overlaps=failures)

def joins(st):
    # 外周統合の後で、まだ逆向きに重なるタイル境界辺があるかを独立に調べる。
    src=read(RAW/'gsi_bldg'/(st['slug']+'.json'))['buildings']
    lines=defaultdict(list)
    issues=[]
    for i,p,k in joined(src,{}):
        if not src[i]['cut']:continue
        for a,b in zip(p,p[1:]+p[:1]):
            if a==b or (a[0]!=b[0] and a[1]!=b[1]):continue
            axis=0 if a[0]==b[0] else 1
            c=a[axis]
            pos=((c+180)/360 if axis==0 else .5-.5*math.asinh(math.tan(math.radians(c)))/math.pi)*65536
            if abs(pos-round(pos))>.00002:continue
            u,v=a[1-axis],b[1-axis]
            lo,hi=sorted([u,v])
            for start,end,forward,idx in lines[axis,c,k]:
                if idx!=i and forward!=(u<v) and min(end,hi)-max(start,lo)>1e-7:
                    issues.append([idx,i,round(1e5*(min(end,hi)-max(start,lo)),3)])
            lines[axis,c,k].append((lo,hi,u<v,i))
    return issues

def main():
    before=read(ROOT/'out/review3/verify.json')['cities']
    result={}
    for name,st in stations.items():
        if name not in supplement:continue
        slug=st['slug']
        q=read(GEO/(slug+'.json'))['stats']
        assert q['osm']==before[name]['stats']['osm']
        report=mesh(slug,q)
        result[name]=dict(report,unjoined=joins(st),before=q['osm'],after=q['buildings'])
        print(name,'OSM重複',len(report['overlaps']),report['overlaps'][:2],'接合漏れ',len(result[name]['unjoined']),result[name]['unjoined'][:5],flush=True)
    save(DEST/'buildings.json',result)
if __name__=='__main__':main()
