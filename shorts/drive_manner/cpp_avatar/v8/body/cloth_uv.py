"""Metric charts for the knitted panels and pressed pleats, in millimetres."""
import numpy as np

def length(x):
    return np.linalg.norm(x,axis=-1)

def metric(panel):
    # Two right/up derivative pairs per quad. The common point is B or D
    # because the diagonal in the exported GLB goes from A to C.
    n,h,w=panel.shape[:3]
    grid=np.arange(h*w).reshape(h,w)
    a=grid[:-1,:-1].ravel()
    b,c,d=a+1,a+1+w,a+w
    tri=np.stack([np.c_[b,a,c],np.c_[d,c,a]],axis=1).reshape(-1,3)
    P=panel.reshape(n,-1,3)[:,tri]
    sign=np.array([-1.,1.])[np.arange(len(tri))%2]
    u=(P[:,:,1]-P[:,:,0])*sign[:,None]
    v=(P[:,:,0]-P[:,:,2])*sign[:,None]
    # Align the vertical tangent with the lengthwise grain.
    h=length(v)
    y=(u*v).sum(2)/h
    x=length(np.cross(u,v))/h
    dy=sign/h
    dx=sign/x
    shear=-dy*y/x
    g=np.stack([np.stack([-dx+shear,dx,-shear],axis=-1),
                np.stack([dy,dy*0,-dy],axis=-1)],axis=-2)
    return tri,g,x*h

def block_solver(tri,g,area,shape):
    """Factor the strip Laplacian once, using only its three block diagonals."""
    n,h,w=shape
    H=g.swapaxes(-1,-2)@g*area[...,None,None]
    blocks=np.zeros((h,2,w,w,n))
    for i in range(3):
        for j in range(3):
            a,b=tri[:,i],tri[:,j]
            valid=a//w<=b//w
            a,b=a[valid],b[valid]
            np.add.at(blocks,(a//w,b//w-a//w,a%w,b%w),H[:,valid,i,j].T)
    blocks[0,0,0,0]+=1 # pin one corner, leaving orientation free
    main,upper=blocks.transpose(1,0,4,2,3)
    lower=upper.swapaxes(-1,-2)
    inv=np.empty_like(main)
    step=np.empty_like(main)
    for i in range(h):
        inv[i]=np.linalg.inv(main[i] if i==0 else main[i]-lower[i-1]@step[i-1])
        step[i]=inv[i]@upper[i]
    def solve(rhs):
        b=rhs.reshape(h,w,n,2).transpose(0,2,1,3)
        for i in range(h):
            b[i]=inv[i]@(b[i] if i==0 else b[i]-lower[i-1]@b[i-1])
        for i in range(h-2,-1,-1):
            b[i]-=step[i]@b[i+1]
        return b.transpose(1,0,2,3).reshape(n,h*w,2)
    return solve

def flatten(panel,grain=.035,steps=24,relax=0):
    """Local/global as-rigid-as-possible fit with a weak lengthwise constraint."""
    n,h,w=panel.shape[:3]
    tri,g,area=metric(panel)
    solve=block_solver(tri,g,area,(n,h,w))
    grad=g.swapaxes(-1,-2)*area[...,None,None]
    rotation=np.broadcast_to(np.eye(2),(*area.shape,2,2)).copy()
    for _ in range(steps):
        rhs=np.zeros((h*w,n,2))
        np.add.at(rhs,tri,(grad@rotation).transpose(1,2,0,3))
        uv=solve(rhs)
        G=g@uv[:,tri]
        a=G[...,0,0]+G[...,1,1]+grain
        b=G[...,0,1]-G[...,1,0]
        d=np.hypot(a,b)
        rotation[...,0,0]=rotation[...,1,1]=a/d
        rotation[...,0,1]=b/d
        rotation[...,1,0]=-b/d
    # Project outliers at the hem turn onto a bounded stretch and integrate
    # the corrected derivatives. The other triangles share the remaining ease.
    for _ in range(relax):
        # 2x2 Jacobian as the sum of a similarity and a reflection.
        # Their magnitudes add or subtract to give the two singular values.
        a,b,c,d=G[...,0,0],G[...,0,1],G[...,1,0],G[...,1,1]
        m=np.hypot(a+d,b-c)
        r=np.hypot(a-d,b+c)
        push=np.maximum(0,.925-(m-r)*.5)
        pull=np.minimum(0,1.63-(m+r)*.5)
        add=(push+pull)/m
        sub=(pull-push)/np.maximum(r,1e-8)
        u,v=(a+d)*add,(b-c)*add
        x,y=(a-d)*sub,(b+c)*sub
        constrained=G.copy()
        constrained[...,0,0]+=.85*(u+x)
        constrained[...,0,1]+=.85*(v+y)
        constrained[...,1,0]+=.85*(y-v)
        constrained[...,1,1]+=.85*(u-x)
        rhs=np.zeros((h*w,n,2))
        np.add.at(rhs,tri,(grad@constrained).transpose(1,2,0,3))
        uv=solve(rhs)
        G=g@uv[:,tri]
    uv=uv.reshape(n,h,w,2)
    uv-=uv.min((1,2),keepdims=True)
    return uv

def panels(obj,count,fold=False):
    p=np.array(obj.p)[obj.fabric_grid]
    if fold:
        # Reverse the rows to put the hem below the waistband on the map.
        p=np.concatenate([p[::-1],p[::-1,:1]],axis=1)[None]
    step=(p.shape[2]-1)//count
    return np.array([q[:,i:i+step+1] for q in p for i in range(0,count*step,step)])

# Scales are pixels per mm. Integer repeats keep the fine yarn legible in
# indexed PNGs. The 45-degree diagonal period is measured normal to the yarn.
KNIT=np.array([17/2.2,9/1.7])
WOOL=np.array([4.,11/3])/(.9*np.sqrt(2.))
KNIT_SIZE=(3980,3872)
WOOL_SIZE=(3410,4068)
LINING_SIZE=(590,3810)

def corners(charts,fold=False):
    q=np.stack([charts[:,:-1,:-1],charts[:,:-1,1:],charts[:,1:,1:],charts[:,1:,:-1]],axis=3)
    if fold:q=q[:,::-1]
    return q.transpose(1,0,2,3,4).reshape(-1,4,2)

def strips(obj,count,scale,size,fold=False):
    panel=panels(obj,count,fold)
    uv=flatten(panel,grain=.02,steps=24,relax=110 if fold else 30)*scale
    # Disjoint charts. Splits are hidden in the folds and do not split the mesh.
    groups=np.split(uv,2)
    y=5
    for j,group in enumerate(groups):
        x=9
        for q in group:
            q+=np.array([x,y])
            x=int(np.ceil(q[:,:,0].max()))+22
        assert x<size[0],(obj.name,x)
        if not fold:
            # Leave the top right for three collar charts.
            assert j==0 or (x<2740 and y>=1880), (x,y)
        y=int(np.ceil(group[:,:,:,1].max()))+16
    assert y-10<size[1],(obj.name,y)
    obj.charts=uv
    chunks=[corners(uv,True)] if fold else [corners(g) for g in groups]
    obj.uv=(np.concatenate(chunks)/size).tolist()

def lining(obj):
    # The lining runs the other way round. Rotate its charts into the long
    # gutter next to the outer skirt, reserving the corner for the bar tacks.
    panel=panels(obj,12,True)[:,::-1]
    uv=flatten(panel)*2.84
    uv=uv[...,::-1].copy()
    uv[...,0]*=-1
    y=8
    for q in uv:
        q+=np.array([10,y])-q.min((0,1))
        y=int(np.ceil(q[:,:,1].max()))+21
    assert y<LINING_SIZE[1] and uv[:,:,:,0].max()<LINING_SIZE[0]
    obj.uv=(corners(uv)/LINING_SIZE).tolist()

def unwrap(parts):
    for p in parts:
        if p.tile=='Bodice / rib knit':
            strips(p,12,KNIT,KNIT_SIZE)
        elif p.tile=='Skirt / pressed pleats':
            strips(p,14,WOOL,WOOL_SIZE,True)
        elif p.tile=='Skirt / inner facing':
            lining(p)
        elif p.tile=='Armscye':
            # Use distance along the binding, including the curves at the ends.
            points=np.array(p.p)[p.fabric_grid]
            along=length(np.roll(points,-1,axis=0)-points).mean(1)
            across=length(np.roll(points,-1,axis=1)-points).mean(0)
            u=np.r_[0,np.cumsum(across)]/across.sum()
            v=np.r_[0,np.cumsum(along)]/along.sum()
            x,y=np.meshgrid(u,v)
            p.uv=corners(np.stack([y,x],axis=-1)[None]).tolist()
