"""Curved patch modelling in metres. +Z forward, +Y up. Indexed glTF 2 writer."""
from math import sin, cos, pi, tau, sqrt, atan2, radians, hypot
from collections import defaultdict
from pathlib import Path
import json, struct, io, os
import numpy as np
from PIL import Image

X,Y,Z = np.eye(3)
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-16)
def rot(axis,angle):
    x,y,z=unit(axis)
    k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+sin(angle)*k+(1-cos(angle))*k@k
def mix(a,b,t): return a+(b-a)*t
def clamp(t): return min(1,max(0,t))
def ease(t):
    t=clamp(t)
    return t*t*(3-2*t)
def curve(p,t):
    # Shape-preserving cubic Hermite interpolation. p is ordered in the first coordinate.
    i=0
    while i+2<len(p) and t>p[i+1][0]:i+=1
    def slope(j):
        return (p[j+1][1]-p[j][1])/(p[j+1][0]-p[j][0])
    def tangent(j):
        if j==0:return slope(0)
        if j==len(p)-1:return slope(j-1)
        a,b=slope(j-1),slope(j)
        return 0 if a*b<=0 else (2*a*b)/(a+b)
    a,b=p[i],p[i+1]
    h=b[0]-a[0]
    u=clamp((t-a[0])/h)
    return mix(a[1],b[1],ease(u))+h*u*(1-u)*((1-u)*tangent(i)-u*tangent(i+1))
def lin(a=0,b=1,n=10):
    return [a+(b-a)*i/n for i in range(n+1)]
def span(pts,n=5):
    return [a for l,r in zip(pts,pts[1:]) for a in lin(l,r,n)[:-1]]+[pts[-1]]
def roundloop(points, radius, n=4, edge=1, closed=True):
    # Radius specifies setback at the corner to the two tangent points.
    p=np.array(points,float)
    l=len(p)
    v=np.roll(p,-1,0)-p
    le=np.linalg.norm(v,axis=-1)
    d=np.minimum(np.broadcast_to(radius,l),.49999*np.minimum(le,np.roll(le,1)))
    if not closed:d[0]=d[-1]=0
    a=p-unit(np.roll(v,1,0))*d[:,None]
    b=p+unit(v)*d[:,None]
    poly=[]
    for i in range(l):
        if d[i]>0:
            for t in lin(0,1,n if n else 1):
                poly.append((1-t)**2*a[i]+2*t*(1-t)*p[i]+t**2*b[i])
        else:poly.append(p[i])
        if edge>1 and (closed or i<l-1):
            for t in lin(0,1,edge)[1:-1]:poly.append(mix(b[i],a[(i+1)%l],t))
    if closed:poly.append(poly[0])
    return np.array(poly)
def rect(w,h,r,n=5,edge=1):
    return roundloop(np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*[w/2,h/2],r,n,edge)
def srgb(rgb):
    v=np.array(list(bytes.fromhex(rgb)),float)/255
    return np.where(v>.04045,((v+.055)/1.055)**2.4,v/12.92).tolist()
def mat(name,color,m=0,r=.5,coat=0,cr=.09,alpha=1,glow=0,norm=None,scale=.3):
    pm={'baseColorFactor':srgb(color)+[alpha],'metallicFactor':m,'roughnessFactor':r}
    item={'name':name,'doubleSided':True,'pbrMetallicRoughness':pm}
    if glow:item['emissiveFactor']=[min(1,c*glow) for c in srgb(color)]
    if alpha<1:item['alphaMode']='BLEND'
    if coat:item['extensions']={'KHR_materials_clearcoat':{'clearcoatFactor':coat,'clearcoatRoughnessFactor':cr}}
    if norm:item['normalTexture']={'index':scene.tex[norm],'scale':scale}
    scene.mats[name]=item
def init():
    global scene
    scene=Model()
    return scene
class Model:
    def __init__(self):
        self.parts={}
        self.parents={}
        self.origins={}
        self.mats={}
        self.tex={}
        self.images=[]
        self.extras={}
        self.reuse={}
        self.turn={}
    def part(self,name,o=(0,0,0),parent=None,info=None):
        self.active=name
        if name not in self.parts:
            self.parts[name]=defaultdict(list)
            self.parents[name]=parent
            self.origins[name]=np.array(o,float)
            if info:self.extras[name]=info
        return name
    def texture(self,name,pix):
        out=io.BytesIO()
        Image.fromarray(np.asarray(pix,dtype=np.uint8)).save(out,'PNG',compress_level=5)
        self.tex[name]=len(self.images)
        self.images.append((name,out.getvalue()))
    def put(self,m,p,f,n=None,uv=None):
        if m not in self.mats:raise KeyError(m)
        p=np.asarray(p,dtype='f').reshape(-1,3)
        f=np.asarray(f,np.int32).reshape(-1,3)
        if n is None:
            a,b,c=p[f].transpose(1,0,2)
            normals=np.cross(b-a,c-a)
            n=np.zeros_like(p)
            for i in range(3):np.add.at(n,f[:,i],normals)
            n=unit(n)
        else:n=np.asarray(n,dtype='f').reshape(-1,3)
        # Keep the broad exterior surfaces facing out (shadow normal offsets in three.js).
        if self.active in ['Frame','Door_L','Door_R','Liftgate','Nose'] and m in ['Body','Roof','Piano','Chrome','Plate','Ruby','Garnet','Graphite','Void','Shadow chrome','Machine']:
            x,y,z=p.mean(axis=0)
            d=n.mean(axis=0)
            if self.active=='Liftgate': outward=-Z
            elif self.active=='Nose': outward=Z
            elif np.ptp(p[:,0])>.25 and np.ptp(p[:,2])>.2 and y>1.24:outward=Y
            elif abs(z)>1.22 and np.ptp(p[:,0])>.11 and np.ptp(p[:,2])<.51 and np.ptp(p[:,1])>.21:outward=Z*np.sign(z)
            elif np.ptp(p[:,0])>.257 and np.ptp(p[:,2])>.21 and np.ptp(p[:,1])<.236:outward=Y
            else:outward=X*np.sign(x)
            if d@outward<0:
                f=f[:,::-1]
                n=-n
        if 'normalTexture' in self.mats[m]:
            if uv is None:
                # Continuous planar UVs for the tiny grain on interior trim
                uv=np.stack([p[:,0]+.618*p[:,2],p[:,1]+.41*p[:,2]],-1)*4
            uv=np.asarray(uv,'f').reshape(-1,2)
        else:uv=None
        self.parts[self.active][m].append((p,n,f,uv))
    def pack(self):
        groups={}
        for name,part in self.parts.items():
            for m,lst in part.items():
                p,n,f,u=zip(*lst)
                ix=np.cumsum([0]+[len(q) for q in p[:-1]])
                f=np.concatenate([ff+i for ff,i in zip(f,ix)])
                p=np.concatenate(p)
                n=np.concatenate(n)
                n[np.linalg.norm(n,axis=1)<.5]=Y
                a,b,c=p[f].transpose(1,0,2)
                f=f[(np.cross(b-a,c-a)**2).sum(axis=1)>1.e-25]
                if len(f):
                    groups[name,m]=(p,n,f,None if u[0] is None else np.concatenate(u))
        return groups
    def glb(self,filename,bake=False,groups=None):
        if groups is None:groups=self.pack()
        ao={}
        if bake:
            from shade import ambient
            ao=ambient(self,groups)
            if 'Cavity' not in self.tex:
                self.texture('Cavity',np.tile(np.arange(256,dtype='uint8')[None,:,None],(2,1,3)))
        buf=bytearray()
        g={'asset':{'version':'2.0','generator':'DANIEL / cars3d parametric surfaces'},
           'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'materials':[],
           'accessors':[],'bufferViews':[],'extensionsUsed':['KHR_materials_clearcoat']}
        def write(data,target=0):
            desc={'buffer':0,'byteOffset':len(buf),'byteLength':len(data)}
            if target:desc['target']=target
            g['bufferViews'].append(desc)
            buf.extend(data)
            buf.extend(b'\0'*(-len(buf)%4))
            return len(g['bufferViews'])-1
        def accessor(a,bounds=False):
            isindex=a.ndim==1
            typ,dt=((5123,'<u2') if a.max()<65536 else (5125,'<u4')) if isindex else (5126,'<f4')
            a=np.asarray(a,dt)
            desc={'bufferView':write(a.tobytes(),34963 if isindex else 34962),
                  'componentType':typ,'count':len(a),'type':'SCALAR' if isindex else 'VEC'+str(a.shape[1])}
            if bounds:
                desc.update(min=a.min(0).tolist(),max=a.max(0).tolist())
            g['accessors'].append(desc)
            return len(g['accessors'])-1
        if self.images:
            g['images']=[{'name':k,'mimeType':'image/png','bufferView':write(data)} for k,data in self.images]
            g['textures']=[{'source':i} for i in range(len(self.images))]
        mids={}
        nodes={k:i for i,k in enumerate(self.parts)}
        tris=0
        for name,part in self.parts.items():
            parent=self.parents[name]
            nd={'name':name}
            d=self.origins[name].copy()
            if parent:
                d-=self.origins[parent]
                g['nodes'][nodes[parent]].setdefault('children',[]).append(nodes[name])
            else:g['scenes'][0]['nodes'].append(nodes[name])
            if np.any(d):nd['translation']=d.round(7).tolist()
            if name in self.turn:nd['rotation']=[0,1,0,0]
            if name in self.extras:nd['extras']=self.extras[name]
            g['nodes'].append(nd)
            if name in self.reuse:
                j=g['nodes'][nodes[self.reuse[name]]]['mesh']
                nd['mesh']=j
                tris+=sum(g['accessors'][k['indices']]['count']//3 for k in g['meshes'][j]['primitives'])
                continue
            if not part:continue
            primitives=[]
            for m in part:
                if (name,m) not in groups:continue
                p,n,f,uv=groups[name,m]
                attr={'POSITION':accessor(p-self.origins[name],True),'NORMAL':accessor(n)}
                if uv is not None:
                    attr['TEXCOORD_0']=accessor(uv)
                    a,b,c=p[f].transpose(1,0,2)
                    q,l,r=uv[f].transpose(1,0,2)
                    v,w=l-q,r-q
                    sign=np.where(v[:,0]*w[:,1]-v[:,1]*w[:,0]<0,-1.,1.)[:,None]
                    tx=((b-a)*w[:,1:2]-(c-a)*v[:,1:2])*sign
                    ty=((c-a)*v[:,:1]-(b-a)*w[:,:1])*sign
                    t,j=np.zeros_like(p),np.zeros_like(p)
                    for i in range(3):
                        np.add.at(t,f[:,i],unit(tx))
                        np.add.at(j,f[:,i],unit(ty))
                    t=t-(n*t).sum(1,keepdims=True)*n
                    bad=np.linalg.norm(t,axis=1)<1.e-5
                    t[bad]=np.cross(n[bad],np.eye(3)[np.argmin(abs(n[bad]),axis=1)])
                    t=unit(t)
                    attr['TANGENT']=accessor(np.column_stack([t,np.where((np.cross(n,t)*j).sum(1)<0,-1.,1.)]))
                material=self.mats[m].copy()
                if (name,m) in ao:
                    ix=int(uv is not None)
                    v=ao[name,m]
                    attr['TEXCOORD_'+str(ix)]=accessor(np.column_stack([(v*255+.5)/256,np.full(len(v),.5)]))
                    material['occlusionTexture']={'index':self.tex['Cavity'],'texCoord':ix}
                if m not in mids:
                    mids[m]=len(g['materials'])
                    g['materials'].append(material)
                primitives.append({'attributes':attr,'indices':accessor(f.ravel()),'material':mids[m]})
                tris+=len(f)
            if primitives:
                nd['mesh']=len(g['meshes'])
                g['meshes'].append({'name':name+' geometry','primitives':primitives})
        g['buffers']=[{'byteLength':len(buf)}]
        js=json.dumps(g,separators=(',',':'),allow_nan=False).encode()
        js+=b' '*(-len(js)%4)
        data=struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(buf),len(js),0x4e4f534a)+js+struct.pack('<II',len(buf),0x004e4942)+buf
        Path(filename).write_bytes(data)
        print(filename,tris,'triangles',len(data),'bytes',flush=True)
        return dict(triangles=tris,bytes=len(data),nodes=len(nodes),materials=len(mids))
def part(*a,**kw):return scene.part(*a,**kw)
def grid(m,pts,uv=None,normals=None):
    p=np.asanyarray(pts,float)
    h,w=p.shape[:2]
    if normals is None:
        # Join normals across a parametric seam, retain the two UVs.
        def dv(a):
            d=np.empty_like(a)
            d[1:-1]=a[2:]-a[:-2]
            d[0]=a[1]-a[0]
            d[-1]=a[-1]-a[-2]
            if len(a)>3 and abs(a[-1]-a[0]).max()<1.e-7:
                d[0]=d[-1]=a[1]-a[-2]
            return d
        normals=unit(np.cross(dv(p.transpose(1,0,2)).transpose(1,0,2),dv(p)))
    i=(np.arange(h-1)[:,None]*w+np.arange(w-1)).ravel()
    f=i[:,None]+[0,1,w+1,0,w+1,w]
    scene.put(m,p,f,normals,uv)
def patch(m,rows,cols,fn):
    grid(m,[[fn(u,t) for u in cols] for t in rows])
def cap(m,points,center=None):
    p=np.array(points)
    if np.linalg.norm(p[0]-p[-1])<1e-7:p=p[:-1]
    i=np.arange(len(p))
    if center is None:center=p.mean(axis=0)
    scene.put(m,np.vstack([p,center]),np.stack([i,(i+1)%len(i),0*i+len(i)],-1))
def panel(m,outline,fn,levels,capend=True,capstart=True):
    # Sweep a custom, usually rounded, outline over (relative size, depth).
    p=np.asanyarray(outline)
    if abs(p[-1]-p[0]).max()>1e-7:p=np.vstack([p,p[0]])
    center=p[:-1].mean(0)
    rows=[[fn(x,y,d) for x,y in (p-center)*a+center] for a,d in levels]
    grid(m,rows)
    if capend:cap(m,rows[-1])
    if capstart:cap(m,rows[0][::-1])
def box(m,c,size,r=0,R=None,n=3):
    # A six-sided filleted solid with analytic smooth normals.
    b=np.array(size)/2
    r=min(r,b.min()*.9999)
    axes=np.eye(3) if R is None else R
    for k in range(3):
        for s in (-1,1):
            j=(k+1)%3
            l=(k+2)%3
            def samples(j):
                return np.r_[np.linspace(-b[j],r-b[j],n+1),np.linspace(b[j]-r,b[j],n+1)] if r else np.array([-b[j],b[j]])
            x,y=np.meshgrid(samples(j),samples(l)*s)
            a=np.empty(x.shape+(3,))
            a[:,:,k]=b[k]*s
            a[:,:,j]=x
            a[:,:,l]=y
            if r:
                h=a.clip(-b+r,b-r)
                no=unit(a-h)
                a=h+r*no
            else:no=np.zeros_like(a)+s*np.eye(3)[k]
            grid(m,c+a@axes.T,normals=no@axes.T)
def frame(axis):
    d=unit(np.asarray(axis))
    t=unit(np.cross(Y if abs(d[1])<.97 else Z,d))
    return t,np.cross(d,t),d
def spin(m,c,axis,profile,n=48,solid=False,st=0,end=tau,tex=False):
    u,v,d=frame(axis)
    a=np.linspace(st,end,n+1)[:,None]
    ring=np.cos(a)*u+np.sin(a)*v
    p=np.array([c+x*d+r*ring for x,r in profile])
    uv=np.array([np.column_stack([a[:,0]/tau,(0*a[:,0]+x)]) for x,r in profile]) if tex else None
    grid(m,p,uv=uv)
    if solid:
        cap(m,p[0,::-1])
        cap(m,p[-1])
def disc(m,c,axis,r,h,n=32,b=.001):
    a=h/2
    b=min(b,a*.96,r*.8)
    spin(m,c,axis,[(-a,r-b),(-a+b,r),(a-b,r),(a,r-b)],n,True)
def ball(m,c,scale,R=None,n=24,l=12,power=1):
    a=np.linspace(0,tau,n+1)
    t=np.linspace(-pi*.4999,pi*.4999,l+1)[:,None]
    x=np.cos(t)*np.cos(a)
    p=np.stack([x,np.broadcast_to(np.sin(t),x.shape),np.cos(t)*np.sin(a)],-1)
    if power!=1:p=np.sign(p)*abs(p)**power
    p=p*scale
    if R is not None:p=p@R.T
    grid(m,p+c)
def pipe(m,points,r,n=8,ends=True,axis=None):
    p=np.array(points,float)
    d=unit(np.diff(p,axis=0))
    tang=unit(np.concatenate([d[:1],d[:-1]+d[1:],d[-1:]]))
    closed=np.linalg.norm(p[0]-p[-1])<1.e-7
    if closed:tang[0]=tang[-1]=unit(d[0]+d[-1])
    if axis is None:axis=np.eye(3)[np.argmin(abs(tang).max(0))]
    b=unit(np.cross(tang,axis))
    a=np.cross(b,tang)
    t=np.linspace(0,tau,n+1)[None,:,None]
    radius=np.broadcast_to(r,(len(p),))
    q=p[:,None,:]+radius[:,None,None]*(np.cos(t)*a[:,None,:]+np.sin(t)*b[:,None,:])
    grid(m,q)
    if ends and not closed:
        cap(m,q[0,::-1])
        cap(m,q[-1])
def hoop(m,c,axis,r,b,n=48,k=8,st=0,end=tau):
    u,v,d=frame(axis)
    t=np.linspace(st,end,n+1)[:,None]
    pipe(m,c+r*(np.cos(t)*u+np.sin(t)*v),b,k,False,d)
