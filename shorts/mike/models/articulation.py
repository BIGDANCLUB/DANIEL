"""Additional deform bones and pose-space correctives for the six packed rigs.
Distances in this module are in cm except for Blender bone transforms.
"""
from studio import *
from expression import array,add
from pose import part
from mathutils import Vector

SIDES=(('Left',1),('Right',-1))
DIGITS=('Index','Middle','Ring','Pinky','Thumb')
# Offset from the parent roll at each station. Y is the longitudinal bone axis.
ROLL={'Arm':(.20,.61),'ForeArm':(0,.33,.68),'UpLeg':(.24,.66)}
BEND='(x*x+z*z)' # sin^2(swing/2), independent of axial rotation

def driver(curve,r,bone,expr,twist=False):
    d=curve.driver
    while d.variables:d.variables.remove(d.variables[0])
    for axis in ('y' if twist else 'wxyz'):
        v=d.variables.new()
        v.name=axis;v.type='TRANSFORMS'
        t=v.targets[0];t.id=r;t.bone_target=bone
        t.transform_type='ROT_'+axis.upper()
        t.transform_space='LOCAL_SPACE'
        t.rotation_mode='SWING_TWIST_Y' if twist else 'QUATERNION'
    d.expression=expr

def direction(r,bone,axis):
    # Rotate local +Y, then express it in the rest axes of the armature.
    row=r.data.bones[bone].matrix_local[axis]
    return f'({2*row[0]:.6f}*(x*y-z*w)+{row[1]:.6f}*(1-2*(x*x+z*z))+{2*row[2]:.6f}*(x*w+y*z))'

def helpers(r):
    bpy.context.view_layer.objects.active=r
    r.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bones=r.data.edit_bones
    for side,s in SIDES:
        for k,roll in ROLL.items():
            src=bones[side+k]
            for i,a in enumerate(roll):
                b=bones.new(side+k+'Twist'+str(i+1))
                b.parent=src
                b.head=src.head+src.vector*a
                b.tail=b.head+src.vector*.23
                b.roll=src.roll
        for k in ('Arm','ForeArm','Leg','Hand'):
            src=bones[side+k]
            b=bones.new(side+k+'Hinge')
            b.parent=src.parent;b.head=src.head;b.tail=src.tail;b.roll=src.roll
        for k in ('Clavicle','Scapula'):
            src=bones[side+'Shoulder']
            b=bones.new(side+k);b.parent=src
            b.head=src.head+Vector((0,.069,-.057) if k=='Scapula' else (0,0,0))
            b.tail=b.head+Vector((s*src.length*.82,0,0))
            b.align_roll(Vector((0,0,1)))
    bpy.ops.object.mode_set(mode='OBJECT')
    for side,s in SIDES:
        for k,roll in ROLL.items():
            for i,a in enumerate(roll):
                b=r.pose.bones[side+k+'Twist'+str(i+1)]
                b.rotation_mode='XYZ'
                driver(b.driver_add('rotation_euler',1),r,side+k,f'{a-1}*y',True)
        for k in ('Arm','ForeArm','Leg','Hand'):
            b=r.pose.bones[side+k+'Hinge']
            target=k+'Twist1' if k in ROLL else k
            c=b.constraints.new('COPY_ROTATION')
            c.target=r;c.subtarget=side+target
            c.target_space=c.owner_space='POSE';c.influence=.5
        up=direction(r,side+'Arm',2)
        forward=direction(r,side+'Arm',1)
        for k,f in [('Clavicle',.31),('Scapula',.46)]:
            b=r.pose.bones[side+k];b.rotation_mode='XYZ'
            driver(b.driver_add('rotation_euler',0),r,side+'Arm',f'{f}*max(0,{up}+.63)')
            driver(b.driver_add('rotation_euler',2),r,side+'Arm',f'{s*.21}*min(0,{forward}+.06)')
    bpy.context.view_layer.update()

def unit(x):
    return x/np.maximum(1e-7,np.linalg.norm(x,axis=-1,keepdims=True))

def along(p,v):
    return (p*v).sum(1)

def weights_of(o):
    names=[g.name for g in o.vertex_groups]
    wt={k:np.zeros(len(o.data.vertices)) for k in names}
    for v in o.data.vertices:
        for g in v.groups:wt[names[g.group]][v.index]=g.weight
    return wt

def set_weights(o,wt):
    for k,v in wt.items():
        g=o.vertex_groups.get(k)
        if g:g.remove(np.arange(len(v)).tolist())
        elif v.max()<.001:continue
        else:g=o.vertex_groups.new(name=k)
        val=np.round(v*256).astype(int)
        for a in np.unique(val):
            if a>0:g.add(np.flatnonzero(val==a).tolist(),float(a)/256,'REPLACE')

def sculpt(o,p,delta):
    q=(delta*.01).astype('f').ravel()
    for verts in [o.data.vertices]+([k.data for k in o.data.shape_keys.key_blocks] if o.data.shape_keys else []):
        v=np.empty_like(q);verts.foreach_get('co',v);verts.foreach_set('co',v+q)
    o.data.update()
    return p+delta

def shape(o,p,label,delta,r,bone,expr):
    keys=o.data.shape_keys
    if keys and label in keys.key_blocks:
        key=keys.key_blocks[label]
        key.data.foreach_set('co',((p+delta)*.01).astype('f').ravel())
        key.driver_remove('value')
    else:
        if np.max(abs(delta))<.002:return
        add(o,label,p+delta)
        key=o.data.shape_keys.key_blocks[label]
    driver(key.driver_add('value'),r,bone,expr)

def bonespace(r,name):
    b=r.data.bones[name]
    a=np.array(b.head_local)*100
    v=np.array(b.tail_local)*100-a
    return a,unit(v),np.linalg.norm(v)

def hands(r,side,p,wt):
    wrist,axis,length=bonespace(r,side+'Hand')
    knuckles=[bonespace(r,side+'Hand'+f+'1')[0] for f in DIGITS]
    dorsal=unit(np.cross(knuckles[-2]-knuckles[0],knuckles[1]-wrist))
    if dorsal[0]*wrist[0]<0:dorsal=-dorsal
    offset=np.zeros_like(p)
    for f,kn,width,extra in zip(DIGITS,knuckles,[.95,1.02,.94,.86,1.03],[.06,.29,-.12,-.39,0]):
        prefix=side+'Hand'+f
        influence=sum(wt.get(prefix+str(j),0) for j in range(1,4))
        if np.max(influence)==0:continue
        # Dorsal tendons converge towards the wrist. Stop below the first joint.
        v=unit(kn-wrist);t=along(p-wrist,v)
        depth=along(p-kn,dorsal)
        across=along(p-kn,unit(np.cross(v,dorsal)))
        ext=np.linalg.norm(kn-wrist)
        back=smooth((depth+.05)/.86)*smooth((4.6-depth)/1.6)
        if f!='Thumb':
            ridge=(.18*gauss(across/.51)-.052*gauss((abs(across)-.8)/.42))*gauss((t-.62*ext)/4)
            offset+=((ridge+.34*gauss((t-ext)/1.05)*gauss(across/.9))*back)[:,None]*dorsal
        for j in range(1,4):
            a,v,l=bonespace(r,prefix+str(j))
            h=along(p-a,v)
            radial=p-a-h[:,None]*v
            joint=.12*gauss(h/.52)-.054*gauss((h-.73)/.36)
            scale=width-1+joint-.062*smooth(h/l)
            offset+=wt[prefix+str(j)][:,None]*(radial*scale[:,None]+v*(extra*(j-1+h/l)/3)[:,None])
    return offset

def outerwear(r,o,p,wt):
    """Draft the lower coat on the jacket itself, continuing the waist loops."""
    from scipy.sparse import csr_matrix
    h=bonespace(r,'Hips')[0][2]
    coat=r['actor'] in ('npc_man','npc_woman')
    long=r['actor']=='npc_woman'
    label=o['part'].split('.')[0]
    x,y,z=p.T
    if label=='Binding':
        if abs(z.mean()-h+10)>2:return p
    arm=sum((a for k,a in wt.items() if 'Arm' in k or 'Hand' in k),np.zeros(len(p)))
    torso=smooth((.75-arm)/.58)
    d=z-h
    blend=smooth((15-d)/12)*torso
    # Waist, high hip and skirt are one continuous mesh. Keep the lowest
    # row level and use the original edge piping on that same contour.
    t=np.arctan2(x/19,-(y+3.3)/14)
    q=smooth((12-d)/22)
    rise=smooth((9-d)/18)
    length=22 if long else 13 if coat else 8
    rx=16.4+(8.3 if coat else 5.5)*q
    ry=12.7+(5.6 if coat else 3.6)*q
    newz=z-(length-10)*rise
    newz+=smooth((-d-6)/3)*(h-length-newz)
    dest=np.c_[rx*np.sin(t),-3.3-ry*np.cos(t),newz]
    p=sculpt(o,p,(dest-p)*blend[:,None])
    # Drape depends on the nearer thigh, with a shared centre front.
    for k in wt:wt[k]*=1-blend
    leg=smooth((6-d)/16)*(.94 if coat else .54)
    wt.setdefault('Hips',np.zeros(len(p)))[:] += blend*(1-leg)
    for side,s in SIDES:
        wt.setdefault(side+'UpLeg',np.zeros(len(p)))[:] += blend*leg*smooth((s*x+7)/14)
    if label=='Binding':return p
    # Diffuse discontinuities along the cloth surface, never across the air
    # gap to the upper arm. Preserve both cuffs, neckline and lapel attachment.
    e=np.empty(len(o.data.edges)*2,'i');o.data.edges.foreach_get('vertices',e)
    i,j=e.reshape(-1,2).T
    A=csr_matrix((np.ones(len(i)),(i,j)),shape=(len(p),len(p)))
    A=A+A.T
    rings=A.multiply(1/np.maximum(A.sum(axis=1),1)).tocsr()
    sz=bonespace(r,'LeftArm')[0][2]
    zone=smooth((abs(x)-6)/7)*smooth((z-sz+21)/10)*smooth((sz+9-z)/4)
    zone=np.maximum(zone,.64*torso*smooth((y+5)/6)*smooth((z-h-8)/9))
    values=np.array(list(wt.values())).T
    for i in range(12):values+=.67*zone[:,None]*(rings@values-values)
    wt.update(zip(list(wt),values.T.copy()))
    wt['Sleeve transition']=zone
    wt['Fabric ease']=np.maximum(.9*zone,torso*smooth((z-h-9)/8)*smooth((sz-z)/5)*smooth((y+3)/5))
    for group,steps,strength in [('Fabric ease',5,.58),('Sleeve transition',8,.68)]:
        mod=o.modifiers.new(group,'SMOOTH')
        mod.vertex_group=group;mod.factor=strength;mod.iterations=steps
        o.modifiers.move(len(o.modifiers)-1,len(o.modifiers)-2)
    return p

def passenger(r):
    # A few disconnected hip faces from the helper mesh remain underneath
    # the slacks. Exclude only this hidden patch, including during squats.
    skin=part(r,'Skin')
    hip=skin.vertex_groups.new(name='Under slacks')
    idx=[v.index for v in skin.data.vertices if any(('Leg' in skin.vertex_groups[g.group].name or skin.vertex_groups[g.group].name=='Hips') and g.weight>.1 for g in v.groups)]
    hip.add(idx,1,'REPLACE')
    mask=skin.modifiers.new('Tailored coverage','MASK')
    mask.vertex_group=hip.name;mask.invert_vertex_group=True
    skirt=part(r,'Coat skirts')
    if skirt:
        # The old rigid overlay is retained for compatibility. Its hem and
        # silhouette now belong to the uninterrupted jacket surface.
        skirt.hide_render=skirt.hide_viewport=True

def deform(r,o):
    label=o['part'].split('.')[0]
    skin=label=='Skin'
    main=r['actor']=='mike'
    p=array(o)
    wt=weights_of(o)
    if r['actor'].startswith('npc_') and label in ('Binding','Jacket'):
        p=outerwear(r,o,p,wt)
    zero=np.zeros(len(p))
    def weight(k):return wt.get(k,zero)
    def shift(k,dest,f):
        amount=weight(k)*f
        wt[k]=weight(k)-amount
        wt[dest]=weight(dest)+amount
    def key(name,d,b,ex):shape(o,p,name,d,r,b,ex)
    if skin:
        delta=sum(hands(r,side,p,wt) for side,s in SIDES)
        p=sculpt(o,p,delta)
    # Refit both the exposed arm and the sleeve/cuff on the same radial field.
    if main and label in ('Skin','Henley','Binding'):
        delta=np.zeros_like(p)
        for side,s in SIDES:
            pivot,u,L=bonespace(r,side+'Arm')
            elbow,v,F=bonespace(r,side+'ForeArm')
            t=along(p-elbow,u);h=along(p-elbow,v)
            blend=smooth((t+4)/8)
            radial=p-elbow-(t*(1-blend))[:,None]*u-(h*blend)[:,None]*v
            mask=smooth((weight(side+'Arm')+weight(side+'ForeArm')-.12)/.65)
            # Taper from the triceps into the epicondyles and from the radial belly to the watch.
            amount=.199*gauss((t+9)/8.5)+.16*gauss(t/3.9)+.146*gauss((h-8)/8)+.068*gauss((h-F+5)/3.5)
            radial[:,1]*=1+.46*gauss((t+10)/7.8)
            delta-=radial*(amount*mask)[:,None]
        p=sculpt(o,p,delta)
    if r['actor']=='npc_b' and label in ('Skin','Jacket','Binding'):
        a,_,_=bonespace(r,'Neck')
        x,y,z=(p-a).T
        fac=gauss((z-1)/5)*smooth((10-abs(x))/3)*smooth((9-z)/4)
        p=sculpt(o,p,np.stack([-.143*x,-.119*y,.39*gauss(y/5)],1)*fac[:,None])
    if skin:
        neck,_,_=bonespace(r,'Neck')
        x,y,z=(p-neck).T
        g=gauss((z-1)/4)*smooth((9-z)/4)*smooth((11-abs(x))/4)
        key('Neck tension',np.stack([-.07*x,-.04*y,.61+.16*abs(x)],1)*g[:,None],'Neck',f'min(1,10*{BEND})')
    for side,s in SIDES:
        def bone(k):return bonespace(r,side+k)
        def auto(tag,q,k,scale=2):key(tag+'.'+side,q,side+k,f'min(1,{scale}*{BEND})')
        if skin:
            for f in DIGITS:
                k='Hand'+f+'1'
                a,v,l=bone(k)
                d=p-a;radial=d-along(d,v)[:,None]*v
                auto('Knuckle.'+f,radial*(.23*gauss(np.linalg.norm(d,axis=1)/1.66))[:,None],k,2.7)
        for k,parent in [('ForeArm','Arm'),('Leg','UpLeg')]:
            w=weight(side+k)+weight(side+parent)
            if w.max()<.1:continue
            arm=k=='ForeArm'
            a,v,l=bone(k)
            _,u,length=bone(parent)
            axis=unit(u+v)
            h=along(p-a,axis)
            cross=p-a-h[:,None]*axis
            radius=(4.6 if main else 4.1) if arm else 6.6
            g=smooth((w-.35)/.62)
            # Two linear segments with a slerped, untwisted midsection.
            region=smooth((radius*2.5-abs(h))/radius)*g
            mid=np.maximum(0,1-abs(h)/(radius*1.25))
            before=weight(side+parent)
            after=weight(side+k)
            wt[side+parent]=before*(1-region)+w*region*(h<0)*(1-mid)
            wt[side+k]=after*(1-region)+w*region*(h>=0)*(1-mid)
            wt[side+k+'Hinge']=w*region*mid
            front=unit(np.array([0,-1 if arm else 1,0])-axis*axis[1]*(-1 if arm else 1))
            lateral=np.cross(axis,front)
            # Correct each quadrant independently, including rotated elbow poles.
            for tag,vec in zip(('Inner','Outer','Medial','Lateral'),(front,-front,lateral,-lateral)):
                u0=along(cross,vec)/radius
                b=along(cross,np.cross(axis,vec))/radius
                outside=smooth(-u0)*gauss(b/.74)
                inside=smooth(u0)
                j=h/radius
                ridge=(.325*gauss(j/.39)-.064*gauss((abs(j)-.87)/.4))*outside
                compression=inside*(.13*gauss(j/1.48)+.094*gauss((j+.12*b)/.24))
                offset=-vec*((ridge+compression)*radius)[:,None]
                if not arm:
                    offset+=cross*(.14*gauss((abs(j)-.91)/.43))[:,None]
                else:
                    offset-=cross*(.066*gauss(j/.85))[:,None]
                if not skin:
                    fold=(.39*np.sin(3.23*h+.65*b)-.24*np.cos(1.77*h-.65*b))*gauss(j/1.54)
                    offset+=unit(cross)*(fold*(.17+inside))[:,None]
                m=r.data.bones[side+k].matrix_local.to_3x3()
                vx,_,vz=np.array(m).T@vec
                expr=f'min(1,1.65*{BEND})*max(0,({vx:.5f}*(x*y-z*w)+{vz:.5f}*(x*w+y*z))/sqrt(max(.0001,{BEND}*(1-{BEND}))))**2'
                key(('Elbow.' if arm else 'Knee.')+tag+'.'+side,offset*g[:,None],side+k,expr)
            if arm:
                fac=gauss((h+9)/5.2)*g
                auto('Flex',(.34*front+.049*cross-axis*.91)*fac[:,None],k,2.12)
        if weight(side+'Arm').max()>.01 or weight(side+'Shoulder').max()>.01:
            pivot,u,L=bone('Arm')
            x,y,z=(p-pivot).T
            t=along(p-pivot,u)
            area=smooth((r.data.bones["Neck"].head_local.z*100+3-p[:,2])/5)*gauss(x/9)*gauss((z+3)/10)*smooth((p[:,0]*s-6)/7)
            rear=smooth((y+1)/6)
            shift(side+'Shoulder',side+'Scapula',rear*.82)
            shift(side+'Shoulder',side+'Clavicle',.82)
            shift('Spine2',side+'Scapula',area*rear*.53)
            shift('Spine2',side+'Clavicle',area*(1-rear)*.43)
            shift(side+'Arm',side+'ArmHinge',.78*gauss((t-1)/6))
            if label in ('Bodice','Jacket','Skin','Henley','Binding'):
                folds=zero if skin else .26*np.cos(1.83*(z+.55*s*x)+y*.31)*gauss((z+8)/4)
                field=np.c_[-.088*x,.033*y,1.54-.076*z+folds]*area[:,None]
                X,Y,Z=[direction(r,side+'Arm',i) for i in range(3)]
                for tag,expr,d in [
                    ('Abduct',f'max(0,({s}*{X}-.47)*1.86)',field*.72),
                    ('Advance',f'max(0,-{Y})',np.c_[-.047*x,-1.23-.05*y,.77+folds]*area[:,None]),
                    ('Raise',f'max(0,{Z})',field*1.5),
                    ('Across',f'max(0,-{s}*{X})',np.c_[-s*.84-.04*x,-1.38-.08*y,.95+folds]*area[:,None])]:
                    key(tag+'.'+side,d,side+'Arm',expr)
        for k,tag in [('UpLeg','Hip'),('Foot','Ankle'),('Hand','Wrist')]:
            a,v,l=bone(k)
            dist=np.linalg.norm(p-a,axis=1)
            if k=='UpLeg':
                x,y,z=(p-a).T
                f=gauss((z+3)/8)*smooth((s*p[:,0]+1)/6)*smooth((18-abs(x))/6)
                if label not in ('Skin','Trousers','Denim','Skirt','Overlap','Blind hem','Jacket','Coat skirts'):continue
                front=smooth(-y/6)
                crease=(.64*gauss((z+3+.38*s*x)/1.45)+.39*np.sin(1.7*z+.44*s*x))*front
                auto(tag,np.c_[-.042*x,crease-.046*y,front*1.12]*f[:,None],k,1.45)
            else:
                if k=='Hand':
                    shift(side+k,side+'HandHinge',.87*gauss(dist/4.1))
                    shift(side+'ForeArm',side+'HandHinge',.49*gauss(dist/3.7))
                radial=p-a-along(p-a,v)[:,None]*v
                f=gauss(dist/(5.5 if k=='Foot' else 4.2))
                auto(tag,radial*(f*.145)[:,None],k,3.8)
        for k,stations in ROLL.items():
            if weight(side+k).max()<.001:continue
            a,v,l=bone(k)
            t=along(p-a,v)/l
            w=weight(side+k)
            curve=(*stations,1.)
            for j,b in enumerate(curve):
                factor=np.interp(t,curve,np.eye(len(curve))[j])
                wt[side+k+('Twist'+str(j+1) if b<1 else '')]=w*factor
    if skin:
        joint=np.zeros(len(p))
        for side,s in SIDES:
            a,v,l=bonespace(r,side+'ForeArm')
            joint+=gauss(np.linalg.norm(p-a,axis=1)/8.6)
        wt['Elbow blend']=joint
        mod=o.modifiers.new('Olecranon transition','CORRECTIVE_SMOOTH')
        mod.vertex_group='Elbow blend';mod.factor=.56;mod.iterations=3
        o.modifiers.move(len(o.modifiers)-1,1)
    set_weights(o,wt)
    o.modifiers['Skeleton'].use_deform_preserve_volume=label in ('Skirt','Overlap','Blind hem','Coat skirts')

def upgrade(r):
    helpers(r)
    if r["actor"].startswith("npc_"):passenger(r)
    for o in r.children:
        if o.type=='MESH' and 'Skeleton' in o.modifiers and o['part'].split('.')[0] in (
            'Skin','Jacket','Bodice','Henley','Binding','Denim','Trousers','Outseam','Selvedge','Skirt','Overlap','Blind hem','Coat skirts'):
            deform(r,o)
    r['joint_revision']=2
    bpy.context.view_layer.update()

if __name__=='__main__':
    for name in sys.argv[1:] or HEIGHT:
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'joints/old_models'/(name+'.blend')))
        r=bpy.data.objects[name]
        upgrade(r)
        bpy.context.preferences.filepaths.save_version=0
        path=OUT/('.'+name+'.joint.blend')
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
        path.replace(OUT/(name+'.blend'))
