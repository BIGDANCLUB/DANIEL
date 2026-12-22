from studio import *
from bake import lo,span,readfit,axes,proj,iris,views
def features(w):
    if w.main:
        w.v,w.O,w.cams=readfit(w.name)
        w.tree=cKDTree(w.v[:N])
    else:w.O=w.eye*[0,1,1]
    if w.name=='emily':
        x,y,z=(w.v-w.O).T
        w.v[:,2]+=.20*gauss((abs(x)-2.54)/1.08)*gauss((z+6.2)/1.28)*smooth((1-y)/1.2)
        w.tree=cKDTree(w.v[:N])
    w.eye=loc(w.v,'helper-l-eye')
    w.parts={}
    w.pivots={}
def portrait(w,cam,k):
    c=w.cams[k]
    r=axes(c)
    cam.data.type='PERSP'
    cam.data.lens=c[2]*c[-1]*36/1254
    cam.data.shift_x=(627-c[0])/1254
    cam.data.shift_y=(c[1]-627)/1254
    cam.location=(w.O-r[2]*c[-1])*.01
    cam.rotation_euler=Matrix((r*[ [1],[-1],[-1]]).T).to_euler()
def skin(w,keep=None):
    v=w.v[:N]
    shade='middleage' if w.name in ('npc_man','npc_woman') else 'young'
    sex='female' if w.fem else 'male'
    path=next((MH/f'skins/{shade}_caucasian_{sex}').glob('*.png'))
    m=mat('Complexion',(.64,.585,.56) if not w.fem else (.78,.73,.65),.51,texture=path,bump=.41)
    param(m,'Subsurface Weight',.055)
    param(m,'Subsurface Scale',.0022)
    param(m,'Subsurface Radius',(1,.66,.47))
    if keep is None:keep=v[F,2].mean(1)>w.eye[2]-21
    used,f=np.unique(F[keep],return_inverse=True)
    uv=UV.reshape(-1,4,2)[keep]
    o=geo('Skin',v[used],f.reshape(-1,4),m,uv,1,w.w[used])
    w.skin=o;w.used=used
    if not w.main:
        if w.name=='npc_a':
            m.node_tree.nodes['Principled BSDF'].inputs[0].links[0].from_node.inputs[2].default_value=(.194,.095,.067,1)
        if w.fem:
            x,y,z=(v[used]-w.O).T
            lips=gauss((x/2.62)**4)*gauss((z+6.2)/.68)*smooth((2-y)/1.55)
            blush=gauss((abs(x)-4.3)/2.1)*gauss((z+2.6)/1.16)*smooth((4-y)/1.6)
            color=1-lips[:,None]*[.13,.64,.5]-blush[:,None]*[.015,.167,.128]
            if w.name=='npc_woman':
                lines=gauss((abs(x)-(1.95-.44*(z+4.55)))/.19)*gauss((z+5.8)/1.75)*smooth((2-y)/2)
                color-=lines[:,None]*.21
            attr=o.data.color_attributes.new(name='Rouge',type='FLOAT_COLOR',domain='POINT')
            attr.data.foreach_set('color',np.c_[color,np.ones(len(color))].astype('f').ravel())
            nt=m.node_tree
            bs=nt.nodes['Principled BSDF']
            tint=nt.nodes.new('ShaderNodeVertexColor');tint.layer_name='Rouge'
            mul=nt.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1
            nt.links.new(bs.inputs[0].links[0].from_socket,mul.inputs[1])
            nt.links.new(tint.outputs[0],mul.inputs[2]);nt.links.new(mul.outputs[0],bs.inputs[0])
        return o
    u=o.data.uv_layers.new(name='Portrait')
    u.data.foreach_set('uv',np.array((uv-lo)/span,'f').ravel())
    nt=m.node_tree
    p=nt.nodes.get('Principled BSDF')
    t=nt.nodes.new('ShaderNodeTexImage')
    t.extension='CLIP'
    t.image=bpy.data.images.load(str(TMP/(w.name+'-skin.png')))
    src=nt.nodes.new('ShaderNodeUVMap')
    src.uv_map='Portrait'
    nt.links.new(src.outputs[0],t.inputs[0])
    mix=nt.nodes.new('ShaderNodeMixRGB')
    nt.links.new(t.outputs[1],mix.inputs[0])
    nt.links.new(p.inputs[0].links[0].from_socket,mix.inputs[1])
    nt.links.new(t.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],p.inputs[0])
    x,y,z=(v[used]-w.O).T
    tone=nt.nodes.new('ShaderNodeMixRGB')
    tone.blend_type='MULTIPLY'
    tone.inputs[0].default_value=1
    import tone as calibration
    coord=proj(v[used]-w.O,w.cams[0])
    adjust=calibration.field(w.name,coord)
    base=[1.01,.995,.96] if w.fem else [.88,.905,.89]
    tint=base*(1+(adjust-1)*smooth((14-y[:,None])/8))
    pigment=o.data.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT')
    pigment.data.foreach_set('color',np.c_[tint,np.ones(len(x))].astype('f').ravel())
    at=nt.nodes.new('ShaderNodeVertexColor');at.layer_name='Pigment'
    nt.links.new(at.outputs[0],tone.inputs[2])
    nt.links.new(mix.outputs[0],tone.inputs[1])
    desat=nt.nodes.new('ShaderNodeHueSaturation')
    desat.inputs['Saturation'].default_value=.934
    nt.links.new(tone.outputs[0],desat.inputs['Color'])
    noise=nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=690
    noise.inputs['Detail'].default_value=2
    nt.links.new(nt.nodes.get('Texture Coordinate').outputs['Object'],noise.inputs[0])
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.208
    ramp.color_ramp.elements[0].color=(.56,.43,.39,1)
    ramp.color_ramp.elements[1].position=.37
    nt.links.new(noise.outputs[0],ramp.inputs[0])
    flecks=nt.nodes.new('ShaderNodeMixRGB');flecks.blend_type='MULTIPLY'
    flecks.inputs[0].default_value=.62
    nt.links.new(ramp.outputs[0],flecks.inputs[2])
    nt.links.new(desat.outputs[0],flecks.inputs[1])
    nt.links.new(flecks.outputs[0],p.inputs[0])
    # Tint the lip seam with reflected colour. Keep the throat dark.
    lip=gauss((z+(6.18 if w.fem else 6.58))/.48)*smooth((3.26-abs(x))/.57)*smooth((1.26-y)/1.35)
    o.data.attributes.new('Vermilion','FLOAT','POINT').data.foreach_set('value',lip.astype('f'))
    at=nt.nodes.new('ShaderNodeAttribute');at.attribute_name='Vermilion'
    p.inputs['Emission Color'].default_value=(.144,.048,.032,1)
    nt.links.new(at.outputs['Fac'],p.inputs['Emission Strength'])
    shine=.54-.16*gauss(x/2.1)*gauss((z+6.6)/1.1)*smooth(-y)-.20*gauss(x/1.25)*gauss((z+3)/2)-.07*gauss((z-4)/2)
    o.data.attributes.new('Gloss','FLOAT','POINT').data.foreach_set('value',shine.astype('f'))
    at=nt.nodes.new('ShaderNodeAttribute');at.attribute_name='Gloss'
    nt.links.new(at.outputs['Fac'],p.inputs['Roughness'])
    return o
def details(w):
    v=w.v
    paths=[('teeth/teeth_base','Teeth','ffffff'),('tongue/tongue01','Tongue','a44746')]
    if w.main:
        __import__('oral').dental(w)
        paths=paths[1:]
    if not w.main:paths+=[('eyebrows/eyebrow009','Brows','49312a')]
    for path,label,c in paths:
        a,f,uv=proxy(v,path)
        if label=='Teeth' and w.main:
            a[:,1]+=(.14 if w.fem else .24)+.51*smooth((abs(a[:,0])-1.3)/.95)
        m=mat(label,c,.5,texture=next((MH/path).glob('*.png')),cut=label=='Brows')
        w.parts[label]=geo(label,a,f,m,uv,0)
    eyes(w)
    if w.main:whiskers(w)
def eyes(w):
    glass=mat('Corneal film','ffffff',.09)
    nt=glass.node_tree
    mix=nt.nodes.new('ShaderNodeMixShader')
    glossy=nt.nodes.new('ShaderNodeBsdfAnisotropic')
    glossy.inputs['Roughness'].default_value=.085
    mix.inputs[0].default_value=.015
    nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
    nt.links.new(glossy.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])
    m=mat('Iris','ffffff',.53)
    param(m,'Specular IOR Level',.13)
    nt=m.node_tree
    at=nt.nodes.new('ShaderNodeVertexColor')
    at.layer_name='Iris'
    p=nt.nodes.get('Principled BSDF')
    nt.links.new(at.outputs[0],p.inputs[0])
    nt.links.new(at.outputs[0],p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value=.08
    fem=w.fem
    for side,s in [('Right',-1),('Left',1)]:
        bone=side+'Eye'
        if w.main:
            diameter=1.1*iris[w.name][0][2]/w.cams[0][2]
            center=w.O+[s*(2.88 if fem else 2.91),1.17,.145 if fem else -.035]
        else:
            center=w.eye*[s,1,1]+[0,0,-.07]
            diameter=1.43 if fem else 1.36
        w.pivots[bone]=center
        radius=1.91 if w.main else 1.70
        ns=88 if w.main else 28
        theta=np.arange(ns)*2*pi/ns
        r=np.r_[.0001,.385,.405,.47,.57,.66,.8,.88,.94,1.,1.025,1.16,1.45,1.8,2.05,2.25,2.45,2.6]*diameter/2
        a=np.r_[np.arcsin(np.minimum(r/radius,.996)),np.linspace(1.42,pi-.002,10)][:,None]
        x,z=np.sin(a)*np.cos(theta)*radius,np.sin(a)*np.sin(theta)*radius
        y=-np.cos(a)*radius+.16*s*x
        q=np.stack([x*(.92 if w.main else 1),y,z],axis=2)
        t=np.sin(a)*radius*2/diameter
        rad=np.random.default_rng(133).random(ns)
        base=np.array([.124,.132,.054] if fem else [.048,.089,.146])
        if w.name in ('npc_a','npc_b'):base=np.array([.099,.048,.021])
        colors=base*(.64+rad*1.05)[None,:,None]*(.95-.28*np.sin(theta))[None,:,None]*np.ones_like(q)
        colors*=np.where(t>.86,.3,1)[:,:,None]
        colors[t[:,0]<.401]=.001
        colors[(t[:,0]>1.01)|(a[:,0]>1.2)]=[.31,.29,.255]
        colors*=np.clip(1-.72*smooth((z+.26)/.65),.25,1)[:,:,None]
        o=grid('Globe.'+side,q+center,m,bind=bone)
        attr=o.data.color_attributes.new(name='Iris',type='FLOAT_COLOR',domain='POINT')
        attr.data.foreach_set('color',np.c_[colors.reshape(-1,3),np.ones(x.size)].astype('f').ravel())
        if not w.main:
            light=mat('Eye reflection','fbf6ea',.17)
            param(light,'Emission Color',(1,.94,.86,1))
            param(light,'Emission Strength',1.32)
            ball('Eye spark',center+[-.16,-1.702-.024*s,.163],[.082,.038,.057],light,bone,10)
        if w.main:
            q[:,:,1]-=.025+.034*gauss(t/.96)
            light=mat('Window glint','ffffff',.19)
            param(light,'Emission Color',(1,1,1,1))
            param(light,'Emission Strength',2.6)
            ball('Catchlight',center+[-.157,-1.951-.027*s,.165],[.064,.024,.053],light,bone,10)
            grid('Cornea.' +side,q[:17:2,::2]+center,glass,bind=bone)
def whiskers(w):
    from mathutils.bvhtree import BVHTree
    rng=np.random.default_rng(46)
    v=w.v-w.O
    bvh=BVHTree.FromPolygons(v.tolist(),F.tolist())
    def plant(x,z,dx,dz,r,hair):
        p,n,_,_=bvh.ray_cast(Vector((x,-12,z)),Vector((0,1,0)))
        if p is None:return
        d=np.array((dx,0,dz));d-=np.dot(n,d)*np.array(n)
        u=np.array(p)+np.array(n)*.024
        hair.add(sweep(np.array([u,u+d*.5+np.array(n)*.04,u+d])+w.O,[r,r*.83,.001],3))
    brow=Bundle();lash=Bundle();rim=Bundle()
    for s in [-1,1]:
        ctrl=v[[6984,6980,6981,6987]].copy()
        path=spline(ctrl,450)
        for j,(x,y,z) in enumerate(path):
            t=j/len(path)
            plant(s*x,z+rng.normal(0,(1-t*.66)*(.14 if w.fem else .205)),s*rng.uniform(.11,.36),.22-.39*t,.009 if w.fem else .014,brow)
        upper=v[[6848,6841,6838,6785,6784,6790,6793,6796,6799,6805]]
        lower=v[[6852,6857,6834,6831,6828,6825,6820,6814,6805]]
        border=spline(lower,26)*[s,1,1]+w.O+[0,-.046,.018]
        rim.add(sweep(border,.035*np.sin(np.linspace(.05,pi-.05,26))**.4,6))
        path=spline(upper,64)*[s,1,1]+w.O+[0,-.04,.012]
        lash.add(sweep(path,(.065 if w.fem else .039)*np.sin(np.linspace(.02,pi-.02,64))**.5,6))
        for j,p in enumerate(path[4:-2]):
            t=j/60
            d=(.85 if w.fem else .38)*rng.uniform(.6,1.1)*(.52+t*.62)
            end=d*np.array([s*(t*.89-.22+rng.normal(0,.13)),-.45,.58+rng.normal(0,.11)])
            lash.add(sweep(spline([p,p+end*.54+[0,-.08,-.084],p+end],5),np.linspace(.022,.001,5),4))
    for group,label,col,rough in [(brow,'Brows','72452c' if w.fem else '301d17',.58),(lash,'Lashes','241416',.53),(rim,'Waterline','b26e5f',.23)]:
        w.parts[label]=group.create(label,mat(label,col,rough))
    if w.name=='mike':
        beard=Bundle()
        for _ in range(4600):
            x=rng.uniform(-6.4,6.4);z=rng.uniform(-11.5,-4.2)
            if -z<7.6-3.2*gauss((abs(x)-6.5)/1.6)-2.8*gauss(x/2.4):continue
            if abs(x)<3.35 and abs(z+6.6)<1.1-.13*abs(x):continue
            if (x/6.5)**2+((z+5)/6.5)**2>1:continue
            plant(x,z,.045*x/3+rng.normal(0,.06),rng.uniform(-.19,-.06),rng.uniform(.005,.014),beard)
        w.parts['Stubble']=beard.create('Stubble',mat('Chestnut','392419',.62))
