"""Pack the exported avatar, poses, and a local inspection tool into one file."""
from base64 import b64encode
from io import BytesIO
from pathlib import Path
import gzip
import json
from PIL import Image, ImageOps

out=Path('out')
modules=Path('.cache/v2/node_modules')
three=modules/'three'
vrm=modules/'@pixiv/three-vrm'
jsm=three/'examples/jsm'


def pack(data):
    return b64encode(gzip.compress(data,compresslevel=6,mtime=0)).decode('ascii')


def miniature(path):
    with Image.open(path) as source:
        img=ImageOps.contain(source.convert('RGB'),(160,166),Image.Resampling.LANCZOS)
        buf=BytesIO()
        img.save(buf,'JPEG',quality=89,subsampling=0)
        return 'data:image/jpeg;base64,'+b64encode(buf.getvalue()).decode('ascii')


assets={
    'core':three/'build/three.core.min.js',
    'three':three/'build/three.module.min.js',
    'utils':jsm/'utils/BufferGeometryUtils.js',
    'loader':jsm/'loaders/GLTFLoader.js',
    'orbit':jsm/'controls/OrbitControls.js',
    'vrm':vrm/'lib/three-vrm.module.min.js',
}
code={key:path.read_text() for key,path in assets.items()}
thumbs={key:miniature(out/'poses'/(key+'.png')) for key in ['stand','drive','window','one','point','recline','down']}
thumbs['t']=miniature(out/'front.png')
template=Path('viewer.html').read_text()
for name,value in {
    'THUMBNAILS':json.dumps(thumbs),
    'AVATAR':pack((out/'kanamori_v1.vrm').read_bytes()),
    'MODULES':pack(json.dumps(code).encode('utf8')),
    'POSEDATA':(out/'poses.json').read_text(),
    'GUIDES':Path('poses.js').read_text(),
    'LICENSES':(three/'LICENSE').read_text()+'\n'+(vrm/'LICENSE').read_text()
}.items():
    token='@@'+name+'@@'
    assert template.count(token)==1
    template=template.replace(token,value)
path=out/'kanamori_viewer.html'
path.write_text(template)
print(path,path.stat().st_size,'bytes')
