"""Facial actions with linked accessory keys. Rest position is the approved fit."""
from studio import *
presets={
    'Smile':{'mouth-corner-puller':.66,'mouth-elevation':.26,'mouth-open':.18,'eyebrows-*-up':.17},
    'Focus':{'eyebrows-*-down':.81,'mouth-compression':.26,'mouth-depression':.31},
    'Shout':{'mouth-open':.88,'mouth-elevation':.57,'mouth-retraction':.46,'eyebrows-*-up':.53,'eyebrows-*-inner-up':.64,'nose-*-dilatation':.24},
    'Pain':{'mouth-open':.31,'mouth-retraction':.65,'eyebrows-*-inner-up':.73,'eyebrows-*-down':.67,'mouth-depression':.47,'eye-*-closure':1},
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
    kind='teeth/teeth_base'
    teeth=proxy(v,kind)[0]
    lower=(proxy(v+target('expression/units/caucasian/mouth-open'),kind)[0]-teeth)[:,2]<-1
    m=w.parts['Teeth'].data.materials[0]
    nt=m.node_tree
    bs=nt.nodes.get('Principled BSDF')
    nt.links.new(bs.inputs[0].links[0].from_socket,bs.inputs['Emission Color'])
    bs.inputs['Emission Strength'].default_value=.24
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
        # In hm08 the buccal lining has a separate UV island. Keep its sides
        # inside the cheek when the jaw opens, without moving the outer skin.
        if w.name=='mike' and name in ('Shout','OpenMouth','Pain'):
            inner=np.unique(F.ravel()[UV[:,1]<.124])
            x,y,z=(v[inner]-w.O).T
            weight=smooth((abs(x)-2.23)/1.02)*gauss((z+7.23)/2.3)*gauss((y-.6)/2.81)
            weight*=.38 if name=='Pain' else 1
            d[inner,0]-=.53*np.sign(x)*weight
            d[inner,1]+=.39*weight
        add(w.skin,name,(v+d)[w.used])
        for label,ob in w.parts.items():
            p,i,a=table[label]
            off=(d[i]*a).sum(1)
            if label in ('Teeth','Tongue'):
                kind='teeth/teeth_base' if label=='Teeth' else 'tongue/tongue01'
                off=proxy(v+d,kind)[0]-proxy(v,kind)[0]
            if label=='Teeth':
                opened=factors.get('mouth-open',0)
                off[~lower]=0
                if opened:
                    off[~lower,2]=-.23 if name=='Smile' else -.15
                    off[~lower,1]=-.16 if name=='Smile' else -.06
                    off[lower,2]-=.13
                    # Keep the lower gum behind the moving cheek on wide vowels.
                    wide=max(0,(opened-.35)/.53)
                    off[lower,0]-=.195*wide*p[lower,0]*smooth((abs(p[lower,0])-1.1)/1.45)
                    off[lower,1]+=.48*wide*smooth((abs(p[lower,0])-1.2)/1.42)
            if label=="Tongue":
                # Keep the tip close to the lower incisors. The back stays anchored.
                wide=max(0,(factors.get("mouth-open",0)-.35)/.53)
                freedom=smooth((5.8-(p[:,1]-w.O[1]))/6)
                off[:,2]-=2.08*wide*freedom
                off[:,1]+=.59*wide*freedom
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
