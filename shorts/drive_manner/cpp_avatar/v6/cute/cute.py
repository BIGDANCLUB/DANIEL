"""水無瀬の顔をかわいらしく：たれ目ぎみ・まゆをやわらかく・あごを短く丸く・口を少し小さく、前髪を下げて薄くする。
使い方: cute.py IN OUT [名前=値 ...]   IN は gather ①・crown をかけた後の VRM"""
import sys,json,struct,warnings,io,os
import numpy as np
warnings.simplefilter('ignore')
O=dict(tail=3.2,inner=.4,brow=2.4,chin=4,round=.17,cheek=.8,tip=1.2,mouth=.92,fringe=9,thin=.72)
src,out=sys.argv[1:3]
for a in sys.argv[3:]: k,v=a.split('='); assert k in O; O[k]=float(v)
b=bytearray(open(src,'rb').read()); n=struct.unpack_from('<I',b,12)[0]
g=json.loads(bytes(b[20:20+n])); base=28+n
def view(i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]
    return a,np.ndarray((a['count'],3),'<f4',buffer=b,offset=base+v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',12),4))
def step(v,a,c): t=np.clip((v-a)/(c-a),0,1); return t*t*(3-2*t)
# 顔の前の面の奥行き
skin=np.concatenate([view(p['attributes']['POSITION'])[1].copy() for m in g['meshes'] if m['name'][:2] in('01','22','23') for p in m['primitives'] if g['materials'][p['material']]['name']=='Minase | complexion'])
skin=skin[skin[:,2]>.005]; skin=np.concatenate([skin,skin*[-1,1,1]])
C=.002; X0,Y0=-.09,1.42; W,H=91,121; grid=np.full((W,H),np.nan)
for x,y,z in skin:
    i,k=round((x-X0)/C),round((y-Y0)/C)
    if 0<=i<W and 0<=k<H: grid[i,k]=np.nanmax([grid[i,k],z])
def around(v): e=np.pad(v,1,mode='edge'); return np.stack([e[1+dx:e.shape[0]-1+dx,1+dy:e.shape[1]-1+dy] for dx in(-1,0,1) for dy in(-1,0,1)])
while np.isnan(grid).any(): grid=np.where(np.isnan(grid),np.nanmean(around(grid),0),grid)
for _ in range(4): grid=np.tensordot(np.array([1,2,1,2,4,2,1,2,1])/16,around(grid),1)
def depth(x,y):
    u=np.clip((x-X0)/C,0,W-1.001); v=np.clip((y-Y0)/C,0,H-1.001); i=u.astype(int); k=v.astype(int); u=u-i; v=v-k
    return grid[i,k]*(1-u)*(1-v)+grid[i+1,k]*u*(1-v)+grid[i,k+1]*(1-u)*v+grid[i+1,k+1]*u*v
EC=.0363   # 寄せた後の目の中心（左右の幅 0.015〜0.0584）
def tilt(x):
    u=(x-EC)/.0225
    return -O['tail']*np.clip(u,0,1.15)**1.7+O['inner']*0*u-O['inner']*np.clip(-u,0,1)**2
def face(p,part):
    x,y=np.abs(p[:,0]).astype('f8'),p[:,1].astype('f8'); s=np.sign(p[:,0]); q=p.astype('f8').copy()
    fr=(p[:,2]>0)
    # 目じりを下げる（高さの動きは横の位置だけで決め、閉じたまぶたもずれない）
    e=step(x,.004,.014)*(1-step(x,.062,.080))*step(y,1.462,1.484)*(1-step(y,1.542,1.575))*fr
    if part=='21': q[:,1]+=tilt(np.full_like(x,EC))/1000
    elif part=='24':
        u=np.clip((x-.034)/.026,-1,1); q[:,1]-=O['brow']*u/1000   # まゆ：内側を上げ、外側を下げる
    else: q[:,1]+=tilt(x)*e/1000
    # あごを短く、先を丸く。ほおをふっくら
    # 口のまわりとあごは同じだけ上げる（開いた口がくずれない）。縮むのは鼻の下だけ
    c=(1-step(y,1.4625,1.484))*step(y,1.400,1.424)*step(p[:,2],-.01,.03)
    q[:,1]+=O['chin']*c/1000
    r=np.exp(-((y-1.438)/.0095)**2)*fr; q[:,0]*=1+O['round']*r*step(x,0,.010)*(1-step(x,.045,.072))
    q[:,1]+=O['tip']*np.exp(-(x/.009)**2)*(1-step(y,1.428,1.440))*c/1000
    k=np.exp(-((y-1.474)/.014)**2)*step(x,.03,.062)*fr; q[:,0]+=s*O['cheek']*k/1000
    # 口
    m=(1-step(x,.017,.03))*step(y,1.438,1.450)*(1-step(y,1.462,1.476))*fr
    q[:,0]*=1-(1-O['mouth'])*m
    return q.astype('f4')
def hair(p,part):
    q=p.astype('f8').copy(); x,y,z=q.T.copy()
    if part=='07': q[:,1]-=O['fringe']/1000*(1-step(y,1.60,1.664))
    # 前髪のふくらみを、おでこの近くへ寄せる
    y1=q[:,1]; w=step(y1,1.50,1.545)*(1-step(y1,1.625,1.66))*step(z,.0,.05); f=depth(x,y1); over=np.clip(z-f,0,None)
    q[:,2]-=over*(1-O['thin'])*w
    return q.astype('f4')
seen=set()
for m in g['meshes']:
    part=m['name'][:2]
    fn=face if part in('01','20','21','22','23','24','25') else hair if part in('04','05','06','07') else None
    if not fn: continue
    for p in m['primitives']:
        i=p['attributes']['POSITION']
        if i in seen: continue
        seen.add(i); a,arr=view(i); arr[:]=fn(arr.copy(),part)
        a['min']=[float(k) for k in arr.min(0)]; a['max']=[float(k) for k in arr.max(0)]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from iris import paint
o=io.BytesIO(); paint(None).save(o,'PNG'); png=o.getvalue(); binlen=struct.unpack_from('<I',b,20+n)[0]
mat=next(m for m in g['materials'] if m['name']=='Minase | violet slate iris'); im=g['images'][g['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]
g['bufferViews'].append(dict(buffer=0,byteOffset=binlen,byteLength=len(png))); im['bufferView']=len(g['bufferViews'])-1; im['mimeType']='image/png'
b+=png+bytes(-len(png)%4); struct.pack_into('<I',b,20+n,len(b)-base); g['buffers'][0]['byteLength']=len(b)-base
j=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); rest=bytes(b[20+n:])
open(out,'wb').write(struct.pack('<4sIIII',b'glTF',2,20+len(j)+len(rest),len(j),0x4E4F534A)+j+rest)
