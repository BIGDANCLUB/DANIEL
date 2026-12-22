"""Dress patterns cut on the fitted hm08 helper surface. Measurements in cm."""
from studio import *
from mathutils.bvhtree import BVHTree
from bake import normals
from scipy.ndimage import gaussian_filter1d
import face

def textile(label,col):
    m=mat(label,col,.69,bump=.47)
    param(m,'Sheen Weight',.105)
    nt=m.node_tree
    noise=nt.nodes.new('ShaderNodeTexNoise')
    nt.links.new(nt.nodes.get('Texture Coordinate').outputs['Object'],noise.inputs[0])
    noise.inputs['Scale'].default_value=37
    noise.inputs['Detail'].default_value=6
    mix=nt.nodes.new('ShaderNodeMixRGB')
    c=np.asarray(rgb(col))
    mix.inputs[1].default_value=tuple(c*.79)+(1,)
    mix.inputs[2].default_value=tuple(c*1.23)+(1,)
    nt.links.new(noise.outputs[0],mix.inputs[0])
    nt.links.new(mix.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
    return m

def pattern(w):
    _,f,_=obj(MP/'3dobjs/base.obj','helper-tights')
    used,f=np.unique(f,return_inverse=True)
    o=geo('Pattern',w.v[used],f.reshape(-1,4),None,sub=2 if w.main else 1,bind=None)
    me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v=np.empty(len(me.vertices)*3,'f')
    me.vertices.foreach_get('co',v)
    f=np.empty(len(me.loops),'i')
    me.loops.foreach_get('vertex_index',f)
    bpy.data.objects.remove(o,do_unlink=True)
    return v.reshape(-1,3).astype(float)*100,f.reshape(-1,4)

def cut(v,f,d):
    """Interpolate a zero contour across each shared edge, keep positive side."""
    vt=list(v)
    cache={};edges={}
    inside=d[f]>=0
    fs=list(f[inside.all(1)])
    for q in f[inside.any(1)&~inside.all(1)]:
        poly=[];cap=[]
        for i,j in zip(q,np.roll(q,-1)):
            if d[i]>=0:poly.append(i)
            if (d[i]>=0)!=(d[j]>=0):
                pair=tuple(sorted((i,j)))
                if pair not in cache:
                    cache[pair]=len(vt)
                    vt.append(v[i]+d[i]/(d[i]-d[j])*(v[j]-v[i]))
                cap.append(cache[pair]);poly.append(cap[-1])
        fs.append(poly)
        for a,b in zip(cap[::2],cap[1::2]):
            edges.setdefault(a,set()).add(b);edges.setdefault(b,set()).add(a)
    keep=np.unique(np.concatenate(fs))
    idx=np.zeros(len(vt),int);idx[keep]=np.arange(len(keep))
    loops=[]
    while edges:
        a=next(iter(edges));ring=[a]
        while a in edges:
            nxt=edges.pop(a)
            if not nxt:break
            b=nxt.pop();ring.append(b)
            if b not in edges:break
            edges[b].discard(a)
            a=b
        if len(ring)>5:loops.append(idx[ring])
    return np.array(vt)[keep],[idx[t].tolist() for t in fs],loops

def solid(o,cm):
    a=o.modifiers.new('Turned edge','SOLIDIFY')
    a.thickness=.01*cm
    return o
def surface(v,f):
    tree=BVHTree.FromPolygons(v.tolist(),f)
    def trace(x,z,side=-1,off=.05):
        x,z=np.broadcast_arrays(x,z)
        y=np.array([(tree.ray_cast((float(a),side*40,float(b)),(0,-side,0))[0] or (0,side*10,0))[1] for a,b in zip(x.flat,z.flat)]).reshape(x.shape)
        return np.stack([x,y+side*off,z],-1)
    return trace
def seam(w,p,r,m,label='Seam',bone=None):
    v=sweep(p,r,6)
    return grid(label,v,m,bind=bone if bone else w.near(v))
def shell(w,name,v,f,d,m,r):
    p,fs,loops=cut(v,f,d)
    wt=w.near(p,8)
    if name=='Henley':wt=__import__('physique').sleeve_weights(p,wt)
    o=geo(name,p,fs,m,bind=wt)
    solid(o,.15)
    for ring in loops:
        q=gaussian_filter1d(p[ring],.8,axis=0)
        if name=='Henley':
            edge=sweep(q,r,6)
            grid('Binding',edge,m,bind=__import__('physique').sleeve_weights(edge.reshape(-1,3),w.near(edge)))
        else:seam(w,q,r,m,'Binding')
    return o,surface(p,fs)

def ellipse(t,rx,ry,cy,z,cx=0):
    return np.stack(np.broadcast_arrays(cx+rx*np.sin(t),cy-ry*np.cos(t),z),-1)
def rings(rows,n=48):
    cx,cy,z,a,b=np.array(rows).T[:,:,None]
    return ellipse(np.arange(n)*2*pi/n,a,b,cy,z,cx)
def rounded(label,p,size,m,bind='Hips',r=.2,axes=None):
    v=np.array([[x,y,z] for z in (-1,1) for y in (-1,1) for x in (-1,1)])*np.array(size)*.5
    if axes is not None:v=v@axes
    o=geo(label,v+p,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],m,bind=bind,smooth=False)
    mod=o.modifiers.new('Bevel','BEVEL');mod.width=r*.01;mod.segments=3
    return o
def edges(w,p):
    x,y,z=p.T;x=abs(x)
    a=joint(w.v,'LeftArm')
    arm=(x-a[0])*.44+(a[2]-z)*.9
    inarm=x-(16 if w.fem else 21.2)-.20*np.maximum(0,a[2]-z-19)
    if w.name=="mike":inarm=x-20.12-.23*np.maximum(0,133-z)
    if w.main:
        cuff=np.minimum(arm-(12 if w.fem else 13),inarm)
        if w.fem:
            neck=np.where(y<0,130+1.64*x+.24*(y+17),146+.48*x)
        else:
            neck=153.4+.30*(y+13)+.038*x*x-2.05*gauss(x/1.28)*smooth(-y)
    else:
        cuff=np.minimum(joint(w.v,'LeftHand')[2]+2-z,x-21)
        neck=joint(w.v,'Neck')[2]-1+.19*y+.038*x*x
        if w.name in ('npc_woman','npc_man'):neck-=3.05*smooth((-y-2)/4)*smooth((11-x)/4)
    return cuff,neck-z

def foundation(w,top,bottom):
    v,f=pattern(w)
    if w.name=="mike":
        import physique,jersey
        physique.sculpt(v)
    x,y,z=v.T
    n=normals(v,f)
    r=abs(x)
    if w.name=='mike':
        front=jersey.make(w,top)
        face.skin(w,jersey.skin_margin(w))
    else:
        cuff,neck=edges(w,v)
        hem=110 if w.name=='emily' else joint(w.v,'Hips')[2]-10
        if not w.main:hem=np.where(abs(x)>21,hem-18,hem)
        d=np.minimum.reduce([-cuff,neck,z-hem])
        # Short folds running from the underarm and across the waistband.
        disp=.22+.11*np.cos(.73*x+1.89*z)*gauss((z-118)/8)
        if w.name=='emily':
            ang=np.arctan2(z-113,np.maximum(.1,14-x))
            disp+=.47*np.sin(23*ang+.14*x)*gauss((z-120)/10)*smooth((-y-1)/6)
            disp+=.52*gauss((x+.71*(z-131))/1.28)*smooth((-y-4)/6)
        else:
            disp+=.52*gauss((z-111)/2.1)+(.24*np.sin(2*z-.55*r)+.17*np.sin(1.32*z+.83*r))*gauss((z-116)/8)
            disp+=.28*np.sin(1.62*z-.49*r)*gauss((r-16)/5)*gauss((z-125)/12)
        disp+=.21*np.sin(cuff*2.27-.57*y)*gauss((cuff+2.35)/3)
        if not w.main:disp+=.78+.77*smooth((joint(w.v,'Hips')[2]+3-z)/11)
        p=v+n*disp[:,None]
        p+=n*(.30*gauss((cuff+1.4)/.73)+.23*gauss((neck-1.31)/.65))[:,None]
        if w.name=='emily':
            # Tuck the cut edge into the continuous waistband, including the back.
            t=np.arctan2(p[:,0]/13.35,-(p[:,1]+6.5)/11.13)
            tuck=smooth((118-p[:,2])/6)
            p[:,0]+=(13.35*np.sin(t)-p[:,0])*tuck
            p[:,1]+=(-6.5-11.13*np.cos(t)-p[:,1])*tuck
        _,front=shell(w,'Bodice' if w.name=='emily' else 'Jacket',p,f,d,top,.25)
        x0,y0,z0=w.v[F].mean(1).T
        a,b=edges(w,np.c_[x0,y0,z0])
        keep=((a>-3)&(abs(x0)> (14.7 if w.fem else 19.5))&(z0>70))|((b<3)&(z0>119))
        if w.main:
            arm_ids=[j for j,k in enumerate(weights) if k.endswith(('Arm','Hand','Shoulder'))]
            arm_factor=w.w[F].mean(1)[:,arm_ids].sum(1)
            keep&=((arm_factor>.52)|(b<3)|(abs(x0)>32))
            keep&=~((z0<(138 if w.fem else 152))&(z0>(120 if w.fem else 128))&(abs(x0)>(14 if w.fem else 17))&(arm_factor<.76))
        if w.name=='emily':
            keep|=(z0<58.6)&(z0>6)
            # Taper only the hidden upper margin of the legs into the lined hem.
            shank=w.v[:N];edge=smooth((shank[:,2]-54.5)/3.7)*smooth((65-shank[:,2])/4)
            shank[:,0]*=1-.14*edge
            shank[:,1]-=.14*(shank[:,1]+5.9)*edge
            face.skin(w,keep)
            return front,None
        face.skin(w,keep)
    belt=108.04 if w.main else joint(w.v,'Hips')[2]+1
    d=np.minimum.reduce([belt-z,z-(17 if w.main else 8.5),28-r])
    fold=.28*np.sin(1.57*z+.86*y+.25*x)+.34*np.sin(1.26*z-.63*r-.47*y)
    disp=.36+.52*gauss((z-52)/10)+1.45*smooth((36-z)/15)
    disp+=fold*(gauss((z-54)/8)+gauss((z-22)/8))
    if w.name=="mike":
        disp+=physique.whiskers(r,z,x)*smooth((-y-5)/7)
        disp+=fold*(1.15*gauss((z-52)/7.22)*smooth((y+4)/4)+.92*gauss((z-23)/6.31))
    else:
        disp+=fold*.52*gauss((z-91)/6)+.23*np.sin(1.93*z+.32*x+.37*y)*gauss((z-93)/6)
        disp+=.97-1.02*smooth((z-belt+18)/5)
    p=v+n*disp[:,None]
    pants,back=shell(w,'Denim' if w.main else 'Trousers',p,f,d,bottom,.18)
    return front,back
