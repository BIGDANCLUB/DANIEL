"""目・まゆを顔の中央へ寄せ、口を少し上げる。顔の輪郭・髪・耳・首は動かさない。
使い方: gather.py IN OUT 片目を寄せるmm 口を上げるmm"""
import sys,json,struct
import numpy as np
src,out,eye,mouth=sys.argv[1],sys.argv[2],float(sys.argv[3])/1000,float(sys.argv[4])/1000
b=bytearray(open(src,'rb').read()); n=struct.unpack_from('<I',b,12)[0]
g=json.loads(bytes(b[20:20+n])); base=28+n
def step(v,a,c): t=np.clip((v-a)/(c-a),0,1); return t*t*(3-2*t)
def warp(p):
    x,y=np.abs(p[:,0]).astype('f8'),p[:,1].astype('f8')
    # 目のまわりは形を変えずに横へずらし、鼻すじと輪郭へ向けてなめらかに0にする
    w=step(x,0,.014)*(1-step(x,.067,.0835))*step(y,1.458,1.482)*(1-step(y,1.551,1.59))
    m=(1-step(x,.018,.045))*step(y,1.432,1.452)*(1-step(y,1.462,1.480))
    q=p.copy(); q[:,0]-=(np.sign(p[:,0])*eye*w).astype('f4'); q[:,1]+=(mouth*m).astype('f4')
    # 顔の丸みにそってすべらせる（目が沈まず、横の髪との前後も変わらない）
    # 目の高さの範囲では奥行きの動きを上下で同じにする（まぶたを閉じた時に瞳が突き抜けない）
    lv=1.515+np.minimum(p[:,1]-1.482,0)+np.maximum(p[:,1]-1.551,0); u=p.copy(); v=q.copy(); u[:,1]=v[:,1]=lv
    f=np.where(p[:,2]>0,1,0); q[:,2]+=(f*(depth(v)-depth(u))).astype('f4'); return q
def view(i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]
    return a,np.ndarray((a['count'],3),'<f4',buffer=b,offset=base+v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',12),4))
skin=np.concatenate([view(p['attributes']['POSITION'])[1].copy() for m in g['meshes'] if m['name'][:2] in('01','22','23') for p in m['primitives'] if g['materials'][p['material']]['name']=='Minase | complexion'])
skin=skin[(skin[:,2]>.005)&(skin[:,1]<1.62)]; skin=np.concatenate([skin,skin*[-1,1,1]])
C=.002; X0,Y0=-.09,1.42; best={}
for x,y,z in skin:
    k=(round((x-X0)/C),round((y-Y0)/C)); best[k]=max(best.get(k,-1),z)
grid=np.full((91,101),np.nan)
for (i,k),z in best.items():
    if 0<=i<91 and 0<=k<101: grid[i,k]=z
def around(v): e=np.pad(v,1,mode='edge'); return np.stack([e[1+dx:e.shape[0]-1+dx,1+dy:e.shape[1]-1+dy] for dx in(-1,0,1) for dy in(-1,0,1)])
import warnings; warnings.simplefilter('ignore')
while np.isnan(grid).any(): grid=np.where(np.isnan(grid),np.nanmean(around(grid),0),grid)
for _ in range(4): grid=np.tensordot(np.array([1,2,1,2,4,2,1,2,1])/16,around(grid),1)
def depth(p):
    u=np.clip((p[:,0]-X0)/C,0,89.999); v=np.clip((p[:,1]-Y0)/C,0,99.999); i=u.astype(int); k=v.astype(int); u=u-i; v=v-k
    return grid[i,k]*(1-u)*(1-v)+grid[i+1,k]*u*(1-v)+grid[i,k+1]*(1-u)*v+grid[i+1,k+1]*u*v
seen=set()
for m in g['meshes']:
    if m['name'][:2] not in('01','20','21','22','23','24','25'): continue
    for p in m['primitives']:
        i=p['attributes']['POSITION']
        if i in seen: continue
        seen.add(i); a,arr=view(i)
        arr[:]=warp(arr.copy()); a['min']=[float(k) for k in arr.min(0)]; a['max']=[float(k) for k in arr.max(0)]
j=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); rest=bytes(b[20+n:])
open(out,'wb').write(struct.pack('<4sIIII',b'glTF',2,20+len(j)+len(rest),len(j),0x4E4F534A)+j+rest)
