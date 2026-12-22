"""A contiguous Henley drafted on Mike's subdivided torso. All lengths in cm."""
from tailor import *
from expression import array
import physique
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

CUFF=13.65
HEM=108.02

def round_neck(p):
    x,y,z=p.T
    front=smooth((-y+1)/6)
    low=156.16+.021*x*x+.00059*x**4-3.18*gauss(x/1.09)
    high=161.57+.015*x*x
    return front*low+(1-front)*high-z

def sleeves(v,f,length):
    # The oblique section plane also intersects the ribs. Follow connected
    # components from both hands so it never cuts an opening into the ribs.
    t=physique.arm_frame(v)[0]
    src=f.ravel();dst=np.roll(f,1,1).ravel()
    beyond=t>length
    keep=beyond[src]&beyond[dst]
    graph=coo_matrix((np.ones(keep.sum()),(src[keep],dst[keep])),(len(v),len(v)))
    labels=connected_components(graph,directed=False,return_labels=True)[1]
    x=v[:,0]
    arm=np.isin(labels,labels[[x.argmin(),x.argmax()]])
    return np.where(arm|~beyond,length-t,10.)

def anatomical(w):
    z=w.v[F,2].mean(1)
    sel,f=np.unique(F[(z>94)&(z<172)],return_inverse=True)
    base=geo('Tailor dummy',w.v[sel],f,None,sub=2,bind=w.w[sel])
    obj=base.evaluated_get(bpy.context.evaluated_depsgraph_get())
    v=array(obj);me=obj.data
    f=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',f)
    f=f.reshape(-1,4)
    cols=[list(weights).index(k.name) for k in obj.vertex_groups]
    wt=np.zeros((len(v),len(weights)))
    for a in me.vertices:
        for g in a.groups:wt[a.index,cols[g.group]]=g.weight
    wt/=np.maximum(1e-8,wt.sum(1,keepdims=True))
    bpy.data.objects.remove(base,do_unlink=True)
    return v,f,wt

def skin_margin(w):
    p=w.v[:N]
    top=round_neck(p)
    arms=sleeves(p,F,CUFF-3.65)
    # Tuck the hidden margin inside the band when the shoulders are raised.
    margin=smooth((top-.12)/1.99)*smooth((p[:,2]-147)/4)
    p[:,0]*=1-.103*margin
    p[:,1]-=(p[:,1]+2.1)*.105*margin
    p[:,2]-=.79*margin
    return (np.min(top[F],1)<1.84)|(arms[F].min(1)<0)

def band_paths(fs):
    # Exactly one closed cycle each for neck, right cuff, hem and left cuff.
    boundary=set()
    for poly in fs:
        for i,j in zip(poly,poly[1:]+poly[:1]):
            if (j,i) in boundary:boundary.remove((j,i))
            else:boundary.add((i,j))
    follow=dict(boundary)
    assert len(follow)==len(boundary)
    rings=[]
    while follow:
        i=next(iter(follow))
        path=[i]
        while follow[path[-1]]!=i:path.append(follow.pop(path[-1]))
        follow.pop(path[-1]);rings.append(np.array(path))
    assert len(rings)==4, [len(path) for path in rings]
    return rings

def make(w,m):
    v,f,wt=anatomical(w)
    x,y,z=v.T
    r=abs(x)
    t,h,a,b=physique.arm_frame(v)
    cutarm=sleeves(v,f,CUFF)
    neck=round_neck(v)
    d=np.minimum.reduce((cutarm,neck,z-HEM))
    arm=wt[:,list(weights).index('LeftArm')]+wt[:,list(weights).index('RightArm')]
    cuffzone=smooth((arm-.41)/.42)*smooth((t-6)/6)
    # Maintain a thin, even ease at the cuff and around the neck.
    n=normals(v,f)
    ease=.54+.18*smooth((135-z)/9)+.36*gauss((z-110.74)/2.43)
    ease*=1-.83*smooth((arm-.09)/.34)*smooth((.92-arm)/.25)
    ease+=(.44-ease)*smooth((z-152)/6)
    ease+=(.112-ease)*cuffzone
    torso=physique.shirt(v.copy())
    p=v+(torso-v)*(1-cuffzone[:,None])
    p[:,0]+=np.sign(x)*.64*gauss((r-19.3)/2.14)*gauss((z-135.4)/5.05)*smooth((.55-arm)/.32)
    # Close the narrow sight line through the underarm above the binding.
    tuck=gauss((r-20.0)/2.58)*gauss((z-139.0)/3.2)*smooth((.56-arm)/.24)
    p[:,0]+=.62*np.sign(x)*tuck
    folds=physique.tension(v)
    # Compression creases fanning out from the sleeves toward the deltoid.
    for m0,rise,strength in [(.54,-.74,.145),(1.16,.31,.212),(2.54,-.82,.163),(-2.8,1.82,.133)]:
        u=(z-138.2-m0*(r-21.1)-rise)/np.hypot(1,m0)
        folds+=strength*(gauss(u/.59)-.72*gauss((u-.75)/.66))*gauss((z-140)/6.8)*gauss((r-22.3)/6.4)
    folds*=1.52+.45*gauss((r-21)/4.5)*gauss((z-139)/9)
    p+=n*(ease+folds*(1-cuffzone)*(.99+.36*smooth((124-z)/7)))[:,None]
    # A curved seam running from either side of the neck into the axilla.
    seamdist=(r-20.64+.27*(z-141)+.022*(z-141)**2)*.79
    line=smooth((z-137)/6)*smooth((160.9-z)/2.9)*smooth((abs(y)-3)/4)
    p+=n*((.077*gauss(seamdist/.46)-.076*gauss((abs(seamdist)-.49)/.19))*line)[:,None]
    # Cut position and all point data with exactly the same interpolation.
    data,fs,_=cut(np.c_[p,n,arm,seamdist,line,v,wt],f,d)
    p=data[:,:3];n=norm(data[:,3:6]);arm=data[:,6]
    seamdist,line=data[:,7:9].T;orig=data[:,9:12];wt=data[:,12:]
    rings=band_paths(fs)
    def key(ix):
        x,y,z=p[ix].mean(0)
        return 0 if z>151 else 2 if z<116 else 1 if x<0 else 3
    rings.sort(key=key)
    assert [key(i) for i in rings]==list(range(4))
    def distance(ix):
        q=p[ix]
        iq=(np.roll(q,1,axis=0)+q)*.5
        return cKDTree(np.vstack([q,iq])).query(p)[0]
    collar=distance(rings[0])
    cuff=np.minimum(distance(rings[1]),distance(rings[3]))
    rib=1-smooth((collar-1.88)/.22)
    sleeve=smooth((arm-.25)/.42)
    edge=(1-smooth((cuff-1.64)/.18))*sleeve
    p+=n*(.245*rib+.036*edge+.112*gauss((collar-1.83)/.31)-.113*gauss((collar-2.37)/.24)
          +sleeve*(.115*gauss((cuff-1.51)/.31)-.062*gauss((cuff-2.04)/.29)))[:,None]
    o=geo('Henley',p,fs,m,bind=wt)
    solid(o,.096)
    # Keep the sleeve edges and ribs registered while softening armature pinches.
    region=o.vertex_groups.new(name='Shoulder cloth')
    region_weight=smooth((abs(orig[:,0])-10.9)/7)*smooth((orig[:,2]-131)/8)*smooth((cuff-2.12)/3)*smooth((collar-2.4)/3.2)
    for a0 in np.unique(region_weight.round(2)):
        if a0>0:region.add(np.where(region_weight.round(2)==a0)[0].tolist(),float(a0),'REPLACE')
    relax=o.modifiers.new('Shoulder ease','CORRECTIVE_SMOOTH')
    relax.vertex_group=region.name;relax.factor=.76;relax.iterations=25
    relax.smooth_type='LENGTH_WEIGHTED'
    o.modifiers.move(1,0)
    o['continuous_edges']=4
    # Separate fields in the knit material give the bands properly aligned ribs.
    attrs={'Rib':rib,'Cuff':edge,'Welt':np.minimum(collar,cuff),
           'Band region':np.maximum(1-smooth((collar-2.2)/.7),sleeve),
           'Raglan':seamdist,'Seam region':line,'Neck angle':np.arctan2(orig[:,0],-orig[:,1]-2)}
    for label,values in attrs.items():
        o.data.attributes.new(label,'FLOAT','POINT').data.foreach_set('value',values.astype('f'))
    w.knit=[(o,orig,arm)]
    binding=mat('Olive binding','393522',.8,bump=.37)
    param(binding,'Specular IOR Level',.14)
    for i,ix in enumerate(rings):
        # Closed cross sections with no loose end at the underarm.
        q=p[ix];tangent=norm(np.roll(q,-1,axis=0)-np.roll(q,1,axis=0))
        xaxis=norm(np.cross(n[ix],tangent))
        phi=np.arange(7)*2*pi/7
        rad=.052 if i in (1,3) else .084
        rim=q[:,None]-n[ix,None]*.03+rad*(np.cos(phi)[None,:,None]*n[ix,None]+np.sin(phi)[None,:,None]*xaxis[:,None])
        rim=np.concatenate([rim,rim[:1]])
        ids=np.repeat(np.r_[ix,ix[:1]],len(phi))
        obj=grid('Binding',rim,binding,bind=wt[ids])
        if i in (1,3):w.knit.append((obj,orig[ids],arm[ids]))
    return surface(p,fs)

def knit(m):
    """Waffle relief and ribbing in the undeformed cloth coordinates."""
    param(m,'Roughness',.79)
    param(m,'Specular IOR Level',.12)
    param(m,'Sheen Weight',.041)
    nt=m.node_tree;node=nt.nodes.new;wire=nt.links.new
    def plug(src,dst):
        if isinstance(src,(float,int)):dst.default_value=src
        else:wire(src,dst)
    def op(name,a,b=0):
        q=node('ShaderNodeMath');q.operation=name
        plug(a,q.inputs[0]);plug(b,q.inputs[1]);return q.outputs[0]
    def mul(a,b):return op('MULTIPLY',a,b)
    def plus(a,b):return op('ADD',a,b)
    def attribute(k):
        a=node('ShaderNodeAttribute');a.attribute_name=k
        return a.outputs['Fac']
    def line(x,center,width):
        return op('MAXIMUM',0,plus(1,mul(op('ABSOLUTE',plus(x,-center)),-1/width)))
    tc=node('ShaderNodeTexCoord')
    coords=node('ShaderNodeSeparateXYZ')
    wire(tc.outputs['Generated'],coords.inputs[0])
    # Generated coordinates are stable through skeletal and shape-key motion.
    a,b,c=coords.outputs[:3]
    weft=plus(mul(a,2032),mul(b,514))
    warp=plus(mul(c,1586),mul(a,51))
    def trough(t):return plus(.5,mul(.5,op('COSINE',t)))
    waffle=mul(trough(weft),trough(warp))
    rib=attribute('Rib');band=attribute('Cuff')
    rag=attribute('Raglan');extent=attribute('Seam region')
    welts=attribute('Welt')
    double=mul(extent,plus(line(rag,-.26,.12),line(rag,.26,.12)))
    sew=plus(double,plus(mul(band,line(welts,1.48,.088)),mul(rib,line(welts,1.78,.094))))
    height=plus(mul(waffle,plus(1,mul(-.88,rib))),mul(rib,trough(mul(attribute('Neck angle'),204))))
    height=plus(height,mul(sew,1.06))
    bs=nt.nodes['Principled BSDF'];bump=bs.inputs['Normal'].links[0].from_node
    bump.inputs['Distance'].default_value=.00039
    bump.inputs['Strength'].default_value=.69
    wire(plus(height,mul(.23,bump.inputs['Height'].links[0].from_socket)),bump.inputs['Height'])
    shade=plus(1.043,mul(-.155,waffle))
    shade=plus(shade,mul(-.155,plus(rib,band)))
    shade=plus(shade,mul(-.49,mul(attribute('Band region'),line(welts,1.93,.159))))
    shade=plus(shade,mul(-.41,mul(line(rag,0,.51),extent)))
    shade=plus(shade,mul(.56,sew))
    tone=node('ShaderNodeMixRGB');tone.blend_type='MULTIPLY';tone.inputs[0].default_value=1
    wire(bs.inputs[0].links[0].from_socket,tone.inputs[1]);wire(shade,tone.inputs[2])
    wire(tone.outputs[0],bs.inputs[0])
