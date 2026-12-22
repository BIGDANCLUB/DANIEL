"""標高タイルと OSM 海岸線を同一の東・南メートル格子へ変換。"""
from tokaido_prepare import *
from functools import lru_cache
import cv2
from PIL import Image
GEO=ROOT/'graphics/geo'
def save(path,d):
    path.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf8')
def xyz(lon,lat,z):
    n=(2**z)*256
    return (lon+180)*(n/360)-.5, (1-np.arcsinh(np.tan(np.deg2rad(lat)))/np.pi)*(n*.5)-.5
@lru_cache(96)
def tile(z,x,y):
    path=RAW/'dem'/str(z)/str(x)/f'{y}.png'
    if not path.exists():return None
    r,g,b=np.array(Image.open(path).convert('RGB'),np.int32).transpose(2,0,1)
    v=r*65536+g*256+b
    return np.where(v==8388608,np.nan,np.where(v>=8388608,v-16777216,v)*.01).astype('f')
def sample(lon,lat,z):
    xx,yy=xyz(lon,lat,z)
    i,j=int(xx.min()//256),int(yy.min()//256)
    n,m=int(xx.max()//256)+1,int(yy.max()//256)+1
    a=np.full(((m-j)*256,(n-i)*256),np.nan,'f')
    for x in range(i,n):
        for y in range(j,m):
            t=tile(z,x,y)
            if t is not None:a[(y-j)*256:(y-j+1)*256,(x-i)*256:(x-i+1)*256]=t
    X,Y=np.meshgrid((xx-i*256).astype('f'),(yy-j*256).astype('f'))
    return cv2.remap(a,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
@lru_cache(1)
def coast():
    return [np.array([(p['lon'],p['lat']) for p in w['geometry']]) for w in read(RAW/'osm_base/coast.json')]
def grid(lon,lat,r,N,z,high=None):
    a=np.linspace(-r,r,N)
    dx=111320*math.cos(math.radians(lat))
    X,Y=lon+a/dx,lat-a/110946
    h=sample(X,Y,z)
    if high:
        for st in high:
            i=np.where(abs(X-st['lon'])<.023)[0];j=np.where(abs(Y-st['lat'])<.019)[0]
            if i.size*j.size==0:continue
            sub=np.ix_(j,i)
            b=sample(X[i],Y[j],14)
            k=np.clip((2030-np.hypot((X[i]-st['lon'])*dx,(Y[j,None]-st['lat'])*110946))/520,0,1)
            h[sub]=np.where((k>0)&np.isfinite(b),k*b+(1-k)*np.nan_to_num(h[sub]),h[sub])
    # 海岸線を隔壁にして閉領域を分類。小島・桟橋は有向線の陸側（左）を使う。
    cut=np.ones(h.shape,np.uint8)
    seed=np.zeros(h.shape,'f')
    for w in coast():
        if w[:,0].max()<X[0] or w[:,0].min()>X[-1] or w[:,1].max()<Y[-1] or w[:,1].min()>Y[0]:continue
        pts=(w-[lon,lat])*[dx,-110946]*((N-1)*.5/r)+(N-1)*.5
        cv2.polylines(cut,[pts.round().astype(np.int32)],False,0)
        d=np.diff(pts,axis=0)
        L=np.hypot(*d.T)
        n=d[:,::-1]*[1,-1]/np.maximum(.01,L[:,None])
        for side in [-1,1]:
            q=((pts[1:]+pts[:-1])*.5+side*n*1.4).round().astype(int)
            ok=(q.min(1)>=0)&(q.max(1)<N)
            np.add.at(seed,(q[ok,1],q[ok,0]),side*L[ok])
    if z==11:
        outside=(X<138.98)|(X>139.88)|(Y[:,None]<35.03)|(Y[:,None]>35.74)
        cut[outside]=0
    num,idx=cv2.connectedComponents(cut,connectivity=4)
    v=np.bincount(idx.ravel(),np.isfinite(h).ravel()*2.-1)+np.bincount(idx.ravel(),seed.ravel())*6
    water=v[idx]<0
    water[cut==0]=False
    if z==11:water[outside]=~np.isfinite(h[outside])
    h=np.maximum(0,np.nan_to_num(h))
    h[water]=0
    return h,water
def hill(st,rails,ground):
    name=st['name'];hot=name!='小田原'
    N=513;r=2048
    h,w=grid(st['lon'],st['lat'],r,N,14)
    h=cv2.GaussianBlur(h,(5,5),.86)
    datum=float(h[256,256]);h-=datum
    if not hot:h*=.57
    mask=np.ones(h.shape,np.uint8)
    for rail in rails:
        if rail['level']<0:continue
        coords=np.array(rail['pts'])*[.125,-.125]+256
        cv2.polylines(mask,[coords.round().astype(np.int32)],False,0,4)
    band=cv2.distanceTransform(mask,cv2.DIST_L2,5)*8
    x,y=np.meshgrid((np.arange(N)-256)*8,(np.arange(N)-256)*8)
    flat=np.maximum(np.clip(band/58,0,1),np.clip((np.hypot(x,y)-220)/240,0,1))
    h=h*flat*flat*(3-2*flat)
    if hot:
        h[w]=-datum-1
    print(name,'station elevation',datum,'min max',h.min(),h.max())
    ground.update(datum=datum,sea=-datum-1 if hot else -datum*.57)
    (GEO/(st['slug']+'.dem')).write_bytes(np.round(h*50).clip(-32767,32767).astype('<i2').tobytes())
    # 裾のテクスチャも同じ海岸線。砂浜は OSM 面、沖は岸からの距離で色を変える。
    n=2049
    water=cv2.resize(w.astype(np.uint8),(n,n),interpolation=cv2.INTER_NEAREST)
    shade=cv2.resize(h,(n,n))
    forest=np.clip((shade-(24 if hot else 12))/49,0,1)
    rng=np.random.default_rng(53)
    noise=rng.normal(0,7,(n,n)).astype('f')+cv2.resize(rng.normal(0,11,(375,375)).astype('f'),(n,n))
    land=np.array([124,120,113],np.float32)+forest[:,:,None]*[-80,-44,-81]+noise[:,:,None]
    if hot:
        # 防波堤と護岸のみ、地表メッシュより細かい 2 m 間隔でマスクを再計算。
        water=grid(st['lon'],st['lat'],r,n,14)[1].astype('B')
        dis=cv2.distanceTransform(water,cv2.DIST_L2,5)
        edges=np.exp(-dis*.018)
        land[water==1]=(np.array([9,72,122])+edges[:,:,None]*[3,94,37]+noise[:,:,None]*.31)[water==1]
        # 駅前の道路データが終わる外縁も、同じ位置にある広域の道と鉄道につなぐ。
        for k,c,thick in [('roads',(82,82,84),6),('rails',(87,71,57),3)]:
            dx=111320*math.cos(math.radians(st['lat']))
            for e in read(RAW/'osm_base'/(k+'.json')):
                p=e.get('geometry',[])
                if not p or e.get('tags',{}).get('tunnel')=='yes' or not any(abs(q['lat']-st['lat'])<.021 and abs(q['lon']-st['lon'])<.025 for q in p):continue
                q=np.rint([[(v['lon']-st['lon'])*dx*.5+1024,(st['lat']-v['lat'])*55473+1024] for v in p]).astype('i')
                cv2.polylines(land,[q],False,c,thick)
        xx,yy=np.ogrid[-1024:1025,-1024:1025]
        # 市街地の外で DEM に合わせて斜面の緑を増やす。
        edge=np.clip((np.hypot(xx,yy)-390)/200,0,1)
        mass=cv2.resize(rng.normal(0,1,(160,160)).astype('f'),(n,n))
        f=edge*np.clip((shade+55+mass*12)/75,0,.94)*(water==0)
        land+=f[:,:,None]*(np.array([33,83,29])+noise[:,:,None]*1.4-land)
    if hot and name!='熱海':
        # 勾配の強いところ、道路と水際から離れた山腹を、街路・護岸と区別。
        gradient=np.hypot(*np.gradient(cv2.GaussianBlur(shade,(0,0),5)))/2
        mask=(water==0).astype('B')
        for road in ground['roads']:
            pts=np.round(np.asarray(road['pts'])*[.5,-.5]+1024).astype('i')
            cv2.polylines(mask,[pts],False,0,round(road['width']/2)+1)
        for rail in rails:
            if rail['level']>=0:
                pts=np.round(np.asarray(rail['pts'])*[.5,-.5]+1024).astype('i')
                cv2.polylines(mask,[pts],False,0,7)
        d=cv2.distanceTransform(mask,cv2.DIST_L2,5)
        # 道路の密度・起伏に応じて宅地の舗装、芝地、濃い緑を連続的に変える。
        rural=np.clip((d-2)/20,0,1)*np.clip(.14+1.9*gradient+.16*mass+.35*edge,0,.96)
        land+=rural[:,:,None]*(np.array([60,93,39])+noise[:,:,None]*1.5-land)
        land[water==0]*=.89
    for p in ground['beach']:
        cv2.fillPoly(land,[np.round(np.array(p['ring'])*[.5,-.5]+1024).astype('i')],(211,182,126))
    Image.fromarray(land.clip(0,255).astype('uint8')).save(GEO/(st['slug']+'_terrain.jpg'),quality=93)
    return h
