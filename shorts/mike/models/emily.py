"""Wrap dress, pendant and low pumps."""
from tailor import *
def skirt(w,m):
    dims=np.array([[55,18.2,11.4,-5.9],[66,19,11.6,-5.6],[80,21.22,12.81,-3.55],[88,21.2,13.47,-1.82],[95,18.8,13.63,-2.98],[100,17.24,12.8,-4.8],[107,14.29,10.84,-6.51],[113.5,13.44,11.24,-6.59]])
    shape=CubicSpline(dims[:,0],dims[:,1:],axis=0)
    def panel(t,z,extra=0):
        a,b,c=shape(z).transpose(2,0,1)
        x=np.sin(t)*a
        ang=np.arctan2(113-z,np.maximum(.1,12-x))
        wave=np.sin(23*ang+.065*x+.002*(z-113)**2)
        fold=(.5*wave+.17*np.sin(39*ang))*gauss((z-110)/18)*smooth(np.cos(t)*1.66)
        s=smooth((112-z)/49)
        phase=10*t+.4*np.sin(3*t)+.019*(z-74)
        fold+=s*(.72*np.sin(phase)+.29*np.sin(2*phase+.7)+.23*np.sin(14*t+.04*z))+extra
        fold*=1-.77*smooth((z-106)/5)
        return ellipse(t,a+fold,b+fold,c,z)
    t,z=np.meshgrid(np.linspace(-pi,pi,97)[:-1],np.linspace(55.4,113.5,64))
    def skirt_weights(q):
        p=q.reshape(-1,3)
        v=w.near(p,12)
        f=smooth((94-p[:,2])/14)
        u=smooth((p[:,0]+8)/16)
        v*=1-f[:,None]
        for name,k in [('RightUpLeg',1-u),('LeftUpLeg',u)]:v[:,list(weights).index(name)]+=f*k
        return v
    def sew(name,q,wrap):
        solid(grid(name,q,m,wrap,bind=skirt_weights(q)),.16)
        for a in ([q[0]] if wrap else [q[0],q[:,-1]]):
            v=sweep(a,.125,6)
            grid('Blind hem',v,m,bind=skirt_weights(v))
    sew('Skirt',panel(t,z),True)
    u,v=np.meshgrid(np.linspace(0,1,55),np.linspace(0,1,62))
    z=55.28+v*57.97+5.32*u**5*(1-v)
    t=-1.76+u*(1.65+1.13*np.sqrt(v+.001))
    sew('Overlap',panel(t,z,.24+.22*u**7),False)
    p=rings([[0,-6.5,108,14.61,11.95],[0,-6.5,109,14.35,11.84],[0,-6.42,111,14.23,11.92],[0,-6.47,112.5,13.96,11.81],[0,-6.5,113.8,13.9,11.94]],80)
    solid(grid('Sash',p,m,bind=w.near(p)),.22)
    c=np.array([11.9,-13.15,111.53])
    ball('Knot',c,[2.66,2.17,2.38],m,'Spine')
    for d in [-1,1]:
        a,b=np.meshgrid(np.linspace(-1,1,12),np.linspace(0,1,32))
        v=np.stack([3.31*b+d*(2.3*b+.51*np.sin(7*b))+a*(2.38+.52*np.sin(6*b)),-1.72-1.78*np.sin(2.51*b)+.48*np.sin(5*a+.64*b),-(24-4*d)*b+2*a*b],-1)+c
        solid(grid('Ribbon',v,m,False,bind=w.near(v,9)),.17)
        line=spline([c,c+[d*2.38,-1,-3],c+[d*3.7,-1.32,-8.11],c+[d*1.78,-.7,-7.61],c],26)
        seam(w,line,.91,m,'Bow','Spine')
def necklace(w):
    gold=mat('Gold','f2ba61',.22,.78)
    param(gold,'Emission Color',(.18,.099,.018,1))
    param(gold,'Emission Strength',.43)
    front=surface(w.v,F.tolist())
    x=np.linspace(-6.1,6.1,54)
    z=138.68+.71*np.abs(x)
    q=front(x,z,off=.33)
    seam(w,q,.093,gold,'Chain')
    p=q[27]+[0,-1.29,-1.04]
    a=np.linspace(0,2*pi,42)
    seam(w,p+np.stack([np.sin(a),np.zeros_like(a),np.cos(a)],1),.178,gold,'Pendant')
    ball('Citrine',p,[.72,.39,.72],mat('Gem','ffd483',.16,.17),'Spine2')
def shoes(w):
    leather=mat('Champagne','dfb894',.29)
    sole=mat('Sole','997058',.43)
    for side in ['RightFoot','LeftFoot']:
        x,y,_=joint(w.v,side)
        p=rings([[x,y-5,.24,4.11,11.88],[x,y-5.33,.7,4.54,12.52],[x,y-5.31,2.8,4.82,12.31],[x,y-5.18,4.8,4.42,11.73],[x,y-4.69,5.6,4,10.02]])
        p[:,:,2]+=smooth((p[:,:,1]+16)/17)*4.83
        solid(grid('Court shoe',p,leather,sub=1,bind=side),.35)
        p=rings([[x,y+3,0,1.23,1.24],[x,y+3,.7,1.42,1.41],[x,y+3,4.6,2.02,2.35],[x,y+2,5.64,3.74,4.13]])
        grid('Heel',p,leather,bind=side)
        ball('Heel tap',[x,y+3,.24],[1.47,1.54,.24],sole,side)
        ball('Fore sole',[x,y-13.2,.65],[3.86,4.9,.65],sole,side)
        ball('Vamp',[x,y-12.5,3.45],[4.18,5.44,2.18],leather,side,28)

        # Domed instep fills the opening of the pump.
        ball('Instep',[x,y-4.35,6.46],[3.57,8.51,3.48],mat('Instep skin','c89276',.58),side,24,basis=rotation(np.array([0.,-1,0]),np.array([0.,-1,-.36])).T)
def outfit(w):
    m=textile('Scarlet crepe','93091c')
    param(m,'Roughness',.84)
    param(m,'Specular IOR Level',.14)
    param(m,'Sheen Weight',.062)
    nt=m.node_tree;wire=nt.links.new
    bump=nt.nodes['Principled BSDF'].inputs['Normal'].links[0].from_node
    weave=nt.nodes.new('ShaderNodeMath');weave.operation='MULTIPLY'
    for i,axis in enumerate('XZ'):
        yarn=nt.nodes.new('ShaderNodeTexWave')
        yarn.bands_direction=axis
        yarn.inputs['Scale'].default_value=812+i*57
        yarn.inputs['Distortion'].default_value=.48
        wire(nt.nodes['Texture Coordinate'].outputs['Object'],yarn.inputs[0])
        wire(yarn.outputs[0],weave.inputs[i])
    grain=nt.nodes.new('ShaderNodeMixRGB')
    grain.inputs[0].default_value=.66
    wire(bump.inputs['Height'].links[0].from_socket,grain.inputs[1])
    wire(weave.outputs[0],grain.inputs[2])
    wire(grain.outputs[0],bump.inputs['Height'])
    bump.inputs['Distance'].default_value=.00021
    shirt,_=foundation(w,m,m)
    x=np.linspace(.5,11.55,38)
    p=shirt(x,130.52-1.48*x,off=.11)
    seam(w,p,.231,m,'Wrap binding')
    skirt(w,m)
    necklace(w)
    shoes(w)

def tear(w):
    wet=mat('Tear film','90b5bd',.072)
    param(wet,'IOR',1.333)
    param(wet,'Coat Weight',.86)
    param(wet,'Coat Roughness',.046)
    nt=wet.node_tree
    out=nt.nodes.get('Material Output')
    mix=nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=.58
    nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
    nt.links.new(nt.nodes['Principled BSDF'].outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],out.inputs[0])
    z=w.O[2]-1.16
    x=4.27
    p=surface(w.v,F.tolist())(x,z,off=.115)
    ball('Tear',p,[.192,.164,.37],wet,n=20)
    gleam=mat('Reflection','fcfcf7',.13)
    param(gleam,'Emission Color',(1.,.94,.88,1.))
    param(gleam,'Emission Strength',1.21)
    ball('Tear shine',p+[.109,-.136,.133],[.06,.054,.093],gleam)

def tear_control(w):
    w.rig['Tear']=False
    for ob in w.rig.children:
        if ob.name.startswith('Tear'):
            for key in ('hide_render','hide_viewport'):
                d=ob.driver_add(key).driver
                v=d.variables.new();v.name='tear';v.type='SINGLE_PROP'
                v.targets[0].id=w.rig;v.targets[0].data_path='["Tear"]'
                d.expression='1-tear'

def wet_eyes(w):
    """Expose the moist lower lash line as JoyTears rises, independently of Tear."""
    material=w.parts['Waterline'].data.materials[0]
    p=material.node_tree.nodes['Principled BSDF']
    for socket,fn in [('Coat Weight','joy'),('Roughness','.23-.17*joy'),('Emission Strength','.6*joy')]:
        d=p.inputs[socket].driver_add('default_value').driver
        v=d.variables.new();v.name='joy';v.type='SINGLE_PROP'
        v.targets[0].id=w.skin
        v.targets[0].data_path='data.shape_keys.key_blocks["JoyTears"].value'
        d.expression=fn
    param(material,'Coat Roughness',.062)
    param(material,'Emission Color',(.52,.47,.41,1))
