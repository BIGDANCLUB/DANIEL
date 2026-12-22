"""Turntables. Rasterize the evaluated mesh at every frame; relight from
visibility-tested samples taken in the soft-box studio by Cycles."""
from gallery import *
import subprocess,ctypes as ct
import cv2
cv2.setNumThreads(1)
from bake import raster

def geometry(root):
    dg=bpy.context.evaluated_depsgraph_get()
    verts=[];tris=[];offset=0
    for src in root.children:
        if src.hide_render:continue
        o=src.evaluated_get(dg)
        me=o.data
        if o.type=='CURVES':
            p=np.empty(len(me.points)*3,'f')
            me.position_data.foreach_get('vector',p)
            ids=np.array([c.first_point_index for c in me.curves])
            ns=np.diff(np.r_[ids,len(me.points)])
            # Conservatively rasterize the hair bundles. Pigment and highlights
            # come from the same Cycles curves used by the still cameras.
            for count in np.unique(ns):
                idx=ids[ns==count][::4,None]+np.arange(count)
                q=p.reshape(-1,3)[idx].astype(float)
                if count>=16:
                    q=q[:,np.unique(np.r_[np.arange(0,count,2),count-1])]
                    count=q.shape[1]
                t=norm(np.gradient(q,axis=1))
                u=norm(np.cross(t,[1,0,0]))
                b=np.cross(t,u)
                a=np.linspace(0,2*pi,4,endpoint=False)[:,None]
                r=.00121*(1-.81*smooth((np.linspace(0,1,count)-.65)/.37))
                v=q[:,:,None,:]+(np.cos(a)*u[:,:,None,:]+np.sin(a)*b[:,:,None,:])*r[None,:,None,None]
                f=grids(count,4)[:,[0,1,2,2,3,0]].reshape(-1,3)
                f=(f[None,:,:]+np.arange(len(q))[:,None,None]*count*4).reshape(-1,3)
                verts.append(v.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3])
                tris.append(f+offset);offset+=v.size//3
        if o.type!='MESH':continue
        p=np.empty(len(me.vertices)*3,'f')
        me.vertices.foreach_get('co',p)
        m=np.array(o.matrix_world)
        verts.append(p.reshape(-1,3)@m[:3,:3].T+m[:3,3])
        me.calc_loop_triangles()
        f=np.empty(len(me.loop_triangles)*3,'i')
        me.loop_triangles.foreach_get('vertices',f)
        tris.append(f.reshape(-1,3)+offset)
        offset+=len(p)//3
    return np.vstack(verts).astype('f'),np.vstack(tris).astype('i')

def setup(name):
    s=reset();r=load(name)
    cam=studio()
    h=HEIGHT[name]/100
    span=2.19 if name=='mike' else 1.96
    y=-.04
    z=(h+.029)/2
    ground(r)
    return s,r,cam,span,y,z

def render_keys(name,start,stop,step=15):
    # Refresh cached frames when changing the studio samples or the model.
    if start==0:
        for path in TMP.glob(f"{name}_frame[0-9][0-9][0-9].jpg"): path.unlink()
    s,r,cam,span,y,z=setup(name)
    s.render.film_transparent=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    s.render.image_settings.compression=10
    s.render.use_persistent_data=True
    for i in range(start,stop,step):
        view(cam,z,span,i*1.5,y)
        render(TMP/f'{name}_key{i}.png',720,1280,4)

def frame(v,faces,span,angle,w,h):
    a=radians(angle)
    m=np.array([[cos(a),-sin(a),0],[0,0,-1],[sin(a),cos(a),0]],'f')
    p=(v@m.T)*(h/span)
    p[:,:2]+=[w/2-.5,h/2-.5]
    return raster(w,h,p,faces,True)
def movie(name,stop=240):
    s,r,cam,span,cy,cz=setup(name)
    v,f=geometry(r)
    v-=[0,cy,cz]
    print('turntable triangles',len(f),flush=True)
    w,h=1080,1920
    W,H=720,1280
    library=ct.CDLL(str(TMP/'raster.so'))
    step=15
    shade=library.shade
    def ptr(t):return ct.c_void_p(t.ctypes.data)
    @lru_cache(5)
    def src(j):
        im=cv2.imread(str(TMP/f'{name}_key{j}.png'),cv2.IMREAD_UNCHANGED)
        if im is None or im.shape!=(H,W,4):raise ValueError(j)
        d=frame(v,f,span,j*1.5,W,H)
        return im,d
    scale=h/span
    X=np.arange(w,dtype='f')[None,:]-w/2
    Y=np.arange(h,dtype='f')[:,None]-h/2-cz*scale
    bg=(203+8*np.exp(-np.square(X/620))-9*np.square((Y+cz*scale)/h)-12*gauss(Y/165)).astype('f')
    def background(angle):
        a=radians(angle)
        light=bg.copy()
        for x in ([-.18,.18] if name=='mike' else [-.123,.123]):
            q=x*cos(a)+.04*sin(a)
            light-=42*gauss((X-q*scale)/(scale*(.067+.06*abs(sin(a)))))*gauss(Y/7)
            light-=19*gauss((X-q*scale+27)/164)*gauss(Y/23)
        return np.clip(light[:,:,None]+np.array([3,0,0],'f'),0,255).astype('uint8')
    for i in range(stop):
        target=TMP/f'{name}_frame{i:03d}.jpg'
        if i%step==0 and all((TMP/f'{name}_frame{j:03d}.jpg').is_file() for j in range(i,i+step)):
            continue
        if i%step!=0 and target.exists():continue
        if i%step==0:
            print(name,i,flush=True)
            index=np.arange(i-step,i+3*step,step)
            inputs=[src(j%240) for j in index]
            colors,depths=map(np.stack,zip(*inputs))
        depth=frame(v,f,span,1.5*i,w,h)
        rgba=np.zeros((h,w,4),np.uint8)
        delta=(index-i)/step
        phi=np.radians(delta*step*1.5)
        trans=np.c_[np.cos(phi),np.sin(phi),np.exp(-2.31*delta*delta)].astype('f')
        shade(w,h,W,H,*map(ptr,(depth,rgba,depths,colors,trans)),len(index))
        # Fill subpixel cracks in the sampled surface, then antialias its boundary.
        alpha=rgba[:,:,3].copy()
        color=rgba[:,:,:3].copy()
        void=(alpha==0)&(depth<1e5)
        if void.any():
            color[void]=cv2.dilate(color,np.ones((3,3),'uint8'))[void]
            alpha[void]=255
        img=background(i*1.5)
        cv2.copyTo(color,alpha,img)
        img=cv2.GaussianBlur(img,(3,3),.59)
        if i%30==0:cv2.imwrite(str(TMP/f'{name}_still{i}.jpg'),img)
        cv2.imwrite(str(TMP/f'{name}_writing.jpg'),img,[cv2.IMWRITE_JPEG_QUALITY,97])
        (TMP/f'{name}_writing.jpg').replace(target)
    if stop<240:return
    subprocess.run(['ffmpeg','-y','-loglevel','error','-threads','2','-framerate','30','-i',str(TMP/f'{name}_frame%03d.jpg'),'-frames:v','240','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(OUT/f'{name}_turn3d.mp4')],check=True)
    # Match the raw reference sheets and the eight actual orbit frames.
    out=Image.new('RGB',(8*360,1280))
    for i in range(8):
        for k,file in enumerate([ROOT/'turn'/f'{name}_{45*i:03d}.png',TMP/f'{name}_still{30*i}.jpg']):
            out.paste(Image.open(file).convert('RGB').resize((360,640),Image.Resampling.LANCZOS),(360*i,k*640))
    out.save(OUT/f'{name}_compare.jpg',quality=97,subsampling=0)
if __name__=='__main__':
    name=sys.argv[1]
    if len(sys.argv)==3:movie(name,int(sys.argv[2]))
    elif len(sys.argv)>3:render_keys(name,*map(int,sys.argv[2:]))
    else:movie(name)
