"""①の顔をもとに、斜めから見た時だけの形（かわいい顔・低い髪）を morph「slant」として足す。
使い方: blend.py ①.vrm かわいい顔.vrm OUT.vrm"""
import sys,json,struct
import numpy as np
def read(f):
    b=bytearray(open(f,'rb').read()); n=struct.unpack_from('<I',b,12)[0]; return b,json.loads(bytes(b[20:20+n])),28+n,20+n
def pos(b,g,base,p):
    a=g['accessors'][p['attributes']['POSITION']]; v=g['bufferViews'][a['bufferView']]
    return np.ndarray((a['count'],3),'<f4',buffer=b,offset=base+v.get('byteOffset',0)+a.get('byteOffset',0),strides=(v.get('byteStride',12),4))
b,g,base,h=read(sys.argv[1]); c,gc,cb,_=read(sys.argv[2]); add=bytearray(); start=struct.unpack_from('<I',b,h)[0]; done={}; nodes=[]
start+=-start%4; b+=bytes(start-(len(b)-base)); total=0
for k,m in enumerate(g['meshes']):
    D=[pos(c,gc,cb,q)-pos(b,g,base,p) for p,q in zip(m['primitives'],gc['meshes'][k]['primitives'])]
    if not any(np.abs(d).max()>1e-7 for d in D): continue
    for p,d in zip(m['primitives'],D):
        i=p['attributes']['POSITION']
        if i not in done:
            d=d.astype('<f4'); g['bufferViews'].append(dict(buffer=0,byteOffset=start+len(add),byteLength=d.nbytes)); add+=d.tobytes(); total+=d.nbytes
            g['accessors'].append(dict(bufferView=len(g['bufferViews'])-1,componentType=5126,count=len(d),type='VEC3',min=[float(x) for x in d.min(0)],max=[float(x) for x in d.max(0)])); done[i]=len(g['accessors'])-1
        p.setdefault('targets',[]).append(dict(POSITION=done[i]))
    e=m.setdefault('extras',{}); names=e.setdefault('targetNames',[]); names.append('slant'); assert all(len(p['targets'])==len(names) for p in m['primitives']),m['name']
    if 'weights' in m: m['weights'].append(0)
    nodes+=[(i,len(names)-1) for i,n in enumerate(g['nodes']) if n.get('mesh')==k]
g['extensions']['VRMC_vrm']['expressions'].setdefault('custom',{})['slant']=dict(isBinary=False,morphTargetBinds=[dict(node=i,index=j,weight=1.0) for i,j in nodes],overrideBlink='none',overrideLookAt='none',overrideMouth='none')
b+=add; struct.pack_into('<I',b,h,len(b)-base); g['buffers'][0]['byteLength']=len(b)-base
j=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); rest=bytes(b[h:])
open(sys.argv[3],'wb').write(struct.pack('<4sIIII',b'glTF',2,20+len(j)+len(rest),len(j),0x4E4F534A)+j+rest)
print('meshes',len(nodes),'morph MB',round(total/1e6,2),'size',20+len(j)+len(rest))
