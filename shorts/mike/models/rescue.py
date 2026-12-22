"""Single switch for fire-scene soot, sweat and torn cloth."""
from studio import *
from expression import array
from mathutils.bvhtree import BVHTree
def damage(w):
    rng=np.random.default_rng(936)
    tree=BVHTree.FromPolygons(w.v.tolist(),F.tolist())
    wet=mat('Perspiration','deb6a0',.092)
    param(wet,'Coat Weight',.65)
    param(wet,'Transmission Weight',.82)
    param(wet,'IOR',1.335)
    for i in range(24):
        x=rng.uniform(-5.5,5.5)
        z=rng.uniform(2.21,5.08)
        if i>13:x=rng.choice([-1,1])*rng.uniform(3,5.64);z=rng.uniform(-4,-1.53)
        p,n,_,_=tree.ray_cast(w.O+[x,-15,z],(0,1,0))
        if p is not None:
            r=rng.uniform(.044,.108)
            ball('Sweat',np.array(p),[r,.85*r,r*rng.uniform(1.3,2.25)],wet,'Head',10)
    for ob in list(bpy.context.scene.objects):
        if ob.name not in ('Skin','Henley','Denim'):continue
        v=array(ob)
        if ob.name=='Skin':
            x,y,z=(v-w.O).T
            dirt=.72*gauss((x+4)/2.31)*gauss((z+1.9+.52*(x+4))/.88)+.51*gauss((x-3)/2.75)*gauss((z-3.4+.33*x)/1.2)
            dirt+=.79*gauss((z+3.4-.53*(x-4))/.76)*gauss((x-4)/1.37)
            dirt+=.66*smooth((-z-14)/10)
        else:
            x,y,z=v.T
            dirt=.42+.29*np.sin(.31*x+.13*z+.4*y)*np.sin(.34*z+.28*y)
            dirt+=.36*gauss((z-139)/9)*gauss((x-13)/8)
        dirt*=np.clip(.76+.29*np.cos(3*x+1.5*y)*np.sin(z*3.5)+rng.normal(0,.17,len(v)),0,1.24)
        ob.data.attributes.new('Ash','FLOAT','POINT').data.foreach_set('value',np.minimum(.95,dirt).astype('f'))
        if ob.name=='Henley':
            tear=np.zeros(len(v))
            for u,h in [(10,139),(-13,119),(11,137)]:
                tear+=smooth((3.4-abs(x-u))/1.35)*smooth((.94-abs(z-h-.43*(x-u)))/.58)*smooth(-y-7)
            ob.data.attributes.new('Rip','FLOAT','POINT').data.foreach_set('value',tear.astype('f'))
        # Use a unique material on the shirt and legs so accessory bindings stay intact.
        ob.data.materials[0]=ob.data.materials[0].copy()
        nt=ob.data.materials[0].node_tree
        node=nt.nodes.new;wire=nt.links.new
        p=nt.nodes.get('Principled BSDF')
        flag=node('ShaderNodeValue');flag.name='Rescue'
        flag.outputs[0].default_value=0
        def mask(label):
            a=node('ShaderNodeAttribute');a.attribute_name=label
            mul=node('ShaderNodeMath');mul.operation='MULTIPLY'
            wire(a.outputs['Fac'],mul.inputs[0]);wire(flag.outputs[0],mul.inputs[1])
            return mul.outputs[0]
        mix=node('ShaderNodeMixRGB')
        wire(mask('Ash'),mix.inputs[0])
        wire(p.inputs[0].links[0].from_socket,mix.inputs[1])
        mix.inputs[2].default_value=(.008,.006,.004,1)
        wire(mix.outputs[0],p.inputs[0])
        if ob.name=='Henley':
            alpha=node('ShaderNodeMath');alpha.operation='LESS_THAN'
            alpha.inputs[1].default_value=.41
            wire(mask('Rip'),alpha.inputs[0]);wire(alpha.outputs[0],p.inputs['Alpha'])
            shadow=mat('Under tear','291e18',.79)
            for u,h in [(10,139),(-13,119),(11,137)]:
                p,n,_,_=tree.ray_cast((u,-50,h),(0,1,0))
                if p is not None:
                    ball('Under tear',np.array(p)+[0,1.52,0],[4.42,.51,2.68],shadow,'Spine2' if h>130 else 'Spine')
def controls(w):
    rig=w.rig
    rig['Rescue']=False
    for ob in rig.children:
        if ob.type!='MESH' or not ob.data.materials:continue
        m=ob.data.materials[0]
        nt=m.node_tree
        flag=nt.nodes.get('Rescue')
        if flag:
            a=flag.outputs[0].driver_add('default_value').driver
            a.type='AVERAGE'
            v=a.variables.new();v.type='SINGLE_PROP';v.name='soot'
            v.targets[0].id=rig;v.targets[0].data_path='["Rescue"]'
        if ob.name.startswith(('Sweat','Under tear')):
            for prop in ['hide_render','hide_viewport']:
                d=ob.driver_add(prop).driver
                var=d.variables.new();var.type='SINGLE_PROP';var.name='rescue'
                var.targets[0].id=rig;var.targets[0].data_path='["Rescue"]'
                d.expression='1-rescue'
