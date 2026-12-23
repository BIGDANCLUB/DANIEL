"""やさしい瞳を描く（512×512）。瞳孔を丸く大きめに、下の光は淡いすみれ色、光の粒は2つだけ。"""
import numpy as np
from PIL import Image
def paint(old,path=None,N=512,Q=2):
    n=N*Q; v,u=np.mgrid[0:n,0:n]; x=(u+.5)/n*2-1; y=1-(v+.5)/n*2      # 上が +1
    st=lambda a,b,t:(lambda k:k*k*(3-2*k))(np.clip((t-a)/(b-a),0,1))
    mix=lambda a,b,t:a*(1-t[...,None])+np.asarray(b,float)*t[...,None]
    C=lambda h:np.array([int(h[i:i+2],16) for i in(0,2,4)],float)
    r=np.hypot(x/.9,(y+.02)/.9); th=np.arctan2(y,x)
    c=np.broadcast_to(C('383150'),(n,n,3)).copy()
    c=mix(c,C('565273'),st(.75,.05,y)); c=mix(c,C('7d7da3'),st(.15,-.55,y)); c=mix(c,C('b3b2d2'),st(-.35,-.85,y)*.85)
    ray=.5+.5*np.sin(th*46+3*np.sin(th*7)); c+=(ray-.5)[...,None]*16*(st(.30,.55,r)*st(.98,.7,r)*st(.45,-.1,y))[...,None]
    # 下の三日月の光
    g=np.exp(-((np.hypot(x/.62,(y+.18)/.52)-1)/.20)**2)*st(-.12,-.5,y); c=mix(c,C('dcd8ee'),g*.62)
    c=mix(c,C('241d3a'),st(.35,.95,y)*.8)                              # まぶたの影
    p=np.hypot(x/.315,(y-.03)/.30); c=mix(c,C('6d679a'),np.exp(-((p-1.06)/.16)**2)*.35*st(.3,-.2,y)); c=mix(c,C('1e1832'),st(1.10,.82,p))
    c=mix(c,C('2a2240'),st(.80,.97,r)*.92)                             # ふちの線（やわらかく）
    def dot(cx,cy,a,b,s,k,col):
        nonlocal c; d=np.hypot((x-cx)/a,(y-cy)/b); c=mix(c,C(col),st(1+s,1-s,d)*k)
    dot(-.25,.27,.17,.17,.14,1,'fffdf8'); dot(.27,-.36,.085,.085,.22,.9,'f6f3ff')
    im=Image.fromarray(np.clip(c,0,255).astype('u1')).resize((N,N),Image.LANCZOS)
    if path: im.save(path)
    return im
if __name__=='__main__': import sys; paint(None,sys.argv[1])
