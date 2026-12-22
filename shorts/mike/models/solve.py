from landmarks import *
from scipy.optimize import least_squares
from scipy.interpolate import RBFInterpolator
from scipy.spatial.transform import Rotation
import cv2
terms="""head-oval head-square head-diamond head-invertedtriangular head-scale-horiz-incr head-scale-vert-incr head-scale-depth-incr head-back-scale-depth-incr chin-bones-incr chin-height-incr chin-jaw-drop-incr chin-prominent-incr chin-prognathism-incr chin-width-incr cheek-bones-incr cheek-volume-incr cheek-inner-incr cheek-trans-up eye-trans-out eye-trans-up eye-scale-incr eye-corner2-up eye-height2-incr eye-height1-incr eye-height3-incr nose-greek-incr nose-scale-depth-incr nose-scale-horiz-incr nose-scale-vert-incr nose-trans-up nose-point-up nose-nostrils-width-incr nose-point-width-incr nose-curve-concave nose-trans-forward nose-width1-incr nose-width2-incr nose-width3-incr mouth-angles-up mouth-scale-horiz-incr mouth-scale-vert-incr mouth-trans-forward mouth-trans-up mouth-upperlip-height-incr mouth-lowerlip-height-incr mouth-upperlip-volume-incr mouth-lowerlip-volume-incr eyebrows-angle-up eyebrows-trans-up neck-scale-horiz-incr neck-scale-depth-incr""".split()
def deltas():
    for t in terms:
        g=t.split('-')[0]
        if g in ('cheek','eye'):
            yield sum(target(('eyes' if g=='eye' else g)+'/'+s+'-'+t) for s in 'lr')
        else:yield target(g+'/'+t)
def axes(camera):
    x,y,px,yaw,pitch,roll,dist=camera
    return Rotation.from_euler('zyx',[yaw,pitch,roll],degrees=True).as_matrix()[[0,2,1]]*[ [1],[-1],[1]]
def proj(p,c):
    q=p@axes(c).T
    return c[:2]+q[:,:2]*(c[2]*c[-1]/(c[-1]+q[:,2:])) 
def project(p,cams):
    return np.array([proj(p,c) for c in cams])
def solve(name,verbose=False):
    v=body(name)
    O=loc(v,'helper-l-eye')*[0,1,1]
    v-=O
    fem=name=='emily'
    lab,idx,obs=pins(name)
    visible=np.isfinite(obs[:,:,0])
    conf=np.array([.43 if k.startswith(('ear','lobe','trag','jaw','mand','side','temple','zyg','hair')) else .75 if k.startswith(('brow','arch','tail','chin')) else 1 for k in lab])
    init=np.array([[634,390,29,0,0,0,165],[665,365,27.5,28,0,0,165],[845,380,29,90,0,0,165]],float)
    if fem:init[:,0:3]=[[635,381,29],[680,394,29],[847,378,29]]
    scale=np.array([[6,18,1.6,1,3,1,48],[42,18,1.75,8,4,1.8,48],[48,22,1.75,2.5,4,1.8,48]])
    D=np.array(list(deltas()))
    J=D[:,idx].reshape(len(D),-1)
    prior=np.zeros(len(terms))
    for k,b in {'neck-scale-horiz-incr':-.35,'eye-scale-incr':.37,'cheek-bones-incr':.2,'mouth-angles-up':.18,'head-oval':.15}.items(): prior[terms.index(k)]=b
    def get(s):
        return s[:21].reshape(3,7),v[idx]+(s[21:]@J).reshape(-1,3)
    def residual(s):
        cam,p=get(s)
        e=(project(p,cam)-obs)*conf[None,:,None]
        return np.r_[e[visible].ravel(),((cam-init)/scale).ravel()*10,(s[21:]-prior)*14]
    r=least_squares(residual,np.r_[init.ravel(),prior],bounds=(np.r_[(init-scale*2.5).ravel(),prior*0-1],np.r_[(init+scale*2.5).ravel(),prior*0+1]),loss='soft_l1',f_scale=14)
    cams,p=get(r.x)
    v+=(r.x[21:]@D.reshape(len(D),-1)).reshape(v.shape)
    # All paired observations constrain the same 3D displacement under reflection.
    sym=np.where(p[:,0]<-.001,-1.,1.)
    key=np.array([lab.index(k[:-1]+'L') if k.endswith('R') else i for i,k in enumerate(lab)])
    uniq,inverse=np.unique(key,return_inverse=True)
    anchors=p[uniq]
    support=np.array([[0,6,11],[0,14,3],[0,13,-6],[0,7,-14],[0,2,-19],[8,5,-16],[7,7,6],[5,10,5],[8,0,-14],[0,0,10]])
    a=np.vstack([anchors,support])
    both=np.where(a[:,0]>.1)[0]
    ctr=np.vstack([a,a[both]*[-1,1,1]])
    def expand(offset):
        b=np.zeros_like(a);b[:len(anchors)]=offset
        b[a[:,0]<.1,0]=0
        return np.vstack([b,b[both]*[-1,1,1]])
    # Solve for thin plate displacement controls with a strain penalty on neighbouring pairs.
    def interp(values,points):
        return RBFInterpolator(ctr,values,kernel='thin_plate_spline',smoothing=.055)(points)
    L=interp(np.eye(len(ctr)),p)
    diff=ctr[:,None]-ctr[None]
    i,j=np.where(np.triu(np.linalg.norm(diff,axis=2)<4.5,1))
    length=np.linalg.norm(diff[i,j],axis=1)
    def optimize(x):
        b=expand(x.reshape(-1,3))
        delta=L@b
        err=(project(p+delta,cams)-obs)*conf[None,:,None]
        return np.r_[err[visible].ravel(),((b[i]-b[j])/(.24+length[:,None])).ravel()*5,b.ravel()*4]
    rbf=least_squares(optimize,np.zeros(anchors.size),max_nfev=7)
    val=expand(rbf.x.reshape(-1,3))
    # Re-estimate the extrinsics after fitting jaw and eyelids. Penalize
    # foreshortening at very short distances, camera roll and local strain.
    for _ in range(4):
        def camera_loss(s):
            c=s.reshape(3,7)
            e=project(p+L@val,c)-obs
            return np.r_[e[visible].ravel(),((c-init)/scale).ravel()*6]
        cams=least_squares(camera_loss,cams.ravel(),bounds=((init-scale*2.5).ravel(),(init+scale*2.5).ravel())).x.reshape(3,7)
        rbf=least_squares(optimize,rbf.x,max_nfev=3)
        val=expand(rbf.x.reshape(-1,3))
    before=project(p,cams)
    mask=v[:,2]>-21
    v[mask]+=interp(val,v[mask])*smooth((v[mask,2:]+21)/7)*smooth((17-abs(v[mask,:1]))/6)
    # Profile refinement. Lift the submental fold, taper into the neck and
    # soften the angle between the ramus and the point of the chin.
    x,y,z=v.T.copy()
    h=10.6 if fem else 12.3
    v[:,2]+=(.82 if fem else 1.1)*smooth((y+.45)/3.5)*gauss((y-3.7)/4)*gauss((z+h)/1.95)*gauss(x/4.7)
    v[:,1]+=(1.06 if fem else 1.6)*gauss((y-5)/3)*gauss((z+h+2.6)/3.4)*gauss(x/5)
    v[:,0]*=1-(.033 if fem else .078)*gauss((z+h+2)/3.2)*smooth((y-.5)/3.2)
    v[:,1]+=.19*gauss((z+3.4)/1.45)*gauss(x/1.15)*smooth(-y/2)
    v[:,1]-=.29*gauss((abs(x)-4.7)/1.8)*gauss((z+3.7)/2.2)*smooth((4-y)/2)
    v[:,2]+=(.185 if fem else .13)*gauss((abs(x)-2.8)/1.25)*gauss((z+6.4)/1.8)*smooth((1-y)/1.6)
    v[:,1]-=(.38 if fem else .13)*gauss((abs(x)-4.5)/.95)*gauss((z+.45)/1.1)*smooth((3-y)/2)
    # Smooth sparse chin and ear control loops without rounding off lips.
    x,y,z=v.T.copy()
    v[:,2]+=(.47 if fem else .35)*gauss((abs(x)-1.75)/1.15)*gauss((z+h-.15)/1.3)*gauss((y-.6)/2.2)
    v[:,0]*=1+(.085 if fem else .112)*gauss((z+h-1.65)/1.9)*gauss((abs(x)-3.6)/1.55)
    v[:,1]-=.42*gauss((abs(x)-3.7)/1.4)*gauss((z+h-2.8)/2)*gauss((y-1.5)/3.8)
    v[:,2]+=(.135 if fem else .104)*gauss((abs(x)-2.65)/1.1)*gauss((z+6.35)/1.1)*smooth((1-y)/1.65)
    v[:,0]*=1-.042*gauss((abs(x)-2.55)/1.25)*gauss((z+6.3)/1.2)*smooth((1-y)/1.65)
    a,b=F.ravel(),np.roll(F,-1,axis=1).ravel()
    m=(.43*gauss((z+h-1.2)/1.95)*smooth((y+2)/2.1)*smooth((10-y)/4)+.39*smooth((abs(x)-7)/1.8)*gauss((z-.32)/2.1)*gauss((y-10)/3))
    for _ in range(4):
        avg=np.zeros_like(v)
        np.add.at(avg,a,v[b])
        v[:N]+=(avg[:N]/np.maximum(1,np.bincount(a)[:,None])-v[:N])*m[:N,None]
    for j,c in enumerate(cams):
        def final_fit(k):
            return (proj(v[idx],k)-obs[j])[visible[j]].ravel()
        cams[j]=least_squares(final_fit,c,bounds=([400,300,22,c[3]-3,-8,-7,110],[1000,470,40,c[3]+3,8,7,420]),loss='soft_l1',f_scale=3).x
    after=project(v[idx],cams)
    err=np.linalg.norm(after-obs,axis=2)
    if verbose:
        print(name,cams.round(2))
        print('weight',[(k,round(float(w),2)) for k,w in zip(terms,r.x[21:]) if abs(w)>.25])
        print('mean',np.nanmean(err,1),'rms',np.nanmean(err**2,1)**.5)
        for k,a,b,c in zip(lab,idx,err.T,v[idx]):
            if np.any(b>10) or not k.endswith(('L','R')):print(k,a,b.round(1),c.round(2))
    np.savez(TMP/(name+'fit.npz'),v=v+O,O=O,cams=cams)
    data=dict(cameras=cams.tolist(),origin=O.tolist(),targets=dict(zip(terms,r.x[21:])),controls=ctr.tolist(),offsets=val.tolist())
    (OUT/f'{name}_fit.json').write_text(json.dumps(data,indent=1))
    with (OUT/f'{name}_points.csv').open('w') as f:
        print('view,feature,vertex,ref_u,ref_v,project_u,project_v,initial_px,final_px',file=f)
        for k,angle in enumerate(views):
            for j in np.where(visible[k])[0]:
                print(angle,lab[j],idx[j],*obs[k,j],*after[k,j].round(2),round(np.linalg.norm(before[k,j]-obs[k,j]),2),round(err[k,j],2),file=f,sep=',')
    return v,O,cams
def readfit(name):
    a=np.load(TMP/(name+'fit.npz'))
    return a['v'],a['O'],a['cams']
if __name__=='__main__':
    for n in ['mike','emily']:solve(n,True)

def audit():
    import csv
    rows=[]
    for name,width in [('mike',414),('emily',355)]:
        v,O,cameras=readfit(name)
        labs,ii,obs=pins(name)
        pred=project(v[ii]-O,cameras)
        for j,k in enumerate(views):
            img=cv2.imread(str(ROOT/'turn'/f'{name}_face_{k}.png'))
            for a,b in zip(obs[j],pred[j]):
                if np.isnan(a[0]):continue
                cv2.line(img,tuple(a.astype(int)),tuple(b.astype(int)),(210,210,210),1,16)
                cv2.circle(img,tuple(b.astype(int)),4,(70,60,255),-1,16)
                cv2.circle(img,tuple(a.astype(int)),5,(254,240,0),2,16)
            for x,y,d in np.reshape(iris[name][j],(-1,3)):
                cv2.ellipse(img,(int(x),int(y)),(int(d//2),18),0,0,360,(205,238,45),1,16)
            cv2.imwrite(str(OUT/f'{name}_{k}_landmarks.jpg'),img[:820,120:1100])
            r=np.linalg.norm(obs[j]-pred[j],axis=1)
            r=r[np.isfinite(r)]
            rows.append(f'|{name}|{k}|{len(r)}|{r.mean():.2f}|{100*r.mean()/width:.2f}%|{np.percentile(r,90):.2f}|{r.max():.2f}|')
    (OUT/'alignment.md').write_text('# 顔の投影誤差\n\n原寸1254px上でのユークリッド距離。顔幅は耳と髪を除き Mike 414px、Emily 355px とした。水色は手で読んだ点、赤は最終メッシュの制御頂点。黄緑は虹彩の読み取り。虹彩は眼球別体なので皮膚の集計から除いた。\n\n|人物|方向|点数|平均px|顔幅比|90%点px|最大px|\n|---|---|---:|---:|---:|---:|---:|\n'+'\n'.join(rows)+'\n')
