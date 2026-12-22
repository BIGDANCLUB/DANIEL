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
    rho=1+.23*upper+.195*fore-.092*gauss((t-27)/3.3)-.055*cap
    blend=smooth((t-23)/9)
    ax=a*(1-blend)+b*blend
    dx=((rho-1)*ax*(1.11+.14*front)+.25*upper+.16*fore)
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
    x,y,z=p.T.copy()
    r=abs(x)
    # Flatten the front plate, sweep up the lower costal edge toward the sternum.
    e=z-(137.8+2.21*gauss(r/5)-.013*(r-10)**2+.06*r)
    k=smooth((-y-7)/8)*smooth((22-r)/4)
    target=-20.37+.021*(r-8.9)**2+1.89*gauss((r-19.7)/3.41)+.041*(z-144)**2
    p[:,1]+=(target-y)*k*.89*smooth((e+2)/4)*smooth((153-z)/6)
    p[:,1]+=k*(1.18*gauss((e+1.1)/1.4)-.74*gauss((e-1.45)/1.88))*(.46+.54*smooth(r/4))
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
    a=np.arctan2(z-136.9,24-r)
    folds=.27*np.sin(a*27+.26*r+.49)*gauss((z-137)/7.31)*gauss((r-17.9)/5.5)
    return folds+.16*np.sin(z*2.51-.75*r)*gauss((r-16)/6.2)*gauss((z-131.2)/6.3)

def corrective(w):
    # Elbow flexion is independent of global and parent rotations.
    from expression import add,array
    o=w.skin
    p=array(o)
    t,h,a,b=arm_frame(p)
    x,y,z=p.T
    for sign,side in [(1,'Left'),(-1,'Right')]:
        v=p.copy()
        fac=gauss((t-17.4)/6.33)*smooth((x*sign-19)/5.4)*smooth((z-127)/5.2)
        v[:,1]-=fac*(2.27*gauss((a+.1)/4.87)*smooth((-y-3.2)/4.6)+.44*smooth((y+1)/4))
        v[:,0]+=sign*a*.106*fac
        label='Flex.'+side
        add(o,label,v)
        key=o.data.shape_keys.key_blocks[label]
        drv=key.driver_add('value').driver
        var=drv.variables.new();var.name='bend';var.type='TRANSFORMS'
        target=var.targets[0];target.id=w.rig;target.bone_target=side+'ForeArm'
        target.transform_type='ROT_W';target.rotation_mode='QUATERNION';target.transform_space='LOCAL_SPACE'
        drv.expression='min(1,max(0,(1-abs(bend))*2.75))'
