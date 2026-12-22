"""Bake a shoulder corrective into a rest-space key by inverting the local
deformation gradient at the overhead grip."""
from studio import *
from pose import pose
from expression import array

def overhead(r):
    pose(r,'hang')
    for o in r.children:
        if not o.get('part','').startswith(('Henley','Binding')):continue
        q=array(o)
        if q[:,2].max()<130:continue
        restore=[]
        for mod in o.modifiers:
            if mod.type!='ARMATURE':
                restore.append(mod);mod.show_viewport=False
        if not o.data.shape_keys:o.shape_key_add(name='Basis')
        key=o.shape_key_add(name='Overhead',from_mix=False)
        key.value=1
        def calc(v):
            key.data.foreach_set('co',(v*.01).astype('f').ravel())
            o.data.update();bpy.context.view_layer.update()
            return array(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        p=calc(q)
        x,y,z=p.T
        envelope=np.interp(z,[124,130,136,142,148,151,154,157,161,166,174],[17,19,20,21.5,22.6,23.6,25.5,29,35,40,42])
        dx=-np.maximum(0,abs(x)-envelope)*.56*np.sign(x)
        dz=gauss((z-145)/12)*smooth((abs(x)-19)/13)*3.13
        # The opening follows the same interpolated arm weights as the biceps.
        # Correct only the underarm, not the moving ribbed edge.
        delta=np.stack([dx,np.zeros_like(dx),dz],axis=1)
        delta*=.28*smooth((z-132)/6)[:,None]*smooth((154-z)/8)[:,None]
        grad=np.stack([calc(q+a)-p for a in np.eye(3)],axis=2)
        offset=(np.linalg.pinv(grad,rcond=.08)@delta[:,:,None])[:,:,0]
        key.data.foreach_set('co',((q+offset)*.01).astype('f').ravel())
        key.value=0
        for m in restore:m.show_viewport=True
    pose(r,'rest')
