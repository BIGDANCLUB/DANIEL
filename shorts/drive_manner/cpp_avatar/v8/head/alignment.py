"""Screen-space registration against the upper-left panel, in its original pixels."""
from mesh import *
from check_glb import read
from PIL import Image,ImageDraw,ImageFont
import json,sys

def source_jaw(centre,direction):
    raw=np.array(Image.open(REF/'orig_faces.png').convert('RGB'))[:,:,0].astype('f')
    # Follow the first ink stroke outwards from below the nose using 1/8 px steps.
    r=np.arange(38.,117.,.125)
    x,y=(centre+r[None,:,None]*direction[:,None,:]).transpose(2,0,1)
    a=x.astype(int)
    b=y.astype(int)
    u=x-a
    v=y-b
    d=(raw[b,a]*(1-u)+raw[b,a+1]*u)*(1-v)+(raw[b+1,a]*(1-u)+raw[b+1,a+1]*u)*v
    assert (d.min(1)<145).all()
    first=np.argmax(d<145,axis=1)
    ink=np.take_along_axis(d,first[:,None]+np.arange(-2,17),axis=1)
    return r[first+np.argmin(ink,axis=1)-2]

def jaw(position,indices,centre,direction):
    # Farthest ray/edge crossing of the projected GLB Face, excluding the separate ear.
    edge=np.concatenate([indices[:,[0,1]],indices[:,[1,2]],indices[:,[2,0]]])
    vi,vj=np.unique(np.sort(edge,axis=1),axis=0).T
    p=position[vi,:2]-centre
    q=position[vj,:2]-centre
    keep=(np.maximum(p[:,1],q[:,1])>=0.) & (np.maximum(np.linalg.norm(p,axis=1),np.linalg.norm(q,axis=1))>50)
    p=p[keep]
    q=q[keep]
    r=[]
    for dx,dy in direction:
        a=p[:,0]*dy-p[:,1]*dx
        b=q[:,0]*dy-q[:,1]*dx
        mask=(a*b<=0)&(a!=b)
        pt=(p[mask]*b[mask,None]-q[mask]*a[mask,None])/(b[mask]-a[mask])[:,None]
        r.append(np.max(pt@[dx,dy]))
    return np.array(r)

def picture(src,mesh,maximum,preview):
    font=ImageFont.truetype('DejaVuSans.ttf',19)
    small=ImageFont.truetype('DejaVuSans.ttf',16)
    origin=np.array([201,277])
    scale=6
    w,h=232*scale,114*scale
    img=Image.new('RGB',(w,h+68),'#f3f4fa')
    canvas=ImageDraw.Draw(img)
    s=Image.open(REF/'orig_faces.png').convert('RGB')
    s=s.crop((201,277,433,391)).resize((w,h),Image.Resampling.BICUBIC)
    img.paste(s,(0,68))
    for i,(name,path,col) in enumerate([('Original ink',src,'#33f0ee'),('GLB silhouette',mesh,'#ff467c')]):
        x=40+232*i
        canvas.rectangle((x,25,x+22,43),fill=col,outline='#536183',width=1)
        canvas.text((x+36,21),name,fill='#252c46',font=font)
        xy=(path-origin+.5)*scale+(0,68)
        canvas.line([tuple(v) for v in xy],fill=col,width=4 if not i else 2,joint='curve')
    canvas.text((w-36,34),f'181 rays     /     max {maximum:.2f} px     /     {maximum/3.64:.2f}% of head height',font=small,fill='#384268',anchor='rm')
    img.save(OUT/'.contour.jpg' if preview else report('contour','jpg'),quality=97,subsampling=0)

def check(preview=False):
    doc,acc=read(preview)
    primitives={m['name']:m['primitives'][0] for m in doc['meshes']}
    def coords(name):
        p=acc(primitives[name]['attributes']['POSITION'])
        return (p-[0,Y0,0])/(S,-S,S)+(317,0,0)
    pos=coords('Face')
    uv=acc(primitives['Face']['attributes']['TEXCOORD_0'])
    idx=acc(primitives['Face']['indices']).reshape(-1,3)
    centre=np.array([317.,295.])
    angles=np.radians(np.arange(-90,91))
    direction=np.stack((np.sin(angles),np.cos(angles)),axis=1)
    ref=source_jaw(centre,direction)
    glb=jaw(pos,idx,centre,direction)
    errors=abs(glb-ref)
    maximum=float(errors.max())
    print('Jaw registration max %.3f px, mean %.3f px, %.3f%% of drawing height'%(maximum,errors.mean(),maximum/3.64))
    picture(centre+ref[:,None]*direction,centre+glb[:,None]*direction,maximum,preview)
    landmarks={}
    def mark(name,target,value):
        value=np.asarray(value)[:2]
        landmarks[name]=dict(source=target,model=value.round(3).tolist(),error_px=round(float(np.linalg.norm(value-target)),3))
    def edge(j,u):
        return pos[np.argmin(np.linalg.norm(uv-(.032+u*.928,.738+.012*j),axis=1))]
    for j,s in enumerate([-1,1]):
        label=('viewer_left','viewer_right')[j]
        mark(label+'.inner',[317+26*s,245],edge(j,0))
        mark(label+'.outer',[317+86*s,236],edge(j,.5))
        # Both discs retain the optical centre at UV (.5,.5). In B the
        # painted bottom is rounder, so the box centre is no longer the pupil.
        ir=coords('Iris')
        uv_iris=acc(primitives['Iris']['attributes']['TEXCOORD_0'])
        centre=ir[((ir[:,0]-317)*s>0)&(np.linalg.norm(uv_iris-.5,axis=1)<1.e-6)]
        assert len(centre)==1
        mark(label+'.iris',[317+53*s,242],centre[0])
        brow=coords('Brow')
        brow=brow[(brow[:,0]-317)*s>0]
        middle=brow[(brow[:,0]-317)*s>56]
        middle=middle[(middle[:,0]-317)*s<64]
        mark(label+'.brow',[317+60*s,199],.5*(middle.max(0)+middle.min(0)))
    stroke=coords('LidLine')
    mark('nose',[319,295],stroke[stroke[:,1]>285].mean(0))
    mark('mouth',[318,325],.5*(edge(2,.25)+edge(2,.75)))
    mark('chin',[317,373],pos[pos[:,1].argmax()])
    greatest=max(d['error_px'] for d in landmarks.values())
    data=dict(source='orig_faces.png / upper left / pixels',height_px=364,
              jaw=dict(start=[317,295],rays=len(angles),max_px=round(maximum,3),
                       mean_px=round(float(errors.mean()),3),max_percent=round(maximum/3.64,3)),
              landmark_max_percent=round(greatest/3.64,3),landmarks=landmarks)
    print('Landmarks max %.3f px, %.3f%% of drawing height'%(greatest,greatest/3.64))
    if not preview:report('alignment').write_text(json.dumps(data,indent=2)+'\n')
    assert maximum<=5.46 and greatest<=5.46,data
    return data
if __name__=='__main__':check('--preview' in sys.argv)
