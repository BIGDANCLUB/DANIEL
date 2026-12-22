"""Centimetre sculpt in the bind pose, with corresponding tangent-space maps."""
from studio import *

def arm_frame(p):
    x,y,z=p.T
    r=abs(x)
    t=(r-21.35)*.451+(150.51-z)*.893
    h=(r-33.75)*.598+(125.97-z)*.802
    a=(r-21.35)*.893+(z-150.51)*.451
    b=(r-33.75)*.802+(z-125.97)*.598
    return t,h,a,b

def sculpt(p):
    x,y,z=p.T.copy()
    r=abs(x)
    s=np.sign(x)
    t,h,a,b=arm_frame(p)
    front=smooth((-y-1)/4)
    rear=smooth((y+1)/4)
    # Keep the chest and armpit independent from the inside of the upper arm.
    mask=smooth((r-18.7-.2*(138-z).clip(0,36))/3.55)*smooth((z-102)/8)*smooth((158-z)/7)
    upper=gauss((t-18.75)/9.4)
    fore=gauss((h-9.6)/8.7)
    cap=gauss((t-5)/6.8)
    sag=gauss((t-23)/4)
    rho=1+.276*upper+.225*fore-.092*gauss((t-27)/3.3)-.055*cap
    blend=smooth((t-23)/9)
    ax=a*(1-blend)+b*blend
    dx=((rho-1)*ax*(1.11+.14*front)+.51*upper+.16*fore)
    # Distinct outer triceps head and brachioradialis.
    dx+=.62*gauss((a-5.8)/2.3)*gauss((t-14.8)/6.1)
    dx+=.54*gauss((b-4.7)/2.7)*gauss((h-5.1)/5.8)
    dx-=.67*gauss((b+4.7)/2.5)*gauss((h-12.4)/6.5)
    dy=(y+2.6)*(rho-1)*.69
    dy-=front*(1.46*gauss((a+.3)/3.55)*gauss((t-18.4)/6.1)-.71*gauss((a-3.69)/1.38)*upper)
    dy-=front*(1.03*gauss((b-2.7+.22*h)/2.4)*gauss((h-8)/7.4)-.56*gauss((b+.46+.10*h)/1.15)*fore)
    dy+=front*.75*gauss((h+.15+.55*b)/1.24)*gauss(b/4.2)
    dy+=rear*(.98*gauss((a+2)/2.78)*upper+.82*gauss((a-3.72)/2.28)*gauss((t-15)/6.2)-.54*gauss((a-.72+.24*(t-17))/1.07)*upper)
    dy+=rear*.72*gauss((b-2.6+.21*h)/2.3)*gauss((h-9)/9)
    p[:,0]+=s*dx*mask
    p[:,1]+=dy*mask
    # Trapezius and neck. Stop well below the fitted mandible.
    k=gauss((z-160.4)/5.5)*smooth((168.2-z)/4)*smooth((16-r)/7)
    p[:,0]+=x*.155*k
    p[:,1]+=(y+.9)*.085*k
    p[:,2]+=1.19*gauss((r-12)/6.2)*gauss((z-157.8)/4.25)
    # Quads under denim, with a teardrop just medial to the kneecap.
    thigh=smooth((z-54)/11)*smooth((101-z)/16)*smooth((26-r)/5)
    p[:,0]+=s*thigh*(.62*gauss((r-21)/4.4)-.42*gauss((r-6)/3.7)*gauss((z-68)/9.5))
    p[:,1]-=thigh*front*(1.31*gauss((r-14.9-.09*(z-80))/4.73)+1.02*gauss((r-8.2)/3.83)*gauss((z-68)/6.2)+.81*gauss((r-21.2)/3.61))
    return p

def shirt(p):
    p[:,0]-=np.sign(p[:,0])*.94*gauss((abs(p[:,0])-20.61)/2.84)*gauss((p[:,2]-134.21)/3.29)
    x,y,z=p.T.copy()
    r=abs(x)
    # Flatten the front plate, sweep up the lower costal edge toward the sternum.
    e=z-(138.14+1.36*gauss(r/5)+.003*(r-10)**2-.018*r)
    k=smooth((-y-7)/8)*smooth((22-r)/4)
    target=-20.37+.021*(r-8.9)**2+1.89*gauss((r-19.7)/3.41)+.041*(z-144)**2
    p[:,1]+=(target-y)*k*.89*smooth((e+2)/4)*smooth((153-z)/6)
    p[:,1]+=k*(1.13*gauss((e+1.1)/1.4)-.65*gauss((e-1.45)/1.88))*(.46+.54*smooth(r/4))
    p[:,1]+=k*.8*gauss(r/1.35)*gauss((z-142)/6.85)
    p[:,1]+=k*.49*gauss((e+3.7)/2)
    border=r-19.6+.28*(z-146)
    p[:,1]+=smooth((-y-4)/5)*gauss((z-147)/6.2)*(1.26*gauss(border/1.27)-1.14*gauss((border-4.53)/3))
    t,h,a,b=arm_frame(p)
    p[:,1]+=gauss((t-11+.42*a)/1.24)*gauss((a-2)/5)*smooth((-y-3)/4)*.94
    k=smooth((y-1)/5)
    p[:,1]+=k*(1.17*gauss((r-8.14+.58*(z-150))/5.51)*gauss((z-151)/9.61)
               +1.57*gauss((r-14.3-.38*(z-136))/4.7)*gauss((z-135)/10.72)
               -.84*gauss((r-10-.58*(z-142))/1.88)*gauss((z-143)/7.5)
               -.51*gauss(r/1.83)*gauss((z-146)/15))
    return p

def apply(w):
    w.v[:N]=sculpt(w.v[:N])
    w.tree=cKDTree(w.v[:N])

def tension(v):
    x,y,z=v.T
    r=abs(x)
    # Unequal folds from a few local compression points along the belt.
    folds=np.zeros_like(x)
    for h,tilt,curv,center,length,wide,amp in [
            (110.5,.035,.004,1,14,.88,.42),(113.9,-.23,.015,-9,9,1.08,.46),
            (115.2,.21,-.008,10,7.1,.74,.36),(119.6,.32,.014,16,6.5,1.15,.24)]:
        u=x-center
        d=(z-h-tilt*u-curv*u**2-.46*np.tanh(y/6))/wide
        folds+=amp*(gauss(d)-.56*gauss((d+.99)*1.2))*gauss(u/length)
    folds+=.22*gauss((z-113.6+.3*x)/1.14)*gauss((x+15)/6.4)
    # Axilla tension radiates both into the chest and the sleeve.
    for j,(slope,reach,width,amp) in enumerate([(-1.02,8,.82,.23),(-.44,11,.76,.25),(.12,10,.67,.21),(.82,7.6,.62,.22),(2.21,5,.63,.18)]):
        u=21.65-r
        d=(z-136.65-slope*u-.24*j-.28*np.sign(x))/np.hypot(1,slope)
        folds+=amp*(gauss(d/width)-.56*gauss((d+.74)/width))*gauss(u/reach)*gauss((z-137)/8.3)
    return folds

def whiskers(r,z,x):
    waves=np.zeros_like(r)
    for level,slope,curve,reach,width,amp in [(90.9,.54,-.013,17,.73,.32),(90.4,.14,.002,13,.57,.30),
            (90.1,-.37,.008,13,.83,.3),(88,-.68,.012,9,.63,.23)]:
        d=(z-level-slope*r-curve*r*r-.52*np.sign(x))/width
        waves+=amp*(gauss(d)-.55*gauss((d+1.32)*.9))*gauss((r-4.7)/reach)
    return waves*smooth(r/3)*smooth((22-r)/6)

def bend(p,sign):
    x,y,z=p.T
    t,h,a,b=arm_frame(p)
    fac=gauss((t-18.75)/5.3)*smooth((x*sign-19)/5.4)*smooth((z-124)/4)
    return fac[:,None]*np.stack([sign*(a*.106+1.83*gauss((a-3)/4)),
           -(2.27*gauss((a+.1)/4.87)*smooth((-y-3.2)/4.6)+.44*smooth((y+1)/4)),np.full_like(a,1.1)],1)

def corrective(w):
    # Elbow flexion is independent of global and parent rotations.
    from expression import add,array
    o=w.skin
    p=array(o)
    for sign,side in [(1,'Left'),(-1,'Right')]:
        label='Flex.'+side
        add(o,label,p+bend(p,sign))
        key=o.data.shape_keys.key_blocks[label]
        drv=key.driver_add('value').driver
        var=drv.variables.new();var.name='bend';var.type='TRANSFORMS'
        target=var.targets[0];target.id=w.rig;target.bone_target=side+'ForeArm'
        target.transform_type='ROT_W';target.rotation_mode='QUATERNION';target.transform_space='LOCAL_SPACE'
        drv.expression='min(1,max(0,(1-abs(bend))*2.75))'
        for obj,orig,arm in w.knit:
            offset=bend(orig,sign)*smooth((arm[:,None]-.25)/.5)
            if abs(offset).max()>.001:add(obj,label,array(obj)+offset,w.skin)

def sleeve_weights(p,base):
    r,y,z=p.T.copy(); side=r>0;r=abs(r)
    t,h,a,b=arm_frame(p)
    u=smooth((z-120)/9)*smooth((r-11)/7.6)
    # Nonlinear blend across the deltoid, independent from the nearby rib cage.
    arm=smooth((r-17.2-.18*(146-z).clip(0,24))/8.8)
    arm=np.maximum(arm,smooth((t-6)/9)*smooth((r-21.7)/3.73))
    arm*=smooth((z-132)/6.24)
    shoulder=smooth((r-10)/12)*.68*smooth((z-132)/10)
    buf=np.zeros_like(base)
    for k,q in zip(['Right','Left'],[~side,side]):
        buf[:,list(weights).index(k+'Arm')]=q*arm
        buf[:,list(weights).index(k+'Shoulder')]=q*shoulder*(1-arm)
    buf[:,list(weights).index('Spine2')]=(1-arm)*(1-shoulder)
    return base+(buf-base)*u[:,None]

def relief(kind,r,z,back):
    # Analytic height in cm. The two halves of each atlas are anterior/posterior.
    g=gauss
    tint=np.ones_like(z)
    if kind=='Skin':
        t=(r-21.35)*.451+(150.51-z)*.893
        h=(r-33.75)*.598+(125.97-z)*.802
        a=(r-21.35)*.893+(z-150.51)*.451
        b=(r-33.75)*.802+(z-125.97)*.598
        peak=g((t-18.4)/6.38)
        swell=g((h-8.6)/8.77)
        if back:
            height=peak*(.78*g((a+2.2)/3.25)+.56*g((a-3.6)/2.66)-.37*g((a+.32*(t-16))/1.39))
            height+=.47*g((b+.33*h-3)/2.69)*swell-.24*g((b-.19*h+1.5)/1.31)*swell
            vessel=.119*g((b-.91*np.sin(h*.27)-1.1)/.28)*g((h-14)/7.2)
        else:
            e=t-23.6+.27*a
            height=.92*g((a+1.1)/4.17)*peak-.38*g((a-3.4-.11*(t-18))/1.46)*peak
            height-=.39*g(e/1.22)*g((a+1)/4.6)
            height+=swell*(.57*g((b-2.91+.17*h)/2.24)-.24*g((b+.22*h)/1.35)+.34*g((b+3.6)/2.38))
            height-=.29*g((h+.55*b+.43)/1.05)*g(b/3.7)
            path=a-1.62+.24*(t-17)+.44*np.sin(t*.6)
            vessel=.104*g(path/.245)*g((t-19.8)/7.65)
            vessel+=.11*g((b+.75+.65*np.cos(h*.49)-.08*h)/.285)*g((h-11)/9.03)
            vessel+=.098*g((b-1.52+.32*(h-6)+.29*np.sin(.65*h))/.212)*g((h-8)/5.11)
            vessel+=.08*g((b+2.9-.34*(h-6)+.21*np.sin(h*.7))/.21)*g((h-6)/5.4)
            tint-=.13*g(e/1.32)*g((a+1)/4.3)+.08*g((h+.4*b)/1.53)*g(b/4)
        gate=smooth((r-19)/4)*smooth((z-102)/7)*smooth((149-z)/6)
        return (height+vessel)*gate,1+(tint-1-vessel*.89)*gate
    if kind=='Henley':
        e=z-(138.14+1.36*g(r/5)+.003*(r-10)**2-.018*r)
        q=r-19.8+.28*(z-146)
        gate=smooth((22-r)/4)
        if not back:
            lower=g((e+.8)/1.09)*gate
            height=(-.31*lower+.4*g((e-1.52)/2.52)*gate-.41*g(r/1.31)*g((z-144)/6.71))
            height-=.59*g(q/1.46)*g((z-146)/6.5)
            tint-=.13*lower+.21*g(q/1.67)*g((z-146)/7.1)+.20*g(r/1.53)*g((z-141)/4.3)
        else:
            valley=g((r-10-.51*(z-142))/1.95)*g((z-143)/8.5)
            height=.77*g((r-14.3-.38*(z-136))/4.3)*g((z-135)/10.72)-.55*valley-.38*g(r/1.5)*g((z-144)/11)
            tint-=.17*valley+.13*g(r/2.1)*g((z-144)/11)+.236*smooth((r-15)/5)*smooth((z-135)/6)
        # At the underarm the grain compresses along the lines of pull.
        pleats=tension(np.stack([r,np.full_like(r,10 if back else -10),z],axis=-1).reshape(-1,3)).reshape(r.shape)*g((z-138)/11)
        for m,offset,amp in [(.45,-.62,.32),(.95,.28,.35),(2.39,-1.07,.31),(-1.28,.38,.22)]:
            d=(z-136.7-m*(r-20.6)-offset)/np.hypot(1,m)
            pleats+=amp*(g(d/.74)-.87*g((d-.8)/.53))*g((r-22.8)/6.9)*g((z-139.5)/7.51)
        # Gathered cloth is brightest on a ridge and darkens in the fold.
        # The rays get wider as they extend up and out across the deltoid.
        u=r-20.74
        for m,dy in [(.52,1.04),(.91,1.49),(1.61,1.61),(3.37,1.24)]:
            dist=(z-137.8-dy-m*u-.018*u*u)/np.hypot(1,m)
            spread=.34+.24*smooth(u/7)
            fold=g((dist-.65)/(spread*1.3))-.96*g(dist/spread)
            pleats+=.4*fold*g((r-24)/6.8)*g((z-142.65)/6.7)*smooth((u+.4)/2.9)
        height+=.98*pleats
        tint+=.95*pleats
        return height,tint
    if kind=='Denim':
        thigh=g((r-12.36)/6.5)*g((z-77.8)/18.7)
        wrinkles=g((z-54)/6.26)*(1 if back else .54)+.95*g((z-22)/6.16)
        k=np.sin(2.14*z+.85*r)+.63*np.sin(3.32*z-.52*r)
        tint+=(.15 if back else .97)*thigh+.49*g((r-15.7)/5.4)*g((z-56)/7.5)+wrinkles*(.37+.28*k)
        if not back:
            tint+=.97*whiskers(r,z,r)-.15*g((r-4)/6)*g((z-83)/15)
        return .164*wrinkles*k+(.0 if back else .49)*whiskers(r,z,r)+.84*thigh-.27*g((r-10.18-.08*(z-72))/1.46)*g((z-72)/11),tint
    t=np.arctan2(111-z,abs(12-r)+1.6)
    return .26*np.sin(t*22+.064*r+.002*(z-113)**2)*g((z-101)/17)+.145*np.cos(.76*r-.086*z)*g((z-63)/12),tint
def atlas(kind):
    import cv2
    cv2.setNumThreads(1)
    start,stop={'Skin':(95,156),'Henley':(105,168),'Denim':(12,114),'Crepe':(50,151)}[kind]
    extent=60 if kind=='Skin' else 38
    res=896
    z,r=np.meshgrid(np.linspace(start,stop,res,dtype='f'),np.linspace(0,extent,res,dtype='f'),indexing='ij')
    maps=[]
    for rear in [False,True]:
        H,tint=relief(kind,r,z,rear)
        dy,dx=np.gradient(H,(stop-start)/(res-1),extent/(res-1))
        n=norm(np.stack([-dx,-dy,np.ones_like(dx)],-1))
        maps.append(np.dstack([.5+.5*n,tint*.495]))
    pixels=np.hstack(maps)
    path=TMP/(kind+'-relief.png')
    cv2.imwrite(str(path),np.clip(pixels[::-1,:,[2,1,0,3]]*255,0,255).astype('uint8'))
    image=bpy.data.images.load(str(path))
    image.alpha_mode='CHANNEL_PACKED'
    image.colorspace_settings.name='Non-Color'
    return image,start,stop,extent

def relief_maps(w):
    from expression import array
    for kind in (['Skin','Henley','Denim'] if w.name=='mike' else ['Crepe']):
        image,lo,hi,extent=atlas(kind)
        mats=set()
        for label in (['Overlap','Skirt','Bodice'] if kind=='Crepe' else [kind]):
            ob=bpy.data.objects[label]
            p=array(ob);me=ob.data
            m=me.materials[0]
            ix=np.array([l.vertex_index for l in me.loops])
            ny=np.repeat(np.array([f.normal.y for f in me.polygons]),[f.loop_total for f in me.polygons])
            x,y,z=p[ix].T
            if kind=='Crepe':x=x.copy()
            uv=me.uv_layers.new(name='Sculpt')
            uv.data.foreach_set('uv',np.c_[.5*(abs(x)/extent+(ny>0)),(z-lo)/(hi-lo)].astype('f').ravel())
            if m in mats:continue
            mats.add(m)
            nt=m.node_tree;node=nt.nodes.new;wire=nt.links.new
            tc=node('ShaderNodeUVMap');tc.uv_map='Sculpt'
            tex=node('ShaderNodeTexImage');tex.image=image;tex.extension='EXTEND'
            wire(tc.outputs[0],tex.inputs[0])
            n=node('ShaderNodeNormalMap');n.uv_map='Sculpt'
            wire(tex.outputs[0],n.inputs[1])
            bs=nt.nodes['Principled BSDF']
            bump=bs.inputs['Normal'].links[0].from_node
            wire(n.outputs[0],bump.inputs['Normal'])
            if kind=='Crepe':continue
            mul=node('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=2.024
            wire(tex.outputs['Alpha'],mul.inputs[0])
            mix=node('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
            wire(bs.inputs[0].links[0].from_socket,mix.inputs[1])
            wire(mul.outputs[0],mix.inputs[2])
            wire(mix.outputs[0],bs.inputs[0])
