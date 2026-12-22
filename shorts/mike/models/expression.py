"""Facial actions with linked accessory keys. Rest position is the approved fit."""
from studio import *
import oral
presets={
    'Smile':{'mouth-corner-puller':.52,'mouth-elevation':.33,'mouth-open':.187,'eyebrows-*-up':.17},
    'Focus':{'eyebrows-*-down':.81,'mouth-compression':.26,'mouth-depression':.31},
    'Shout':{'mouth-open':.88,'mouth-elevation':.57,'mouth-retraction':.46,'eyebrows-*-down':.68,'eye-*-opened-up':.49,'eyebrows-*-inner-up':.19,'nose-*-dilatation':.24},
    'Pain':{'mouth-open':.205,'mouth-retraction':.73,'mouth-elevation':.62,'eyebrows-*-inner-up':.08,'eyebrows-*-down':1.11,'nose-*-elevation':.51,'mouth-depression':.28,'eye-*-closure':1},
    'Relief':{'mouth-corner-puller':.42,'eyebrows-*-inner-up':.52,'eye-*-closure':.24},
    'CloseEyes':{'eye-*-closure':1},
    'Blink':{'eye-*-closure':1},
    'OpenMouth':{'mouth-open':.82}}
def drive(socket,ob,path):
    d=socket.driver_add('value').driver
    d.type='AVERAGE'
    v=d.variables.new()
    v.name='amount';v.type='SINGLE_PROP'
    v.targets[0].id=ob
    v.targets[0].data_path=path
def array(ob):
    a=np.empty(3*len(ob.data.vertices),'f')
    ob.data.vertices.foreach_get('co',a)
    return a.reshape(-1,3).astype(float)*100
def add(ob,key,v,source=None):
    if not ob.data.shape_keys:ob.shape_key_add(name='Basis')
    k=ob.shape_key_add(name=key,from_mix=False)
    k.value=0
    k.data.foreach_set('co',(v*.01).astype('f').ravel())
    if source:drive(k,source,'data.shape_keys.key_blocks["'+key+'"].value')
def actions(w):
    v=w.v
    table={}
    m=w.parts['Teeth'].data.materials[0]
    nt=m.node_tree
    bs=nt.nodes.get('Principled BSDF')
    nt.links.new(bs.inputs[0].links[0].from_socket,bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=.39
    for name,ob in w.parts.items():
        p=array(ob)
        d,i=w.tree.query(p,k=6)
        a=1/(d**2+.006)
        table[name]=(p,i,(a/a.sum(1,keepdims=True))[:,:,None])
    actions=dict(presets)
    if w.fem:
        actions['Smile']={**presets['Smile'],'eye-*-slit':.47,'mouth-corner-puller':.695,'mouth-elevation':.41,'mouth-open':.206}
        actions['JoyTears']={'eye-*-opened-up':1.02,'eyebrows-*-inner-up':1.08,'eyebrows-*-up':.62,
                             'mouth-corner-puller':.29,'mouth-elevation':.18,'mouth-open':.095}
    for name,factors in actions.items():
        d=np.zeros_like(v)
        for term,value in factors.items():
            for side in (['left','right'] if '*' in term else ['']):
                t=target('expression/units/caucasian/'+term.replace('*',side)).copy()
                if term.endswith('closure'):
                    t[:,2]*=1.21 if w.fem else .92
                    t[:,1]-=np.minimum(-t[:,2],.6)*.23
                if term=='mouth-open':t[:,1]*=.64
                d+=t*value
        # In hm08 the buccal lining has a separate UV island. Keep its sides
        # inside the cheek when the jaw opens, without moving the outer skin.
        if w.name=='mike' and name in ('Shout','OpenMouth','Pain'):
            inner=np.unique(F.ravel()[UV[:,1]<.124])
            x,y,z=(v[inner]-w.O).T
            weight=smooth((abs(x)-2.23)/1.02)*gauss((z+7.23)/2.3)*gauss((y-.6)/2.81)
            weight*=.38 if name=='Pain' else 1
            d[inner,0]-=.53*np.sign(x)*weight
            d[inner,1]+=.39*weight
        if name=='JoyTears':
            x,y,z=(v-w.O).T
            gather=gauss((abs(x)-1.99)/1.64)*gauss((z-1.89)/1.04)*smooth((2-y)/2)
            d[:,0]-=.315*np.sign(x)*gather
            d[:,2]+=.18*gather
        if w.fem and name in ('Smile','JoyTears'):
            x,y,z=(v-w.O).T
            cheek=gauss((abs(x)-4.2)/2.14)*gauss((z+2.12)/1.34)*smooth((3-y)/2)
            d[:,2]+=(.37 if name=='Smile' else .13)*cheek
            d[:,1]-=.12*cheek
        if name in ('Pain','Shout'):
            x,y,z=(v-w.O).T
            bridge=gauss((abs(x)-1.71)/1.7)*gauss((z-1.67)/.99)*smooth((2-y)/2)
            d[:,0]-=.37*bridge*np.sign(x)
            d[:,2]-=(.39 if name=='Pain' else .2)*bridge
            if name=='Pain':
                d[:,2]+=.26*gauss((abs(x)-3.73)/1.82)*gauss((z+1.25)/.93)*smooth((2-y)/2)
        if name in ('Shout','OpenMouth','Pain','Smile'):
            x,y,z=(v-w.O).T
            # Smooth the corner displacement without changing the rest lips.
            neighbours=np.roll(F,1,axis=1).ravel()
            source=F.ravel()
            totals=np.bincount(source,minlength=len(v))
            for i in range(2):
                avg=np.stack([np.bincount(source,weights=q[neighbours],minlength=len(v)) for q in d.T],1)/np.maximum(1,totals[:,None])
                d+=(avg-d)*(.52*gauss((abs(x)-2.58)/.92)*gauss((z+6.51)/1.38)*smooth((2-y)/2))[:,None]
        add(w.skin,name,(v+d)[w.used])
        for label,ob in w.parts.items():
            p,i,a=table[label]
            off=(d[i]*a).sum(1)
            if label=='Teeth':off=oral.crowns(w,name,p)
            if label=="Tongue":
                # Keep the tip close to the lower incisors. The back stays anchored.
                off=np.zeros_like(p)
                if 'mouth-open' in factors:
                    wide=factors['mouth-open']
                    front=smooth((5.8-(p[:,1]-w.O[1]))/6)
                    off[:,2]-=1.57*wide*front
                    if name in ('Smile','JoyTears'):
                        off[:,2]-=.46*front
                        off[:,1]+=.55*front
                    off[:,1]+=.41*wide*front
                    off[:,1]-=.95*front*gauss((p[:,0]/1.35)) if name in ('Shout','OpenMouth') else 0
            if label=='Lashes' and 'eye-*-closure' in factors:
                x,y,z=(p-w.O).T
                ctrl=v[[6848,6841,6838,6785,6784,6790,6793,6796,6799,6805]]-w.O
                off=oral.closed_lashes(p,w,ctrl)*factors['eye-*-closure']
            if label=='Waterline' and name in ('Shout','Smile'):continue
            if np.max(abs(off))>.00001:add(ob,name,p+off,w.skin)
        if 'eye-*-closure' in factors:
            for ob in bpy.context.scene.objects:
                if ob.name.startswith(('Globe.','Cornea.','Catchlight')):
                    add(ob,name,array(ob)+[0,.58*factors['eye-*-closure']**3,0],w.skin)
