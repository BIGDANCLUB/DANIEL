"""Build hair.glb, a preview with the merged head, and an editable .blend.
nice -n 10 python3 -B build.py [--quick | --preview]"""
import sys,os,struct,json,io,copy
sys.dont_write_bytecode=True
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from pathlib import Path
import numpy as np
from PIL import Image
from sheets import make,PARTS,Fair,smooth

HERE=Path(__file__).resolve().parent
MERGED=HERE/'.work/actor.vrm'
ACTOR_INPUTS=('../head/head_b.glb','../body/body.glb','../../out/minase_v7.vrm',
              '../merge/assemble.py','../merge/soft.py','../merge/neck.py','../merge/shape.py','hair.glb')

def ensure_actor():
    # Assemble locally so concurrent exports in ../../out cannot mix versions.
    import subprocess
    if MERGED.exists() and all((HERE/f).stat().st_mtime_ns<=MERGED.stat().st_mtime_ns
                               for f in ACTOR_INPUTS if (HERE/f).exists()):
        return
    MERGED.parent.mkdir(exist_ok=True)
    temp=MERGED.with_name(f'actor-{os.getpid()}.vrm')
    try:
        subprocess.run([sys.executable,'-B','assemble.py',str(temp),'../head/head_b.glb'],
                       cwd=HERE/'../merge',check=True)
        temp.replace(MERGED)
    finally:
        temp.unlink(missing_ok=True)

OUT=HERE/'out'
OUT.mkdir(exist_ok=True)
def read_glb(f):
    if f==MERGED:ensure_actor()
    with open(f,'rb') as src:
        src.seek(12)
        n=struct.unpack('<I',src.read(4))[0]
        src.read(4)
        doc=json.loads(src.read(n))
        src.read(8)
        return doc,src.read()

def write_glb(f,d,b):
    b+=b'\0'*(-len(b)%4)
    d['buffers']=[dict(byteLength=len(b))]
    j=json.dumps(d,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
    j+=b' '*(-len(j)%4)
    tmp=f.with_name('.'+f.name)
    tmp.write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(b)+len(j),len(j),0x4e4f534a)+j+struct.pack('<I4s',len(b),b'BIN\0')+b)
    tmp.replace(f)

def rig():
    # v7 translations in metres, all local rotations are identity.
    with (HERE/'../../out/minase_v7.vrm').open('rb') as f:
        f.seek(12)
        n=struct.unpack('<I',f.read(4))[0]
        f.read(4)
        data=json.loads(f.read(n))
    ns=[q for q in data['nodes'] if 'mesh' not in q]
    pr={j:i for i,n in enumerate(ns) for j in n.get('children',[])}
    def pos(i):
        return np.array(ns[i]['translation'])+(pos(pr[i]) if i in pr else 0)
    return ns,np.array([pos(i) for i in range(len(ns))]),pr
BONES,POS,PARENTS=rig()
BI={q['name']:i for i,q in enumerate(BONES)}
def world(p):
    return p*(.001,-.001,.001)+(0,1.657,0)
def weights(P):
    # A single spatial field for absolutely all vertices. Move the start
    # of the nape blend forward slightly to free the collar at full yaw.
    x,y,z=P.T
    side=smooth((abs(x)-.049)/.029)*smooth((z+.098)/.063)
    a=smooth((1.477-y)/(.191-.065*side))
    # Beside the collar the lock should drape from the nape by the time
    # it reaches the garment. Extend the same position-only field toward
    # the chest so yaw cannot drag the inner lip through the piping.
    collar=smooth((abs(x)-.029)/.019)*smooth((z-.005)/.020)
    a=np.maximum(a,collar*smooth((1.468-y)/.104))
    # Behind the ears the larger locks settle onto the nape earlier.
    # Keep the small section beside the ear attached to the head.
    rear=smooth((-z-.014)/.033)*smooth((np.hypot(x,z+.006)-.077)/.023)
    a=np.maximum(a,rear*smooth((1.502-y)/.100))
    b=smooth((1.379-y)/.175)
    c=smooth((1.258-y)/.166)
    d=smooth((1.130-y)/.144)
    ws=np.stack([1-a,a-b,b-c,c-d,d],1)
    keys=np.array([BI[k] for k in ('head','HairNape','HairMid','HairEnds','HairTip')])
    ix=np.argsort(-ws,axis=1)[:,:4]
    W=np.take_along_axis(ws,ix,axis=1)
    assert np.allclose(W.sum(1),1.) and W.min()>=-1e-9
    # Zero out joint indices wherever the vertex has no influence.
    return np.where(W>0,keys[ix],0),W

def seated(P):
    # Preserve the displacement in head/hair.py, applied by position only.
    x,y,z=P.T
    f=smooth(((1.66312-y)/.00068-420)/445)
    return f[:,None]*np.stack([.00068*19+.058*x,x*0,.00068*10-.14*(z+.00068*160)],1)
def images():
    v=np.arange(2048,dtype='f')[:,None]/2047
    u=v.T
    # Subtle albedo variation. The broad highlight and fine fibres come from look.mjs.
    grain=(np.sin(u*131)*.43+np.sin(u*337)*.25+np.sin(u*545)*.22)*.03
    img=(1.+grain+.05*(v-.5))[...,None]*np.array([37.,33.,44.],dtype='f')
    mem=io.BytesIO()
    Image.fromarray(np.rint(img).astype(np.uint8)).save(mem,format='PNG',compress_level=4)
    return mem.getvalue()
def batch(m):
    if m.mat=='HairInner':return m.mat
    if m.name.startswith(('Drape','Split','End','Shoulder','Behind.','Layer.')) or 'Drape' in m.name or 'Shoulder' in m.name:return 'Lengths'
    return 'Fringe'
def counts():
    def stats(items):
        q=sum(m.counts for m in items)
        return dict(parts=len(items),quads=q,triangles=0,triangulated=q*2)
    return dict(total=stats(PARTS.values()),materials={mat:stats([m for m in PARTS.values() if m.mat==mat]) for mat in ['Hair','HairInner']})

def glb(tex):
    d=dict(asset={'version':'2.0','generator':'Minase v8 / hair'},scene=0,scenes=[{'nodes':[0]}],
           nodes=copy.deepcopy(BONES),skins=[],meshes=[],materials=[],images=[],textures=[],accessors=[],bufferViews=[])
    buf=bytearray()
    def put(group,val):
        d[group].append(val)
        return len(d[group])-1
    def view(b,target=None):
        idx=put('bufferViews',dict(buffer=0,byteOffset=len(buf),byteLength=len(b)))
        if target:d['bufferViews'][idx]['target']=target
        buf.extend(b)
        buf.extend(b'\0'*(-len(buf)%4))
        return idx
    def acc(a,ct=5126,bounds=False,norm=False):
        a=np.asarray(a,dtype={5121:'u1',5123:'<u2',5126:'<f4'}[ct]).reshape(len(a),-1)
        target=None if a.shape[1]==16 else 34963 if a.shape[1]==1 else 34962
        info=dict(bufferView=view(a.tobytes(),target),componentType=ct,count=len(a),type={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[a.shape[1]])
        if bounds:info.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        if norm:info['normalized']=True
        return put('accessors',info)
    ibm=np.broadcast_to(np.eye(4),(len(BONES),4,4)).copy()
    ibm[:,3,:3]=-POS
    put('skins',dict(name='Minase',joints=list(range(len(BONES))),skeleton=0,inverseBindMatrices=acc(ibm)))
    put('images',dict(name='Hair',mimeType='image/png',bufferView=view(tex)))
    put('textures',dict(source=0))
    for mat in ('Hair','HairInner'):
        pbr=dict(metallicFactor=0.,roughnessFactor=.65,baseColorTexture={'index':0})
        if mat=='HairInner':pbr['baseColorFactor']=[.68,.67,.77,1.]
        put('materials',dict(name=mat,pbrMetallicRoughness=pbr,doubleSided=True))
    for name in ['Lengths','Fringe','HairInner']:
        group=[m for m in PARTS.values() if batch(m)==name]
        def rows(attr):
            return np.concatenate([getattr(q,attr).reshape(-1,getattr(q,attr).shape[-1]) for q in group])
        P=world(rows('p'))
        n=rows('n')*(1,-1,1)
        J,W=weights(P)
        col=np.rint(255*np.column_stack([rows('col'),np.ones(len(P))]))
        faces=[]
        start=0
        for m in group:
            faces.append(m.faces()+start)
            start+=m.p.size//3
        tri=np.concatenate(faces)[:,[0,1,2,0,2,3]]
        attrs=dict(POSITION=acc(P,bounds=True),TEXCOORD_0=acc(rows('uv')),NORMAL=acc(n),
                   COLOR_0=acc(col,5121,norm=True),JOINTS_0=acc(J,5123),WEIGHTS_0=acc(W))
        prim=dict(attributes=attrs,indices=acc(tri.ravel(),5123),material=int(name=='HairInner'))
        mesh=dict(name=name,primitives=[prim])
        delta=seated(P)
        if abs(delta).max()>0:
            mesh.update(extras={'targetNames':['seatDrape']},weights=[0.])
            prim['targets']=[{'POSITION':acc(delta,bounds=True)}]
        idx=put('meshes',mesh)
        d['scenes'][0]['nodes'].append(put('nodes',dict(name=name,mesh=idx,skin=0)))
    return d,buf
def preview(src='hair.glb',head=None,dst='preview.glb'):
    # Copy just the used head materials and accessors. The new hair and the
    # head share one v7 skin so head poses apply the same transform to both.
    d,chunk=read_glb(HERE/src)
    # The approved face and collar can change independently while drawing.
    # Read the deformed meshes directly, excluding the previously merged hair.
    h,b=read_glb(MERGED if head is None else HERE/'../head'/head)
    assert [h['nodes'][j]['name'] for j in h['skins'][0]['joints']]==[n['name'] for n in BONES]
    buf=bytearray(chunk)
    from functools import lru_cache
    @lru_cache(None)
    def copyid(group,id):
        v=copy.deepcopy(h[group][id])
        if group=='bufferViews':
            a=v.get('byteOffset',0)
            v['byteOffset']=len(buf)
            buf.extend(b[a:a+v['byteLength']])
            buf.extend(b'\0'*(-len(buf)%4))
        elif group in ('images','accessors'):
            if 'bufferView' in v:v['bufferView']=copyid('bufferViews',v['bufferView'])
            # Face B stores expression displacements as sparse glTF accessors.
            if 'sparse' in v:
                for key in ('indices','values'):
                    entry=v['sparse'][key]
                    entry['bufferView']=copyid('bufferViews',entry['bufferView'])
        elif group=='textures':
            v['source']=copyid('images',v['source'])
            if 'sampler' in v:v['sampler']=copyid('samplers',v['sampler'])
        elif group=='materials':
            def fix(q):
                if isinstance(q,dict):
                    for key,val in q.items():
                        if key.endswith('Texture'):val['index']=copyid('textures',val['index'])
                        else:fix(val)
            fix(v)
        d.setdefault(group,[]).append(v)
        return len(d[group])-1
    def clear_unused(attrs):
        # The copied neck has arbitrary indices in its zero-weight slots.
        # Clean up only the in-memory preview, leaving all weights intact.
        def values(key):
            acc=d['accessors'][attrs[key]]
            view=d['bufferViews'][acc['bufferView']]
            dtype=np.dtype({5121:'u1',5123:'<u2',5126:'<f4'}[acc['componentType']])
            return np.ndarray((acc['count'],4),dtype,buffer=buf,
                              offset=view.get('byteOffset',0)+acc.get('byteOffset',0),
                              strides=(view.get('byteStride',4*dtype.itemsize),dtype.itemsize))
        if 'JOINTS_0' in attrs:
            values('JOINTS_0')[values('WEIGHTS_0')==0]=0
    for node in h['nodes']:
        if 'mesh' not in node or node['name'].startswith('Body /'):continue
        m=copy.deepcopy(h['meshes'][node['mesh']])
        if all(h['materials'][p['material']]['name'].startswith('Hair') for p in m['primitives']):continue
        for p in m['primitives']:
            p['material']=copyid('materials',p['material'])
            p['indices']=copyid('accessors',p['indices'])
            for attrs in [p['attributes']]+p.get('targets',[]):
                for k,id in attrs.items():
                    attrs[k]=copyid('accessors',id)
                    view=d['accessors'][attrs[k]].get('bufferView')
                    if view is not None:d['bufferViews'][view]['target']=34962
            d['bufferViews'][d['accessors'][p['indices']]['bufferView']]['target']=34963
            clear_unused(p['attributes'])
        d['scenes'][0]['nodes'].append(len(d['nodes']))
        d['nodes'].append(dict(name=node['name'],mesh=len(d['meshes']),skin=0))
        d['meshes'].append(m)
    write_glb(HERE/dst,d,buf)
def run():
    if '--preview' in sys.argv:
        preview()
        return
    make()
    tex=images()
    doc,data=glb(tex)
    stats=counts()
    print(stats, 'fair displacement',round(Fair.maximum,4),'mm')
    if '--quick' in sys.argv:
        write_glb(OUT/'.test.glb',doc,data)
        preview('out/.test.glb')
        (OUT/'.test.glb').unlink()
    else:
        for path in (HERE/'.bpy51',HERE/'../body/.work/b51'):
            if (path/'bpy/5.1').is_dir():
                sys.path.insert(0,str(path))
                break
        from scene import scene
        scene(sys.modules[__name__],tex,stats)
        write_glb(HERE/'hair.glb',doc,data)
        preview()
        (OUT/'counts.json').write_text(json.dumps(stats,indent=2)+'\n')
if __name__=='__main__':run()
