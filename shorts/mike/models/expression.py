"""Facial actions with linked accessory keys. Rest position is the approved fit."""
from studio import *
presets={
    'Smile':{'mouth-corner-puller':.78,'mouth-elevation':.26,'mouth-open':.21,'eyebrows-*-up':.17},
    'Focus':{'eyebrows-*-down':.81,'mouth-compression':.26,'mouth-depression':.31},
    'Shout':{'mouth-open':.88,'mouth-elevation':.57,'mouth-retraction':.46,'eyebrows-*-up':.53,'eyebrows-*-inner-up':.64,'nose-*-dilatation':.24},
    'Pain':{'mouth-open':.31,'mouth-retraction':.65,'eyebrows-*-inner-up':.73,'eyebrows-*-down':.67,'mouth-depression':.47,'eye-*-closure':1},
    'Relief':{'mouth-corner-puller':.42,'eyebrows-*-inner-up':.52,'eye-*-closure':.36},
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
    for name,ob in w.parts.items():
        p=array(ob)
        d,i=w.tree.query(p,k=6)
        a=1/(d**2+.006)
        table[name]=(p,i,(a/a.sum(1,keepdims=True))[:,:,None])
    for name,factors in presets.items():
        d=np.zeros_like(v)
        for term,value in factors.items():
            for side in (['left','right'] if '*' in term else ['']):
                t=target('expression/units/caucasian/'+term.replace('*',side)).copy()
                if term.endswith('closure'):
                    t[:,2]*=1.21 if w.fem else .92
                    t[:,1]-=np.minimum(-t[:,2],.6)*.23
                if term=='mouth-open':t[:,1]*=.64
                d+=t*value
        add(w.skin,name,(v+d)[w.used])
        for label,ob in w.parts.items():
            p,i,a=table[label]
            off=(d[i]*a).sum(1)
            if label in ('Teeth','Tongue'):
                kind='teeth/teeth_base' if label=='Teeth' else 'tongue/tongue01'
                off=proxy(v+d,kind)[0]-proxy(v,kind)[0]
            if label=='Lashes' and 'eye-*-closure' in factors:
                x,y,z=(p-w.O).T
                ctrl=v[[6848,6841,6838,6785,6784,6790,6793,6796,6799,6805]]-w.O
                off[:,2]=-np.interp(abs(x),ctrl[:,0],ctrl[:,2]-np.linspace(-.52,-.28,10))*factors['eye-*-closure']
                off[:,1]-=.06
            if np.max(abs(off))>.00001:add(ob,name,p+off,w.skin)
        if 'eye-*-closure' in factors:
            for ob in bpy.context.scene.objects:
                if ob.name.startswith(('Globe.','Cornea.','Catchlight')):
                    add(ob,name,array(ob)+[0,.58*factors['eye-*-closure']**3,0],w.skin)
