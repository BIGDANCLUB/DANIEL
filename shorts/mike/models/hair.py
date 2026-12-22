"""Swept locks with parallel-transport frames, longitudinal UVs and fine tips."""
from studio import *
from mathutils.bvhtree import BVHTree
import cv2

def surface(w):
    v=w.v-w.O
    bvh=BVHTree.FromPolygons(v.tolist(),F.tolist())
    a=np.arange(96)*pi/48
    # Latitude of the hairline; notch at the temple and around the ear.
    low=np.interp(abs((a+pi)%(2*pi)-pi),[0,.31,.62,.87,1,1.16,1.3,1.45,1.8,2,2.45,pi],
                  [31,35,34,22,14,-18,-2,0,2,-19,-43,-48])
    if w.fem:low-=np.where(np.cos(a)<.45,12,0)
    b=np.linspace(np.radians(low),np.full_like(a,pi/2-.002),24)
    rays=np.stack([np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)],2)
    center=np.array([0,7.9,1.1])
    v=[]
    for d in rays.reshape(-1,3):
        p,_,_,_=bvh.ray_cast(Vector(center),Vector(d))
        v.append(np.array(p) if p is not None else center+d*8)
    p=np.array(v).reshape(rays.shape)
    for _ in range(3):p=.5*p+.25*(np.roll(p,1,1)+np.roll(p,-1,1))
    p+=rays*(.36+.42*np.sin(b).clip(0))[:,:,None]
    p[0]-=rays[0]*.45
    return p

def hairmat(w):
    rng=np.random.default_rng(31)
    x=rng.normal(size=1536)
    fiber=np.zeros((256,len(x)))
    for width,power in [(2,.16),(8,.22),(80,.17),(220,.14)]:
        a=rng.normal(size=(3,1536//width))
        fiber+=cv2.resize(a,(1536,256),interpolation=cv2.INTER_CUBIC)*power
    fiber+=x*.15
    tone=np.array([184,132,81]) if w.name=='emily' else np.array([78,49,34])
    if w.name=='npc_woman':tone=np.array([109,76,58])
    if w.name in ('npc_man','npc_a'):tone=np.array([46,36,34])
    a=np.linspace(0,1,256)[:,None]
    fiber*=.76
    fiber+=.91-.26*(a**5)
    path=TMP/(w.name+'-strand.png')
    cv2.imwrite(str(path),np.clip(fiber[:,:,None]*tone[::-1],4,250).astype('uint8'))
    m=mat('Silk',(.97,.96,.96),.55,texture=path)
    param(m,'Specular IOR Level',.145)
    param(m,'Anisotropic',.45)
    nt=m.node_tree
    bump=nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.26
    bump.inputs['Distance'].default_value=.00043
    nt.links.new(nt.nodes.get('Image Texture').outputs[0],bump.inputs['Height'])
    nt.links.new(bump.outputs[0],nt.nodes.get('Principled BSDF').inputs['Normal'])
    return m

class Groom:
    def __init__(self,w):
        self.w=w
        self.rng=np.random.default_rng(32)
        self.body=Bundle()
        self.tips=Bundle()
    def lock(self,points,width,depth=1,count=3,axis=(1,0,0),steps=26):
        rng=self.rng
        if not self.w.main:steps=13;count=0
        p=spline(points,steps)
        if self.w.name=='emily':
            x,y,z=p.T.copy()
            p[:,1]+=smooth((6-y)/6)*smooth((abs(x)-2)/3)*gauss((z+.65)/4.9)*6
            p[:,2]+=smooth((4-y)/4)*smooth((6-abs(x))/3)*gauss((z-6)/2)*.54
            p[:,0]*=1-.045*gauss((z-6)/5)
            p[:,2]-=smooth((z-6)/5)*.57
            p[:,1]-=.27*gauss((z-6.5)/1.5)*smooth((4-abs(x))/1.75)
            p[:,0]-=.5*smooth((5-y)/4)*gauss((z-8)/2)
            p[:,1]+=.95*gauss((z-9)/2)*smooth((2-y)/3)
        if self.w.name=='mike':
            x,y,z=p.T.copy()
            p[:,1]-=1.58*smooth((y-10)/4)*smooth((-z-3)/4)
            p[:,0]*=1-.065*smooth((y-10)/4)*smooth((-z-3)/4)

        t=np.linspace(0,1,len(p))
        tangent=norm(np.gradient(p,axis=0))
        u=[norm(np.cross(tangent[0],np.cross(axis,tangent[0])))]
        for d in tangent[1:]:u.append(norm(u[-1]-np.dot(d,u[-1])*d))
        u=np.array(u)
        b=np.cross(tangent,u)
        k=rng.uniform(-.33,.33)+np.sin(7*t+rng.uniform(0,6))*.27
        u,b=(np.cos(k)[:,None]*u+np.sin(k)[:,None]*b,np.cos(k)[:,None]*b-np.sin(k)[:,None]*u)
        taper=.015+.985*(smooth(t/.18)*smooth((1-t)/.34))**.42
        r=width*taper
        n=10 if self.w.main else 7
        a=np.linspace(0,2*pi,n)[None,:,None]
        hull=p[:,None,:]+r[:,None,None]*(np.cos(a)*u[:,None,:]+np.sin(a)*b[:,None,:]*depth)
        uv=np.stack(np.broadcast_arrays(rng.random()+np.linspace(0,width*.46,n),.98-.96*t[:,None]),2)
        self.body.add(hull+self.w.O,uv,False)
        for j in range(count):
            a=rng.uniform(0,2*pi)+.24*np.sin(5*t+rng.random()*4)
            dist=r+rng.uniform(.024,.27)+(.08 if self.w.fem else .025)*np.sin(12*t+j)
            strand=p+dist[:,None]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*b*depth)
            strand+=t[:,None]**5*rng.normal(size=3)*width*.4
            edge=rng.uniform(.009,.024)*taper[:,None]*u
            self.tips.add(np.stack((strand-edge,strand+edge),1)+self.w.O,wrap=False)
    def finish(self):
        pigment(self.w,self.body.create('Locks',hairmat(self.w)))
        if self.tips.size:self.tips.create('Silk threads',mat('Tips','edc989' if self.w.fem else '946447',.41))
def short(g):
    rng=g.rng
    for s in [-1,1]:
        for j in range(24):
            t=j/23
            p=np.array([[6.7-1.8*t,4.7-4*t,-2.7+8*t],[7.3-.7*t,4-1.7*t,1+6*t],
                 [7.83-.1*t,6.5,1.5+6.2*t],[8.1-.2*t,9,1.75+5.6*t],
                 [7.62,12.5,.3+6*t],[6.2,15.2,-2.2+6*t],[4.1,17,-5.8+6*t],[1,17.9,-7+6*t]])
            p[:,0]*=s
            p+=rng.normal(size=p.shape)*.145
            g.lock(p,.43+.37*t,.76,4,(0,0,1),22)
        for j in range(15):
            t=j/14
            x=6.4*t
            p=[[s*x,12,6],[s*(x+1),15-t*1.5,6],[s*(x+.2),17.6-3*t*t,3.9],
               [s*x,18.4-2.4*t*t,0],[s*(x-.3),17.7-2.8*t*t,-3.8],[s*(x-.5),15-3*t*t,-7.4+t*1.2]]
            g.lock(p,.82,.88,2,steps=18)
        for j in range(12):
            t=j/11
            p=np.array([[6,2.2,3+3*t],[7.1,3.4,4+3*t],[7.3,6,6+2*t],[6.4,10,8.3],[5.8,12,6.6],[6,15,4]])+rng.normal(size=(6,3))*.26
            p[:,0]*=s
            g.lock(p,.94,.93,2,(0,0,1),17)
        for j in range(12):
            t=j/11
            p=np.array([[7.1,6,-.6+t],[7.8,9,1.4+t],[7.37,12.5,.2+t*2],[6.4,14,-2.7+t*3],[5.7-t*2,15.3,-5],[4.8-t,15.6,-6.9]])+rng.normal(size=(6,3))*.26
            p[:,0]*=s
            g.lock(p,.78,.82,1,(0,0,1),16)
    for j in range(46):
        t=2*j/45-1
        x=t*6
        k=t*t
        h=.6*sin(t*5)+.16*cos(t*11)
        p=np.array([[x,-.25+2.7*k,5.9-.5*k],[x+.72,-1.7+3*k,7.7-k+h*.36],
            [x+.33,-.65+3*k,10.05-2.6*k+h*.65],[x-.91,2.8+2*k,11.18-2.4*k+h*.65],
            [x*1.07-.53,6.6,11.22-2.85*k],[x*1.18+.22,9.8,11.09-3.2*k],
            [x*1.14,13.4-k,9.8-3*k],[x,16.1-1.5*k,7.2-2.5*k],
            [x*.93,17.8-k*2.3,3.4-2*k],[x*.88,17.7-k*2,-1.5-k]])
        p+=rng.normal(size=p.shape)*.16
        g.lock(p,rng.uniform(.51,.99),.92,5,steps=32)

def long(g):
    rng=g.rng
    # Fan from the part over the crown. Vary phase and length across the back.
    for s in (1,-1):
        for j in range(29):
            t=j/28
            f=sin(t*pi*.5);c=cos(t*pi*.5)
            x=9*c
            y=7+10*f
            phase=t*3+s
            p=[[2,1+t*9,7.7+2*f],[2+s*2,1+t*10,10.8+1.1*f],
               [2+s*5*c,2+11*f,10.55+1.1*f],[s*(8*c+1),4+11*f,7.8+1.85*f],
               [s*10*c,6+11*f,3.6+1.6*f],[s*(x+1.2),y+1,-.4],[s*x,y+1,-5.3]]
            for i in range(1,8):
                k=i*1.73+phase
                p.append([s*(x+1.7*sin(k)+.34*i-1.2*f),y+1.2*cos(k)+i*.55*f,-5.3-i*(3.65+.42*sin(phase*2))])
            p=np.array(p)+rng.normal(size=(len(p),3))*.35
            p[-1,2]+=rng.normal()*1.75
            g.lock(p,rng.uniform(1.42,2.32),.76,4,(0,1,0),45)
        for j in range(15):
            t=j/14
            p=np.array([[2+s*2.2*t,-.68+t*2,6.25],[2+s*2.8,-.92+t*2,7.6],[2+s*4.7,0+t*3,8.4],[s*7.1,2+t*4,6],
                        [s*8.5,4+t*5,2.8],[s*9,4+t*5,-1],[s*9,5+t*5,-5],[s*8,6+t*5,-10],
                        [s*9.5,9+t*5,-15],[s*11,10+t*6,-20]])+rng.normal(size=(10,3))*.31
            g.lock(p,1.12,.91,2,(0,1,0),29)
    for t in np.linspace(0,1,15):
        x=2.4-6*t
        p=np.array([[x,-.47+t*.25,5.35],[x+.55,-1.85,7.68],[x+.47,-2.1,8.8],[x-1,-1.6,10.1],[x-2,.45,10],[x-3.5,2,8.5],[x-4,4,5.7]])
        p+=rng.normal(size=p.shape)*.09
        g.lock(p,.52,.83,2,(1,0,0),30)
    # Forelock on her right sweeps across the temple onto the bodice.
    for s in [-1,1]:
        for j in range(16 if s==-1 else 10):
            a=j/(15 if s==-1 else 9)
            if s<0:
                p=[[2,-1.13+a*5,6.13+a*2],[.8,-2.9+a*5,9.65+a*1.4],[-2,-3+a*5,9.7+a*2],
                   [-4.75-a,-2.3+a*5,7.3+a*1.9],[-5.85-a*2,-2.3+a*5,3.2+a*2],
                   [-7.75-a*2,-2.1+a*5,.1+a*1.8],[-10-a*1.3,-.3+a*4,-2.4+a],
                   [-10.1-a*1.4,1+a*4,-5],[-8.45-a*2,.9+a*4,-9],[-9-a*1.4,.45+a*3,-12.7],
                   [-11.4-a,-.45+a*2,-15.7],[-11.8-a,-1+a*1.4,-18.1],[-9.6-a,-3+a,-22],
                   [-10.2-a,-5.9,-24],[-12.8-a,-9,-27.2],[-11-a,-11.6,-31],[-9-a,-12.4,-34]]
            else:
                p=[[2+a,-1.05+a*5,6.25],[4,-1+a*5,8.9],[6.6,1+a*4,7.2],[8.2,1.4+a*4,3.5],
                   [10.2,2+a*4,0],[10.65,3+a*4,-3],[9,4+a*4,-7],[8.7,6+a*4,-11],
                   [10.2,7+a*4,-15],[12.4,8+a*5,-19],[12,12+a*4,-23],[10,13+a*5,-26]]
            p=np.array(p)+rng.normal(size=(len(p),3))*.27
            p[:,0]+=rng.uniform(-.58,.58)
            p[-3:,2]+=rng.uniform(-1.6,1.8)
            g.lock(p,rng.uniform(.97,1.53),.8,6,(0,1,0),57)
def make(w):
    cap=surface(w)
    pigment(w,grid('Roots',cap+w.O,mat('Roots','805335' if w.fem else '33231e',.58)))
    g=Groom(w)
    if w.name=='emily':long(g)
    else:short(g)
    if w.name=='emily':
        # Fine radial roots blend the broad forelock into the forehead.
        for x in np.linspace(-3.9,2.6,54):
            y=-1.43+.025*x*x
            z=6.38-.06*x+.12*sin(2*x)
            p=np.array([[x,y+.37,z-.14],[x+.21,y-.38,z+.56],[x+.31,y-.67,z+1.55],
                 [x-.17,y-.49,z+2.42],[x-1,y+.27,z+3.08],[x-2,y+1,z+3.4]])
            p+=g.rng.normal(size=p.shape)*.055
            g.lock(p,.196,.75,1,(1,0,0),13)
    if w.name=='mike':
        for x in np.linspace(-5,5,16):
            y=17.2-.088*x*x
            g.lock([[x,y,2],[x,y+.31,-1],[x,y-.2,-3.2],[x,y-1.32,-5.7],[x*.87,y-2.5,-7.3]],.96,.85,1,steps=13)
    g.finish()

def pigment(w,o):
    """Feather painted highlights into the fibre texture in two object-space projections."""
    from bake import proj
    masks={
      'mike':[[(418,428),(418,317),(456,213),(518,191),(638,193),(765,185),(800,218),(843,333),(852,423),(852,700),(405,700)],
              [(600,980),(615,503),(604,383),(515,339),(462,367),(451,490),(506,548),(613,558),(620,493),(665,392),(701,260),(781,184),(908,170),(996,189),(1100,828)]],
      'emily':[[(415,513),(403,488),(506,380),(541,217),(580,179),(670,162),(765,178),(810,263),(842,391),(883,470),(852,562),(810,657),(800,760),(880,816),(998,970),(890,1230),(369,1250),(539,800),(483,702)],
               [(373,495),(569,463),(716,402),(771,306),(802,167),(927,163),(1055,664),(1048,1091),(524,1143),(503,892),(619,634),(445,565)]]}
    if not w.main:return
    m=o.data.materials[0];nt=m.node_tree
    p=nt.nodes.get('Principled BSDF')
    pos=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',pos)
    pos=pos.reshape(-1,3)*100-w.O
    idx=np.empty(len(o.data.loops),np.int32);o.data.loops.foreach_get('vertex_index',idx)
    for j,angle in enumerate(('front','side')):
        path=TMP/(w.name+angle+'hair.png')
        if not path.exists():
            img=cv2.imread(str(ROOT/'turn'/f'{w.name}_face_{angle}.png'))
            mask=(np.ptp(img,axis=2)>(21 if w.fem else 9)).astype('uint8')
            if not w.fem:mask|=(img[:,:,2]<145).astype('uint8')
            cv2.fillPoly(mask,[np.array(masks[w.name][j],np.int32)],0)
            mask[1060 if w.fem else 630:]=0
            if not w.fem and j:mask[378:560,480:605]=0
            fade=cv2.GaussianBlur(cv2.erode(mask,np.ones((6,6),'uint8')).astype('f'),(0,0),9)
            cv2.imwrite(str(path),np.dstack([img,(fade*230).astype(np.uint8)]))
        uv=pos.copy()
        if j:uv[:,0]=-abs(uv[:,0])
        xy=proj(uv,w.cams[2*j])/1254
        xy[:,1]=1-xy[:,1]
        layer=o.data.uv_layers.new(name=angle)
        layer.data.foreach_set('uv',xy[idx].astype('f').ravel())
        src=nt.nodes.new('ShaderNodeUVMap');src.uv_map=angle
        t=nt.nodes.new('ShaderNodeTexImage')
        t.image=bpy.data.images.load(str(path),check_existing=True);t.extension='CLIP'
        nt.links.new(src.outputs[0],t.inputs[0])
        mask=smooth((pos[:,1]-1)/6) if j else smooth((12-pos[:,1])/6)
        mask*=.84 if not w.fem else .78
        attr=o.data.attributes.new('Feather'+angle,'FLOAT','POINT')
        attr.data.foreach_set('value',mask.astype('f'))
        a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name=attr.name
        mult=nt.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY'
        nt.links.new(a.outputs['Fac'],mult.inputs[0])
        nt.links.new(t.outputs[1],mult.inputs[1])
        mix=nt.nodes.new('ShaderNodeMixRGB')
        nt.links.new(mult.outputs[0],mix.inputs[0])
        if p.inputs[0].is_linked:nt.links.new(p.inputs[0].links[0].from_socket,mix.inputs[1])
        else:mix.inputs[1].default_value=p.inputs[0].default_value
        nt.links.new(t.outputs[0],mix.inputs[2])
        nt.links.new(mix.outputs[0],p.inputs[0])
