"""Measure the visible Henley in display sRGB and the evaluated arm at each hem."""
from girth import *
from expression import array
from jersey import CUFF
from physique import arm_frame

def sleeves(r):
    pose(r,'rest')
    dg=bpy.context.evaluated_depsgraph_get()
    o=part(r,'Skin').evaluated_get(dg)
    p=array(o)
    tri=np.array([a.vertices[:] for a in o.data.loop_triangles])
    out=[]
    for sign,s in [(-1,1),(1,3)]:
        # Intersect each upper arm with the oblique cutting plane in the bind pose.
        d=arm_frame(p)[0]-CUFF
        a,b=tri.ravel(),np.roll(tri,1,1).ravel()
        k=(d[a]<0)&(d[b]>=0)&(p[a,0]*sign>17)
        a,b=a[k],b[k]
        q=p[a]+(p[b]-p[a])*(d[a]/(d[a]-d[b]))[:,None]
        rim=array(part(r,f'Binding.{s:03d}').evaluated_get(dg))
        for axis,label in [([.893*sign,0,.451],'左右'),([0,1,0],'前後')]:
            u=np.array(axis)/np.linalg.norm(axis)
            diam,outer=[np.ptp(t@u)*10 for t in (q,rim)]
            out.append([('右腕・' if sign<0 else '左腕・')+label,diam,outer,outer-diam])
    return out

def colors(official):
    rows=[]
    for angle in (0,180):
        ref=cv2.imread(str(SRC/f'mike_{angle:03d}.png'))
        _,ground,scale=source(angle)
        if official:
            model=cv2.imread(str(TMP/f'arm{angle}.jpg'))
            cx,cy,s=model.shape[1]*.5,model.shape[0]*.5,model.shape[1]/129.5
            ground2=cy+122.2*s
        else:
            model=cv2.imread(str(TMP/f'jersey{angle}.jpg'))
            cx,cy,s=model.shape[1]*.5,model.shape[0]*.5,model.shape[1]/101.8
            ground2=cy+123.5*s
        def lab(im,x0,z0,px,waist):
            a=cv2.cvtColor(im.astype('f')/255,cv2.COLOR_BGR2Lab)
            y,x=np.indices(im.shape[:2])
            x=(x-x0)/px;z=(z0-y)/px
            def both(x0,x1,z0,z1):
                return a[(abs(x)>x0)&(abs(x)<x1)&(z>=z0)&(z<z1)]
            pieces=[both(3,16,138,149),both(19,26,143,148),both(0,14,waist+10,133),both(0,14,waist,waist+7)]
            return np.stack([p.mean(0,dtype=float) for p in [*pieces,np.vstack(pieces)]])
        target=lab(ref,512,ground,scale,118)
        model_lab=lab(model,cx,ground2,s*191/188,110)
        for label,a,b in zip(['胸' if angle==0 else '肩甲骨','袖','胴','腰','4領域全体'],target,model_lab):
            rows.append([angle,label,a,b,np.linalg.norm(a-b)])
    return rows

def pinholes(m):
    from turn import frame,geometry
    v,f=geometry(m)
    v[:,2]-=1.39
    # Restrict to the strip below the shoulders.
    z=v[f,2]
    f=f[(z.min(1)<.13)&(z.max(1)>-.13)]
    errors=[]
    for i in range(120):
        depth=frame(v,f,.26,i*1.5,1100,364)
        a=(depth>1e5).astype('uint8')
        _,labels,stats,centers=cv2.connectedComponentsWithStats(a)
        for (x,y,w,h,n),(cx,cy) in zip(stats[1:],centers[1:]):
            if x==0 or y==0 or y+h>=364 or x+w>=1100 or n<2:continue
            errors.append((i*1.5,float(cx),float(cy),int(n)))
    return errors

if __name__=='__main__':
    def fmt(x):return ' / '.join('%.2f'%v for v in x)
    reset();m=load('mike')
    report=['# Mike のシャツの測定','', '## 袖口の直径','',
            '初期姿勢の腕を袖口の傾きに合わせて平面で切断し、骨と細分化を適用した肌の断面と、袖端の縫い目を含む外径を比較。単位は mm。左右は本人から見た向き。','',
            '|腕と測定方向|上腕|袖口|径の差|','|---|---:|---:|---:|']
    for label,a,b,d in sleeves(m):report.append(f'|{label}|{a:.2f}|{b:.2f}|{d:+.2f}|')
    report+=['','## オリーブ色','',
             '上段の設定画の原寸画像と、中段を構成する Cycles の JPEG を使用。表示後の sRGB 画素を D65 の CIELAB に変換し、ボタンや背景が入らない左右対称の領域ごとに平均を取り、色差 ΔE76 を算出した。全体は4領域の全画素の平均。',
             '','|方向|部位|設定画 L / a / b|モデル L / a / b|ΔE76|','|---|---|---|---|---:|']
    for angle,label,a,b,d in colors('test' not in sys.argv):report.append(f'|{angle}°|{label}|{fmt(a)}|{fmt(b)}|{d:.2f}|')
    holes=pinholes(m)
    report+=['','## 脇のすき間','',
             '初期姿勢の胸と脇の高さ 126〜152 cm を 14 px/cm で平行投影。1.5 度刻みの120方向を使い、反対側からの同じ投影も含めて1周を検査した。画像の外周に通じない背景が2画素以上まとまった箇所は合計 '+str(len(holes))+' 件。']
    if holes:print('pinholes',holes[:15])
    print(*report,sep='\n')
    if 'test' not in sys.argv:(OUT/'shirt.md').write_text('\n'.join(report)+'\n')
