from solve import *
import ctypes as ct,subprocess
cv2.setNumThreads(2)
def raster(w,h,p,f,depthonly=False):
    if not (TMP/'raster.so').exists():
        subprocess.check_call(['g++','-O3','-shared','-fPIC',str(Path(__file__).with_name('raster.cpp')),'-o',str(TMP/'raster.so')])
    fun=ct.CDLL(str(TMP/'raster.so')).raster
    p=np.ascontiguousarray(p,'f');f=np.ascontiguousarray(f,np.int32)
    d=np.full((h,w),1e6,'f')
    a=None if depthonly else np.full((h,w),-1,np.int32)
    b=None if depthonly else np.zeros((h,w,2),'f')
    fun(w,h,len(f),*[None if t is None else ct.c_void_p(t.ctypes.data) for t in (p,f,a,b,d)])
    return d if depthonly else (a,b,d)
def normals(v,f):
    d=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    n=np.zeros_like(v)
    for i in f.T:np.add.at(n,i,d)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-7)
def refmask(name,k):
    # Hairline, temples, ears and jaw. No silhouette pixels from the background.
    bounds={
    'mike':[[(475,237),(515,211),(633,218),(750,206),(798,227),(826,332),(840,460),(829,596),(797,663),(693,729),(636,747),(562,728),(460,660),(434,602),(426,462),(442,325)],
        [(505,250),(573,204),(714,202),(790,194),(830,244),(846,341),(840,550),(792,667),(753,698),(611,680),(502,613),(454,499),(479,407)],
        [(468,381),(531,360),(582,405),(621,424),(636,496),(692,486),(682,370),(754,245),(820,200),(868,221),(913,342),(904,382),(976,482),(929,528),(935,601),(918,642),(935,694),(901,728),(797,728),(621,654),(580,531),(504,494)]],
    'emily':[[(553,219),(606,204),(696,187),(753,202),(794,263),(811,400),(799,518),(775,592),(716,652),(646,685),(588,671),(488,595),(457,452),(506,380)],
        [(657,203),(767,188),(823,221),(844,324),(855,448),(819,609),(755,690),(691,699),(533,615),(484,492),(566,422),(624,298)],
        [(772,339),(829,206),(872,207),(910,315),(899,382),(962,477),(922,531),(931,570),(902,636),(901,681),(865,700),(753,679),(619,598),(603,463),(678,428)]]}
    a=np.zeros((1254,1254),'f')
    cv2.fillPoly(a,[np.int32(bounds[name][k])],1)
    lab,idx,obs=pins(name)
    for side in ('R','L'):
        pts=np.array([obs[k,lab.index(p+side)] for p in ('inner','topin','top','topout','outer','lowout','bottomlid')])
        pts=pts[np.isfinite(pts[:,0])]
        if len(pts)>2:cv2.fillConvexPoly(a,cv2.convexHull(np.int32(pts)),0)
    return cv2.GaussianBlur(cv2.erode(a,np.ones((5,5),'f')),(0,0),4)
def sample(a,p):
    return cv2.remap(a,p.astype('f').reshape(-1,1,2) if len(p)<30000 else p.astype('f').reshape(-1,1,2),None,cv2.INTER_LINEAR)[:,0]
def gather(im,p):
    return np.concatenate([sample(im,q) for q in np.array_split(p,1+len(p)//28000)])
def images(name,v,cams):
    labels,ids,obs=pins(name)
    for j,(angle,c) in enumerate(zip(views,cams)):
        im=cv2.imread(str(ROOT/'turn'/f'{name}_face_{angle}.png')).astype('f')
        bright=np.clip((im.max(2)-220)/40,0,1)
        im-=bright[:,:,None]*np.maximum(im-180,0)*.31
        # Correct broad baked shading but retain pores and natural pigment.
        im+=(175-cv2.GaussianBlur(im.mean(2),(0,0),26))[:,:,None]*.13
        xy=proj(v[ids],c)
        keep=np.isfinite(obs[j,:,0])
        warp=RBFInterpolator(xy[keep],(obs[j]-xy)[keep],smoothing=130)
        uv=np.mgrid[:1255:6,:1255:6][::-1].transpose(1,2,0).astype('f')
        offset=warp(uv.reshape(-1,2)).reshape(uv.shape)
        offset=cv2.resize(offset.astype('f'),(1254,1254))
        yield np.dstack([im,refmask(name,j)]),offset

# Detail texture covers a window in the native hm08 UV atlas.
lo=np.array([.68,.28]);span=np.array([.32,.4])
def bake(name,size=2048):
    v,o,cams=readfit(name);v-=o
    face=(v[F,2].mean(1)>-17)&(abs(v[F,0].mean(1))<12)
    f=F[face][:,[0,1,2,2,3,0]].reshape(-1,3)
    uv=(UV.reshape(-1,4,2)[face]-lo)/span
    uv=(uv.reshape(-1,2)*[size,-size]+[-.5,size-.5])
    tf=np.arange(len(uv)).reshape(-1,4)[:,[0,1,2,2,3,0]].reshape(-1,3)
    a,b,_=raster(size,size,np.c_[uv,np.zeros(len(uv))],tf)
    im=np.zeros((size,size,4),np.uint8)
    vn=normals(v,f)
    maps=list(images(name,v,cams))
    depths=[raster(1254,1254,np.c_[proj(v,c),v@axes(c)[2]],f,True) for c in cams]
    y,x=np.where(a>=0)
    for sel in np.array_split(np.arange(len(y)),1+len(y)//100000):
        col,row=x[sel],y[sel]
        ij=f[a[row,col]]
        uvw=b[row,col]
        weight=np.c_[1-uvw.sum(1),uvw][:,:,None]
        p=(v[ij]*weight).sum(1)
        n=(vn[ij]*weight).sum(1)
        total=np.zeros((len(p),4))
        for k,c in enumerate(cams):
            q=p.copy();sn=n.copy()
            if k:
                sn[:,0]*=-np.sign(q[:,0])
                q[:,0]=-abs(q[:,0])
            d=axes(c)[2]
            dot=np.maximum(0,-sn@d)
            pt=proj(q,c)
            vis=smooth((gather(depths[k],pt)-q@d+.24)/.19)
            src,offset=maps[k]
            s=gather(src,pt+gather(offset,pt))
            # Preserve frontal asymmetry, prefer the profile on the outer cheeks.
            factor=[3.7/(1+(abs(q[:,0])/5.7)**8),.46,1.55*smooth((abs(q[:,0])-2.4)/3.5)][k]
            w=dot**2.2*vis*factor*s[:,3]
            total[:,:3]+=s[:,:3]*w[:,None];total[:,3]+=w
        color=total[:,:3]/np.maximum(.00001,total[:,3:])
        fade=smooth(total[:,3]/.21)*smooth((p[:,2]+13.1)/1.4)*smooth((12-p[:,1])/3)
        im[row,col]=np.clip(np.c_[color,255*fade],0,255)
    # Feather UV projection boundaries independently from their RGB. Extend
    # the pigment over small gaps to prevent pale seams at the nostrils.
    mask=im[:,:,3].astype('f')/255
    weights=cv2.GaussianBlur(mask,(0,0),14)
    avg=cv2.GaussianBlur(im[:,:,:3].astype('f')*mask[:,:,None],(0,0),14)/np.maximum(.001,weights[:,:,None])
    im[:,:,:3]=np.clip((im[:,:,:3]*mask[:,:,None]+avg*(1-mask[:,:,None]))*[.92,.94,1],0,255)
    im[:,:,3]=(255*weights).astype(np.uint8)
    out=TMP/(name+'-skin.png')
    cv2.imwrite(str(out),im)
    print(name,len(x),out,flush=True)
if __name__=='__main__':
    for n in ['mike','emily']:bake(n)
