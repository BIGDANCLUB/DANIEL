"""取得予定と届いたデータを照合。取得処理の実行や通信はしない。"""
from tokaido_city import *
import csv
DEST=ROOT/'out/review2'

def sources():
    checks=dict(dem={},osm={},stations={},missing=[])
    need=checks['missing']
    # tk_geo_fetch.py の XYZ 範囲を、ローカルのタイルに対して照合する。
    for z in [11,14]:
        jobs=set()
        def idx(lon,lat):
            a,b=xyz(lon,lat,z)
            return int((a+.5)//256),int((b+.5)//256)
        def bbox(x,y,w,h):
            l,t=idx(x,y);r,b=idx(w,h)
            jobs.update((u,v) for u in range(l,r+1) for v in range(t,b+1))
        if z==11:bbox(138.98,35.74,139.88,35.03)
        else:
            for st in stations.values():
                x,y=st['lon'],st['lat']
                bbox(x-.025,y+.02,x+.025,y-.02)
        checks['dem'][z]=len(jobs)
        for i,j in jobs:
            a=tile(z,i,j)
            if a is None or a.shape!=(256,256):need.append([z,i,j])
    tiles=manifest['tiles']
    checks['tiles']=len(tiles)
    checks['variants']=dict(Counter(t['variant'] for t in tiles))
    for t in tiles:
        path=RAW/t['file']
        if not path.exists() or path.open('rb').read(4)!=b'b3dm':need.append(t['file'])
    for key in ['route','coast','water','rails','roads','parks','admin','places']:
        f=RAW/'osm_base'/(key+'.json')
        if not f.exists():need.append(str(f));continue
        data=read(f)
        checks['osm'][key]=len(data)
        if key=='places':checks['placedNames']=sum('lat' in p and 'lon' in p for p in data)
    old=ROOT.parents[1]/'yamanote/video/out/review8/roofs.csv'
    with old.open('r',encoding='utf-8-sig') as f:previous=list(csv.reader(f))[1:]
    with (DEST/'roofs.csv').open('r',encoding='utf-8-sig') as f:current=list(csv.reader(f))[1:]
    for n,st in stations.items():
        slug=st['slug'];key=slug+'.json'
        d=checks['stations'][n]=dict(slug=slug)
        oldCity=n in ('品川','東京')
        raw={}
        if not oldCity:
            for group in ['osm','osm_area','osm_bldg','osm_named']:
                f=RAW/group/key
                if not f.exists():need.append(str(f));continue
                q=read(f);raw[group]=q['rails'] if group=='osm' else q['elements'] if group=='osm_named' else q
                d[group]=len(raw[group])
        if not (GEO/key).exists():continue
        meta=read(GEO/key)
        d.update(stats=meta['stats'],labels={},missing=[],evidence={})
        alltags=[(e['id'],e.get('tags',{})) for k in ['osm_named','osm_bldg'] for e in raw.get(k,[])]
        for name in dict.fromkeys(r[2] for r in current if r[1]==slug):
            if oldCity:
                rec=next(v for v in previous if v[1]==slug and v[4]==name)
                source,id=rec[3],int(rec[2])
            else:
                rec=next(v for v in meta['landmarks'] if v['name']==name)
                source,id=rec['source'],rec['osm']
                assert any(q==id and t.get('name')==source for q,t in alltags),(name,id)
            d['labels'][name]=dict(source=source,id=id)
        for term in {'川崎':['アトレ川崎','ラゾーナ川崎プラザ'],'戸塚':['トツカーナ'],'小田原':['ミナカ小田原']}.get(n,[]):
            hits=[t['name'] for q,t in alltags if term in t.get('name','')]
            if not hits:d['missing'].append(term)
            keys={k for q,t in alltags for k,v in t.items() if term in str(v)}
            d['evidence'][term]=sorted(keys)
    # 欠番と海岸・駅の重なり。標高タイルの xyz は東と南に増える。
    c=coast()
    segment=np.concatenate([np.stack([q[:-1],q[1:]],axis=1) for q in c if len(q)>1])
    lo=segment.min(1);hi=segment.max(1)
    checks['demGaps']=[]
    for value in need:
        if not isinstance(value,list):continue
        z,x,y=value
        lon=lambda i:360*i/2**z-180
        lat=lambda j:math.degrees(math.atan(math.sinh(math.pi*(1-2*j/2**z))))
        a,b=lon(x),lat(y+1)
        u,v=lon(x+1),lat(y)
        cross=int(((hi[:,0]>=a)&(lo[:,0]<=u)&(hi[:,1]>=b)&(lo[:,1]<=v)).sum())
        stops=[n for n,st in stations.items() if a<=st['lon']<u and b<=st['lat']<v]
        q=sample(np.linspace(a,u,24),np.linspace(v,b,24),11)
        info=dict(z=z,x=x,y=y,bounds=np.round([a,b,u,v],5).tolist(),coast=cross,stations=stops,dem11points=int(np.isfinite(q).sum()))
        print(value,info['bounds'],cross,stops,info['dem11points'])
        checks['demGaps'].append(info)
    save(DEST/'sources.json',checks)
    print(checks['dem'],checks['tiles'],checks['variants'],checks['osm'],'missing',need)
    for k,v in checks['stations'].items():
        if 'stats' in v:print(k,v['stats']['buildings'],'・'.join(v['labels']),v['evidence'])
if __name__=='__main__':sources()
