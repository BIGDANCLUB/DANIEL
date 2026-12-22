"""全線と駅近傍の陰影図。DEM・海岸線・河道・道路などを共通のメートル格子に焼く。"""
from tokaido_dem import *
from geo_write import chains
BASE=RAW/'osm_base'
origin=[139.42,35.39]
scale=np.array([111320*math.cos(math.radians(origin[1])),-110946])
def xy(geom):
    return (np.array([(p['lon'],p['lat']) for p in geom])-origin)*scale
def features(e):
    if e.get('geometry'):return [xy(e['geometry'])]
    paths=[xy(m['geometry']).tolist() for m in e.get('members',[]) if m.get('geometry') and m['role']=='outer']
    return [np.array(x) for x in chains(paths)]
def base():
    N=4097;r=48000;px=(N-1)*.5/r
    h,sea=grid(*origin,r,N,11,stations.values())
    print('DEM',h.max(),sea.mean(),flush=True)
    def lines(layer):
        for e in read(BASE/(layer+'.json')):
            for q in features(e):
                if len(q)<2:continue
                pts=np.rint(q*px+N//2).astype('i')
                yield pts,e.get('tags',{}),np.array_equal(pts[0],pts[-1])
    water=np.zeros(h.shape,'B');wood=water.copy();ways=wood.copy();rail=wood.copy()
    for p,t,loop in lines('water'):
        if loop and t.get('waterway') not in ('river','stream','canal'):cv2.fillPoly(water,[p],255)
        elif not loop and t.get('waterway') in ('river','canal'):
            cv2.polylines(water,[p],False,255,4 if t.get('name') in ('多摩川','酒匂川','相模川') else 1)
    for p,t,loop in lines('parks'):
        if loop and t.get('boundary')!='national_park':cv2.fillPoly(wood,[p],235)
    for p,t,loop in lines('roads'):
        if t.get('tunnel')!='yes':cv2.polylines(ways,[p],loop,240,2 if t.get('highway')=='motorway' else 1,cv2.LINE_AA)
    for p,t,loop in lines('rails'):
        if t.get('tunnel')!='yes' and t.get('railway')!='subway':cv2.polylines(rail,[p],False,215,1,cv2.LINE_AA)
    print('水面',water.mean(),flush=True)
    # 近傍は z14 で起伏を補い、3 km ごとに地形を分割する。
    def normal(a):
        u,v=np.gradient(a)
        return np.hypot(u,v)*px
    rng=np.random.default_rng(1431)
    slope=normal(h)
    forest=np.maximum(wood/255.,np.maximum(np.clip((h-38)/120,0,1),np.clip((slope-.042)*9,0,1)*.74)).astype('f')
    forest=cv2.GaussianBlur(forest,(7,7),1.1)
    # 大気遠近と斜光。広い山麓から小さな尾根まで二段の法線に分ける。
    broad=cv2.GaussianBlur(h,(35,35),6)
    dz,dx=np.gradient(.73*h+.27*broad)
    dx*=px*3.4;dz*=px*3.4
    diffuse=(.77+.59*dx-.45*dz)/np.sqrt(1+dx*dx+dz*dz)
    light=np.clip(.22+1.23*diffuse,.14,1.42)
    shadow=np.clip((broad-h)*.018,-.28,.4)
    light*=1-shadow
    detail=rng.normal(0,1,h.shape).astype('f')
    azure=cv2.distanceTransform(sea.astype('B'),cv2.DIST_L2,5)
    edge=np.exp(-azure/32)
    blocks=cv2.resize(rng.normal(0,1,(1550,1550)).astype('f'),(N,N),interpolation=cv2.INTER_NEAREST)
    out=np.empty((N,N,3),'B')
    for k in range(3):
        city=[144,139,134][k]+blocks*26+detail*35
        green=[52,111,55][k]+detail*13+blocks*7
        c=((1-forest)*city+forest*green)*light
        c=np.where(water>0,[38,131,176][k],c)
        c=np.where(sea,[20,94,155][k]+edge*[13,75,42][k]+detail*3,c)
        c=np.where(ways>0,c*.38+[224,205,169][k]*.62,c)
        c=np.where(rail>0,c*.32+[55,57,68][k]*.68,c)
        out[:,:,k]=np.clip(c,7,251).astype('B')
    # 境界は admin 元線を切らずに保持。海面上の延長は除外。
    boundaries=[]
    for e in read(BASE/'admin.json'):
        if not e.get('geometry'):continue
        q=xy(e['geometry'])
        if len(q)<2:continue
        if np.min(np.linalg.norm(q-[-28800,27300],axis=1))<18000 or np.min(np.linalg.norm(q-[26000,-19700],axis=1))<18000:
            if e.get('tags',{}).get('maritime')=='yes':continue
            boundaries.append((cv2.approxPolyDP(q.astype('f'),7,False).reshape(-1,2).astype(float)/1000).round(4).tolist())
    save(GEO/'boundaries.json',boundaries)
    Image.fromarray(out).save(GEO/'coast.jpg',quality=96,subsampling=0)
    Image.fromarray(out).resize((1024,1024)).save(ROOT/'out/review2/coast.jpg',quality=90)
    np.round(h*10).astype('<u2').tofile(GEO/'coast.dem')
    print(len(boundaries),'県境')
if __name__=='__main__':
    base()
