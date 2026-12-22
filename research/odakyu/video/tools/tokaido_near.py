"""駅ごとの地形と OSM の市街地を、寄り用の地表に焼き込む。"""
from tokaido_city import *
def detail(n):
    st=stations[n];slug=st['slug'];radius=1300;N=769
    ground=area(st)
    h,sea=grid(st['lon'],st['lat'],radius,N,14)
    rng=np.random.default_rng(91)
    noise=rng.normal(0,1,(N,N)).astype('f')
    dz,dx=np.gradient(cv2.GaussianBlur(h,(7,7),1.5))
    slope=np.hypot(dx,dz)
    light=np.clip(.31+(.74+.57*dx-.42*dz)/np.sqrt(1+slope*slope),.27,1.45)
    forest=np.maximum(np.clip((slope-.16)*2.6,0,1),np.clip((h-50)/82,0,1))
    color=np.array([163,154,142])+forest[:,:,None]*[-96,-42,-81]
    color*=light[:,:,None]
    color+=noise[:,:,None]*14
    dis=cv2.distanceTransform(sea.astype('B'),cv2.DIST_L2,5)
    color[sea]=np.array([19,105,162])+np.exp(-dis[sea,None]/90)*[16,70,46]
    im=color.clip(0,255).astype('B')
    def pts(p):return (np.array(p)*[384/radius,-384/radius]+384).round().astype('i')
    for key,c in [('water',(31,126,176)),('parks',(81,128,51)),('rail_area',(102,91,77)),('beach',(241,203,151))]:
        for p in ground[key]:cv2.fillPoly(im,[pts(p['ring'])],c)
    for p in ground['roads']:
        if p['level']>=0:cv2.polylines(im,[pts(p['pts'])],False,(100,103,109),max(1,round(p['width']*.32)),cv2.LINE_AA)
    for rail in railways(st):
        if rail['level']>=0:cv2.polylines(im,[pts(rail['pts'])],False,(53,47,45),2,cv2.LINE_AA)
    roofs=[]
    for e in read(RAW/'osm_bldg'/(slug+'.json')):
        t=e.get('tags',{})
        if 'building' not in t:continue
        for poly in rings(e,st):
            p=pts(poly)
            a=cv2.contourArea(p)
            if a<=2:continue
            y=estimate(t,a*11,e['id'])[0]
            roofs.append((p,min(30,round(y*.26))))
    for p,h in roofs:cv2.fillPoly(im,[p+[h,-h]],(38,41,54))
    swatches=[(122,133,141),(229,218,203),(199,194,192),(133,117,110),(219,224,226),(102,91,85),(190,178,160)]
    for p,h in roofs:
        cv2.fillPoly(im,[p],swatches[rng.integers(len(swatches))])
    Image.fromarray(im).save(GEO/(slug+'_near.jpg'),quality=94,subsampling=0)
    return len(roofs)
if __name__=='__main__':
    near={}
    for n,st in stations.items():
        slug=st['slug']
        if all((RAW/f/(slug+'.json')).exists() for f in ('osm_area','osm_bldg','osm')):
            path=GEO/(slug+'_near.jpg')
            if path.exists() and 'force' not in sys.argv:
                near[slug]=read(GEO/'near.json').get(slug,True);continue
            near[slug]=detail(n);print(n,near[slug],flush=True)
    save(GEO/'near.json',near)
