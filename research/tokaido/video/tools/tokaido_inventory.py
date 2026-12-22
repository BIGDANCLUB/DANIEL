from tokaido_prepare import *
from geo_write import local_xy
import re
for s in read(ROOT/'out/timeline.json')['scenes']:
    print(s['id'],round(s['start'],2),round(s['end'],2),' '.join(f"{l['id']}:{l['text']}" for l in s['lines'] if l['id'] in 'SN-4 OD-1 AT-6b W2-5 Y1-1 T1-4 T1-5 SN-1 SN-2 SN-2b SN-2c AT-0 AT-1 KW-5 M2-2 R-5b R-6b Z-2 Z-3 Z-4'.split()))
for n in manifest['stations']:
    st=stations[n];f=st['slug']+'.json'
    e=read(RAW/'osm_named'/f)['elements']
    b=read(RAW/'osm_bldg'/f)
    rails=read(RAW/'osm'/f)['rails']
    print(n,len(b),Counter(i['tags']['route'] for i in rails if i['type']=='rt'))
    pts=[]
    for el in e:
        p=el.get('center',el)
        if 'lat' not in p:continue
        x,y=local_xy(p['lat'],p['lon'],st)
        name=el['tags']['name']
        if math.hypot(x,y)<320 or re.search('ラゾーナ|アトレ川崎|ラスカ|テラスモール|ミナカ|トツカーナ|カレッタ|ららぽーと|小田原城|サンビーチ',name):
            pts.append((math.hypot(x,y),name,round(x),round(y)))
    print(' '.join(f'{name}({x},{y})' for i,(r,name,x,y) in enumerate(sorted(pts)) if i<16 or re.search('ラゾーナ|アトレ川崎|ラスカ|テラスモール|ミナカ|トツカーナ|カレッタ|ららぽーと|小田原城|サンビーチ',name)))
    print([el['tags'].get('name') for el in b if re.search('ラゾーナ|アトレ川崎|ラスカ|テラスモール|ミナカ|トツカーナ|カレッタ|ららぽーと|小田原城',el.get('tags',{}).get('name',''))])
for name in ['tokyo','shinagawa']:
    d=read(ROOT/'graphics/geo'/(name+'.json'))
    print(name,d['stats'],d['landmarks'],set(e['route'] for e in d['rails']))
r=read(RAW/'osm_base/route.json')
print(len(r),Counter(e['type'] for e in r),Counter(e['tags'].get('name') for e in r if e['type']=='way').most_common(18))
print([p['tags'].get('name') for p in read(RAW/'osm_base/places.json') if p['tags'].get('natural')])
