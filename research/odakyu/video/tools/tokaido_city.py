"""駅の OSM と PLATEAU を統合し、屋根上の名札と描画用静的メッシュを作る。"""
from tokaido_dem import *
from geo_area_build import rings, rnd, WIDTH
from geo_write import write_glb, local_xy
from scipy.spatial import cKDTree
import re
# 表記ゆれ・テナント名は併記せず、施設単位で順に候補を試す。
names={'新宿':['小田急ハルク','京王百貨店新宿店','JR新宿ミライナタワー','小田急サザンタワー','タカシマヤタイムズスクエア','新宿エルタワー'],
 '代々木上原':['東京ジャーミー','一般社団法人日本音楽著作権協会','ライオンズマンション代々木上原ガーデン','代々木上原コーポ'],
 '下北沢':['Recipe SHIMOKITA','しもきたフロント','re:load','カトリック世田谷教会','下北沢ハイタウンA棟'],
 '経堂':['Kyodo Corty','千歳郵便局','三井住友銀行','城南信用金庫','日大寮'],
 '登戸':['川崎市立多摩病院','GranSoleil登戸','パークホームズ登戸スクエア','トルナーレ3'],
 '向ヶ丘遊園':['パークタワー向ヶ丘遊園','クロス向ヶ丘','ライフガーデン向ケ丘','Odakyu OX 向ヶ丘遊園店','小田急マルシェ向ヶ丘','プラウド向ヶ丘遊園'],
 '小田急多摩センター':['サンリオピューロランド','パルテノン多摩','ココリア多摩センター','丘の上パティオ','丘の上プラザ商業棟','朝日生命多摩本社'],
 '町田':['小田急百貨店町田店','町田マルイ','町田東急ツインズイースト','ルミネ町田','町田モディ','ヨドバシカメラ','POPビル'],
 '中央林間':['中央林間東急スクエア','etomo中央林間','中央林間病院','大和市市民交流拠点 ポラリス-PoLaRiS-','小田急マルシェ中央林間'],
 '湘南台':['相鉄ローゼン','湘南台 ウエストプラザ','朝日生命湘南台ビル','湘南台温泉;らく','プランヴェール湘南台'],
 '藤沢':['ODAKYU湘南GATE','サンパール藤沢','湘南藤沢オーパ','藤沢市役所','藤沢プライム','FUJISAWA THE TOWER'],
 '本厚木':['厚木MYLOAD 1','ザ・パークハウス本厚木タワー','アミューあつぎ','厚木シティプラザ','厚木市役所','プロミティあつぎビル'],
 '開成':['PANAC'],
 '小田原':['ミナカ小田原','タワー棟','小田原新城下町','国際医療福祉大学 小田原キャンパス','トザンイースト','OdakyuOX','万葉の湯']}
west=set(names)                      # 屋根に載らない名札は出さない
supplement={'中央林間','開成','小田原'}   # PLATEAU が無く、国土地理院の外形を足す駅
terrain={'小田原'}
def num(t,k):
    m=re.match(r'[-+]?[0-9]*\.?[0-9]+',t.get(k,''))
    return float(m[0]) if m else 0
def level(t):
    layer=num(t,'layer')
    if t.get('tunnel') not in (None,'no') or layer<0:return -1
    return int(t.get('bridge') not in (None,'no') or layer>0)
def coords(e,st):
    return rnd(local_xy(p['lat'],p['lon'],st) for p in e.get('geometry',[]))
def railways(st):
    raw=read(RAW/'osm'/(st['slug']+'.json'))['rails']
    rt={}
    for e in raw:
        if e['type']=='rt':
            rt.setdefault(e['id'],[]).append(e['tags']['route'])
    rails=[]
    for e in raw:
        if e['type']!='way':continue
        t=e['tags']
        if t.get('service') in ('yard','siding','spur','crossover'):continue
        routes=rt.get(e['id'],[])
        key=next((r for r in ['odakyu','shinkansen','hakone-tozan','chiyoda','chuo','keio','daiyuzan','monorail','yurikamome','ginza','asakusa','enoden','nambu','keikyu','sotetsu','blue','tokyu','ito','keihin-tohoku','yokosuka','yamanote','tokaido','shonan-shinjuku'] if r in routes),'other')
        if 'sagami' in routes or '相模線' in t.get('name',''):key='sagami'
        if 'gotemba' in routes or '御殿場線' in t.get('name',''):key='gotemba'
        pts=coords(e,st)
        idx=[i for i,q in enumerate(pts) if math.hypot(*q)<1190]
        if not idx:continue
        pts=pts[max(0,min(idx)-1):max(idx)+2]
        if len(pts)>1:rails.append(dict(route=key,level=level(t),pts=pts))
    return rails
def area(st):
    a=dict(roads=[],water=[],channels=[],parks=[],trees=[],rail_area=[],platforms=[],beach=[],plazas=[])
    for e in read(RAW/'osm_area'/(st['slug']+'.json')):
        t=e.get('tags',{})
        if e['type']=='node':
            if t.get('natural')=='tree':a['trees'].append(local_xy(e['lat'],e['lon'],st))
            continue
        h=t.get('highway','').replace('_link','')
        if e['type']=='way' and h in WIDTH and t.get('area')!='yes':
            width=max(WIDTH[h],3.2*num(t,'lanes'),num(t,'width'))
            pts=coords(e,st)
            if False:width=max(width,6)
            if len(pts)>1:a['roads'].append(dict(cls=h,width=min(width,36),level=level(t),oneway=t.get('oneway')=='yes',pts=pts))
            continue
        nat=t.get('natural'); land=t.get('landuse')
        key=('platforms' if t.get('railway')=='platform' or t.get('public_transport')=='platform' else
             'parks' if t.get('leisure') in ('garden','park','pitch') or nat in ('wood','scrub') or land in ('forest','grass','cemetery','religious','orchard') else
             'rail_area' if land=='railway' else 'water' if nat=='water' or 'waterway' in t else
             'beach' if nat=='beach' else 'plazas' if h=='pedestrian' else None)
        if not key:continue
        if (key=='water' and e['type']=='way' and t.get('waterway') in ('canal','river','stream') and level(t)>=0):
            # 線で届いた河川。水域面の無い区間は OSM の中心線に沿って描く。
            width=num(t,'width') or {'帷子川':38,'帷子川分水路':27,'新田間川':24,'幸川':15,'石崎川':20,'柏尾川':32}.get(t.get('name'),4 if t.get('waterway')=='stream' else 11)
            pts=coords(e,st)
            if len(pts)>1:a['channels'].append(dict(pts=pts,width=width))
            continue
        ps=rings(e,st)
        if not ps and key=='platforms' and e['type']=='way' and len(e.get('geometry',[]))>=2:
            a[key].append(dict(line=coords(e,st)))
        for p in ps:a[key].append(dict(ring=rnd(p),name=t.get('name',''),ref=t.get('ref','')))
    return a
def estimate(t,area,id):
    height=num(t,'height')
    if height>0:return height,False
    if num(t,'building:levels')>0:return num(t,'building:levels')*3.25,False
    kind=t['building']
    u=(id*2654435761%4294967296)/4294967296
    if kind=='roof':return 3.2,True
    if kind=='tower':return 34+3.24*int(6*u),True
    if kind=='concrete':return 3.24*int(4+min(4,area**.5*.09)+u*2),True
    if kind in ('house','detached','terrace') or area<92:return 3.6+round(.42+u*.95)*3,True
    if kind in ('roof','shed','garages','garage'):return 3.2,True
    if kind in ('warehouse','industrial','school','train_station'):return 8.5+5*u,True
    return (3.24*int(1+min(6,area**.5*.125)+u*(2 if area<190 else 4))),True
def triangulate(p):
    # 平面の外周を耳切り法で三角形にする（東・北、反時計回り）。
    ids=list(range(len(p)))
    if cv2.contourArea(p,oriented=True)<0:ids.reverse()
    if cv2.isContourConvex(p):return [(ids[0],a,b) for a,b in zip(ids[1:],ids[2:])]
    out=[]
    while len(ids)>3:
        for i,b in enumerate(ids):
            a=ids[i-1];c=ids[(i+1)%len(ids)]
            tri=p[[a,b,c]]
            if cv2.contourArea(tri,oriented=True)<=0:continue
            if any(cv2.pointPolygonTest(tri,tuple(map(float,p[j])),False)>=0 for j in ids if j not in (a,b,c)):continue
            out.append([a,b,c]);ids.pop(i)
            break
        else:break
    if len(ids)==3:out.append(ids)
    return out
def joined(buildings,stats):
    """タイルの共通辺を逆向きにたどる片を結ぶ。辺の両端に重複頂点あり。"""
    from collections import defaultdict
    from bisect import bisect_right,bisect_left
    groups={}; edges={}; owner={}
    # 片方だけ中間頂点を持つ辺や、凹形の切断で折り返した辺にも対応。
    # 同じタイル境界の全端点で区切り、両方向を同じ最小の単位にする。
    def axis(a,c):
        if a[0]==c[0]:return 0
        if a[1]==c[1]:return 1
    stops=defaultdict(set)
    for b in buildings:
        if not b['cut']:continue
        ring=b['ring']
        for a,c in zip(ring,ring[1:]+ring[:1]):
            k=axis(a,c)
            if k is not None and a!=c:stops[k,a[k]].update([a[1-k],c[1-k]])
    cuts={key:sorted(v) for key,v in stops.items()}
    def split(a,c):
        k=axis(a,c)
        if k is None:return [(a,c)]
        values=cuts[k,a[k]]
        start,end=a[1-k],c[1-k]
        lo,hi=sorted((start,end))
        between=values[bisect_right(values,lo):bisect_left(values,hi)]
        if start>end:between.reverse()
        pts=[a]+[(a[0],v) if k==0 else (v,a[1]) for v in between]+[c]
        return zip(pts,pts[1:])
    def root(i):
        while groups[i]!=i:i=groups[i]
        return i
    for i,b in enumerate(buildings):
        if not b['cut']:continue
        pts=list(map(tuple,b['ring']))
        border=set()
        for a,c in zip(pts,pts[1:]+pts[:1]):
            if a==c:continue
            for u,v in split(a,c):
                if (v,u) in border:border.remove((v,u))
                else:border.add((u,v))
        if not border:continue
        groups[i]=i
        edges[i]=sorted(border)
        for a,c in edges[i]:
            # タイル境界は緯線か経線。角だけ接する建物は結合しない。
            if a[0]!=c[0] and a[1]!=c[1]:continue
            k=b['kind']
            j=owner.get((k,c,a))
            if j is not None and i!=j:
                u,v=sorted((root(i),root(j)))
                groups[v]=u
            owner[k,a,c]=i
    parts=defaultdict(list)
    for i in groups:parts[root(i)].append(i)
    stats.update(raw=len(buildings),cut=len(groups),joined=0,merged=0)
    for i,b in enumerate(buildings):
        if b['cut'] and (i not in groups or root(i)!=i):continue
        ring=b['ring']
        if i in parts:
            boundary=set()
            for j in parts[i]:
                for a,c in edges[j]:
                    if (c,a) in boundary:boundary.remove((c,a))
                    else:boundary.add((a,c))
            # 同一棟の複数辺・四隅を消した後、残る閉路のうち外周を採る。
            chains=defaultdict(list)
            for a,c in sorted(boundary):chains[a].append(c)
            loops=[]
            while chains:
                p=next(iter(chains));loop=[]
                while p in chains:
                    loop.append(p);q=chains[p].pop()
                    if not chains[p]:del chains[p]
                    p=q
                    if p==loop[0]:break
                if p==loop[0] and len(loop)>=3:loops.append(loop)
            if not loops:continue
            ring=max(loops,key=lambda r:cv2.contourArea((np.asarray(r)-r[0]).astype('f')))
            stats['joined']+=int(len(parts[i])>1)
            stats['merged']+=len(parts[i])-1
        yield i,ring,b['kind']

def outlines(st,stats):
    raw=read(RAW/'osm_bldg'/(st['slug']+'.json'))
    for e in sorted(raw,key=lambda e:e['type']!='relation'):
        t=e.get('tags',{})
        if t.get('building','no')=='no' or t.get('location')=='underground':continue
        for r in rings(e,st):yield r,t,e['id'],False
    filename=RAW/'gsi_bldg'/(st['slug']+'.json')
    if st['name'] not in supplement or not filename.exists():return
    kinds={'3102':'concrete','3103':'tower','3111':'roof','3112':'roof'}
    for i,ring,k in joined(read(filename)['buildings'],stats):
        p=[local_xy(lat,lon,st) for lon,lat in ring]
        if len(p)>=3:yield p,{'building':kinds.get(k,'yes'),'gsi':k},i+1,True

def extrude(st,z,stats):
    kinds=Counter()
    walls=[]; heights=[];cnt=0
    mask=np.zeros((2700,2700),np.uint8)
    if z is not None:
        tri=z['F'][z['N'][z['F'][:,0],1]>.5]
        cv2.fillPoly(mask,[],1)
        for poly in np.round(z['P'][tri][:,:,[0,2]]+1350).astype('i'):cv2.fillConvexPoly(mask,poly,1)
        mask=cv2.dilate(mask,np.ones((4,4),'B'))
    added=0
    # OSM を先に全て登録。0.25m 格子で輪郭内部の共通部分を測る。
    used=np.zeros((10800,10800),'B') if st['name'] in supplement else None
    for r,t,key,gsi in outlines(st,stats):
        p=cv2.approxPolyDP(np.array(r,'f'),.13,True).reshape(-1,2)
        area=cv2.contourArea(p)
        if area<6:continue
        x,y=p.mean(0)
        if math.hypot(x,y)>(1290 if st['name']=='平塚' else 945):continue
        u=np.round(p*[1,-1]+1350).astype('i')
        samples=np.vstack((u,u.mean(0))).clip(0,2699).astype('i')
        if mask[round(1350-y),round(1350+x)] or mask[samples[:,1],samples[:,0]].mean()>.28:continue
        if used is not None:
            poly=np.rint((p*[1,-1]+1350)*4).astype('i').clip(0,10799)
            if gsi:
                x0,y0,w,h=cv2.boundingRect(poly)
                inside=cv2.fillPoly(np.zeros((h,w),'B'),[poly-np.array([x0,y0],'i')],1)
                interior=cv2.erode(inside,np.ones((3,3),'B'),borderType=cv2.BORDER_CONSTANT,borderValue=0)
                if np.any(interior & used[y0:y0+h,x0:x0+w]):continue
        if cv2.contourArea(p,oriented=True)<0:p=p[::-1].copy()
        tri=triangulate(p)
        if not tri:continue
        cv2.fillPoly(mask,[u],1)
        if used is not None:cv2.fillPoly(used,[poly],1)
        h,inferred=estimate(t,area,key);cnt+=inferred;added+=gsi
        heights.append(h)
        top=np.column_stack((p[:,0],np.full(len(p),h),-p[:,1]))
        bot=top.copy();bot[:,1]=0
        if gsi:
            kinds[t['gsi']]+=1
            if t['building']=='roof':bot[:,1]=h-.32
        q=np.roll(top,-1,axis=0);b=np.roll(bot,-1,axis=0)
        walls.append(np.concatenate([top[tri],np.stack([bot,b,q],1),np.stack([bot,q,top],1)]))
    stats['kinds']=dict(kinds)
    P=np.concatenate(walls).reshape(-1,3).astype('f')
    F=np.arange(len(P),dtype='I').reshape(-1,3)
    VB=np.repeat(np.arange(len(walls),dtype='I'),[len(q)*3 for q in walls])
    h=np.array(heights)
    osm=dict(P=P,F=F,VB=VB,height=h,lod=np.zeros(len(h)),N=normals(P[F]))
    if z is None:return osm,cnt,added
    osm['VB']+=len(z['height']);osm['F']+=len(z['P'])
    return {k:np.concatenate([z[k],v]) for k,v in osm.items()},cnt,added
def normals(p):
    x=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    return np.repeat(x/np.maximum(.00001,np.linalg.norm(x,axis=1,keepdims=True)),3,axis=0)
def shape(z,dem):
    P,N,F,VB,h,lod=[z[k] for k in ('P','N','F','VB','height','lod')]
    nh=len(h)
    # 最下階を斜面に埋め、棟ごとの床・屋上は水平に保つ。
    H=np.zeros(nh,'f')
    if dem is not None:
        from scipy.ndimage import map_coordinates
        v=map_coordinates(dem,[P[:,2]/8+256,P[:,0]/8+256],order=1)
        low=np.full(nh,np.inf);high=-low
        np.minimum.at(low,VB,v);np.maximum.at(high,VB,v)
        H[:]=high*.61+low*.39
        bottom=P[:,1]<.18
        P[bottom,1]-=(H-low+.7)[VB[bottom]]
    # 棟の最小外接矩形に合わせて寄棟の稜線を置く。屋根と外壁が離れないよう
    # 既存外周を軒に使い、中心が外形に入らない複雑な建物は元の屋根を残す。
    ix=np.flatnonzero((lod!=2)&(h>4.1)&(h<10.2))
    idx=F[np.abs(N[F[:,0],1])<.05]
    ids=VB[idx[:,0]]
    top=P[idx,1]>h[ids,None]-.13
    keep=top.sum(1)==2
    edges=idx[keep][top[keep]].reshape(-1,2)
    order=np.argsort(VB[edges[:,0]])
    edges=edges[order];limits=np.r_[0,np.bincount(VB[edges[:,0]],minlength=nh).cumsum()]
    extra=[];vbs=[]
    for i in ix:
        e=edges[limits[i]:limits[i+1]]
        if len(e)<3 or len(e)>14:continue
        xy=P[e[:,0]][:,[0,2]].copy()
        (x,y),(a,b),ang=cv2.minAreaRect(xy)
        if min(a,b)<3 or a*b>265:continue
        d=np.array([np.cos(np.deg2rad(ang)),np.sin(np.deg2rad(ang))])
        if a<b:d=d[::-1]*[-1,1];a,b=b,a
        if cv2.contourArea(cv2.convexHull(xy))<.68*a*b:continue
        q=P[e].copy()
        mid=np.array([x,h[i]+min(b*.22,2.4),y])
        ridge=np.array([d[0],0,d[1]])*max(.1,(a-b*.64)*.5)
        ends=mid+np.sign((q-mid)@ridge)[:,:,None]*ridge
        t=np.stack([q[:,0],q[:,1],ends[:,1]],1)
        cap=np.any(abs(ends[:,0]-ends[:,1])>.01,axis=1)
        t=np.concatenate((t,np.stack([q[:,0],ends[:,1],ends[:,0]],1)[cap]))
        rev=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,1]<0
        t[rev]=t[rev,::-1]
        extra.append(t);vbs.extend([i]*(len(t)*3))
    if extra:
        q=np.concatenate(extra).astype('f')
        N=np.concatenate((N,normals(q)));F=np.vstack((F,np.arange(len(P),len(P)+len(vbs),dtype='I').reshape(-1,3)))
        P=np.vstack((P,q.reshape(-1,3)));VB=np.r_[VB,np.array(vbs,dtype='I')]
    N/=np.maximum(1e-5,np.linalg.norm(N,axis=1,keepdims=True))
    P[:,1]+=H[VB]
    seed=(np.arange(nh)*2654435761%4294967296)/4294967296
    B=np.column_stack((h[VB],seed[VB])).astype('f')
    return P,N,F,B,H[VB],len(extra)
def landmarks(st,P,N,F):
    name=st['name'];out=[]
    el=read(RAW/'osm_named'/(st['slug']+'.json'))['elements']
    tris=P[F[N[F[:,0],1]>.6]]
    # 屋根の三角形内にある候補だけを採用し、外周・吹抜け・隣棟を除く。
    footprints={q['id']:q for q in read(RAW/'osm_bldg'/(st['slug']+'.json'))}
    for key in names[name]:
        opts=[e for e in el if e['tags']['name']==key and 'lat' in e.get('center',e)]
        if name in west:
            # 建物自体の name があれば同名の店や境内の点よりも優先。
            options=[]
            for b in footprints.values():
                if b.get('tags',{}).get('name')!=key or not b.get('geometry'):continue
                q=b['geometry']
                options.append(dict(id=b['id'],center={k:np.mean([p[k] for p in q]) for k in ('lat','lon')}))
            opts=options or opts
            if not opts:continue
        def xy(e):
            p=e.get('center',e)
            return local_xy(p['lat'],p['lon'],st)
        e=min(opts,key=lambda q:math.hypot(*xy(q)))
        x,y=xy(e)
        rad=68 if key in ('カレッタ汐留','テラスモール湘南','ららぽーと湘南平塚') else 36
        t=tris[(tris[:,:,0].min(1)<x+rad)&(tris[:,:,0].max(1)>x-rad)&(tris[:,:,2].min(1)<-y+rad)&(tris[:,:,2].max(1)>-y-rad)]
        dx=np.arange(-rad,rad+1,1.);X,Z=np.meshgrid(x+dx,-y+dx);height=np.full_like(X,-999)
        for a,b,c in t:
            u,v=b-a,c-a
            det=u[0]*v[2]-v[0]*u[2]
            if abs(det)<.01:continue
            r=((X-a[0])*v[2]-(Z-a[2])*v[0])/det;s=((Z-a[2])*u[0]-(X-a[0])*u[2])/det
            height=np.maximum(height,np.where((r>=0)&(s>=0)&(s+r<=1),a[1]+r*u[1]+s*v[1],-999))
        dist=np.hypot(X-x,Z+y)
        score=height*np.where(dist<rad,.54,.2)-dist
        score+=np.minimum(7,cv2.distanceTransform((height>-999).astype('B'),cv2.DIST_L2,5))
        # 大きな街区では隣の超高層棟が同じ探索窓に入る。名称の外周で必ずクリップ。
        poly=rings(footprints[e['id']],st) if e['id'] in footprints else []
        if poly:
            mask=np.zeros_like(X,dtype='B')
            for q in poly:
                pts=(np.asarray(q)-[x,y])*[1,-1]+rad
                cv2.fillPoly(mask,[pts.round().astype('i')],1)
            valid=cv2.erode(mask,np.ones((5,5),'B'))>0
            if np.any(valid&(height>-999)):score[~valid]=-1e6
        if key=='カレッタ汐留':score[height>60]=-1e6
        j,i=np.unravel_index(score.argmax(),score.shape)
        if name in west and (height[j,i]<=-999 or (not poly and dist[j,i]>10) or
                            (poly and not mask[j,i])):continue
        assert height[j,i]>-999
        out.append(dict(name=key,source=key,osm=e['id'],center=[round(x,2),round(y,2)],x=round(X[j,i],3),y=round(-Z[j,i],3),h=round(height[j,i],3)))
    return out
def build_city(n):
    st=stations[n];slug=st['slug']
    ground=area(st);rails=railways(st)
    dem=hill(st,rails,ground) if n in terrain else None
    z=None;cnt=added=0;vector={}
    if manifest['stations'].get(n):
        z=dict(np.load(RAW/'built'/(slug+'.npz')))
    if n in supplement:z,cnt,added=extrude(st,z,vector)
    P,N,F,B,H,pitch=shape(z,dem)
    marks=landmarks(st,P,N,F)
    stats=dict(buildings=len(z['height']),lod2=int(sum(z['lod']==2)),lod1=int(sum(z['lod']==1)),osm=int(sum(z['lod']==0)),inferred=cnt,pitch=pitch)
    stats.update(gsi=added,osm=stats['osm']-added,vertices=len(P),vector=vector)
    print(n,stats,[(q['name'],round(q['x']),round(q['y']),round(q['h'])) for q in marks],flush=True)
    if dem is not None:H.astype('<f4').tofile(GEO/(slug+'.floor'))
    meta=dict(station=n,stats=stats,rails=rails,landmarks=marks,terrain=dem is not None,market=False)
    save(GEO/(slug+'.json'),meta)
    save(GEO/(slug+'_ground.json'),ground)
    write_glb(GEO/(slug+'.glb'),[('buildings',P,N,B,F)])
def shinagawa():
    st=stations['品川'];out=[]
    for e in read(RAW/'osm_base/rails.json'):
        if '京浜急行' not in str(e.get('tags')):continue
        p=coords(e,st)
        if p and min(math.hypot(*q) for q in p)<800:
            out.append(dict(route='keikyu',level=level(e['tags']),pts=p))
    print('品川・京急',len(out))
    save(GEO/'keikyu.json',out)
if __name__=='__main__':
    if len(sys.argv)==1:shinagawa()
    if '--ground' in sys.argv:
        for n in sys.argv[2:] or names:
            st=stations[n]
            a=area(st)
            print(n,'水路',len(a['channels']))
            save(GEO/(st['slug']+'_ground.json'),a)
            if n in terrain:hill(st,railways(st),a)
    else:
        for n in sys.argv[1:] or names:build_city(n)
