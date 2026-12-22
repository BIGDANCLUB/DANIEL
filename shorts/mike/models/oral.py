"""Rounded incisor and canine crowns along two independent dental arches."""
from studio import *
def dental(w):
    crowns=Bundle()
    lum=[];bottom=[]
    def signed(q,p):return np.sign(q)*abs(q)**p
    for lower in [False,True]:
        for side in [-1,1]:
            arc=0
            for j,width in enumerate([.577,.619,.65,.68,.65] if lower else [.833,.686,.697,.65,.6]):
                width*=.947 if w.fem else 1
                a=(arc+width*.5)/2.52;arc+=width
                h=(.84 if lower else 1.06)-.068*j
                lat=np.linspace(-pi/2+.001,pi/2-.001,11)[:,None]
                phi=np.arange(20)*2*pi/20
                u=width*.497*signed(np.cos(phi),.56)*signed(np.cos(lat),.43)
                front=.326*signed(np.sin(phi),.66)*signed(np.cos(lat),.47)
                x=side*2.52*sin(a)+u*cos(a)-front*side*sin(a)
                y=(-2.09 if w.fem else -2.35)+2.52*(1-cos(a))+u*side*sin(a)+front*cos(a)
                y+=.21*lower+.11*j+.15*max(0,j-2)
                z=(-6.59 if w.fem else -6.98)+(-.055-h*.5 if lower else h*.5)+h*.5*signed(np.sin(lat),.44)+.045*j+.01*side
                z+=(-1 if lower else 1)*(.084 if j==1 else -.054 if j==2 else 0)
                teeth=np.stack(np.broadcast_arrays(x,y,z),2)+w.O
                crowns.add(teeth)
                bottom.extend([lower]*x.size)
                lum.extend([1,.79,.46,.136,.032][j]*(1-.33*lower)*(.94+.06*np.cos(lat))*np.ones_like(x))
    m=mat('Teeth','f8f3eb',.32)
    param(m,'Specular IOR Level',.19)
    nt=m.node_tree
    light=nt.nodes.new('ShaderNodeVertexColor');light.layer_name='Enamel'
    p=nt.nodes['Principled BSDF']
    nt.links.new(light.outputs[0],p.inputs[0])
    ob=crowns.create('Teeth',m)
    lum=np.asarray(lum).ravel()
    ob.data.color_attributes.new(name='Enamel',type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',np.c_[lum[:,None]*[.92,.827,.752],np.ones_like(lum)].astype('f').ravel())
    w.parts['Teeth']=ob
    w.bottom=np.array(bottom)
    # The back of the mouth is dark even when the key light is close.
    m=mat('Oral cavity','3b1018',.7)
    ball('Palate',w.O+([0,1.45,-6.82] if w.fem else [0,1.92,-7.11]),[3.02,.83,2.08] if w.fem else [3.55,1.18,3.72],m,'Head',24)
def crowns(w,key,p):
    off=np.zeros_like(p)
    if key not in ('Shout','OpenMouth','Pain','Smile','JoyTears'):return off
    b=w.bottom
    y,z={'Shout':(.75,-2.04),'OpenMouth':(.81,-1.96),'Pain':(.02,-.035),'Smile':(.14,-.65),'JoyTears':(.18,-.35)}[key]
    off[b,2]=z
    off[b,1]=y
    off[~b,2]=.011 if key=='Pain' else .067 if key=='Smile' else .014
    if key in ('Smile','JoyTears'):
        # Restore incisal width along the lower row of rings. Blend neighbouring
        # crowns along one shallow arch with a soft bevel and narrow contacts.
        q=p[~b].reshape(10,11,20,3).copy()
        rings=q.mean(2,keepdims=True)
        center=q[:,5:6].mean(2,keepdims=True)
        left=q[:,5:6]-center
        q[:,:5]=rings[:,:5]+left*np.array([.86,.97,1.005,1.015,1.01])[None,:,None,None]
        level=(-6.64 if w.fem else -7.04)+w.O[2]
        if key=='JoyTears':level+=.052
        front=level+(.064 if key=="JoyTears" else .027)*q[:,:1,:,0]**2
        new=np.array([0,.039,.124,.228,.35])[None,:,None]
        q[:,:5,:,2]=front+new
        q[:,:, :,1]+=.073 if key=='Smile' else .16
        off[~b]=q.reshape(-1,3)-p[~b]
    if key=='OpenMouth':off[~b,2]-=.157 if w.fem else .208
    if key=='Shout':off[~b,2]-=.049 if w.fem else .144
    return off
def closed_lashes(p,w,ctrl):
    # Fold each strand as a whole around its root. Varying displacement on the
    # individual tips used to draw vertical stripes across closed eyelids.
    q=p.copy()
    for section in np.split(q,2):
        roots=section[:384].reshape(64,6,3)
        tips=section[384:].reshape(58,5,4,3)
        center=roots.mean(1)
        amt=np.interp(abs(center[:,0]-w.O[0]),ctrl[:,0],ctrl[:,2]-np.linspace(-.52,-.28,10))
        d=np.c_[np.zeros_like(amt),-.105*np.ones_like(amt),-amt]
        roots+=d[:,None,:]
        delta=tips-tips[:,0:1]
        delta[:,:,:,2]*=-.58
        delta[:,:,:,1]*=1.17
        tips[:]=tips[:,0:1]+d[4:-2,None,None]+delta
    return q-p

def lid_colour(w):
    # The projected portrait contains open-eye mascara. Blend it out only
    # across the upper lid as it stretches, leaving the live lash rim.
    skin=w.skin
    x,y,z=(w.v[w.used]-w.O).T
    weight=smooth((2.01-abs(abs(x)-2.98))/.66)*smooth((1.55-z)/.65)*smooth((z+.19)/.53)*smooth((1.85-y)/1.14)
    skin.data.attributes.new('Lid','FLOAT','POINT').data.foreach_set('value',weight.astype('f'))
    nt=skin.data.materials[0].node_tree
    p=nt.nodes['Principled BSDF']
    node=nt.nodes.new;link=nt.links.new
    lid=node('ShaderNodeAttribute');lid.attribute_name='Lid'
    fac=node('ShaderNodeMath');fac.operation='MULTIPLY'
    link(lid.outputs['Fac'],fac.inputs[0])
    driver=fac.inputs[1].driver_add('default_value').driver
    for name in ('CloseEyes','Blink','Pain'):
        v=driver.variables.new();v.name=name;v.type='SINGLE_PROP'
        v.targets[0].id=skin
        v.targets[0].data_path=f'data.shape_keys.key_blocks["{name}"].value'
    driver.expression='min(1,CloseEyes+Blink+Pain)'
    mix=node('ShaderNodeMixRGB')
    link(fac.outputs[0],mix.inputs[0])
    link(p.inputs[0].links[0].from_socket,mix.inputs[1])
    mix.inputs[2].default_value=(.41,.214,.155,1)
    link(mix.outputs[0],p.inputs[0])
