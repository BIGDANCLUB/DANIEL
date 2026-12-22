"""Native Cycles hair. Groom in eye-relative centimetres, rig the guides."""
from studio import *
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image

class Scalp:
    def __init__(self,w):
        self.C=np.array([0.,7.9,1.45])
        self.w=w
        self.bvh=BVHTree.FromPolygons((w.v[:N]-w.O).tolist(),F.tolist())
        self.na=192
        self.nz=96
        a,z=np.meshgrid(np.arange(self.na)*2*pi/self.na,np.linspace(-1.19,pi/2,self.nz))
        ray=np.stack([np.cos(z)*np.sin(a),-np.cos(z)*np.cos(a),np.sin(z)],2)
        self.D=np.array([self.bvh.ray_cast(Vector(self.C),Vector(d))[3] or 9 for d in ray.reshape(-1,3)]).reshape(a.shape)
        self.D=gaussian_filter(self.D,(.68,.68),mode=('nearest','wrap'))
        # Boundary azimuths picked from the three fitted portraits. The second
        # dip runs in front of the helix, the last follows the nape.
        t=np.array([0,.31,.6,.82,1.01,1.12,1.21,1.28,1.4,1.62,1.86,2.02,2.23,2.53,pi])
        z=np.array([29,32,32,23,9,-3,-27,-16,-8,-6,-6,-18,-35,-48,-51])
        if w.fem:z=np.array([29,32,30,22,6,0,-7,-8,-7,-7,-12,-21,-35,-49,-52])
        self.bounds=(t,np.radians(z))
    def edge(self,a):
        return np.interp(abs((a+pi)%(2*pi)-pi),*self.bounds)
    def on(self,a,b,d=0):
        a,b=np.broadcast_arrays(a,b)
        q=np.stack([np.cos(b)*np.sin(a),-np.cos(b)*np.cos(a),np.sin(b)],-1)
        return self.C+q*(self.radius(q)+d)[...,None]
    def radius(self,q):
        a=np.arctan2(q[...,0],-q[...,1])%(2*pi)
        b=np.arcsin(np.clip(q[...,2],-1,1))
        return map_coordinates(self.D,[(b+1.19)/(pi/2+1.19)*(self.nz-1),a/(2*pi)*self.na],order=1,mode='grid-wrap')
    def cap(self,color):
        a=np.arange(160)*pi/80
        t=np.linspace(0,1,40)[:,None]
        edge=self.edge(a)+.005+.016*np.sin(a*23)+.017*np.cos(a*43)
        p=self.on(a,edge+(pi/2-edge)*t,.142-.205*gauss(t/.024))
        o=grid('Pigmented scalp',p+self.w.O,mat('Hair roots',color,.76),sub=1)
        return o
    def clear(self,q):
        v=q-self.C
        r=np.linalg.norm(v,axis=-1)
        d=norm(v)
        lift=np.maximum(0,self.radius(d)+.092-r)
        lift*=smooth((q[...,2]+9.5)/3.2)
        q+=d*lift[...,None]
        # Front waves over dress and rear waves over the shoulder blades.
        if self.w.name=='emily':
            x,y,z=q.transpose(2,0,1)
            front=(y<8)&(z<-10)
            front_depth=np.interp(-z,[9,11,15,18,21,24,27,30,33,36,44],[4,4,5,1,-2,-4,-7.8,-11,-12.4,-12.6,-10])
            y-=np.maximum(y-front_depth,0)*front*smooth((-z-10)/4)
            back_clear=22.4+.28*np.sin(x*.78+z*.26)
            y+=np.maximum(0,back_clear-y)*(~front)*smooth((-z-12)/9)
            y-=.84*smooth((y-12)/6)*smooth((z+12)/5)
            z-=.38*smooth((z-6)/5)
            z-=smooth((z-2)/5)*smooth((y-9)/7)*(1.7+1.2*smooth((y-14)/2))
            y+=smooth((z-3)/5)*gauss((y+2.8)/2)*.76
            y-=smooth((y-12)/5)*smooth((z-3)/4)*.66
            x-=.31*gauss((z-2)/3)*smooth((6-y)/6)*smooth((-x-3)/3)*-1
        else:
            x,y,z=q.transpose(2,0,1)
            x*=1-.052*gauss((z-1.9)/2)*smooth((y-5)/3)*smooth((abs(x)-7.2)/1.35)
        return q

def palette(w):
    # Sample roots, body, ends and foils in the reference. No texture on hair.
    p=np.asarray(Image.open(ROOT/'turn'/(('emily' if w.fem else 'mike')+'_face_front.png')))
    patches=[(654,161,50),(407,223,50),(355,723,65),(627,81,84)] if w.fem else [(710,154,39),(540,105,58),(400,245,74),(672,76,69)]
    colors=[np.percentile(p[y-24:y+24,x-24:x+24,:3].reshape(-1,3),pct,axis=0) for x,y,pct in patches]
    if w.name=='emily':
        colors=[[122,92,56],[176,141,87],[180,139,83],[227,196,142]]
    return (np.array(colors)/255)**2.2

def shader(w,colors):
    m=mat('Strand colour',colors[1],.55)
    nt=m.node_tree
    h=nt.nodes.new('ShaderNodeBsdfHair')
    h.component='Reflection'
    h.inputs['RoughnessU'].default_value=.32
    h.inputs['RoughnessV'].default_value=.76
    a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name='strand_color'
    nt.links.new(a.outputs[0],h.inputs['Color'])
    add=nt.nodes.new('ShaderNodeAddShader')
    low=nt.nodes.new('ShaderNodeEmission')
    low.inputs[1].default_value=.115 if w.fem else .15
    nt.links.new(a.outputs[0],low.inputs[0])
    nt.links.new(low.outputs[0],add.inputs[0])
    nt.links.new(h.outputs[0],add.inputs[1])
    sheen=nt.nodes.new('ShaderNodeBsdfHair')
    sheen.inputs['RoughnessU'].default_value=.22
    sheen.inputs['RoughnessV'].default_value=.44
    sheen.inputs['Color'].default_value=(.097,.076,.038,1) if w.fem else (.071,.061,.055,1)
    top=nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(sheen.outputs[0],top.inputs[0])
    nt.links.new(add.outputs[0],top.inputs[1])
    nt.links.new(top.outputs[0],nt.nodes.get('Material Output').inputs[0])
    return m

def family(p,count):
    return CubicSpline(np.linspace(0,1,len(p)),np.array(p),axis=0)(np.linspace(0,1,count))
def guides(sc):
    """Control lines sculpted in three views. Return groups, density and spread."""
    rng=np.random.default_rng(25)
    if sc.w.name!='emily':
        lines=[]
        for t in np.linspace(-1,1,28):
            x=t*5.96;k=t*t
            a=t*.86
            r=sc.on(np.array([a]),sc.edge(a))[0]
            h=.56*sin(t*6)+.29*cos(t*16)+.26*sin(t*21)
            lines.append([r,r+[.74,-.45,.75],[x+.86,-1.85+3.3*k,8.22-k+h*.4],
                [x+.44,-1.11+3.6*k,10.46-2.2*k+h],[x-.85,2.7+2*k,11.58-2.56*k+h],
                [x*1.08-.54,6.4,11.32-2.95*k],[x*1.18+.17,9.9,11.26-3.2*k],
                [x*1.15,13.1-k,9.56-3*k],[x*1.08,15.9-1.3*k,6.7-2.6*k],
                [x*.97,17.45-k*2.4,3.58-2*k]])
        yield lines,6040,.72,32
        for s in [-1,1]:
            lines=[]
            for t in np.linspace(0,1,17):
                a=s*(1.19-.71*t)
                b=-.16+1.04*t
                u=np.linspace(0,1,10)
                arc=a+s*(1.38+.28*t)*u
                lat=b+.115*np.sin(u*pi)-.24*u**3+.045*np.sin(12*u+t*3)
                line=sc.on(arc,lat,.08+(.3+1.06*t)*np.sin(pi*u)**.7)
                lines.append(line)
            yield lines,2490,.48,19
            lines=[]
            for a in s*np.linspace(1.04,1.38,7):
                b=sc.edge(a)
                u=np.linspace(0,1,7)
                line=sc.on(a+.03*s*(1-u),b+.46*(1-u)-.135*u,.025+.12*np.sin(u*pi))
                lines.append(line)
            yield lines,600,.139,10
        lines=[]
        for a in np.linspace(1.95,2*pi-1.95,24):
            u=np.linspace(0,1,11)
            lat=1.33*(1-u)+sc.edge(a)*u
            line=sc.on(a+.13*np.sin(6*u+2*a)*(1-u),lat,.075+.91*np.sin(u*pi)**.81)
            lines.append(line)
        yield lines,4750,.51,26
    else:
        for s in [-1,1]:
            lines=[]
            for t in np.linspace(0,1,29):
                f=sin(t*pi*.5);c=cos(t*pi*.5)
                x=10.25*c; y=6.6+10.4*f
                a=1.92-.89*t
                root=[a,-1.32+14*t,6.4+4.37*sin(pi*t*.88)]
                p=[root,[a+2*s,-1+14*t,9.35+2.47*sin(t*pi*.9)],
                    [a+s*(4.86*c+.86),.52+14*f,9.01+2.33*f],[s*(8.33*c+.85),2.87+13*f,6.72+3.6*f],
                    [s*(9.72*c+.53),4.62+12.3*f,3.45+3.43*f],[s*(x+1.12),y+1.4,-.48+1.59*f],[s*x,y+1.9,-5.14]]
                for i in range(1,8):
                    k=i*1.59+2.5*t+s*.3
                    p.append([s*(x+1.74*sin(k)+.22*i-1.12*f),y+2.8+1.25*cos(k)+i*.55,-5.14-i*(3.65+.38*sin(5*t+s))])
                p=np.array(p)+rng.normal(size=(len(p),3))*.19
                p[-1,2]+=rng.normal()*1.25
                lines.append(spline(p,24))
            yield lines,7540,1.11,40
        lines=[]
        # Quiff, part to the right, then a broad S across her far shoulder.
        for t in np.linspace(0,1,24):
            x=1.88-6.15*t**1.34
            a=-.63*t**1.46+.19
            root=sc.on(np.array([a]),sc.edge(a))[0]
            p=[root,[x-.85,-2.1+.88*t,7.58-t*.58],[x-1.51,-2.57+2*t,10.52-2.56*t],
               [-2.3-2.66*t,-2.15+2.7*t,10.8-3.16*t],[-4.63-1.84*t,-1.23+2.81*t,7.58-1.43*t],
               [-5.73-1.83*t,1+2.81*t,3.25-t],[-8.16-1.5*t,4.5+1.9*t,.35-.72*t],
               [-9.91-1.27*t,5.8+1.68*t,-2.53],[-10.12-t,5.45+1.9*t,-5.27],
               [-8.79-1.13*t,3.27+2.4*t,-9.3],[-9.04-1.21*t,1.38+1.35*t,-12.5],
               [-11.47-1.02*t,-1.05+1.25*t,-15.1],[-11.51-1.21*t,-2.35+1.01*t,-18.05],
               [-9.2-1.16*t,-4.88+t,-21.21],[-10.21-1.8*t,-7.1,-24.16],[-12.86-1.6*t,-10.8,-27.28],
               [-10.7-t,-13.55,-31.07],[-8.86-1.62*t,-14.1,-35.3+2.3*sin(9*t)]]
            lines.append(p)
        yield lines,5700,1.03,50
        lines=[]
        for t in np.linspace(0,1,14):
            a=.21+t*.72
            root=sc.on(np.array([a]),sc.edge(a))[0]
            lines.append([root,[3.61+1.93*t,-1.21+1.75*t,8.92-2.21*t],[5.62+t,.36+2.5*t,8.63-2.03*t],
                [7.52+t,1.93+2*t,4.37],[9.07+t,3.29+2*t,1.24],[10.74+t,6.7+1.5*t,-2.52],
                [8.88+1.25*t,8.79+1.12*t,-7.34],[8.33+1.44*t,12+1.36*t,-11.52],
                [10.38+t,17+1.31*t,-15.32],[12.1+t,22,-20.5],[11.2,22.7,-24.3],[8+t,21.63,-28.23+1.81*cos(6*t)]])
        yield lines,2400,.83,36
        locks=[]
        for a in [.86,1.11]:
            u=np.linspace(0,1,18)
            locks.append(sc.on(a+.35*u,sc.edge(a)+.55*(1-u)-.06*u,.04+.33*np.sin(pi*u)))
        yield locks,600,.19,18
        # Additional strands curving out of the part, just above the hairline.
        for s in (1,-1):
            lines=[]
            for a in [s*.06,s*.51]:
                u=np.linspace(0,1,6)
                lines.append(sc.on(a+u*.22,sc.edge(a)+u*.33,.28*np.sin(u*pi)))
            yield lines,220,.16,9
    for s in (1,-1):
        lines=[]
        for a in s*np.linspace(.001,1.28,9):
            u=np.linspace(0,1,6)
            line=sc.on(a+u*.27*s,sc.edge(a)+u*.26-.013,.03+.16*np.sin(u*pi))
            lines.append(line)
        yield lines,1290 if sc.w.name!="emily" else 1390,.117,8

def grow(sc,colors):
    rng=np.random.default_rng(712)
    pos=[];rad=[];col=[];counts=[];guides_data=[];indexes=[];offset=0
    for raw,num,spread,steps in guides(sc):
        if not sc.w.main:num=max(30,num//5);steps=max(6,steps//2)
        lines=np.stack([spline(p,steps) for p in raw])
        controls=lines.shape[0]
        t=np.linspace(0,1,steps)[None,:,None]
        phase=rng.random((num,1,1))*6.28
        cluster=rng.integers(0,controls*4,size=num)
        center=(cluster+.5)*(controls-1)/(controls*4)
        u=np.clip(center+rng.normal(0,.228,num),0,controls-1.00001)
        base=np.floor(u).astype(int)
        p=lines[base]+(lines[base+1]-lines[base])*(u-base)[:,None,None]
        p+=spread*rng.normal(size=(controls*4,1,3))[cluster]*.329*np.sin(pi*t)
        amp=rng.normal(size=(num,1,3)).clip(-2,2)
        fly=rng.random((num,1,1))<.022
        volume=(.267+.11*np.sin(10*t+phase)*np.sin(pi*t))*(1+fly*.95)
        p+=spread*amp*volume*(.39+.61*smooth(t/.15))
        p+=np.sin(17*t+phase)*rng.normal(size=(num,1,3))*.025*spread
        p+=norm(p[:,-1:]-p[:,-2:-1])*rng.normal(size=(num,1,1))*spread*1.3*t**4
        if sc.w.name=='mike' and steps>=19:
            # Locks break into overlapping tips at different distances from the crown.
            angle=2*pi*u[:,None,None]/1.75
            radial=norm(p-sc.C)
            wave=(.28*np.sin(t*17+angle)+.19*np.cos(angle+t*6))*np.sin(t*pi)**.68
            p+=radial*wave*(1 if steps==26 else .58)
            p[:,:,0]+=(.24*np.sin(t*17+angle*.33)*np.sin(t*pi))[:,:,0]
            if steps==26:
                u0=rng.integers(0,4,controls*4)[cluster]
                start=np.where(u0==0,0,.19*(u0-1))
                end=np.where(u0==0,1,.56+.21*(u0-1))
                ix=(start[:,None]+(end-start)[:,None]*t[:,:,0])*(steps-1)
                a=np.minimum(ix.astype(int),steps-2)
                i=np.arange(num)[:,None]
                p=p[i,a]+(p[i,a+1]-p[i,a])*(ix-a)[:,:,None]
                p+=norm(p-sc.C)*(.49*np.sin(pi*t)**.75)
                # Stagger the tips over the long foundation, in 1–2 cm locks.
                roll=rng.uniform(-1,1,(controls*4,1,1))[cluster]
                n=norm(p-sc.C)
                overlay=(u0[:,None,None]>0)*np.sin(pi*t)**.72
                p+=overlay*(n*(.65+.38*roll)+np.cross(n,[0,0,1])*(.98*roll+.64*np.sin(8*t+angle)))

        if sc.w.name=='emily' and steps==50:
            p[:,:,0]+=(.44*np.sin(np.linspace(0,3.5*pi,steps)[None,:]+.52*np.sin(u[:,None])))*smooth(t[:,:,0]/.16)
            p[:,:,2]+=1.04*np.sin(u[:,None]*.72)*smooth(t[:,:,0]/.43)+.44*gauss((t[:,:,0]-.21)/.07)
        if steps==19:
            p[:,:,2]-=.48*gauss((p[:,:,2]-1)/1.55)
        p=sc.clear(p)
        if sc.w.name=='emily' and steps>10:
            p=gaussian_filter(p,(0,1.18,0),mode='nearest')
        root=norm(p[:,0]-sc.C)
        p[:,0]=sc.C+root*(sc.radius(root)-.038)[:,None]
        if steps==8:
            sign=np.sign(lines[-1,0,0])
            ang=rng.uniform(-.055,1.28,(num,1))*sign
            b=sc.edge(ang)+rng.normal(.017,.037,ang.shape)
            dt=t[:,:,0]
            phase0=rng.normal(.035,.075,ang.shape)+(sign*.24 if sc.w.name!="emily" else np.where(ang>.19,.29,-.34))
            p=sc.on(ang+phase0*dt,b+dt*rng.uniform(.05,.26,ang.shape),-.062+.245*np.sin(dt*2))
        if sc.w.name=='emily' and steps==40:
            # A few fibres are rooted along the hidden crown for fullness.
            p[:,0]=sc.on(np.arctan2(root[:,0],-root[:,1]),np.arcsin(root[:,2]),-.025)
        thick=.0115 if sc.w.name=='emily' else .0095
        if steps<11:thick*=.66
        r=.88*thick*(.05+.95*(1-smooth((t-.57)/.45))**.61)*rng.uniform(.71,1.3,(num,1,1))
        tint=rng.normal(1,.22,(controls*4,1,1))[cluster]*rng.uniform(.7,1.32,(num,1,1))
        streak=rng.uniform(0,1,(controls*4,1,1))[cluster]**4
        c=colors[0]+(colors[1]-colors[0])*smooth(t/.26)+(colors[2]-colors[1])*smooth((t-.47)/.51)
        c=(c+(colors[3]-c)*streak*smooth(t/.17)*.74)*tint
        c*=np.array([1.54,1.65,1.86]) if sc.w.fem else np.array([1.53,1.61,1.72])
        if sc.w.name=='emily':
            zone=gauss((p[:,:,0:1]-1.1)/2.15)*gauss((p[:,:,2:3]-7.4)/1.65)*smooth((5-p[:,:,1:2])/4)
            c*=np.array([1.27,1.42,1.66])*(1-np.array([.53,.63,.72])*zone)
        pos.append(p);rad.append(r);col.append(c)
        counts.extend([steps]*num)
        guides_data.append(lines.reshape(-1,3))
        indexes.append(offset+np.rint(u).astype(int)[:,None]*steps+np.arange(steps))
        offset+=lines.size//3
    rest=np.concatenate(guides_data)
    return pos,rad,col,counts,rest,indexes

def attrib(data,name,typ,domain,key,values):
    a=data.attributes.new(name,typ,domain)
    a.data.foreach_set(key,np.asarray(values,'i' if typ=='INT' else 'f').ravel())

def rig_guides(w,ob,points):
    # Native Curves have no shape keys. Sample the skinned guide mesh in
    # the local frame of the Head bone and add only the relative motion.
    me=bpy.data.meshes.new('Flow controls')
    me.from_pydata((points*.01).tolist(),[],[])
    driver=link(me,'Flow controls')
    driver.hide_render=True;driver.display_type='WIRE'
    driver.shape_key_add(name='Basis')
    x,y,z=(points-w.O).T
    u=smooth((-z-7)/27)
    for label,d in [('SwayLeft',[5,0,.7]),('SwayRight',[-5,0,.7]),('FallForward',[0,-5.6,.8])]:
        key=driver.shape_key_add(name=label)
        key.value=0
        key.data.foreach_set('co',((points+u[:,None]*d)*.01).astype('f').ravel())
    influence=smooth((-z-3)/17)
    for k,wt in [('Head',1-.81*influence),('Neck',.26*influence),('Spine2',.55*influence)]:
        vg=driver.vertex_groups.new(name=k)
        for a in np.unique(np.round(wt,2)):
            if a>0:vg.add(np.nonzero(np.round(wt,2)==a)[0].tolist(),float(a),'REPLACE')
    attrib(me,'rest','FLOAT_VECTOR','POINT','vector',points*.01)
    gn=bpy.data.node_groups.new('Lock motion','GeometryNodeTree')
    for direction in ('INPUT','OUTPUT'):gn.interface.new_socket(name='Geometry',in_out=direction,socket_type='NodeSocketGeometry')
    node=gn.nodes.new;wire=gn.links.new
    obj=node('GeometryNodeObjectInfo');obj.transform_space='RELATIVE'
    obj.inputs['Object'].default_value=driver
    def named(k,typ):
        n=node('GeometryNodeInputNamedAttribute');n.data_type=typ;n.inputs[0].default_value=k
        return n.outputs[0]
    diff=node('ShaderNodeVectorMath');diff.operation='SUBTRACT'
    wire(node('GeometryNodeInputPosition').outputs[0],diff.inputs[0])
    wire(named('rest','FLOAT_VECTOR'),diff.inputs[1])
    sample=node('GeometryNodeSampleIndex');sample.data_type='FLOAT_VECTOR'
    wire(obj.outputs['Geometry'],sample.inputs['Geometry'])
    wire(diff.outputs[0],sample.inputs['Value'])
    wire(named('guide','INT'),sample.inputs['Index'])
    setpos=node('GeometryNodeSetPosition')
    wire(node('NodeGroupInput').outputs[0],setpos.inputs[0])
    wire(sample.outputs[0],setpos.inputs['Offset'])
    wire(setpos.outputs[0],node('NodeGroupOutput').inputs[0])
    ob.modifiers.new('Follow guides','NODES').node_group=gn
    return gn

def make(w,light=False):
    sc=Scalp(w)
    colors=palette(w)
    sc.cap(colors[0])
    pos,rad,col,counts,rest,indices=grow(sc,colors)
    material=shader(w,colors)
    for stride in ([1,4] if light and w.main else [1]):
        label='Hair' if stride==1 else 'Hair.preview'
        h=bpy.data.hair_curves.new(label)
        size=[len(t[0]) for t in pos for _ in t[::stride]]
        h.add_curves(size)
        h.set_types(type='CATMULL_ROM')
        p=np.vstack([t[::stride].reshape(-1,3) for t in pos])
        h.position_data.foreach_set('vector',((p+w.O)*.01).astype('f').ravel())
        attrib(h,'radius','FLOAT','POINT','value',np.concatenate([t[::stride].ravel() for t in rad])*.01*stride**.52)
        c=np.vstack([t[::stride].reshape(-1,3) for t in col])
        attrib(h,'strand_color','FLOAT_COLOR','POINT','color',np.c_[c,np.ones(len(c))])
        ob=link(h,label)
        h.materials.append(material)
        ob['strand_count']=len(size)
        ob['guide_count']=sum(len(t[0]) for t in guides(sc))
        print(label,len(size),'curves',len(p),'points',ob['guide_count'],'guides',flush=True)
        if w.name=='emily':
            attrib(h,'guide','INT','POINT','value',np.concatenate([t[::stride].ravel() for t in indices]))
            if stride==1:gn=rig_guides(w,ob,rest+w.O)
            else:ob.modifiers.new('Follow guides','NODES').node_group=gn
        if stride==4:ob.hide_render=True;ob.hide_viewport=True
