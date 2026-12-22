from tokaido_dem import *
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
def path():
    ways=read(RAW/'osm_base/route.json')
    ix={};edges={}
    for w in ways:
        if 'geometry' not in w:continue
        ids=[]
        for p in w['geometry']:
            key=(p['lon'],p['lat'])
            ids.append(ix.setdefault(key,len(ix)))
        for a,b in zip(ids,ids[1:]):edges[a,b]=1
    o=np.array([139.42,35.39]);scale=np.array([111.32*np.cos(np.deg2rad(o[1])),-110.946])
    pts=(np.array(list(ix))-o)*scale
    tree=cKDTree(pts)
    stops=(np.array([(s['lon'],s['lat']) for s in stations.values()])-o)*scale
    dist,ids=tree.query(stops)
    print('駅と線路の最近距離',np.round(dist*1e3))
    for radius in [0.012,.025,.05,.1,.25,.5]:
        E={**{(a,b):7 for a,b in tree.query_pairs(radius)},**edges}
        a,b=np.array(list(E)).T
        costs=np.linalg.norm(pts[a]-pts[b],axis=1)*np.array(list(E.values()))
        graph=csr_matrix((costs,(a,b)),shape=(len(ix),len(ix)))
        lengths,previous=dijkstra(graph,directed=False,indices=ids,return_predecessors=True)
        if np.isfinite(lengths[:,ids]).all():break
    track=[]
    for i,k in enumerate(ids[1:]):
        group=[k]
        while k!=ids[i]:
            m=previous[i,k]
            assert m>=0
            if (m,k) not in edges and (k,m) not in edges and math.dist(pts[m],pts[k])>.015:
                print('join',i,math.dist(pts[m],pts[k]))
            group.append(m);k=m
        if track:track.pop()
        track.extend(reversed(group))
    p=pts[track]
    print('長さ',np.linalg.norm(np.diff(p,axis=0),axis=1).sum(),len(p))
    save(GEO/'tokaido-route.json',cv2.approxPolyDP(p.astype('f'),.004,False).reshape(-1,2).astype(float).round(5).tolist())
if __name__=='__main__':
    path()
