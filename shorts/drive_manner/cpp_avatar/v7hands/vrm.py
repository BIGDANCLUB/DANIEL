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
