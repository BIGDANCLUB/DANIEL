"""Replace only the two hands on the *finished* Minase v6."""
from vrm import ROOT,load,save,raw
import numpy as np
import hand

base=ROOT.parent/'out'
j,b=load(base/'minase_v6.vrm')
def a(k):return raw(j,b,k)
ibm=a(j['skins'][0]['inverseBindMatrices'])
wrist=-ibm[9,12:15].copy()
assert j['meshes'][8]['extras']['targetNames']==['wheelGrip','spoonHold','seatDrape']
p,w,tri=hand.hand()

def normalize(v):
    return v/np.linalg.norm(v,axis=-1,keepdims=True)
n=np.zeros_like(p)
v0,v1,v2=p[tri].transpose(1,0,2)
fn=normalize(np.cross(v1-v0,v2-v0))
for k in range(3):np.add.at(n,tri[:,k],fn)
n[p[:,0]<6.01,0]=.03
n=normalize(n)
assert np.isfinite(n).all()

# Sample the existing complexion palette. A soft pink spot faces the nail side.
def nail(dx,dz,visible,r):
    f=(abs((dx-1.05*r)/(.80*r))**2.6+abs(dz/(.48*r))**2.6)
    return visible*np.clip((1.45-f)*1.3,0,1)
tint=np.zeros(len(p))
for i,(_,tip,y,z,r) in enumerate(hand.fingers):
    tint+=nail(tip-p[:,0],p[:,2]-z,(n[:,1]>.38)&(w[:,4+i*3]>.2),r)
tint+=nail(36-(p-hand.thumbJoint)@hand.D,(p-hand.thumbJoint)@hand.Y,(n@hand.Z>.38)&(w[:,-1]>.2),6.8)
thenar=np.exp(-((p[:,0]-33)/13)**2-((p[:,2]-18)/10)**2)*np.clip(-n[:,1],0,1)
uv=np.stack([(397.5+4*tint)/1024,(1084.5+33*tint+9*thenar)/3008],axis=1)
# Thin inverted hull. Existing jaw contour colour sampled from the face.
def color(rgb):
    return np.rint(65535*((np.array(rgb)/255+.055)/1.055)**2.4)
width=np.interp(p[:,0],[6,20,52,70,132],[.94,.61,.51,.43,.40])
# Reduce thickness at the saddle between fingers, where an expanded
# hull would otherwise cross itself.
for X,Z in [(69,12.9),(69,-1),(65,-14.3)]:
    dist=((p[:,0]-X)/6)**2+((p[:,2]-Z)/2.4)**2
    width*=1-.92*np.exp(-dist)
width*=1-.995*np.exp(-((p[:,0]-41.5)/8)**4-((p[:,2]-23)/5)**4)
ink=np.tile(color([122,57,48,255]),(len(p),1))
skinID=np.argsort(-w,axis=1)[:,:4]
wt=np.take_along_axis(w,skinID,1)
wt=np.rint(65535*wt/wt.sum(1,keepdims=True)).astype(int)
wt[:,0]+=65535-wt.sum(1)
assert wt.min()>=0
for off,s in [(0,1),(24,-1)]:
    for i,chain in enumerate(hand.joints):
        prev=np.zeros(3)
        for h,pt in enumerate(chain):
            k=10+off+i*3+h
            j['nodes'][k]['translation']=((pt-prev)*[s,1,1]/1000).tolist()
            ibm[k,12:15]=-(wrist+pt/1000)*[s,1,1]
            prev=pt

def boundary(f):
    ab=np.concatenate([f[:,[i,(i+1)%3]] for i in range(3)])
    _,ind,count=np.unique(np.sort(ab,axis=1),axis=0,return_index=True,return_counts=True)
    assert count.max()==2
    return ab[ind[count==1]]

def loop(edges,verts):
    links=dict(edges)
    i=max(links,key=lambda i:verts[i,2])
    order=[i]
    while links[order[-1]]!=i:
        order.append(links[order[-1]])
        assert len(order)<=len(edges)
    assert len(order)==len(edges)
    return np.asarray(order)

def zip_rings(old,new):
    # Both rings are in positive angular order around +X. Each step adds
    # a triangle to the shorter diagonal, respecting the two edge cycles.
    def angles(P):
        return np.unwrap(np.arctan2(P[:,2],P[:,1]))
    A=angles(old);B=angles(new)
    A=np.r_[A,A[0]+np.pi*2];B=np.r_[B,B[0]+np.pi*2]
    i=h=0
    m=len(old);l=len(new)
    faces=[]
    while i<m or h<l:
        if h==l or (i<m and A[i+1]-B[h]<B[h+1]-A[i]):
            faces.append([i%m,(i+1)%m,m+h%l]);i+=1
        else:
            faces.append([i%m,m+(h+1)%l,m+h%l]);h+=1
    return np.array(faces)
inner=loop(boundary(tri),p)
assert len(inner)==80
replacements={}
for outline,prim in zip([True,False],j['meshes'][8]['primitives']):
    att=prim['attributes']
    keys=list(att.values())+sum([list(t.values()) for t in prim['targets']],[])
    ip=att['POSITION']
    pos=a(ip)
    face=a(prim['indices']).reshape(-1,3)
    # Retain every original triangle touching the forearm, even at a UV seam.
    x=abs(pos[:,0])-wrist[0]
    cut=.0001 if outline else 0
    face=face[x[face].min(1)<cut]
    ids=np.unique(face)
    remap=np.zeros(len(pos),int)
    remap[ids]=np.arange(len(ids))
    data={k:a(k)[ids].copy() for k in keys}
    # Keep all original morph data through the wrist, including the old
    # forearm fade of the wheel and phone corrections.
    faces=[remap[face]]
    for off,s in [(0,1),(24,-1)]:
        mirror=np.array([s,1,1])
        far=(pos[:,0]*s>=wrist[0]+cut)
        edges=np.concatenate([face[:,[i,(i+1)%3]] for i in range(3)])
        edges=edges[far[edges].all(1)]
        _,unique,inv=np.unique(pos[edges.ravel()],axis=0,return_index=True,return_inverse=True)
        old=edges.ravel()[unique]
        welded=inv.reshape(-1,2)
        if s*(1 if outline else -1)<0:welded=welded[:,::-1]
        order=loop(welded,pos[old])
        old=old[order]
        oldPos=(pos[old]*mirror-wrist)*1000
        # Continue only the seam motion over the first 22 mm of the new
        # wrist. All fingers and the rest of the palm are bone-driven.
        band=p[:,0]<22
        angles=np.arctan2(oldPos[:,2],oldPos[:,1])
        theta=np.arctan2(p[band,2],p[band,1])
        weights=np.exp(38*(np.cos(theta[:,None]-angles)-1))
        blend=np.clip((22-p[band,0])/19,0,1)
        weights=weights/weights.sum(1,keepdims=True)*(blend**2*(3-2*blend))[:,None]
        start=len(data[ip])
        # Duplicated UV seam has exactly the same position and bone weights.
        join=zip_rings(oldPos,p[inner])
        ix=np.r_[np.arange(start,start+len(old)),start+len(old)+inner]
        patch=np.vstack((ix[join],tri+start+len(old)))
        if s*(1 if outline else -1)>0:patch=patch[:,::-1]
        faces.append(patch)
        offset=p+n*width[:,None] if outline else p
        attrs={'POSITION':(wrist+offset/1000)*mirror,'NORMAL':n*mirror*(-1 if outline else 1),
               'COLOR_0':ink,'TEXCOORD_0':uv,'JOINTS_0':np.where(wt,skinID+8+off,0),'WEIGHTS_0':wt}
        values={idx:attrs[name] for name,idx in att.items()}
        for k in keys:
            seam=data[k][remap[old]].copy()
            if k==att.get('TEXCOORD_0'):seam[:]=[397.5/1024,1084.5/3008]
            vals=values.get(k,np.zeros((len(p),data[k].shape[1])))
            if k not in values:vals[band]=weights@seam
            data[k]=np.vstack((data[k],seam,vals))
    F=np.concatenate(faces)
    assert F.max()<65535 and F.max()+1==len(data[ip])
    replacements[prim['indices']]=F.reshape(-1,1)
    replacements.update(data)
    print('ink' if outline else 'skin',len(data[ip]),len(F))
save(base/'minase_v7.vrm',j,b,replacements)
print('length mm',p[:,0].max(),'face',1610-a(19)[:,1].min()*1000)
