"""名札のある棟の属性から、同じ外周の屋根・壁だけを識別するキーを得る。"""
from tokaido_dem import *
from geo_area_build import rings
def main():
    result={}
    from tokaido_city import names
    for name in names:
        slug=stations[name]['slug']
        g,b=split_glb((GEO/(slug+'.glb')).read_bytes())
        def buf(k,dim=3):
            a=g['accessors'][k];v=g['bufferViews'][a['bufferView']]
            return np.frombuffer(b,'f' if a['componentType']==5126 else 'I',count=v['byteLength']//4,offset=v['byteOffset']).reshape(-1,dim)
        P,N,B,F=buf(0),buf(1),buf(2,2),buf(3)
        meta=read(GEO/(slug+'.json'))
        result[name]=[]
        original={e['id']:e for e in read(RAW/'osm_bldg'/(slug+'.json'))}
        for target in meta['landmarks']:
            p=np.array([target['x'],target['h'],-target['y']])
            polys=rings(original[target['osm']],stations[name]) if target['osm'] in original else []
            if not polys:print('点',target['source'])
            elif not any(cv2.pointPolygonTest(np.array(poly,'f'),(p[0],-p[2]),False)>=0 for poly in polys):print('外周外',name,target['name'])
            cand=F[N[F[:,0],1]>.2]
            hits=cand[np.all((P[cand].min(1)-.01<=p)&(P[cand].max(1)+.01>=p),axis=1)]
            for hit in hits:
                tri=P[hit][:,[0,2]].copy()
                if cv2.pointPolygonTest(tri,tuple(p[[0,2]]),True)<-.01:continue
                seed=B[hit[0],1]
                q=P[B[:,1]==seed]
                print(name,target['name'],round(float(seed),6),np.round(q.min(0)),np.round(q.max(0)))
                result[name].append(float(seed))
                break
            else:raise ValueError(target)
    save(GEO/'materials.json',result)
if __name__=='__main__':main()
