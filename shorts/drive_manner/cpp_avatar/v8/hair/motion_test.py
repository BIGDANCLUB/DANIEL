"""Sample the same small, phased bone rotations and vertex sway as motion.mjs.
Check the clearance around the moving shoulder tips against the actual costume."""
import sys,json
sys.dont_write_bytecode=True
from audit import *
from curves import smooth
import lines as L

def animate(P,uv,J,W,t,amp,yaw):
    x,y,z=P.T
    v=uv[:,1]
    a=v*v*(.0022+.0108*smooth((1.46-y)/.34))
    w=np.arctan2(x,-z-.02)
    coords=P+a[:,None]*np.stack([np.sin(1.45*t+w*1.6-v*2.4)+.35*np.sin(t*3.1+w*3),
                                  y*0.,.8*np.sin(t*1.15+w*1.9-v*2)],1)
    A=np.eye(3)
    B=np.zeros(3)
    Q=transform(coords,J,W,yaw)
    for j,key in enumerate(['HairNape','HairMid','HairEnds','HairTip']):
        pivot=POS[BI[key]]
        theta=t*1.93-.42*j
        R=rotation(.006*np.sin(theta)*amp,0)@rotation(.048*np.cos(theta)*amp,1)@rotation(.027*np.sin(theta)*amp,2)
        B+=A@(pivot-R@pivot)
        A=A@R
        f=np.sum((J==BI[key])*W,1,keepdims=True)
        Q+=f*(coords@(A-np.eye(3)).T+B)
    return Q*1000

def test(amp=1.,yaw=0):
    from mathutils.bvhtree import BVHTree
    skin=[]
    for name,p,ix,w,f in body_data():
        if 'arms' not in name and 'Bodice' not in name and 'Neckband' not in name:continue
        skin.append((name,BVHTree.FromPolygons((transform(p,ix,w,yaw,True)*1000).tolist(),
                                                f.tolist(),all_triangles=True)))
    P,J,W,U,F,N=[],[],[],[],[],[]
    offset=0
    for obj in PARTS.values():
        if 'Shoulder.' not in obj.name:continue
        p=world(obj.p.reshape(-1,3))
        j,w=weights(p)
        P.append(p)
        J.append(j)
        W.append(w)
        U.append(obj.uv.reshape(-1,2))
        F.append(obj.faces()[:,[0,2]]+offset)
        N.extend([obj.name]*len(p))
        offset+=len(p)
    p,j,w,uv,f=map(np.vstack,[P,J,W,U,F])
    names=np.array(N)
    names=np.r_[names,names[f[:,0]]]
    limits={}
    for t in np.arange(0.,14.,.15):
        q=animate(p,uv,j,w,t,amp,yaw)
        q=np.vstack((q,q[f].mean(1)))
        mask=(q[:,1]<1419)
        for point,n in zip(q[mask],names[mask]):
            for body,tree in skin:
                location,normal,idx,d=tree.find_nearest(point,50)
                if location is None:continue
                if (np.dot(point-location,normal)<0 and tree.ray_cast(point,(0.,0.,1.))[0] is not None
                        and tree.ray_cast(point,(0.,0.,-1.))[0] is not None):d=-d
                if d<limits.get(n,[999])[0]:
                    limits[n]=[round(d,2),round(float(t),2),body,point.round(1).tolist()]
    return limits

from functools import lru_cache
@lru_cache(None)
def tracks():
    doc,_=read_glb(HERE/'../../out/minase_v7.vrm')
    return dict(doc['extras']['minasePerformance']['takes']['Drive']['tracks'])

def drive_rotations(yaw,wheel=False):
    """Frame 36 and the neck/head ratio in minase_driver.mjs, in hip-local space."""
    from mathutils import Quaternion
    pose={}
    keys=tracks().copy()
    if wheel:keys.update(json.loads((OUT/'cockpit.json').read_text())['wheel'])
    for k,v in keys.items():
        if k not in BI:continue
        x,y,z,w=v if len(v)==4 else v[144:148]
        q=Quaternion((w,x,y,z))
        if k=='head':
            # THREE Euler XYZ and Blender Euler ZYX use the same matrix product.
            a=q.to_euler('ZYX')
            a.y=np.deg2rad(.7*yaw)
            q=a.to_quaternion()
        pose[k]=np.array(q.to_matrix())
    pose['neck']=rotation(np.deg2rad(.3*yaw),1)
    return pose

def skin_matrices(pose):
    D=np.empty((len(BONES),3,4))
    for i,b in enumerate(BONES):
        R=pose.get(b['name'],np.eye(3))
        P=POS[i]
        if i in PARENTS:
            M=D[PARENTS[i]]
            Q=M[:,:3]@P+M[:,3]
            R=M[:,:3]@R
        else:Q=P
        D[i,:,:3]=R
        D[i,:,3]=Q-R@P
    return D

def skin_points(p,J,W,D):
    M=np.einsum('ij,ijkl->ikl',W,D[J])
    return np.einsum('ijk,ik->ij',M[:,:,:3],p)+M[:,:,3]

def collision_meshes():
    # Use the assembled v8n vertices including the new neckline and jaw.
    data=[]
    doc,get=read(MERGED)
    for skin in doc['skins']:
        assert [doc['nodes'][i]['name'] for i in skin['joints']]==[b['name'] for b in BONES]
    for mesh in doc['meshes']:
        name=mesh['name']
        if name.startswith('Body /'):
            if 'Boots' in name or 'Nails' in name:continue
        elif name not in ('Neck','Metal','Gem','Face','Ears'):continue
        for prim in mesh['primitives']:
            a={k:get(v) for k,v in prim['attributes'].items()}
            pos=a['POSITION'].astype(float)
            seat=0.
            names=mesh.get('extras',{}).get('targetNames',[])
            if 'seatDrape' in names:
                seat=get(prim['targets'][names.index('seatDrape')]['POSITION'])
            data.append((name,pos,seat,a['JOINTS_0'],a['WEIGHTS_0'],get(prim['indices']).reshape(-1,3)))
    return data

def hair_triangles():
    P,U,F,who=[],[],[],[]
    start=0
    for m in PARTS.values():
        p=world(m.p.reshape(-1,3))
        f=m.faces()[:,[0,1,2,0,2,3]].reshape(-1,3)
        # The hairline and hidden roots sit inside the scalp by design.
        # Check the entire region below the ear plus the new free facial ends.
        facial=m.name.startswith(('Shoulder.','Trace.','Behind.','Silk.')) or m.name in L.BANGS or m.name.startswith('Bangs.')
        pick=p[f,1].min(1) < (1.545 if facial else 1.471)
        if not pick.any():continue
        ids,idx=np.unique(f[pick],return_inverse=True)
        P.append(p[ids])
        U.append(m.uv.reshape(-1,2)[ids])
        F.append(idx.reshape(-1,3)+start)
        who.extend([m.name]*sum(pick))
        start+=len(ids)
    p=np.vstack(P)
    return p,np.vstack(U),*weights(p),np.vstack(F),np.array(who)

def posed_test(meshes,hair,yaw,sitting,times,amp=1.,wheel=False):
    from mathutils.bvhtree import BVHTree
    pose=drive_rotations(yaw,wheel) if sitting else {
         'head':rotation(np.deg2rad(yaw),1),
         'leftUpperArm':rotation(-1.15,2),'rightUpperArm':rotation(1.15,2)}
    D=skin_matrices(pose)
    bodies=[]
    for name,p,seat,j,w,f in meshes:
        q=skin_points(p+seat*sitting,j,w,D)*1000
        f=f[q[f,1].max(1)>955]
        if len(f):bodies.append((name,BVHTree.FromPolygons(q.tolist(),f.tolist(),all_triangles=True)))
    p,uv,J,W,f,names=hair
    drape=seated(p)*sitting
    # All hair influences descend either from the head or from HairNape.
    # Cache the normalized weights, which do not depend on playback time.
    keys=['head','HairNape','HairMid','HairEnds','HairTip']
    wi=np.stack([((J==BI[k])*W).sum(1) for k in keys],1)
    x,y,z=p.T
    v=uv[:,1]
    a=v*v*(.0022+.0108*smooth((1.46-y)/.34))
    theta=np.arctan2(x,-z-.02)
    out={}
    triangles=f.tolist()
    for t in times:
        moved=p+drape
        if t is not None:
            # sway() runs before morphing and skinning in ../look/look.mjs.
            moved[:,0]+=a*(np.sin(1.45*t+theta*1.6-v*2.4)+.35*np.sin(t*3.1+theta*3))
            moved[:,2]+=.8*a*np.sin(t*1.15+theta*1.9-v*2)
            for i,k in enumerate(keys[1:]):
                phase=t*1.93-.42*i
                pose[k]=rotation(.006*np.sin(phase)*amp,0)@rotation(.048*np.cos(phase)*amp,1)@rotation(.027*np.sin(phase)*amp,2)
        D=skin_matrices(pose)
        M=(wi@D[[BI[k] for k in keys]].reshape(5,12)).reshape(-1,3,4)
        xyz=(np.einsum('ijk,ik->ij',M[:,:,:3],moved)+M[:,:,3])*1000
        tree=BVHTree.FromPolygons(xyz.tolist(),triangles,all_triangles=True)
        for name,other in bodies:
            for i,_ in tree.overlap(other):
                label=names[i]+' / '+name
                q=out.setdefault(label,dict(first=None if t is None else round(float(t),2),pairs=0,where=xyz[f[i]].mean(0).round(1).tolist()))
                q['pairs']+=1
    return dict(frames=len(times),triangles=len(f),intersections=out)

def poses(short=False):
    hair=hair_triangles()
    meshes=collision_meshes()
    times=[None,.0,1.2,2.4,4.5,7.2,10.35,13.05] if short else [None,*np.arange(0.,14.,.15)]
    output={}
    poses=[('seated',True),('studio',False)]
    if (OUT/'cockpit.json').exists():poses.append(('wheel',True))
    for label,sitting in poses:
        for yaw in (0,-40,40):
            key=label+str(yaw)
            q=posed_test(meshes,hair,yaw,sitting,times,wheel=label=='wheel')
            output[key]=q
            print(key,len(times),'samples',len(q['intersections']),'contacts',list(q['intersections'])[:8],flush=True)
    return output

if __name__=='__main__':
    for path in (HERE/'.bpy51',HERE/'../body/.work/b51'):
        if (path/'bpy/5.1').is_dir():
            sys.path.insert(0,str(path))
            break
    import bpy
    assert bpy.app.version[:2]==(5,1)
    make()
    if '--poses' in sys.argv or '--sample' in sys.argv or '--turn' in sys.argv:
        contact=poses('--sample' in sys.argv)
        dest=HERE/'.work/poses.json' if '--sample' in sys.argv else OUT/'poses.json'
        dest.parent.mkdir(exist_ok=True)
        dest.write_text(json.dumps(contact,indent=2)+'\n')
        if '--turn' not in sys.argv:sys.exit(any(q['intersections'] for q in contact.values()))
    data={}
    for amp in [0.,1.]:
        limits=test(amp)
        data[str(amp)]=limits
        print('Bone test scale',amp)
        for n,q in limits.items():print(n,*q)
    if '--turn' in sys.argv:
        data['turn']={}
        for yaw in [-60,-45,-40,-30,30,40,45,60]:
            limits=test(1.,yaw)
            data['turn'][str(yaw)]=limits
            print('head',yaw,'min',min(limits.values(),default='> 50 mm'),flush=True)
    (OUT/'motion_check.json').write_text(json.dumps(data,indent=2)+'\n')
    if '--turn' in sys.argv:sys.exit(any(q['intersections'] for q in contact.values()))
