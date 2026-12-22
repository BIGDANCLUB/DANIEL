"""第4版の外周。取得済みの層だけで地図と市街地の共用データを作る。"""
from tokaido_atlas import *
WIDE=RAW/'wide'
# 3 km パッチにつき64区間。内図のちょうど2倍の画素間隔。
L,T,R,B=-93,-78,135,93
step=3000/64
nx,nz=(R-L)*64//3+1,(B-T)*64//3+1
X=np.linspace(L,R,nx)*1000
Z=np.linspace(T,B,nz)*1000
available={p.stem for p in WIDE.glob('*.json')}
def elements(k):
    if k not in available:return []
    return read(WIDE/(k+'.json'))
def paths(k):
    for e in elements(k):
        for line in features(e):
            if len(line)<2:continue
            pts=np.rint((line-[X[0],Z[0]])/step).astype('i')
            yield pts,e.get('tags',{})

def elevation():
    h=sample(origin[0]+X/scale[0],origin[1]+Z/scale[1],11)
    # 欠測は海。海岸線があれば細い防波堤・港の輪郭を復元する。
    sea=~np.isfinite(h)
    if 'coast' in available:
        split=np.ones_like(h,'B')
        seeds=np.zeros_like(h)
        for p,t in paths('coast'):
            cv2.polylines(split,[p],False,0)
            d=np.diff(p,axis=0)
            length=np.hypot(*d.T)
            for sign in [1,-1]:
                q=np.rint(.5*(p[1:]+p[:-1])+sign*d[:,::-1]*[1,-1]*1.35/np.maximum(.01,length[:,None])).astype('i')
                valid=(q.min(1)>=0)&(q[:,0]<nx)&(q[:,1]<nz)
                np.add.at(seeds,(q[valid,1],q[valid,0]),length[valid]*sign)
        # 湾口の微小な途切れで全体が同じ領域になるのを防ぐため、
        # 海岸から離れた画素は DEM の判定を固定し、近傍だけ向きで補正。
        near=cv2.distanceTransform(split,cv2.DIST_L2,5)
        land=cv2.morphologyEx((~sea).astype('B'),cv2.MORPH_CLOSE,np.ones((3,3),'B'))
        sign=cv2.GaussianBlur(seeds,(9,9),1.4)
        shore=near<=3.5
        sea=np.where(shore,(sign+.07*(land.astype('f')-.5))<0,land==0)&(split!=0)
        print('海の割合',sea.mean(),flush=True)
    # 欠測付近は海へ向かって下げる。山頂は平滑化しない。
    h=np.maximum(0,np.nan_to_num(h))
    h[sea]=0
    return h,sea

def lines(k,shape):
    mask=np.zeros(shape,'B')
    for pts,t in paths(k):
        if t.get('tunnel') not in (None,'no') or t.get('maritime')=='yes':continue
        if k=='water':
            if np.array_equal(pts[0],pts[-1]) and t.get('waterway')!='river':
                cv2.fillPoly(mask,[pts],255)
            else:cv2.polylines(mask,[pts],False,210,1,cv2.LINE_AA)
        elif k=='roads':
            cv2.polylines(mask,[pts],False,220 if t.get('highway')=='motorway' else 142,1,cv2.LINE_AA)
        elif k=='rails':cv2.polylines(mask,[pts],False,188,1,cv2.LINE_AA)
        elif k=='admin':cv2.polylines(mask,[pts],False,98,1,cv2.LINE_AA)
    return mask

def build():
    print('広域',sorted(available),'READY',(WIDE/'READY').exists(),flush=True)
    h,sea=elevation()
    iz,ix=np.unravel_index(h.argmax(),h.shape)
    stats=dict(bounds=[L,T,R,B],size=[nx,nz],step=step,layers=sorted(available),ready=(WIDE/'READY').exists(),
               peak=[X[ix]/1000,Z[iz]/1000,float(h.max())],tiles=len(list((RAW/'dem/11').glob('*/*.png'))))
    print(stats,flush=True)
    np.rint(h*10).astype('<u2').tofile(GEO/'wide.dem')
    # 川・湖・道路・鉄道は DEM 同様の格子に一本化。県境は近傍の注釈より控えめに。
    water,roads,rails,admin=[lines(k,h.shape) for k in ('water','roads','rails','admin')]
    grad=np.hypot(*np.gradient(h))/step
    forest=np.maximum(np.clip((h-38)/120,0,1),np.clip((grad-.042)*9,0,1)*.74)
    # 市の名称点のごく近傍では平らな場所を市街色に寄せる。地名は画面には足さない。
    city=np.ones_like(h,'B')
    for e in elements('places'):
        if e.get('tags',{}).get('place')!='city' or 'lat' not in e:continue
        i,j=np.rint((xy([e])[0]-[X[0],Z[0]])/step).astype(int)
        if 0<=i<nx and 0<=j<nz:city[j,i]=0
    forest*=1-.83*np.clip(1-cv2.distanceTransform(city,cv2.DIST_L2,5)/48,0,1)*np.clip(1-grad*10,0,1)
    forest=cv2.GaussianBlur(forest,(5,5),.72)
    broad=cv2.GaussianBlur(h,(19,19),3)
    dz,dx=np.gradient(.73*h+.27*broad)
    dx*=3.4/step;dz*=3.4/step
    light=np.clip(.22+1.23*(.77+.59*dx-.45*dz)/np.sqrt(1+dx*dx+dz*dz),.14,1.42)
    light*=1-np.clip((broad-h)*.018,-.28,.4)
    del dx,dz,grad,broad,city
    edge=np.exp(-cv2.distanceTransform(sea.astype('B'),cv2.DIST_L2,5)/16)
    rng=np.random.default_rng(417)
    detail=rng.standard_normal(h.shape,dtype='f')
    blocks=cv2.resize(rng.standard_normal((nz*3//4,nx*3//4),dtype='f'),(nx,nz),interpolation=cv2.INTER_NEAREST)
    # 積雪を描く高山帯も DEM の沢と尾根に沿わせる。
    high=np.clip((h-1870)/800,0,1)
    crest=np.clip((h+180*(light-.85)+blocks*45-2490)/430,0,1)
    out=np.empty((nz,nx,3),'B')
    for k in range(3):
        city=[144,139,134][k]+blocks*25+detail*19
        green=[52,111,55][k]+detail*8+blocks*6
        green+=high*([103,117,125][k]-green)
        green+=crest*([224,235,244][k]-green)
        c=((1-forest)*city+forest*green)*light
        del green,city
        for mask,color,strength in [(admin,[238,222,162],.36),(water,[38,131,176],1.),
                                    (roads,[224,205,169],.59),(rails,[55,57,68],.57)]:
            c+=(color[k]-c)*mask*(strength/255)
        c=np.where(sea,[20,94,155][k]+edge*[13,75,42][k]+detail*2,c)
        out[:,:,k]=np.clip(c,7,251).astype('B')
    Image.fromarray(out).save(GEO/'wide.jpg',quality=95,subsampling=0)
    save(GEO/'wide.json',stats)
if __name__=='__main__':build()
