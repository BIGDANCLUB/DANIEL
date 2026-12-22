"""geo_raw/ov/*.pkl（Overture Maps）を、東海道線版のプログラムが読む OpenStreetMap 形式の JSON に直す。
→ geo_raw/osm, osm_area, osm_named, osm_bldg（駅ごと）、osm_base, wide（全体）、graphics/geo/odakyu-route.json
出典: © OpenStreetMap contributors, Overture Maps Foundation"""
import json,math,pickle,re,sys
from pathlib import Path
import shapely
from shapely.ops import substring
ROOT=Path(__file__).resolve().parent.parent;RAW=ROOT/'geo_raw';GEO=ROOT/'graphics/geo';GEO.mkdir(parents=True,exist_ok=True)
ST=json.load(open(RAW/'plan_stations.json',encoding='utf-8'))
L=lambda n:pickle.load(open(RAW/f'ov/{n}.pkl','rb'))
name=lambda s:(s.get('names') or {}).get('primary') or ''
ll=lambda c:[dict(lat=round(p[1],7),lon=round(p[0],7)) for p in c]
ROUTE=[('odakyu','小田急'),('shinkansen','東海道新幹線'),('enoden','江ノ島電鉄|江ノ電'),('nambu','南武線|Nambu'),('sotetsu','相鉄|相模鉄道'),('blue','ブルーライン|横浜市営'),
 ('tokyu','東急|東京急行|Tokyu'),('keio','京王|Keio|井の頭'),('monorail','モノレール'),('hakone-tozan','箱根登山|小田急箱根'),('gotemba','御殿場線'),('sagami','相模線'),('daiyuzan','大雄山線'),
 ('tokaido','東海道'),('yamanote','山手|Yamanote'),('chuo','中央'),('chiyoda','千代田線')]
SKIP=re.compile('跡|旧線|側線|軌道|連絡線|Chuo Shinkansen|リニア')
def route(n):
    if re.search('小田急箱根',n):return 'hakone-tozan'
    return next((k for k,p in ROUTE if re.search(p,n)),'other')
def pieces(s):
    """高さ（level）と橋・トンネルで線を区切る。戻り値：(線, tags)"""
    g=shapely.from_wkb(s['geometry'])
    if g.geom_type!='LineString':return
    lv=[(r['between'] or [0,1],r['value']) for r in s.get('level_rules') or []]
    fl=[(r['between'] or [0,1],r['values']) for r in (s.get('road_flags') or [])+(s.get('rail_flags') or [])]
    wd=[r['value'] for r in s.get('width_rules') or [] if r.get('value')]
    cuts=sorted({0.,1.}|{x for b,_ in lv+fl for x in b})
    out=[]
    for a,b in zip(cuts,cuts[1:]):
        m=(a+b)/2;level=next((v for q,v in lv if q[0]<=m<=q[1]),0);fs={f for q,v in fl if q[0]<=m<=q[1] for f in v}
        t={}
        if level:t['layer']=str(level)
        if 'is_tunnel' in fs:t['tunnel']='yes'
        if 'is_bridge' in fs:t['bridge']='yes'
        if wd:t['width']=str(max(wd))
        if out and out[-1][2]==t:out[-1][1]=b
        else:out.append([a,b,t])
    for a,b,t in out:
        q=g if (a,b)==(0,1) else substring(g,a,b,normalized=True)
        if q.geom_type=='LineString' and q.length>0:yield q,t
def polys(g):
    return [g] if g.geom_type=='Polygon' else list(g.geoms) if g.geom_type=='MultiPolygon' else []
_id=[10**9]
def nid():_id[0]+=1;return _id[0]
def way(c,t,i=None):return dict(type='way',id=i or nid(),tags=t,geometry=ll(c))
def put(p,d):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
WATER={('stream'):'stream','river':'river','canal':'canal'}
def water(s):
    g=shapely.from_wkb(s['geometry']);n=name(s);t={'name':n} if n else {}
    if s['subtype'] in('ocean','physical','spring','human_made'):return
    if s['class'] in('drain','ditch') :return
    if g.geom_type=='LineString':
        if s['class'] in WATER:yield way(g.coords,{**t,'waterway':WATER[s['class']]})
    else:
        for p in polys(g):yield way(p.exterior.coords,{**t,'natural':'water'})
def near():
    seg,land,use,wat,inf,bld=[L(n+'_near') for n in('segment','land','land_use','water','infrastructure','building')]
    seg=[(s,shapely.from_wkb(s['geometry'])) for s in seg]
    for group in(land,use,wat,inf,bld):
        for s in group:s['g']=shapely.from_wkb(s['geometry'])
    for st in ST:
        k=math.cos(math.radians(st['lat']))
        def box(r):return shapely.box(st['lon']-r/(111320*k),st['lat']-r/110946,st['lon']+r/(111320*k),st['lat']+r/110946)
        A=box(1000);R=box(1250);shapely.prepare(A);shapely.prepare(R)
        rails=[];area=[];named=[];bl=[]
        for s,g in seg:
            if not g.intersects(R):continue
            n=name(s)
            if s['subtype']=='rail':
                ps=any('is_passenger' in f['values'] for f in s['rail_flags'] or [])
                if s['class'] in('unknown','funicular','narrow_gauge','tram') or SKIP.search(n) or (not n and not ps):continue
                key=route(n)
                for q,t in pieces(s):
                    if not q.intersects(R):continue
                    # 高さの規則だけがトンネル相当（−1 以下）の地下鉄も地下として扱う
                    if s['class']=='subway' and key not in('odakyu',) and not t.get('bridge') and int(t.get('layer',0))<=0:t={**t,'tunnel':'yes'}
                    w=way(q.coords,{**t,'railway':'rail','name':n});rails.append(w);rails.append(dict(type='rt',id=w['id'],tags=dict(route=key)))
            elif s['subtype']=='road' and g.intersects(A):
                c={'track':'path','unknown':'service','bridleway':'path'}.get(s['class'],s['class'])
                for q,t in pieces(s):
                    if q.intersects(A):area.append(way(q.coords,{**t,'highway':c}))
        for s in land:
            if not s['g'].intersects(A):continue
            c=s['class']
            if c=='tree' and s['g'].geom_type=='Point':area.append(dict(type='node',id=nid(),lat=s['g'].y,lon=s['g'].x,tags={'natural':'tree'}))
            elif c=='tree_row' and s['g'].geom_type=='LineString':
                L_=s['g'].length*100000
                for i in range(int(L_//8)+1):
                    p=s['g'].interpolate(min(1,i*8/max(L_,1)),normalized=True);area.append(dict(type='node',id=nid(),lat=p.y,lon=p.x,tags={'natural':'tree'}))
            else:
                t={'forest':'wood','wood':'wood','scrub':'scrub','shrubbery':'scrub','heath':'scrub','beach':'beach','sand':'beach'}.get(c)
                u={'natural':t} if t else {'landuse':'grass'} if c in('grass','grassland') else None
                if u:area+=[way(p.exterior.coords,u) for p in polys(s['g'])]
        for s in use:
            if not s['g'].intersects(A):continue
            c=s['class'];t={'park':{'leisure':'park'},'garden':{'leisure':'garden'},'pitch':{'leisure':'pitch'},'grass':{'landuse':'grass'},'cemetery':{'landuse':'cemetery'},'grave_yard':{'landuse':'cemetery'},
               'religious':{'landuse':'religious'},'orchard':{'landuse':'orchard'},'railway':{'landuse':'railway'},'pedestrian':{'highway':'pedestrian','area':'yes'},'flowerbed':{'landuse':'grass'},'farmland':{'landuse':'grass'}}.get(c)
            if t:area+=[way(p.exterior.coords,{**t,'name':name(s)}) for p in polys(s['g'])]
        for s in wat:
            if s['g'].intersects(A):area+=list(water(s))
        for s in inf:
            if s['class']!='platform' or not s['g'].intersects(A):continue
            tg=dict(s.get('source_tags') or [])
            if tg.get('bus')=='yes' or tg.get('highway') in('bus_stop','platform') or s['g'].geom_type=='Point':continue
            t={'railway':'platform','name':name(s),'ref':tg.get('ref','')}
            if s['g'].geom_type=='LineString':area.append(way(s['g'].coords,t))
            else:area+=[way(p.exterior.coords,t) for p in polys(s['g'])]
        for s in bld:
            if not s['g'].intersects(A) or s.get('is_underground'):continue
            src=s['sources'][0]
            if src['dataset']!='OpenStreetMap' and st['name'] in('中央林間','開成','小田原'):continue   # 国土地理院の外形を使う
            m=re.match(r'[wr](\d+)',src['record_id'] or '');i=int(m[1]) if m else nid()
            c=s['class'] or 'yes';t={'building':c}
            if s['height']:t['height']=str(s['height'])
            if s['num_floors']:t['building:levels']=str(s['num_floors'])
            if name(s):t['name']=name(s)
            for p in polys(s['g']):
                w=way(p.exterior.coords,t,i);bl.append(w)
                if name(s):
                    c_=p.representative_point();named.append(dict(type='way',id=i,center=dict(lat=c_.y,lon=c_.x),tags=t))
        put(RAW/f"osm/{st['slug']}.json",dict(rails=rails,landmarks=[]));put(RAW/f"osm_area/{st['slug']}.json",area)
        put(RAW/f"osm_named/{st['slug']}.json",dict(elements=named));put(RAW/f"osm_bldg/{st['slug']}.json",bl)
        from collections import Counter
        print(st['name'],'線路',Counter(e['tags']['route'] for e in rails if e['type']=='rt').most_common(6),'地面',len(area),'建物',len(bl),'名前',len(named),flush=True)
def wide():
    for scope,dest in(('region','osm_base'),('wide','wide')):
        seg=L('segment_'+scope);w=L('water_'+scope);rails=[];roads=[]
        for s in seg:
            n=name(s)
            if s['subtype']=='rail':
                if s['class'] not in('standard_gauge','subway','light_rail','monorail','narrow_gauge') or SKIP.search(n) or not n:continue
                if scope=='wide' and s['class']!='standard_gauge':continue
                for q,t in pieces(s):rails.append(way(q.coords,{**t,'railway':'subway' if s['class']=='subway' else 'rail','name':n}))
            else:
                for q,t in pieces(s):roads.append(way(q.coords,{**t,'highway':s['class']}))
        put(RAW/dest/'rails.json',rails);put(RAW/dest/'roads.json',roads)
        ws=[]
        for s in w:
            if s['class'] in('stream','basin','wastewater','pond'):continue
            if scope=='wide' and not name(s):continue
            ws+=list(water(s))
        put(RAW/dest/'water.json',ws)
        # 海岸線：海の面の輪郭。海が右＝陸が左になる向き。データの切れ目（緯線・経線に平行な長い辺）は除く
        co=[]
        for s in w:
            if s['subtype']!='ocean':continue
            for p in polys(shapely.from_wkb(s['geometry'])):
                for ring in [shapely.geometry.polygon.orient(p,-1).exterior,*shapely.geometry.polygon.orient(p,-1).interiors]:
                    cur=[]
                    c=list(ring.coords)
                    for a,b in zip(c,c[1:]):
                        if (a[0]==b[0] and abs(a[1]-b[1])>.004) or (a[1]==b[1] and abs(a[0]-b[0])>.004):
                            if len(cur)>1:co.append(way(cur,{'natural':'coastline'}))
                            cur=[]
                        else:cur=cur or [a];cur.append(b)
                    if len(cur)>1:co.append(way(cur,{'natural':'coastline'}))
        put(RAW/dest/'coast.json',co)
        print(scope,'線路',len(rails),'道路',len(roads),'水',len(ws),'海岸線',len(co),sum(len(x['geometry']) for x in co),flush=True)
    parks=[]
    for s in L('land_use_region'):
        if s['class'] in('park','golf_course'):parks+=[way(p.exterior.coords,{'leisure':'park'}) for p in polys(shapely.from_wkb(s['geometry']))]
    for s in L('land_region'):
        if s['class'] in('forest','wood'):parks+=[way(p.exterior.coords,{'natural':'wood'}) for p in polys(shapely.from_wkb(s['geometry']))]
    put(RAW/'osm_base/parks.json',parks);put(RAW/'osm_base/admin.json',[]);print('緑',len(parks))
if __name__=='__main__':
    for w in sys.argv[1:] or['near','wide']:{'near':near,'wide':wide}[w]()
