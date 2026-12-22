import cv2
from body import *
def mask(a):
    m=((np.ptp(a.astype(float),axis=2)>29)|(a.mean(2)<153)).astype('uint8')
    return (cv2.connectedComponentsWithStats(m)[1]==(cv2.connectedComponentsWithStats(m)[2][1:,4].argmax()+1)).astype('uint8')
def contours(n):
    imgs=[]; data=[]
    for angle in [0,45,90,180]:
        ref=cv2.imread(str(SRC/f'{n}_{angle:03}.png'))
        a=mask(ref)
        y,x=np.nonzero(a)
        h=HEIGHT[n]
        px=np.ptp(y)/h
        cx=(x.max()+x.min())/2 if angle in (0,180) else x[y<y.min()+15*px].mean()
        cache=TMP/(n+"fit.npz")
        v=np.load(cache)["v"][:N] if cache.exists() else body(n)[:N]
        r=np.radians(angle)
        xx=v[:,0]*np.cos(r)-v[:,1]*np.sin(r)
        if angle in (45,90): cx-=xx[v[:,2]>h-15].mean()*px
        pts=np.stack([cx+px*xx,y.max()-v[:,2]*px],1).round().astype('int32')
        b=np.zeros_like(a)
        for p in pts[F]:cv2.fillConvexPoly(b,p,1)
        # Cross-correlate the complete masks for horizontal registration.
        # Vertical and scale come from the soles and crown.
        if angle in (45,90):
            r=cv2.matchTemplate(np.pad(a,((0,0),(260,260))),b,cv2.TM_CCORR)
            dx=int(r.argmax()-260)
            b=cv2.warpAffine(b,np.float32([[1,0,dx],[0,1,0]]),a.shape[::-1])
            print(n,angle,dx,(a&b).sum()/(a|b).sum())
            data.append(f'|{n}|IoU {angle}°|水平 {dx:+d}px|—|{(a&b).sum()/(a|b).sum():.3f}|—|')
        line=np.zeros_like(a)
        cv2.drawContours(line,cv2.findContours(b,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0],-1,255,6,cv2.LINE_AA)
        alpha=.78*line[:,:,None]/255
        img=(ref*(1-alpha)+alpha*[240,211,25]).astype('uint8')
        cv2.putText(img,'%03d   IoU %.3f'%(angle,(a&b).sum()/(a|b).sum()),(22,54),cv2.FONT_HERSHEY_DUPLEX,1.2,(60,50,30),2)
        imgs.append(cv2.resize(img,(500,750),interpolation=3))
        if angle not in (0,90):continue
        mike=n=='mike'
        for label,z,k in ([('chest depth',141 if mike else 128,0)] if angle==90 else
            [('shoulder span',151 if mike else 139,0),('waist',120 if mike else 117,0),
             ('hips',100 if mike else 89,0),('arm',130 if mike else 116,-1),
             ('calf',41,-1),('head',178 if mike else 161,0)]):
            def width(m):
                x=np.flatnonzero(m[round(y.max()-z*px)])
                runs=[a for a in np.split(x,np.where(np.diff(x)>6)[0]+1) if len(a)>6]
                return np.ptp(runs[k] if k else max(runs,key=len))/px
            ra,rb=width(a),width(b)
            data.append(f'|{n}|{label}|{z}|{ra:.1f}|{rb:.1f}|{rb-ra:+.1f}|')
    cv2.imwrite(str(OUT/f'{n}_outline.jpg'),np.hstack(imgs))
    return data
if __name__=='__main__':
    s='\n'.join(contours('mike')+contours('emily'))
    print(s)
    (OUT/'measurements.md').write_text('# 輪郭の水平断面（cm）\n\n|人物|部位|床から|手本|素体|差|\n|---|---|---:|---:|---:|---:|\n'+s+'\n\n手本は髪・服・靴を含む全高を設定身長に正規化。胸は横、ほかは正面。腕は斜めの上腕付近を水平に切った投影幅。髪や袖も含むため人体の実寸とは異なる。\n')

def stage(name):
    from PIL import Image,ImageOps
    sheet=Image.new('RGB',(1800,1050),(35,35,35))
    sheet.paste(Image.open(OUT/f'{name}_outline.jpg').resize((1800,675)),(0,0))
    for i,angle in enumerate((0,45,90)):
        a=Image.open(TMP/f'{name}{angle}.jpg')
        sheet.paste(ImageOps.fit(a,(600,375),centering=(.5,.69)),(i*600,675))
    sheet.save(OUT/f'stage1_{name}.jpg',quality=94)
