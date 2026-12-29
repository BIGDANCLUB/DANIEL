"""Sample the same small, phased bone rotations and vertex sway as motion.mjs.
Check the clearance around the moving shoulder tips against the actual costume."""
import sys,json
sys.dont_write_bytecode=True
from audit import *
from curves import smooth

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
        if 'arms' not in name and 'Bodice' not in name:continue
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
                location,normal,idx,d=tree.find_nearest(point,20)
                if location is None:continue
                if (np.dot(point-location,normal)<0 and tree.ray_cast(point,(0.,0.,1.))[0] is not None
                        and tree.ray_cast(point,(0.,0.,-1.))[0] is not None):d=-d
                if d<limits.get(n,[999])[0]:
                    limits[n]=[round(d,2),round(float(t),2),body,point.round(1).tolist()]
    return limits

if __name__=='__main__':
    for path in (HERE/'.bpy51',HERE/'../body/.work/b51'):
        if (path/'bpy/5.1').is_dir():
            sys.path.insert(0,str(path))
            break
    import bpy
    assert bpy.app.version[:2]==(5,1)
    make()
    data={}
    for amp in [0.,1.]:
        limits=test(amp)
        data[str(amp)]=limits
        print('Bone test scale',amp)
        for n,q in limits.items():print(n,*q)
    if '--turn' in sys.argv:
        data['turn']={}
        for yaw in [-60,-45,-30,30,45,60]:
            limits=test(1.,yaw)
            data['turn'][str(yaw)]=limits
            print('head',yaw,'min',min(limits.values()),flush=True)
    (OUT/'motion_check.json').write_text(json.dumps(data,indent=2)+'\n')
