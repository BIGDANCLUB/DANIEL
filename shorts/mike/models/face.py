from studio import *
def features(w):
    v=w.v
    fem=w.fem
    if w.main:
        mix(v,{'head/head-oval':.24 if fem else 0,'head/head-square':0 if fem else .52,
          'chin/chin-width-incr':0 if fem else .44,'chin/chin-prominent-incr':.14 if fem else .34,
          'cheek/*-cheek-bones-incr':.32,'cheek/*-cheek-volume-incr':.15 if fem else 0,
          'eyes/*-eye-scale-incr':.39 if fem else .14,'eyes/*-eye-corner2-up':.18,
          'nose/nose-scale-horiz-decr':.27 if fem else .07,'nose/nose-point-up':.17 if fem else 0,
          'nose/nose-scale-vert-decr':.16 if fem else 0,'nose/nose-greek-incr':.15,
          'mouth/mouth-scale-horiz-incr':.12 if fem else .23,'mouth/mouth-angles-up':.28,
          'mouth/mouth-upperlip-volume-incr':.36 if fem else .09,
          'mouth/mouth-lowerlip-volume-incr':.31 if fem else .06,
          'eyebrows/eyebrows-angle-up':.21})
    w.eye=loc(v,'helper-l-eye')
    w.tree=cKDTree(v[:N])
def skin(w,keep=None):
    v=w.v[:N]
    shade='middleage' if w.name in ('npc_man','npc_woman') else 'young'
    sex='female' if w.fem else 'male'
    path=next((MH/f'skins/{shade}_caucasian_{sex}').glob('*.png'))
    m=mat('Complexion',(1,.83,.73),.5,texture=path,bump=.15)
    param(m,'Subsurface Weight',.06)
    param(m,'Subsurface Scale',.003)
    if keep is None:keep=v[F,2].mean(1)>w.eye[2]-17
    used,f=np.unique(F[keep],return_inverse=True)
    o=geo('Skin',v[used],f.reshape(-1,4),m,UV.reshape(-1,4,2)[keep],2 if w.main else 1,w.w[used])
    w.skin=o;w.used=used
    return o
def details(w):
    v=w.v
    fem=w.fem
    for path,label,c in [('eyebrows/eyebrow00'+('5' if fem else '9'),'Brows','674029' if fem else '321f19'),
                          ('eyelashes/eyelashes0'+('1' if fem else '1'),'Lashes','261414'),
                          ('teeth/teeth_base','Teeth','fffffa'),('tongue/tongue01','Tongue','a44746')]:
        a,f,uv=proxy(v,path)
        m=mat(label,c,.5,texture=next((MH/path).glob('*.png')),cut=label in ('Brows','Lashes'))
        geo(label,a,f,m,uv,1 if w.main else 0)
    a,f,uv=proxy(v,'eyes/high-poly')
    m=mat('Iris',(1.32,1.32,1.32),.24,texture=MH/('eyes/materials/green_eye.png' if fem else 'eyes/materials/blue_eye.png'))
    o=geo('Eyes',a,f,m,uv,2,None)
    for side,s in [('Left',1),('Right',-1)]:
        o.vertex_groups.new(name=side+'Eye').add(np.where(a[:,0]*s>0)[0].tolist(),1,'REPLACE')
