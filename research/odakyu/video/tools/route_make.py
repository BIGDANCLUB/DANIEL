"""小田急 3 路線の中心線（東・南 km）を graphics/geo/odakyu-route.json に書く。OSM の線路の上を、駅を順に通る最短経路でたどる。"""
import json,math,heapq
from collections import defaultdict
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent.parent
xy=lambda la,lo:((lo-139.42)*111.32*math.cos(math.radians(35.39)),(35.39-la)*110.946)
G=defaultdict(dict)
for w in json.load(open(R/'geo_raw/osm_base/rails.json')):
    n=w['tags'].get('name','')
    if '小田急' not in n or '箱根' in n:continue
    q=[(p['lon'],p['lat']) for p in w['geometry']]
    for a,b in zip(q,q[1:]):
        A,B=xy(a[1],a[0]),xy(b[1],b[0]);d=math.dist(A,B)*(1 if any(k in n for k in('小田原線','江ノ島線','多摩線')) else 1.3)
        G[a][b]=G[b][a]=min(d,G[a].get(b,9e9))
K=list(G);P=np.array([xy(b,a) for a,b in K])
# 端点のわずかなずれ（25 m 以内）はつなぐ
ends=[i for i,k in enumerate(K) if len(G[k])==1]
for i in ends:
    d=np.hypot(*(P-P[i]).T)
    for j in np.nonzero(d<.025)[0]:
        if j!=i:G[K[i]].setdefault(K[j],d[j]*2+.001);G[K[j]].setdefault(K[i],d[j]*2+.001)
t=(R/'graphics/stations.js').read_text(encoding='utf-8')
S={s['name']:s for s in json.loads(t[t.index('['):t.rindex(']')+1])}
S['片瀬江ノ島']=dict(lat=35.3090,lon=139.4829);S['新百合ヶ丘']=dict(lat=35.60361,lon=139.50722)
def near(n):
    p=xy(S[n]['lat'],S[n]['lon']);return K[int(np.hypot(*(P-p).T).argmin())]
def path(a,b):
    D={a:0};prev={};h=[(0,a)]
    while h:
        d,u=heapq.heappop(h)
        if u==b:break
        if d>D[u]:continue
        for v,w in G[u].items():
            if d+w<D.get(v,9e9):D[v]=d+w;prev[v]=u;heapq.heappush(h,(d+w,v))
    o=[b]
    while o[-1]!=a:o.append(prev[o[-1]])
    return o[::-1],D[b]
L={'小田原線':['新宿','登戸','新百合ヶ丘','相模大野','本厚木','新松田','小田原'],'江ノ島線':['相模大野','湘南台','藤沢','片瀬江ノ島'],'多摩線':['新百合ヶ丘','唐木田']}
out={}
for k,v in L.items():
    pts=[];tot=0
    for a,b in zip(v,v[1:]):
        p,d=path(near(a),near(b));tot+=d;pts+=p if not pts else p[1:]
    q=[xy(b,a) for a,b in pts];r=[q[0]]
    for p in q[1:-1]:
        if math.dist(p,r[-1])>.04:r.append(p)
    out[k]=[[round(x,4),round(z,4)] for x,z in r+[q[-1]]];print(k,len(out[k]),f'{tot:.1f} km')
(R/'graphics/geo/odakyu-route.json').write_text(json.dumps(out,ensure_ascii=False))
import re
for n,s in S.items():
    d=min(math.dist(xy(s['lat'],s['lon']),p) for l in out.values() for p in l)
    if d>.15:print('線路から遠い駅',n,round(d,2))
