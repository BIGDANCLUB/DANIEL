import json,struct
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parent
def load(path):
    data=Path(path).read_bytes()
    n=struct.unpack_from('<I',data,12)[0]
    return json.loads(data[20:20+n]),bytearray(data[n+28:])

def raw(j,b,k):
    a=j['accessors'][k]
    v=j['bufferViews'][a['bufferView']]
    assert 'byteStride' not in v
    return np.frombuffer(b,dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],
        offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]).reshape(a['count'],-1)

def save(path,j,b,replacements):
    chunks={}
    for k,arr in replacements.items():
        a=j['accessors'][k]
        assert a.get('byteOffset',0)==0
        arr=arr.astype(raw(j,b,k).dtype)
        a['count']=len(arr)
        if 'min' in a:
            a['min']=arr.min(0).tolist()
            a['max']=arr.max(0).tolist()
        chunks[a['bufferView']]=arr.tobytes()
    data=bytearray()
    for k,v in enumerate(j['bufferViews']):
        pos=v.get('byteOffset',0)
        piece=chunks[k] if k in chunks else b[pos:pos+v['byteLength']]
        v.update(byteOffset=len(data),byteLength=len(piece))
        data+=piece
        data+=bytes(-len(data)%4)
    j['buffers'][0]['byteLength']=len(data)
    s=json.dumps(j,ensure_ascii=False,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4)
    out=struct.pack('<4sIII4s',b'glTF',2,len(s)+len(data)+28,len(s),b'JSON')
    path.write_bytes(out+s+struct.pack('<I4s',len(data),b'BIN\0')+data)
