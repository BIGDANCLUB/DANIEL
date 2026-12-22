"""街中カメラ用の中景。地図の画素が広がる範囲だけ、実線形と細かい地表色で補う。"""
from tokaido_atlas import *
from geo_area_build import WIDTH

stations4=['横浜','川崎','平塚','熱海','小田原','真鶴','湯河原','品川','東京']
def generate():
    table={}
    p=np.asarray(Image.open(GEO/'coast.jpg'))
    rng=np.random.default_rng(301)
    # 奥行き約4 kmまで使用。外周で地図へクロスフェード。
    size=2048; m=4
    surfaces={}
    for n in stations4:
        st=stations[n]
        key=st['slug']
        c=(np.array([st['lon'],st['lat']])-origin)*scale
        sx=math.cos(math.radians(origin[1]))/math.cos(math.radians(st['lat']))
        axis=(np.arange(size,dtype='f')-(size-1)*.5)*m
        u,v=np.meshgrid((c[0]+sx*axis)/23.4375+2048,(c[1]+axis)/23.4375+2048)
        a=cv2.remap(p,u.astype('f'),v.astype('f'),cv2.INTER_LINEAR)
        base=cv2.GaussianBlur(a,(0,0),5).astype('f')
        field=rng.standard_normal((size,size),dtype='f')
        # 近景の屋根・樹冠が小さくなる先は色の粒だけで表す。
        mass=cv2.resize(rng.standard_normal((631,631),dtype='f'),(size,size),interpolation=cv2.INTER_NEAREST)
        fine=cv2.resize(rng.standard_normal((1224,1224),dtype='f'),(size,size),interpolation=cv2.INTER_NEAREST)
        r,g,b=base.transpose(2,0,1)
        sea=np.clip((b-r-18)/53,0,1)
        hills=np.clip((g-r-8)/44,0,1)
        mask=(1-sea)*(1-.59*hills)
        shade=field*19+fine*26+mass*27
        for i in range(3):
            a[:,:,i]=np.clip(a[:,:,i]*.26+base[:,:,i]*.74+(shade-20)*mask,4,249).astype('B')
        surfaces[n]=(a,c,np.array([sx,1]))
        table[key]='fringe_'+key+'.jpg'
    # 幹線と水路は実在の座標を使う。手前の個別メッシュには変更を加えない。
    for layer in ['water','roads','rails']:
        for e in read(BASE/(layer+'.json')):
            t=e.get('tags',{})
            if t.get('tunnel')=='yes' or t.get('railway')=='subway':continue
            for q in features(e):
                if len(q)<2:continue
                lo,hi=q.min(0),q.max(0)
                for a,c,s in surfaces.values():
                    if max(*(lo-c),*(c-hi))>4170:continue
                    pts=np.rint((q-c)/(s*m)+(size-1)*.5).astype('i')
                    if layer=='water':
                        if np.array_equal(pts[0],pts[-1]) and t.get('waterway')!='river':
                            cv2.fillPoly(a,[pts],(32,107,156))
                        elif t.get('waterway') in ('river','canal'):
                            cv2.polylines(a,[pts],False,(28,98,149),4,cv2.LINE_AA)
                    elif layer=='roads':
                        w=max(1,round(WIDTH.get(t.get('highway'),7)/m))
                        cv2.polylines(a,[pts],False,(174,171,161),w+1,cv2.LINE_AA)
                        cv2.polylines(a,[pts],False,(80,83,89),w,cv2.LINE_AA)
                    else:cv2.polylines(a,[pts],False,(67,59,55),1,cv2.LINE_AA)
        print(layer,flush=True)
    for n,(a,c,s) in surfaces.items():
        Image.fromarray(a).save(GEO/table[stations[n]['slug']],quality=90)
    save(GEO/'fringe.json',table)
if __name__=='__main__':generate()
