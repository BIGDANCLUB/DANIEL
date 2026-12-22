"""Compare mean sRGB under the portrait camera in CIE Lab, D65."""
from body import *
from PIL import Image
import cv2
zones={'mike':[(632,272,50,27),(512,457,45,27),(755,457,45,27),(632,678,43,20),(632,487,21,12),(642,826,62,26)],
       'emily':[(631,261,55,28),(523,454,34,23),(745,454,34,23),(635,638,33,14),(635,481,18,12),(642,793,62,26)]}
def mean(a,regions):
    return np.array([a[y-h:y+h,x-w:x+w,:3].mean((0,1)) for x,y,w,h in regions])
def lab(rgb):
    return cv2.cvtColor(np.array(rgb,np.float32).reshape(1,-1,3)/255,cv2.COLOR_RGB2LAB)[0]
def field(n,p):
    r=np.array(zones[n])
    d=np.linalg.norm(p[:,None]-r[None,:,:2],axis=2)
    w=np.exp(-np.square(d/[132,100,100,81,63,98]))
    values=np.array(gains[n])
    return 1+w@(values-1)/np.maximum(1,w.sum(1,keepdims=True))
gains={'mike':[[.938,.899,.883],[1.033,.979,.923],[.972,.929,.895],[1.104,1.154,1.144],[1.04,.873,.855],[1.157,.734,.479]],
       'emily':[[.883,.826,.82],[.885,.763,.684],[.919,.85,.828],[.89,.9,.89],[1.183,1.14,1.1],[1.51,1.14,1.036]]}
def test(n,quick):
    path=TMP/f'{n}_t.jpg' if quick else OUT/f'face_check_{n}.jpg'
    a=np.array(Image.open(path))
    if quick:
        y=cv2.resize(a,(930,880))
        x=np.array(Image.open(ROOT/'turn'/f'{n}_face_front.png'))[:880,162:1092]
    else:x,y=a[:880,:930],a[880:,:930]
    def read(img):
        return mean(img,[(a-162,b,c,d) for a,b,c,d in zones[n]])
    x,y0=read(x),read(y)
    a,b=lab(x),lab(y0)
    print(n,np.round(np.c_[x,y0,np.linalg.norm(a-b,axis=1)],2))
    print('update',np.round((x/y0)**2.26*gains[n],3).tolist())
    out=f'\n## {n.title()}\n\n|部位|中心、半幅、半高|手本 sRGB|描画 sRGB|手本 Lab|描画 Lab|ΔE76|\n|---|---|---|---|---|---|---:|\n'
    def fmt(q):return ' '.join(f'{v:.1f}' for v in q)
    for tag,r,i,j,k,l in zip(['額','画面左ほお','画面右ほお','あご','鼻','首'],zones[n],x,y0,a,b):
        out+=f'|{tag}|{r}|{fmt(i)}|{fmt(j)}|{fmt(k)}|{fmt(l)}|{np.linalg.norm(k-l):.2f}|\n'
    def diff(p):return np.linalg.norm(p[:5].mean(0)-p[5])
    out+=f'\n顔5部位の平均 Lab と首の差は手本 {diff(a):.2f}、描画 {diff(b):.2f}。\n'
    if n=='emily':
        out+='\n### 髪の旧採取点（参考）\n\n髪の判定は hair.md にある全領域の分布を使用。\n\n|場所|目標|描画 sRGB|ΔE76|\n|---|---|---|---:|\n'
        for tag,(cx,cy),c in zip(['根元','中間','明るい筋'],[(654,161),(407,223),(627,81)],['7A5C38','B08D57','E3C48E']):
            ref=bytes.fromhex(c)
            pix=y[cy-24:cy+24,cx-186:cx-138,:3].reshape(-1,3)
            q=np.percentile(pix,85 if tag=='明るい筋' else 50,axis=0)
            l,m=lab([list(ref),q])
            out+=f'|{tag} ({cx},{cy})|#{c}|{fmt(q)}|{np.linalg.norm(l-m):.2f}|\n'
        out+='\n髪は48px四方のチャンネル別中央値、明るい筋は85パーセンタイル。\n'
        print(out.split('###')[-1])
    return out
if __name__=='__main__':
    quick='quick' in sys.argv
    out='# 肌と髪の色\n\nface_check の正面上下を比較。正面原画の左上基準、単位 px。表示後の矩形内 sRGB 平均を D65 の CIE Lab に変換。色差はユークリッド距離。\n'
    for n in zones:out+=test(n,quick)
    if not quick:(OUT/'color.md').write_text(out)
