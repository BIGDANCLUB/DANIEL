"""A deterministic glTF writer. Preserve the exact v7 bind matrices and joint order."""
from mesh import *
colors=dict(Skin='ffe6d6',Nail='ffcec4',Knit='b32638',Trim='202946',Skirt='333851',
            SkirtInner='252942',Belt='252a41',Leather='51362f',Sole='2c1d1d',Metal='ebbd71')
rough=dict(Skin=.64,Nail=.34,Knit=.85,Trim=.78,Skirt=.78,SkirtInner=.93,Belt=.47,Leather=.45,Sole=.72,Metal=.29)
def rgb(mat):return np.array(list(bytes.fromhex(colors[mat])))/255
def linear(c):return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def channel(part):
    i=parts.index(part)
    return np.array([(clamp(x),part.line,.70+.28*((i*.61803398875+.42)%1),1) for x in part.ao])
def groups():
    g=defaultdict(list)
    for part in parts:g[(part.group,part.mat)].append(part)
    return g
def tangent_vectors(pos,norm,uv,indices):
    # Different UV islands have independent derivatives, including the reflected hand.
    tri=np.array(indices).reshape(-1,3)
    A,B,C=np.asarray(pos)[tri].transpose(1,0,2)
    a,b,c=np.asarray(uv)[tri].transpose(1,0,2)
    u,v=b-a,c-a
    normal=np.asarray(norm)
    d=u[:,0]*v[:,1]-v[:,0]*u[:,1]
    fac=np.sign(d)[:,None]
    t=np.zeros_like(normal)
    r=t.copy()
    du=((B-A)*v[:,1:2]-(C-A)*u[:,1:2])*fac
    dv=((C-A)*u[:,:1]-(B-A)*v[:,:1])*fac
    for i in range(3):
        np.add.at(t,tri[:,i],du)
        np.add.at(r,tri[:,i],dv)
    t-=(t*normal).sum(1)[:,None]*normal
    length=np.linalg.norm(t,axis=1)
    for i in np.flatnonzero(length<1e-10):
        t[i]=np.cross(normal[i],np.eye(3)[np.argmin(abs(normal[i]))])
    t/=np.linalg.norm(t,axis=1)[:,None]
    return np.c_[t,np.where((np.cross(normal,t)*r).sum(1)<0,-1,1)]

def make_glb(out,tex=None):
    binary=bytearray()
    nodes=[dict(b) for b in bones]
    doc={'asset':{'version':'2.0','generator':'Minase v8 • body'},'scene':0,'scenes':[{'nodes':[0]}],
        'nodes':nodes,'skins':[],'meshes':[],'materials':[],'accessors':[],'bufferViews':[]}
    def view(s,target=None):
        v={'buffer':0,'byteOffset':len(binary),'byteLength':len(s)}
        if target:v['target']=target
        binary.extend(s);binary.extend(bytes(-len(binary)%4))
        doc['bufferViews'].append(v)
        return len(doc['bufferViews'])-1
    def data(x,dtype='<f4',bounds=False,norm=False,target=34962):
        x=np.asarray(x,dtype=dtype)
        desc={'bufferView':view(x.tobytes(),target),'componentType':{'<f4':5126,'u1':5121,'<u2':5123,'<u4':5125}[dtype],
            'count':len(x),'type':{1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[x.shape[-1]]}
        if bounds:desc.update(min=x.min(0).tolist(),max=x.max(0).tolist())
        if norm:desc['normalized']=True
        doc['accessors'].append(desc)
        return len(doc['accessors'])-1
    ib=np.tile(np.eye(4).reshape(16),(len(bones),1))
    ib[:,12:15]=-J*.001
    doc['skins'].append({'name':'Minase','joints':list(range(84)),'skeleton':0,'inverseBindMatrices':data(ib,target=None)})
    files={}
    def texture(path):
        if path not in files:
            i=len(files);files[path]=i
            doc.setdefault('images',[]).append({'name':path.stem,'mimeType':'image/png','bufferView':view(path.read_bytes())})
            doc.setdefault('textures',[]).append({'source':i})
        return {'index':files[path]}
    mats={}
    for (group,mat),ps in groups().items():
        if mat not in mats:
            pbr={'baseColorFactor':[*linear(rgb(mat)),1.0],'roughnessFactor':rough[mat],'metallicFactor':1. if mat=='Metal' else 0.}
            material={'name':mat,'doubleSided':mat in ['Skirt','SkirtInner'],'pbrMetallicRoughness':pbr}
            if tex and mat in tex:
                t=tex[mat]
                if 'color' in t:pbr.update(baseColorFactor=[1,1,1,1],baseColorTexture=texture(t['color']))
                if 'normal' in t:material['normalTexture']=texture(t['normal'])
                if 'orm' in t:pbr.update(roughnessFactor=1.,metallicRoughnessTexture=texture(t['orm']))
            mats[mat]=len(doc['materials']);doc['materials'].append(material)
        pos=[];norm=[];uv=[];col=[];weights=[];joints=[];indices=[]
        keys=sorted(set(k for p in ps for k in p.morph))
        targets={k:[] for k in keys}
        normal_targets={k:[] for k in keys}
        singles=[]
        for p in ps:
            P=np.array(p.p)*.001
            N=p.bind_normals(P);C=channel(p)
            delta={}
            for k in keys:
                morph=P.copy()
                for v,d in p.morph.get(k,{}).items():morph[v]+=d*.001
                delta[k]=p.bind_normals(morph)-N
                if (p.tile=='arm' and k in ('wheelGrip','spoonHold')) or (k=='seatDrape' and (p.group=='Skirt' or p.tile=='leg')):
                    from rig import posed,skinmat
                    mode={'wheelGrip':'drive','spoonHold':'spoon','seatDrape':'chair'}[k]
                    # Normals at a corrected joint need the inverse of the actual
                    # blended rotation, not the normals of the inverse-warped mesh.
                    ns=p.normal(posed(p,mode))
                    recovered=np.linalg.solve(skinmat(p,mode)[:,:,:3],ns[:,:,None])[:,:,0]
                    recovered/=np.linalg.norm(recovered,axis=1)[:,None]
                    delta[k]=recovered-N-(delta['seatDrape'] if k in ('wheelGrip','spoonHold') else 0)
            seen={}
            for f,uvs in zip(p.f,p.uv):
                ii=[]
                for v,(u,t) in zip(f,uvs):
                    k=(v,round(u,8),round(t,8))
                    if k not in seen:
                        seen[k]=len(pos)
                        pos.append(P[v]);norm.append(N[v]);uv.append([u,1.-t]);col.append(C[v])
                        jw=p.w[v];joints.append(list(jw)+[0]*(4-len(jw)));weights.append(list(jw.values())+[0.]*(4-len(jw)))
                        for m in keys:
                            targets[m].append(p.morph.get(m,{}).get(v,(0,0,0)))
                            normal_targets[m].append(delta[m][v])
                    ii.append(seen[k])
                if len(ii)==3:singles.append(len(indices)//3)
                for j in range(1,len(ii)-1):indices.extend([ii[0],ii[j],ii[j+1]])
        attrs=dict(POSITION=data(pos,bounds=True),NORMAL=data(norm),TEXCOORD_0=data(uv),
            COLOR_0=data(np.rint(np.array(col)*255),'u1',norm=True),JOINTS_0=data(joints,'u1'),WEIGHTS_0=data(weights))
        if 'normalTexture' in doc['materials'][mats[mat]]:
            # Yarn, twill and belt height maps use +Y toward Blender V+.
            # The GLB image origin changes, the physical bitangent does not.
            basis=np.array(uv)
            if mat in ('Knit','Trim','Skirt','SkirtInner','Belt'):basis[:,1]=1-basis[:,1]
            attrs['TANGENT']=data(tangent_vectors(pos,norm,basis,indices))
        prim={'attributes':attrs,'indices':data(np.array(indices).reshape(-1,1),'<u2',target=34963),'material':mats[mat]}
        name='Body / '+group+' / '+mat
        mesh={'name':name,'primitives':[prim],'extras':{'singleTriangles':singles}}
        if keys:
            prim['targets']=[{'POSITION':data(np.array(targets[k])*.001,bounds=True),'NORMAL':data(normal_targets[k])} for k in keys]
            mesh['weights']=[0.]*len(keys)
            mesh['extras']['targetNames']=keys
        doc['scenes'][0]['nodes'].append(len(nodes))
        nodes.append({'mesh':len(doc['meshes']),'skin':0,'name':name})
        doc['meshes'].append(mesh)
    doc['buffers']=[{'byteLength':len(binary)}]
    datajson=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode()
    datajson+=b' '*(-len(datajson)%4)
    dest=out.with_suffix('.writing')
    with dest.open('wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,len(datajson)+len(binary)+28,len(datajson),b'JSON'))
        f.write(datajson);f.write(struct.pack('<I4s',len(binary),b'BIN\0'));f.write(binary)
    dest.replace(out)
    print('Wrote',out.name,round(out.stat().st_size/1e6,3),'MB')
