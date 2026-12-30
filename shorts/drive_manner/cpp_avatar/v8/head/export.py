"""Write the v7 rest hierarchy verbatim. No inverse-axis rotations on the rig."""
from mesh import *
import json,struct,collections
from paint import BASE
import atlas

def skeleton():
    with (HERE/'../../out/minase_v7.vrm').open('rb') as f:
        f.seek(12)
        n=struct.unpack('<I',f.read(4))[0]
        f.read(4)
        src=json.loads(f.read(n))
    bones=[n for n in src['nodes'] if 'mesh' not in n]
    X=np.zeros((len(bones),3))
    parents=[None]*len(bones)
    def rec(i,p):
        X[i]=p+np.asarray(bones[i]['translation'])
        for j in bones[i].get('children',[]):
            parents[j]=i
            rec(j,X[i])
    rec(0,np.zeros(3))
    return bones,X,parents
BONES,POS,PARENTS=skeleton()
BI={b['name']:i for i,b in enumerate(BONES)}

def weights(m):
    ws=[]
    for x,y,z in world(m.p):
        if m.bone=='fall':
            # Keep the roots attached to the rotating head. Neighbouring transitions overlap
            # so there is no crease at an individual pivot in the long hair.
            split=[1.,smooth((1.477-y)/.191),smooth((1.379-y)/.175),
                   smooth((1.258-y)/.166),smooth((1.130-y)/.144),0.]
            names=('head','HairNape','HairMid','HairEnds','HairTip')
            ws.append([(BI[b],split[i]-split[i+1]) for i,b in enumerate(names) if split[i]>split[i+1]])
            continue
        elif m.bone.endswith('Pendant'):
            # v7's pivot is higher than the attachment on the new earlobe.
            pivot=POS[BI[m.bone],1]
            attach=Y0-301.4*S
            share=sat((attach-y)/max(.0001,pivot-y))
            ws.append([(BI['head'],1-share),(BI[m.bone],share)])
            continue
        elif m.bone=='neck':
            a=[('head',1.451),('neck',1.385),('upperChest',1.326)]
        else:
            ws.append([(BI[m.bone],1.)])
            continue
        for (b,h),(c,l) in zip(a,a[1:]):
            if y>l:
                t=smooth((h-y)/(h-l))
                ws.append([(BI[b],1-t),(BI[c],t)])
                break
        else:ws.append([(BI[a[-1][0]],1.)])
    return ws
def linear(name):
    return [((v/255+.055)/1.055)**2.4 if v>10 else v/(255*12.92) for v in bytes.fromhex(BASE[name])]
def count():
    total=collections.defaultdict(collections.Counter)
    for m in PARTS:
        t=sum(len(q)==3 for q in m.f)
        total[m.mat].update(parts=1,quads=len(m.f)-t,triangles=t,triangulated=len(m.f)*2-t)
    val=sum(total.values(),collections.Counter())
    skin={m.name:sum(len(f)==4 for f in m.f) for m in PARTS if m.mat=='FaceSkin'}
    count=skin['Face']+skin['Neck']
    assert 2.2<=count/8030<=2.6
    info=dict(total=val,materials=total,skin_quads=skin,face_and_neck=count,
              face_and_neck_relative_to_S1=round(count/8030,4))
    report('counts').write_text(json.dumps(info,indent=2)+'\n')
    print(info['total'])
    return info
def normals(p,tri):
    a,b,c=p[tri].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-18)
    normals=np.zeros_like(p)
    for k in range(3):np.add.at(normals,tri[:,k],n)
    return normals/np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1.e-15)
def flatten(group):
    tri=[]
    lines=set()
    start=0
    for m in group:
        for q in m.f:
            tri.append(tuple(start+i for i in q[:3]))
            if len(q)==4:tri.append((q[0]+start,q[2]+start,q[3]+start))
            for i,j in zip(q,q[1:]+q[:1]):
                lines.add((min(i,j)+start,max(i,j)+start))
        start+=len(m.p)
    return np.array(tri),np.array(sorted(lines))

def softened(name,P,tri):
    n=normals(P,tri)
    if name=='Face':
        x,y,z=((P-[0,Y0,0])/(S,-S,S)).T
        # The key light should read the continuous cheek plane through the jaw transition.
        radius=np.column_stack([x*.81,(217-y)*.41,z+24])
        radius/=np.maximum(np.linalg.norm(radius,axis=1,keepdims=True),1.e-10)
        # Keep the shadow continuous as the surface curls under the jaw.
        def ease(t):
            u=np.clip(t,0,1)
            return u*u*(3-2*u)
        t=ease((z-2)/94)*ease((y-241)/55)
        t*=.34+.54*ease((y-283)/57)
        t*=1.-.86*ease((-.13-n[:,2])/.86)
        n=n+(radius-n)*t[:,None]
    if name in ('Lengths','Fringe','Ears'):
        # Keep the hand-shaped helix round where its two folds meet.
        # Subdue glints on the silhouette of individual locks.
        for _ in range(2 if name=='Ears' else 1):
            sm=np.zeros_like(n)
            a,b,c=tri.T
            for i,j in [(a,b),(b,c),(c,a)]:
                np.add.at(sm,i,n[j])
                np.add.at(sm,j,n[i])
            n+=(.071 if name=='Ears' else .013)*sm
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1.e-12)
def batch(m):
    if m.mat=='FaceSkin':
        return 'Face' if m.name=='Face' else 'Neck' if m.name=='Neck' else 'Ears'
    if m.mat=='Hair':
        return 'Lengths' if m.bone=='fall' else 'Fringe'
    return m.mat
def glb(images,preview=False):
    finish()
    atlas.layout()
    data=bytearray()
    d={'asset':{'version':'2.0','generator':'Minase v8 / head'},'scene':0,
       'scenes':[{'nodes':[0]}],'nodes':list(BONES),'skins':[],'meshes':[],'materials':[],
       'images':[],'textures':[],'buffers':[],'bufferViews':[],'accessors':[]}
    def append(k,v):
        d[k].append(v)
        return len(d[k])-1
    def view(b):
        i=append('bufferViews',dict(buffer=0,byteOffset=len(data),byteLength=len(b)))
        data.extend(b)
        data.extend(b'\0'*(-len(data)%4))
        return i
    def acc(a,ct=5126,bounds=False,norm=False,morph=False):
        a=np.array(a,dtype={5121:'u1',5123:'<u2',5126:'<f4'}[ct]).reshape(len(a),-1)
        info=dict(componentType=ct,count=len(a),type={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[a.shape[1]])
        # Save full float deltas for all moving vertices and normals.
        # An absent base bufferView implies zero for each unlisted vertex.
        if morph:
            assert len(a)<65536 and a.shape[1]==3 and ct==5126
            idx=np.flatnonzero(np.any(a!=0,axis=1)).astype('<u2')
        if morph and len(idx) and len(idx)*14+256<a.nbytes:
            info['sparse']=dict(count=len(idx),
                    indices=dict(bufferView=view(idx.tobytes()),componentType=5123),
                    values=dict(bufferView=view(a[idx].tobytes())))
        else:
            info['bufferView']=view(a.tobytes())
            if info['type']!='MAT4':
                # Ordinary vertex and index streams have explicit targets.
                # Matrices and sparse payloads are not GPU vertex buffers.
                d['bufferViews'][info['bufferView']]['target']=34963 if info['type']=='SCALAR' else 34962
        if bounds:info.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        if norm:info['normalized']=True
        return append('accessors',info)
    ibm=np.broadcast_to(np.eye(4),(len(BONES),4,4)).copy()
    ibm[:,3,:3]=-POS
    append('skins',dict(name='Minase',joints=list(range(len(BONES))),skeleton=0,inverseBindMatrices=acc(ibm)))
    mats={}
    for mat in dict.fromkeys(m.mat for m in PARTS):
        pbr={'metallicFactor':.84 if mat=='Metal' else 0,'roughnessFactor':.20 if mat in ('Gem','Metal') else .65}
        if mat in images:
            img=append('images',dict(name=mat,mimeType='image/png',bufferView=view(images[mat].read_bytes())))
            pbr['baseColorTexture']={'index':append('textures',dict(source=img))}
        else:pbr['baseColorFactor']=[*linear(mat),1.]
        mats[mat]=append('materials',dict(name=mat,pbrMetallicRoughness=pbr,doubleSided=mat.startswith('Hair')))
    lines={}
    for name in dict.fromkeys(map(batch,PARTS)):
        group=[m for m in PARTS if batch(m)==name]
        P=world(np.concatenate([m.p for m in group]))
        uv=np.concatenate([m.uv for m in group])
        col=np.concatenate([m.colors for m in group])
        ws=[q for m in group for q in weights(m)]
        J=np.zeros((len(ws),4),int)
        W=np.zeros((len(ws),4))
        for i,row in enumerate(ws):
            for k,(j,w) in enumerate(row):
                if w>0:J[i,k],W[i,k]=j,w
        tri,_=flatten(group)
        remap,uv,draw,ln=atlas.indexed(group)
        lines[name]=ln.tolist()
        N=softened(name,P,tri)
        drawN=N[remap]
        if name=='Gem':
            cut=np.concatenate([np.full(len(m.p),m.name.startswith('Sapphire')) for m in group])[remap]
            drawN[cut]=normals(P[remap],draw)[cut]
        col,J,W=col[remap],J[remap],W[remap]
        attrs=dict(POSITION=acc(P[remap],bounds=True),TEXCOORD_0=acc(uv),NORMAL=acc(drawN),
                   COLOR_0=acc(np.rint(255*np.column_stack([col,np.ones(len(col))])),5121,norm=True),
                   JOINTS_0=acc(J,5123),WEIGHTS_0=acc(W))
        prim=dict(attributes=attrs,indices=acc(draw.reshape(-1),5123),material=mats[group[0].mat])
        mesh=dict(name=name,primitives=[prim])
        names=list(dict.fromkeys(k for m in group for k in m.shapes))
        if SOFT and name=='EyeWhite' and names:
            # The backplate now also follows the cast shadow. Keep the
            # indices assigned by the original plate and tear-film islands.
            order=('blink blinkRight closedSmile delight smilingEyes happy angry sad '
                   'surprised relaxed scream worried openSmile grin smile notice blinkLeft').split()
            assert set(names)==set(order)
            names=order
        if names:
            mesh.update(extras=dict(targetNames=names),weights=[0.]*len(names))
            prim['targets']=[]
            for k in names:
                delta=world(np.concatenate([m.shapes.get(k,m.p) for m in group]))-P
                t={'POSITION':acc(delta[remap],bounds=True,morph=name=='Face')}
                if name in ('Face','Tongue','Teeth'):
                    t['NORMAL']=acc((softened(name,P+delta,tri)-N)[remap],morph=name=='Face')
                prim['targets'].append(t)
        i=append('meshes',mesh)
        d['scenes'][0]['nodes'].append(append('nodes',dict(mesh=i,skin=0,name=name)))
    d['buffers']=[dict(byteLength=len(data))]
    js=json.dumps(d,separators=(',',':'),allow_nan=False).encode()
    js+=b' '*(-len(js)%4)
    dest=OUT/'.preview.glb' if preview else MODEL.with_suffix('.glb')
    assert 28+len(js)+len(data)<=16_000_000
    tmp=HERE/('.'+MODEL.name+'.glb')
    tmp.write_bytes(struct.pack('<4s4I4s',b'glTF',2,28+len(js)+len(data),len(js),0x4e4f534a,js[:4])+js[4:]+struct.pack('<I4s',len(data),b'BIN\x00')+data)
    tmp.replace(dest)
    (OUT/'.preview.json' if preview else report('.edges')).write_text(json.dumps(lines,separators=(',',':')))
    print('GLB %.2f MB'%(dest.stat().st_size/1e6))
