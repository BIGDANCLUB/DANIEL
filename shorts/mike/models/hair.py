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
        z=np.array([29,32,32,23,8,-4,-27,-17,-9,-7,-6,-18,-35,-48,-51])
        if w.fem:z=np.array([29,32,30,22,6,0,-7,-8,-7,-7,-12,-21,-35,-49,-52])
        if w.name=='npc_man':z[:5]+=[9,14,21,17,6]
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
        m=mat('Hair roots',color,.76)
        if self.w.name=='emily':
            # Fade the pigmented area below the first row of real hair.
            front=smooth((np.cos(a)-.25)/.6)
            edge=self.edge(a)+.014+.006*np.cos(16*a)
            b=edge+(pi/2-edge)*t
            p=self.on(a,b,.115-.15*gauss(t/.041))
        o=grid('Pigmented scalp',p+self.w.O,m,sub=1)
        if self.w.name=='emily':
            coverage=smooth(t/(.128*front+.02))
            attrib(o.data,'Scalp coverage','FLOAT','POINT','value',coverage.ravel())
            nt=m.node_tree
            mask=nt.nodes.new('ShaderNodeAttribute');mask.attribute_name='Scalp coverage'
            nt.links.new(mask.outputs['Fac'],nt.nodes['Principled BSDF'].inputs['Alpha'])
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
            z-=1.34*smooth((z-6)/5)*smooth((14-y)/9)
            y-=1.26*smooth((y-11)/6)*smooth((z+8)/6)
        return q

def palette(w):
    # Sample roots, body, ends and foils in the reference. No texture on hair.
    p=np.asarray(Image.open(ROOT/'turn'/(('emily' if w.fem else 'mike')+'_face_front.png')))
    patches=[(654,161,50),(407,223,50),(355,723,65),(627,81,84)] if w.fem else [(710,154,39),(540,105,58),(400,245,74),(672,76,69)]
    colors=[np.percentile(p[y-24:y+24,x-24:x+24,:3].reshape(-1,3),pct,axis=0) for x,y,pct in patches]
    if w.name=='emily':
        colors=[[85,49,29],[155,111,75],[161,115,74],[225,189,147]]
    if w.name=='npc_woman':colors=[[55,43,38],[82,68,59],[135,129,124],[195,188,180]]
    if w.name=='npc_a':colors=[[14,9,7],[26,17,13],[34,24,16],[55,36,25]]
    if w.name=='npc_man':colors=[[53,37,29],[76,54,41],[91,70,54],[155,147,133]]
    if w.name=='npc_b':colors=[[48,35,32],[78,45,37],[90,53,43],[133,75,47]]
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
    sheen.inputs['Color'].default_value=(.054,.035,.026,1) if w.fem else (.071,.061,.055,1)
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
                a=s*(1.17-.75*t)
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
                x=10.12*c; y=6.6+10.4*f
                a=3.78-2.36*t
                root=[a,-1.32+14*t,6.4+4.37*sin(pi*t*.88)]
                p=[root,[a+2*s,-1+14*t,8.45+2.57*sin(t*pi*.9)],
                    [a+s*(4.26*c+.56)-1.72*c,.52+14*f,8.27+2.85*f],[s*(8.33*c+.85),2.87+13*f,6.72+3.6*f],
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
            x=3.63-2.87*t**1.4
            a=-.36*t**1.44+.37
            root=sc.on(np.array([a]),sc.edge(a))[0]
            p=[root,[x+.16,-1.69+2.11*t,7.47-t*.31],[x-.91,-2.1+3.68*t,9.41+t*.13],
               [-.51-2.22*t,-1.76+4.94*t,10.73-.64*t],[-2.87-2.14*t,-.45+4.66*t,9.29-.64*t],
               [-4.28-1.74*t,.53+3.13*t,5.78-.67*t],[-4.69-1.84*t,1.54+3.52*t,2.71-t],
               [-6.64-1.94*t,2.65+2.76*t,.12-.69*t],[-10.78-.84*t,5.77+2.45*t,-1.06],
               [-12.31-.61*t,6.53+1.75*t,-4.06],[-11.96-.52*t,5.97+1.61*t,-6.64],
               [-9.28-2.12*t,5.07+1.3*t,-8.58],[-7.25-6.15*t,2.07+1.5*t,-11.94],
               [-5.62-9.12*t,-1.06+1.12*t,-14.69],[-5.21-9.27*t,-4.26+1.3*t,-17.3],
               [-5.03-7.82*t,-6.23+t,-20.48],[-7.62-6.84*t,-8.91,-23.56],[-11.83-4.14*t,-11.94,-26.21],
               [-11.54-3.05*t,-13.55,-28.22],[-10.57-1.21*t,-14.11,-30.41+1.55*sin(9*t)]]
            lines.append(p)
        yield lines,5700,1.03,50
        lines=[]
        for t in np.linspace(0,1,14):
            a=.34+t*.61
            root=sc.on(np.array([a]),sc.edge(a))[0]
            lines.append([root,[4.79+1.55*t,.29+1.86*t,7.91-1.72*t],[6.88+t,1.41+2.31*t,7.47-2.35*t],
                [7.15+t,2.31+1.54*t,4.57],[7.85+t,3.45+1.41*t,1.69],[9.26+t,5.53+1.46*t,-2.73],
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
            if steps==40:
                x,y,z=p.transpose(2,0,1)
                x*=1-.105*smooth((-z-5)/12)
                x+=smooth((x-3)/5)*1.46*gauss((z+14)/3.3)
                y-=3.9*smooth((-z-15)/8)*smooth((20-y)/6+.66)
                p[:,:,2]+=2.5*smooth((-p[:,:,2]-11)/20)
            if steps==50:
                p[:,:,1]-=.64*smooth((p[:,:,2]+7)/4)*smooth((7-p[:,:,2])/5)
            if steps==36:
                p[:,:,1]-=1.01*gauss((p[:,:,2]+2)/4)

            p=gaussian_filter(p,(0,1.11,0),mode='nearest')
            if steps==50:
                p[:,:,0]+=norm(p-sc.C)[:,:,0]*.44*gauss((p[:,:,2]+8)/2.7)
                p[:,:,1]-=.86*gauss((p[:,:,2]-6.98)/2.11)
                p[:,:,2]-=.44*gauss((p[:,:,2]-6.98)/1.28)
            x,y,z=p.transpose(2,0,1)
            x-=1.64*gauss((z-5)/3.44)*smooth((x-5)/5)*smooth((y-3)/4)
            x+=1.03*gauss((z-5)/3.19)*smooth((-x-5)/5)*smooth((y-3)/4)
            z+=1.65*smooth((z-5)/5)*smooth((y-.8)/5)*gauss((x+1)/6.55)*smooth((14-y)/5)
            x+=1.35*gauss((z+.13)/3.5)*gauss((x+6.9)/2.7)
            if steps==50:
                y-=.74*gauss((z-.32)/2.75)*gauss((x+6.6)/3.4)
                y+=.97*gauss((z+2.23)/2.79)
                x+=.61*gauss((z+1.64)/1.83)
                x-=.48*gauss((z-2)/2)
                x-=.84*gauss((z+27)/3.3)
                x-=.71*gauss((z+8)/2.21)*smooth((x+10)/4)
                x+=.36*gauss((z-.72)/2.8)
                x-=.63*gauss((z+24)/2.15)
                z+=.86*gauss((z+24.1)/4)
                y-=.78*gauss((z-7.11)/1.84)*gauss((x+.8)/2)
            x-=.18*gauss((z+1)/3.1)*gauss((x-8)/1.2)
            if steps==40:
                z-=.84*gauss((z+14)/2.6)*smooth((x-4)/5)
                y-=.88*gauss((z+14)/3.3)*smooth((x-4)/5)
            x-=1.01*gauss((z-5)/2.95)*smooth((x-5.2)/3)
            x-=.92*gauss((z+7.82)/2.79)*smooth((x-5.2)/3)
            x+=1.67*gauss((z+14.32)/2.84)*smooth((x-6.2)/4)
            if steps==50:
                x-=.48*smooth((-z-11)/5)+1.34*gauss((z+25)/2.9)*smooth((x+13)/3)
                x+=2.93*gauss((z+24)/3.5)*smooth((-x-10)/4)
                x-=1.23*gauss((z+12.9)/2.83)*smooth((-x-9)/4)
                x+=.89*gauss((z+14)/3.2)*smooth((x+9)/4)
                x-=.85*gauss((z+6)/2.4)*smooth((x+10)/2)
                x+=1.31*gauss((z+29)/2.9)
                y+=2.21*smooth((-z-8)/5)
                z+=1.26*smooth((-z-18)/8)
            if steps==40:
                y-=4.43*smooth((-z-10)/10)*smooth((y-16)/6)
                y+=.92*gauss((z+16)/2.8)
                z-=3*smooth((-z-9)/8)*smooth((x-5)/4)
                x-=.69*smooth((z-5)/4)*smooth((11-y)/6)
                x+=.89*smooth((-x-4)/3)*gauss((z-7.24)/2.64)
                z-=1.59*smooth((y-8)/5)*smooth((z-6)/4)
                z+=.83*gauss((z-11)/2.5)*smooth((10-y)/5)*gauss(x/5)
                x+=.93*smooth((x-6)/4)*gauss((z+3)/3.7)
                x+=1.77*gauss((z+14)/3.2)*smooth((x-7)/4)
                y-=gauss((z+14.6)/3.37)*smooth((x-4)/5)*(6.33*smooth((12-x)/5)+2.74)
                tlong=smooth((-z-15)/4)
                y+=tlong*(2.31*gauss((z+20)/3.1)-1.11*gauss((z+28)/3.4))
                y-=tlong*smooth((-x-4)/6)*2.34
                if lines[0,4,0]<0:
                    # Fan the inner sheets into the forelock.
                    fan=smooth((7-u[:,None])/7)*gauss((z-6.15)/4.72)
                    y-=fan*4.15
                    x+=fan*1.18
            y+=.5*smooth((z-4)/5)*smooth((2-y)/3)
            z+=.91*gauss((z-8)/2.46)*smooth((5-y)/5)*gauss(x/4)
            
            z-=.52*smooth((z-6)/4)*smooth((2-y)/3)
            y-=.94*smooth((z-6)/3)*smooth((2-y)/4)
            x-=.78*gauss((z+1)/2.7)*smooth((x-5)/3)*smooth((7-y)/3)

        root=norm(p[:,0]-sc.C)
        p[:,0]=sc.C+root*(sc.radius(root)-.038)[:,None]
        if steps==8:
            sign=np.sign(lines[-1,0,0])
            ang=rng.uniform(-.055,1.28,(num,1))*sign
            b=sc.edge(ang)+rng.normal(.017,.037,ang.shape)
            dt=t[:,:,0]
            phase0=rng.normal(.035,.075,ang.shape)+(sign*.24 if sc.w.name!="emily" else np.where(ang>.34,.29,-.34))
            p=sc.on(ang+phase0*dt,b+dt*rng.uniform(.05,.26,ang.shape),-.062+.245*np.sin(dt*2))
        if sc.w.name=='emily' and steps==40:
            # A few fibres are rooted along the hidden crown for fullness.
            p[:,0]=sc.on(np.arctan2(root[:,0],-root[:,1]),np.arcsin(root[:,2]),-.025)
        thick=.0115 if sc.w.name=='emily' else .0095
        if steps<11:thick*=.43 if sc.w.name=="emily" else .66
        r=.88*thick*(.05+.95*(1-smooth((t-.57)/.45))**.61)*rng.uniform(.71,1.3,(num,1,1))
        tint=rng.normal(1,.22,(controls*4,1,1))[cluster]*rng.uniform(.7,1.32,(num,1,1))
        streak=rng.uniform(0,1,(controls*4,1,1))[cluster]**4
        c=colors[0]+(colors[1]-colors[0])*smooth(t/.26)+(colors[2]-colors[1])*smooth((t-.47)/.51)
        c=(c+(colors[3]-c)*streak*smooth(t/.17)*.74)*tint
        c*=np.array([1.54,1.65,1.86]) if sc.w.fem else np.array([1.53,1.61,1.72])
        if sc.w.name=='emily':
            zone=gauss((p[:,:,0:1]-1.1)/2.15)*gauss((p[:,:,2:3]-7.4)/1.65)*smooth((5-p[:,:,1:2])/4)
            c*=np.array([1.26,1.38,1.29])*(1-.55*zone)
            c*=1-.33*gauss((p[:,:,1:2]-9)/5.7)*gauss((p[:,:,2:3]+9)/10)
            c*=1-.10*gauss((p[:,:,2:3]+24)/7)
            c*=1-.44*gauss((p[:,:,2:3]+4)/5)*smooth((p[:,:,1:2]-6)/6)
            c*=1-.59*gauss((p[:,:,2:3]-6.42)/1.21)*gauss((p[:,:,0:1]+.48)/2.43)*smooth((5-p[:,:,1:2])/5)
            c[:,:,2:3]*=.968+.275*smooth((c[:,:,0:1]-.61)/.75)-.18*smooth((.49-c[:,:,0:1])/.34)
            c*=1+.12*smooth((p[:,:,2:3]+18)/5)*smooth((8-p[:,:,1:2])/5)
            c*=rng.uniform(.161,1.845,(controls*4,1,1))[cluster]
            if steps<=9:c*=.265
            c*=1-.098*smooth((p[:,:,1:2]-7)/7)*smooth((c[:,:,0:1]-.39)/.6)
            c[:,:,2:3]*=.937+.061*smooth((c[:,:,0:1]-.52)/.51)-.091*smooth((.63-c[:,:,0:1])/.47)
            c[:,:,2:3]*=1-.104*smooth((.41-c[:,:,0:1])/.38)
            if steps==50:
                p[:,:,0]-=.68*gauss((p[:,:,2]-2.2)/1.89)
                p[:,:,1]-=.35*gauss((p[:,:,2]-3.1)/2.28)
        if sc.w.name=='emily' and steps>=36:
            p=gaussian_filter(p,(0,1.49 if steps==50 else .81,0),mode='nearest')
        if sc.w.name=='mike':
            x,y,z=p.transpose(2,0,1)
            if steps==32:
                k=smooth((x-3)/2.7)*smooth((5-y)/4)*gauss((z-6.8)/3.23)
                y+=1.04*k
                z-=.54*k
                x+=.57*k
            if steps==19:
                x+=.23*gauss((z-3)/2)*smooth((x-5)/2)
                y-=.71*gauss((z-3)/2)*smooth((x-5)/2)
                c*=1-.35*gauss((z[:,:,None]-3)/2)*smooth((x[:,:,None]-5)/2)
        if sc.w.name=='emily':
            x,y,z=p.transpose(2,0,1)
            pigment=c[:,:,0:1]
            dark=smooth((.68-pigment)/.6)
            c*=1+dark*np.array([.055,-.023,.003])
            c/=1+.092*np.maximum(pigment-1.25,0)
            if steps==50:
                # Open the surface wave behind the ear; spread the inner root
                # lines across the transition from crown to forehead.
                k=smooth((u[:,None]-11)/9)*gauss((z-4.6)/3.72)
                x-=.85*k
                y+=.7*k
                y+=.77*gauss((z+7)/2.73)
                y-=.68*gauss((z+13)/4.4)
            if steps==40 and lines[0,4,0]<0:
                k=smooth((10-u[:,None])/9)*gauss((z-3.8)/3.17)
                x+=1.19*k
                y-=1.96*k
            if steps==36:
                # A fine outer lock in front of the right shoulder.
                pick=u<3.5
                c[pick]*=1-.55*smooth((t-.36)/.35)
                v=u[pick,None]/3.5
                t0=np.linspace(0,1,steps)
                tip=np.array([[9.71,6,-4.43],[9.09,4.47,-7.64],[9.51,3.22,-11.22],[11.35,.47,-14.1],[11.73,-2.98,-17.2],[10.02,-4.9,-19.57],[9.15,-6.02,-22.35]])
                wave=spline(tip,steps)
                v0=smooth((t0-.33)/.2)[None,:]
                for j,k in enumerate([x,y,z]):
                    val=np.interp(np.clip((t0-.38)/.62,0,1),t0,wave[:,j])[None,:]
                    delta=(v-.5)*[1.87,1.24,5.63][j]+np.sin(v*14+t0*7)*[.34,.29,.71][j]
                    k[pick]+=v0*(val+delta-k[pick])
            if steps==40:
                z+=np.sin(u[:,None]*1.66)*.56*smooth((-z-10)/4)
            if steps>=36:
                x+=.67*gauss((x+4.5)/2.1)*gauss((z-2.37)/3.1)
                x+=.98*gauss((x+12.6)/3.2)*gauss((z+8.14)/2.14)
                x-=.86*gauss((x+13.95)/2.63)*gauss((z+17.4)/2.19)
                x+=.84*gauss((x-11.64)/2.97)*gauss((z+5.26)/2.62)
                x+=.47*gauss((x+4.43)/1.85)*gauss((z-1.28)/1.75)
                x-=.54*gauss((x+5.5)/1.58)*gauss((z+6)/2.49)
                y-=.71*gauss((x+6)/2.44)*gauss((z-.38)/1.46)*smooth((7-y)/5)
                x-=.82*gauss((x+10.47)/2.18)*gauss((z+25.4)/2.45)
                x-=1.1*gauss((x-12.6)/3.6)*gauss((z+8.37)/3.05)
                x-=.75*gauss((x+4.72)/2.9)*gauss((z+8.56)/3.42)
                x+=.86*gauss((x+6.55)/3.17)*gauss((z+21.5)/3.71)
                x-=.94*gauss((x+9.3)/3.2)*gauss((z+28.9)/3.33)
                x+=.73*gauss((x+12.4)/3)*gauss((z+25.6)/2.53)
                x-=.43*gauss((x-5.89)/2.75)*gauss((z-9)/3.3)
                x-=.72*gauss((x-6.58)/3.1)*gauss((z+13.2)/2.32)
                y-=.51*gauss((x+5.2)/2.51)*gauss((z-.85)/2.33)
        if sc.w.name=='emily' and steps==40:
            # Maintain clearance behind the dressed shoulder blades.
            x,y,z=p.transpose(2,0,1)
            alpha=smooth((-z-12)/7)*smooth((y-8)/6)
            y+=alpha*np.maximum(0,22.22+.27*np.sin(x+z*.4)-y)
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
    # The side drawing carries the long wave behind her shoulder.
    # Blend in a second physical drape with the same roots and strand IDs.
    q=points-w.O
    fore=np.zeros(len(q))
    begin=2*29*40
    fore[begin:begin+24*50]=1
    h=smooth((-z-1.2)/10)*fore
    dest=points.copy()
    dest[:,1]+=h*(np.interp(-z,[1,5,8,12,17,21,27,31],[6.2,10,11,11.6,15,18.2,20.1,21.1])-y)
    dest[:,0]+=h*(-x*.17)
    dest[:,1]+=fore*(.84*gauss((z+.5)/2.6)-2.37*gauss((z+15.3)/4.17)+2.41*gauss((z+20.17)/3.25)-2.98*gauss((z+25.48)/3.6))
    dest[:,1]+=(1-fore)*gauss((z+14)/4.33)*smooth((x-1)/6)*3.64
    dest[:,1]+=(1-fore)*gauss((z-9)/2.31)*smooth((y-7)/6)*.48
    dest[:,2]-=.71*smooth((z-8)/3.1)*smooth((y-1.6)/4)
    dest[:,1]-=fore*1.09*gauss((z+14)/2.8)
    dest[:,0]-=fore*smooth((-z-9)/9)*smooth((z+34)/7)*(14.8+.63*(x+10))
    frac=np.zeros_like(x)
    frac[begin:begin+24*50]=np.repeat(np.linspace(-1,1,24),50)
    dest[:,1]+=fore*smooth((-z-14)/5)*(-.44+2.66*frac-4.13*gauss((z+19.4)/3.35)+1.66*gauss((z+26)/4.2))
    dest[:,1]+=fore*(2.48*gauss((z+4.3)/2.45)-2.85*gauss((z+15)/4.21)-4.47*gauss((z+26)/6))
    drape=slice(begin+24*50,begin+24*50+4*36)
    dest[drape,1]+=np.tile(26*smooth((np.linspace(0,1,36)-.4)/.55),4)
    key=driver.shape_key_add(name='TuckBack',from_mix=False)
    key.value=0
    key.data.foreach_set('co',(dest*.01).astype('f').ravel())
    # Swivel in the other reference as a separate pin-able shoulder drape.
    dest=points.copy()
    dest[drape,1]+=np.tile(25*smooth((np.linspace(0,1,36)-.39)/.56),4)
    u=smooth((-z-6)/8)
    dest[:,0]-=u*fore*(3.22-.95*gauss((z+13)/4)-.64*gauss((z+22)/3))
    dest[:,0]-=smooth((8-z)/7)*gauss((z+10)/5)*smooth((x-4)/3)*2.03
    dest[:,0]-=smooth((z+6)/6)*smooth((abs(x)-5)/3)*1.23
    dest[:,0]-=gauss((z-9)/3)*smooth((4-x)/4)*1.48
    dest[:,0]-=gauss((z+26)/3)*fore*.31
    dest[:,0]+=gauss((z+14.1)/3)*fore*.36
    dest[:,0]+=gauss((z-1)/2.62)*gauss((x+6)/2.9)*.91
    dest[:,0]-=gauss((z+8)/3.8)*gauss((x+7)/3)*.66
    dest[:,0]+=fore*(1.34*gauss((z+1.4)/2.41)+1.32*gauss((z+24.6)/2.36))
    dest[:,0]-=fore*.95*gauss((z+7.9)/3.31)
    dest[:,0]-=smooth((x-2)/3)*gauss((z+12.1)/4)*1.27
    dest[:,2]+=smooth((-x-1)/4)*gauss((z-9)/2.4)*.38
    dest[:,0]+=fore*(.97*gauss((z+1.7)/1.87)*smooth((x+10)/3)-1.1*gauss((z+6)/2.64)*smooth((x+11)/4)+1.05*gauss((z+10.45)/2.46)*smooth((-x-8)/3))
    dest[:,0]-=fore*(1.59*gauss((z+26.94)/3.51)+.61*gauss((z+2.15)/2.86)*smooth((-x-9)/2))
    dest[:,0]+=.96*gauss((z-9.1)/2.65)*smooth((-x-4)/2)
    dest[:,0]-=.78*smooth((x-5)/3)*gauss((z-6)/3.71)
    dest[:,0]-=.66*smooth((x-5)/3)*gauss((z+13)/4)
    dest[:,2]-=1.22*smooth((x-5)/3)*gauss((z+16)/4.1)
    dest[:,2]+=.61*gauss((z-6.4)/1.61)*smooth((4-y)/4)
    for start,count,steps in [(0,58,40),(begin,24,50),(begin+1200,14,36)]:
        sl=slice(start,start+steps*count)
        for k in (driver.data.shape_keys.key_blocks['TuckBack'],):
            a=np.array([p.co[:] for p in k.data])*100
            a[sl]=points[sl]+gaussian_filter((a[sl]-points[sl]).reshape(count,steps,3),(0,1.46,0),mode='nearest').reshape(-1,3)
            k.data.foreach_set('co',(a*.01).astype('f').ravel())
        dest[sl]=points[sl]+gaussian_filter((dest[sl]-points[sl]).reshape(count,steps,3),(0,1.25,0),mode='nearest').reshape(-1,3)
    key=driver.shape_key_add(name='DrapeRight',from_mix=False)
    key.value=0
    key.data.foreach_set('co',(dest*.01).astype('f').ravel())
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
    pos,rad,col,counts,rest,indices=(grow if w.main else passengers)(sc,colors)
    if w.name=='emily':
        soften_hairline(sc,colors,pos,rad,col,rest,indices)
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
        ob['guide_count']=sum(len(t[0]) for t in guides(sc)) if w.main else 0
        print(label,len(size),'curves',len(p),'points',ob['guide_count'],'guides',flush=True)
        if w.name=='emily':
            attrib(h,'guide','INT','POINT','value',np.concatenate([t[::stride].ravel() for t in indices]))
            if stride==1:gn=rig_guides(w,ob,rest+w.O)
            else:ob.modifiers.new('Follow guides','NODES').node_group=gn
        if stride==4:ob.hide_render=True;ob.hide_viewport=True

def passengers(sc,colors):
    """Distinct medium-distance haircuts in head space, with tapered ends."""
    name=sc.w.name
    rng=np.random.default_rng(837)
    pos=[];rad=[];col=[]
    def emit(p,r):
        n,l=p.shape[:2]
        t=np.linspace(0,1,l)[None,:]
        p+=rng.normal(0,.019,p.shape)
        pos.append(p)
        rad.append(r*rng.uniform(.76,1.2,(n,1))*(1-.92*smooth((t-.69)/.31)))
        tone=rng.choice([1,2,3],n,p=[.45,.29,.26] if name=='npc_woman' else [.62,.29,.09])
        c=colors[tone][:,None]*rng.uniform(.74,1.32,(n,1,1))
        col.append(colors[0]+(c-colors[0])*smooth(t/.32)[...,None])
    if name=='npc_woman':
        # Crown part and full, inward-curving hem at the jaw.
        n=5350;t=np.linspace(0,1,26)[None,:]
        a=rng.choice([-1,1],(n,1))*rng.uniform(.83,pi,(n,1))
        length=rng.normal(0,.38,(n,1))+.38*np.cos(17*a)
        b=1.57-1.65*np.minimum(t/.58,1)
        d=rng.uniform(.78,2.22,(n,1))+.28*np.sin(15*a)
        p=sc.on(a-.14*np.sign(a)*(1-t),b,d*smooth(t/.26)+.2)
        u=np.maximum(0,(t-.58)/.42)
        r=1+.059*np.sin(u*pi)-.224*u**4
        p[:,:,:2]=sc.C[:2]+(p[:,:,:2]-sc.C[:2])*r[...,None]
        p[:,:,2]-=u*(11.62+length)
        p[:,:,0]+=1.07*(1-smooth(t/.48))
        p=gaussian_filter(p,(0,1.2,0),mode='nearest')
        emit(p,.038)
        n=1550;t=np.linspace(0,1,21)[None,:]
        a=rng.choice([-1,1],(n,1),p=[.7,.3])
        v=rng.uniform(.22,.99,(n,1))
        p=sc.on(.23+(a*1.29-.23)*t,.41+.75*v-(.62+.44*v)*t**2,
                .21+(1.12+.97*v)*np.sin(t*2.3))
        emit(p,.034)
    elif name=='npc_b':
        n=4260;t=np.linspace(0,1,24)[None,:]
        a=rng.uniform(-pi,pi,(n,1));b=sc.edge(a)+rng.uniform(-.02,.06,(n,1))
        h=np.abs(a)
        # Travel over the crown from the fringe and around from the nape.
        turn=smooth((h-.13)/1.15)
        phi=a+(np.sign(a)*pi-a)*t
        lat=b*(1-t)+.41*t+(1.07-.91*turn)*np.sin(pi*t)
        p=sc.on(phi,lat,.14+(.63+rng.random((n,1))*.71)*np.sin(pi*t))
        tie=np.array([0,17.91,5.25])
        p+=(tie-p)*smooth((t-.66)/.34)[...,None]
        emit(p,.038)
        # Comb across the crown in a second coordinate system. Azimuth is
        # singular at the top, so a single radial fan leaves a bare triangle.
        n=2080;t=np.linspace(0,1,29)[None,:]
        x=rng.uniform(-.67,.67,(n,1))
        theta=.605-.17*abs(x)+2.19*t
        side=x*(1-.82*smooth((t-.48)/.55))
        direction=np.stack([side,-np.cos(theta),np.sin(theta)],-1)
        unit=norm(direction)
        lift=.22+(.88+.71*rng.random((n,1)))*np.sin(pi*t)**.74
        p=sc.C+unit*(sc.radius(unit)+lift)[...,None]
        p+=(tie-p)*smooth((t-.77)/.23)[...,None]
        emit(p,.032)
        n=2800;t=np.linspace(0,1,29)[None,:]
        a=rng.uniform(0,pi*2,(n,1))
        length=rng.normal(0,1,(n,1))
        r=np.sqrt(rng.random((n,1)))*(1.24+1.76*np.sin(2.85*t))*(1-.83*t**5)
        p=np.stack([r*np.cos(a)+9.4*smooth(t)+1.43*np.sin(t*6),
                    r*np.sin(a)+4.64*smooth(t/.34)-2.45*t**3,
                    2.42*np.sin(t*5.4)-(18.7+length)*t**1.8],2)
        emit(p+tie,.039)
        a=np.linspace(0,2*pi,30)
        tube('Hair tie',sc.w.O+tie+np.stack([1.51*np.cos(a),np.sin(a)*1.05,-1.04*np.sin(a)],-1),.34,mat('Elastic','302331'))
    else:
        n=8200;t=np.linspace(0,1,16)[None,:]
        a=rng.uniform(-pi,pi,(n,1))
        b=sc.edge(a)+(1.57-sc.edge(a))*rng.random((n,1))**1.29
        if name=='npc_a':
            phase=rng.uniform(0,2*pi,(n,1))+t*13
            d=rng.uniform(.46,1.65,(n,1))*(.67+.5*smooth(b))
            p=sc.on(a+.039*np.sin(phase),b+.029*np.cos(phase),.12+d*t)
            emit(p,.052)
        else:
            delta=.12+.56*smooth(b)
            p=sc.on(a+np.sign(a)*t*.28,b+np.cos(a)*delta*t,
                    .1+(.38+.56*smooth(b))*np.sin(t*2.66)*rng.uniform(.7,1.42,(n,1)))
            emit(p,.034)
    return pos,rad,col,None,None,None

def soften_hairline(sc,palette,pos,rad,col,rest,indices):
    # Only the roots of the fringe move with the scalp. Keep the original
    # numbered guides so existing shots retain their hand-set hair motion.
    rng=np.random.default_rng(622)
    tree=cKDTree(rest)
    def emit(p,diameter,tone):
        n,count=p.shape[:2]
        u=np.linspace(0,1,count)[None,:]
        indices.append(np.broadcast_to(tree.query(p[:,0])[1][:,None],(n,count)))
        pos.append(p)
        rad.append(diameter*rng.uniform(.77,1.26,(n,1))*(1-.94*smooth((u-.44)/.57)))
        variation=rng.uniform(.61,1.25,(n,1,1))
        c=palette[0]+(palette[1]-palette[0])*smooth(u[...,None]/.48)*tone
        col.append(c*variation*np.array([1.65,1.52,1.31]))
    # Fine hairs at varied heights, arcing away from a lateral part.
    n=1456
    t=np.linspace(0,1,15)[None,:]
    a=rng.uniform(-.79,.77,(n,1))
    start=sc.edge(a)+rng.normal(-.009,.032,(n,1))+.006*np.sin(a*18)-.028*gauss((a-.09)/.21)
    direction=np.where(a<.314,-1,1)
    length=rng.uniform(.065,.36,(n,1))
    az=a+direction*length*(.44*t+.56*t**2)
    lat=start+(.078+length*.61)*t+.054*np.sin(np.pi*t)
    depth=-.054+(.21+length*.87)*np.sin(t*2.27)
    p=sc.on(az,lat,depth)
    emit(p,.0047,.92)
    # A second, recessed lock crosses the shadow behind the quiff in 3/4 view.
    n=1168
    t=np.linspace(0,1,24)[None,:]
    u=rng.random((n,1))
    anchors=np.array([[-2.28,1.36,8.44],[-4.73,1.17,7.53],[-6.38,2.14,5.79],
                      [-7.24,3.66,3.81],[-7.99,4.63,1.49],[-9.02,5.5,-.43],[-10.38,6.45,-2.79]])
    p=spline(anchors,24)[None,:,:]+(u-.5)[:,:,None]*[-1.68,3.37,1.04]
    p+=rng.normal(0,.128,(n,1,3))+.084*np.sin(25*u+9*t)[...,None]
    p[:,0]=sc.on(-.31-.2*u[:,0],.946+.16*u[:,0],-.041)
    p=sc.clear(p)
    emit(p,.0093,1.06)
