"""まゆより上（髪のてっぺん・前髪の分け目・おでこ）だけを、なめらかに下げる。
目・まゆ・鼻・口・あごは動かさない。  使い方: lower_crown.py IN OUT 下げる長さmm [始まりの高さm] [上の角を丸める割合]"""
import sys,json,struct
import numpy as np
src,out,mm=sys.argv[1],sys.argv[2],float(sys.argv[3]); y0=float(sys.argv[4]) if len(sys.argv)>4 else 1.532
rnd=float(sys.argv[5]) if len(sys.argv)>5 else 0
b=bytearray(open(src,'rb').read()); n=struct.unpack_from('<I',b,12)[0]
g=json.loads(bytes(b[20:20+n])); base=20+n+8; seen=set(); top=0
for m in g['meshes']:
    for p in m['primitives']: seen.add(p['attributes']['POSITION'])
acc=g['accessors']
top=max(acc[i]['max'][1] for i in seen); H=top-y0; R=mm/1000
drop=lambda y:R*np.clip((y-y0)/H,0,1)**1.5
for i in seen:
    a=acc[i]; v=g['bufferViews'][a['bufferView']]; assert a['componentType']==5126 and 'sparse' not in a
    st=v.get('byteStride',12); o=base+v.get('byteOffset',0)+a.get('byteOffset',0)
    arr=np.ndarray((a['count'],3),'<f4',buffer=b,offset=o,strides=(st,4))
    t=np.clip((arr[:,1]-y0)/H,0,1).astype('f4'); t=t*t*(3-2*t)
    arr[:,0]*=1-rnd*t
    arr[:,1]-=drop(arr[:,1].astype('f8')).astype('f4')
    a['min']=[float(x) for x in arr.min(0)]; a['max']=[float(x) for x in arr.max(0)]
j=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode(); j+=b' '*(-len(j)%4)
rest=bytes(b[20+n:]); res=struct.pack('<4sIIII',b'glTF',2,20+len(j)+len(rest),len(j),0x4E4F534A)+j+rest
open(out,'wb').write(res); print('top',top,'->',max(acc[i]['max'][1] for i in seen))
