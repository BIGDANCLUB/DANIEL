"""地理院の接合辺と、駅から近い OSM の施設名候補を一覧化する。"""
from tokaido_city import *
for name in stations:
    if name not in supplement:continue
    st=stations[name]; f=st['slug']+'.json'
    src=read(RAW/'gsi_bldg'/f)['buildings']
    a=[q for q in src if q['cut']]
    edges=Counter()
    for b in a:
        r=list(map(tuple,b['ring']))
        edges.update(zip(r,r[1:]+r[:1]))
    print(name,len(a),sum(1 for e in edges if e[::-1] in edges),Counter(q['kind'] for q in src))
    found={}
    for e in read(RAW/'osm_named'/f)['elements']+read(RAW/'osm_bldg'/f):
        s=e.get('tags',{}).get('name')
        if not s or not re.search('駅ビル|センター|役所|役場|病院|公民館|文化|会館|図書|城|学校|博物|記念|資料館|大学|小学校|市民|ホテル|神社|宮$|寺$|院$|漁|港|百貨店|プラザ|モール|ラスカ|迎賓館|旅館|ホール|公園|聖堂|教会|稲荷|小田急|西友|マート|タワー',s) or re.search('医院|歯科|マート|整骨|接骨|美容|鍼灸',s):continue
        q=e.get('center',e)
        if 'lat' not in q:
            if not e.get('geometry'):continue
            q={k:np.mean([p[k] for p in e['geometry']]) for k in ('lat','lon')}
        x,y=local_xy(q['lat'],q['lon'],st)
        if math.hypot(x,y)<800:found[s]=(round(math.hypot(x,y)),s,round(x),round(y),'B' if 'geometry' in e else '')
    print(' '.join(f'{s}{b}({x},{y})' for d,s,x,y,b in sorted(found.values())[:32]))
