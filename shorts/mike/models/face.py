from studio import *
def features(w):
    v=w.v
    fem=w.fem
    if w.main:
        mix(v,{'head/head-oval':.24 if fem else 0,'head/head-square':0 if fem else .35,
          'chin/chin-width-incr':0 if fem else .26,'chin/chin-prominent-incr':.14 if fem else .34,
          'cheek/*-cheek-bones-incr':.32,'cheek/*-cheek-volume-incr':.15 if fem else 0,
          'eyes/*-eye-scale-incr':.39 if fem else .14,'eyes/*-eye-corner2-up':.18,
          'nose/nose-scale-horiz-decr':.27 if fem else .07,'nose/nose-point-up':.17 if fem else 0,
          'nose/nose-scale-vert-decr':.16 if fem else 0,'nose/nose-greek-incr':.15,
          'mouth/mouth-scale-horiz-incr':.12 if fem else .23,'mouth/mouth-angles-up':.28,
          'mouth/mouth-upperlip-volume-incr':.36 if fem else .09,
          'mouth/mouth-lowerlip-volume-incr':.31 if fem else .06,
          'eyebrows/eyebrows-angle-up':.21})
        x,y,z=v.T.copy()
        d=z-w.eye[2]; r=abs(x)
        front=smooth((-y-6)/6)
        if fem:
            v[:,0]*=1-.08*gauss((d+8)/4)
            v[:,1]+=.58*gauss(x/2)*gauss((d+2)/3.5)*front
            v[:,2]-=.24*gauss((d+4)/2)*gauss(x/2)*front
            v[:,1]-=.38*gauss((d+9)/2)*front
        else:
            v[:,2]+=.54*gauss((d+7)/3)*front
            v[:,1]-=.22*gauss((d+8)/3)*front
        v[:,2]+=gauss((d+10)/5)*front*(.34 if fem else .69)
        v[:,1]-=.36*gauss((r-4.5)/2.6)*gauss((d+2.3)/2.1)*front
        v[:,1]+=.19*gauss((r-3)/1.65)*gauss(d/1.1)*front
        v[:,0]*=1+.07*gauss((d+6)/2.4)*front*gauss(r/4.2)
        v[:,2]+=(.31 if fem else .21)*gauss((r-2.65)/1.25)*gauss((d+(6 if fem else 7))/1.8)*front
        v[:,2]+=(.08 if fem else .1)*gauss((r-3.25)/1.45)*gauss((d-.35)/.5)*front
    w.eye=loc(v,'helper-l-eye')
    w.tree=cKDTree(v[:N])
def skin(w,keep=None):
    v=w.v[:N]
    shade='middleage' if w.name in ('npc_man','npc_woman') else 'young'
    sex='female' if w.fem else 'male'
    path=next((MH/f'skins/{shade}_caucasian_{sex}').glob('*.png'))
    m=mat('Complexion',(.75,.62,.55) if not w.fem else (1,.77,.66),.5,texture=path,bump=.15)
    param(m,'Subsurface Weight',.06)
    param(m,'Subsurface Scale',.003)
    if keep is None:keep=v[F,2].mean(1)>w.eye[2]-17
    used,f=np.unique(F[keep],return_inverse=True)
    o=geo('Skin',v[used],f.reshape(-1,4),m,UV.reshape(-1,4,2)[keep],2 if w.main else 1,w.w[used])
    complexion(w,o,m,used)
    w.skin=o;w.used=used
    return o
def details(w):
    v=w.v
    fem=w.fem
    for path,label,c in [('eyebrows/eyebrow00'+('3' if fem else '9'),'Brows','674029' if fem else '321f19'),
                          ('eyelashes/eyelashes0'+'1','Lashes','261414'),
                          ('teeth/teeth_base','Teeth','fffffa'),('tongue/tongue01','Tongue','a44746')]:
        a,f,uv=proxy(v,path)
        if label=='Brows':a[:,1]-=.08
        m=mat(label,c,.5,texture=next((MH/path).glob('*.png')),cut=label in ('Brows','Lashes'))
        geo(label,a,f,m,uv,1 if w.main else 0)
    a,f,uv=proxy(v,'eyes/high-poly')
    m=mat('Iris',(.97,.96,.92),.24,texture=MH/('eyes/materials/green_eye.png' if fem else 'eyes/materials/blue_eye.png'))
    nt=m.node_tree
    p=nt.nodes.get('Principled BSDF')
    nt.links.new(p.inputs['Base Color'].links[0].from_socket,p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value=.095
    glass=mat('Tear film','ffffff',.09)
    nt=glass.node_tree
    p=nt.nodes.get('Principled BSDF')
    p.inputs['Transmission Weight'].default_value=1
    p.inputs['IOR'].default_value=1.04
    mix=nt.nodes.new('ShaderNodeMixShader')
    glossy=nt.nodes.new('ShaderNodeBsdfAnisotropic')
    glossy.inputs['Roughness'].default_value=.09
    mix.inputs[0].default_value=.055
    nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
    nt.links.new(glossy.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])
    f=np.array(f);uv=uv.reshape(-1,4,2)
    outer=(uv[:,:,0].mean(1)>.825)&(uv[:,:,1].mean(1)<.18)
    for sel,label,shader in [(outer,'Cornea',glass),(~outer,'Eyes',m)]:
        ix,fi=np.unique(f[sel],return_inverse=True)
        q=a[ix].copy()
        q[:,2]-=.085 if fem else .21
        q[:,0]-=.073*np.sign(q[:,0])
        q[:,1]+=.12
        o=geo(label,q,fi.reshape(-1,4),shader,uv[sel],1,None)
        for side,s in [('Left',1),('Right',-1)]:
            o.vertex_groups.new(name=side+'Eye').add(np.where(q[:,0]*s>0)[0].tolist(),1,'REPLACE')

def field(o,name,a):
    attr=o.data.attributes.new(name,'FLOAT','POINT')
    attr.data.foreach_set('value',np.array(a,'f'))
    nt=o.data.materials[0].node_tree
    at=nt.nodes.new('ShaderNodeAttribute')
    at.attribute_name=name
    return at.outputs['Fac']
def tint(m,mask,c):
    nt=m.node_tree
    p=nt.nodes.get('Principled BSDF')
    a=nt.nodes.new('ShaderNodeMixRGB')
    a.blend_type='MULTIPLY'
    a.inputs[2].default_value=(*c,1)
    nt.links.new(mask,a.inputs[0])
    nt.links.new(p.inputs[0].links[0].from_socket,a.inputs[1])
    nt.links.new(a.outputs[0],p.inputs[0])
def complexion(w,o,m,ix):
    x,y,z=w.v[ix].T
    r=abs(x); d=z-w.eye[2]; fem=w.fem
    front=smooth((-y-7)/5)
    lip=(d+(6.12 if fem else 6.61)-.19*gauss((r-2.6)/1.3))
    a=smooth((1.32-.22*r-abs(lip))/.32)*smooth((2.9-r)/.65)*front
    tint(m,field(o,'Lips',a),(1.03,.34,.46) if fem else (.9,.76,.75))
    cheek=gauss((d+2.5)/2.4)*gauss((r-5)/2)*front
    tint(m,field(o,'Blush',cheek),(1.15,.63,.63) if fem else (1,.86,.8))
    nt=m.node_tree
    p=nt.nodes.get('Principled BSDF')
    sheen=.54-a*.23-.11*front*(gauss((d-3)/2)+gauss(x/1.4)*gauss((d+2)/2))
    nt.links.new(field(o,'Sheen',sheen),p.inputs['Roughness'])
    if w.name=='mike':
        beard=smooth((-d-5.2+1.6*gauss((r-6)/1.7)+1.5*gauss(r/2))/1.7)*smooth((d+13.8)/2)*smooth((-y-2)/4)*(1-a)
        noise=nt.nodes.get('Noise Texture')
        ramp=nt.nodes.new('ShaderNodeValToRGB')
        for e,t,c in zip(ramp.color_ramp.elements,[.43,.57],[.18,.86]):
            e.position=t;e.color=(c,c,c,1)
        nt.links.new(noise.outputs[0],ramp.inputs[0])
        mult=nt.nodes.new('ShaderNodeMath')
        mult.operation='MULTIPLY'
        nt.links.new(field(o,'Beard',beard),mult.inputs[0])
        nt.links.new(ramp.outputs[0],mult.inputs[1])
        tint(m,mult.outputs[0],(.07,.115,.17))
