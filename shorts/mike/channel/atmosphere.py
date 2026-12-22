"""Procedural fire, airborne embers and distant wind-blown smoke."""
import cv2
import numpy as np
cv2.setNumThreads(1)

def sat(a):
    return np.clip(a,0,1)

def smooth(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)

def rgb(*v):
    return np.array(v,dtype="f")

def grid(w,h):
    y,x=np.mgrid[0:h,0:w].astype('f')
    return x/w,y/h

def turbulence(x,y,seed,octaves=6,gain=.54):
    rng=np.random.default_rng(seed)
    data=rng.standard_normal((512,512),dtype='f')
    a=0
    for j in range(octaves):
        a=a+gain**j*cv2.remap(data,x+17*j,y+33*j,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
        x,y=1.64*x+1.19*y,1.64*y-1.19*x
    return a

def blur(a,r):
    if r>6:
        h,w=a.shape[:2]
        s=max(2,int(r/3))
        little=cv2.resize(a,(w//s,h//s),interpolation=cv2.INTER_AREA)
        return cv2.resize(blur(little,r/s),(w,h),interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(a,(0,0),r)

def sparks(w,h,seed,count):
    r=np.random.default_rng(seed)
    glints=np.zeros((h,w,3),'f')
    for depth,n in enumerate([count,int(count*.13),int(count*.022)]):
        buf=np.zeros_like(glints)
        for i in range(n):
            x=int(r.uniform(0,w))
            y=int(h*r.uniform(.04,1)**.83)
            size=r.uniform(.25,1.66)*[1.2,2.4,6.1][depth]*h/1440
            length=size*r.uniform(.7,5.8)
            dx=int((x*.8/w-.6+r.normal()*.22)*length)
            p=r.uniform(.25,1.1)
            cv2.line(buf,(x,y),(x+dx,y-int(length)),(p,p*r.uniform(.17,.64),p*.045),max(1,int(size)))
        glints+=blur(buf,[.53,1.65,4.8][depth]*h/1440)*[1,.86,.78][depth]
    return glints+blur(glints,6*h/1440)*rgb(3.4,1,.3)

def inferno(w,h):
    # Vary the lateral displacement with height to roll the flame fronts.
    x,y=grid(w,h)
    u=x*1.78
    a=turbulence(u*3.2,y*3.2,119)
    b=turbulence(u*3.3,y*3.3,442)
    xx=u+.054*a+.066*(1-y)
    yy=y+.045*b
    curls=turbulence(xx*6,yy*3.1,9,7,.58)
    tongues=turbulence(12*xx+.26*curls,4*yy+.25*curls,801,6,.56)
    thin=turbulence(29*xx+.34*curls,15*yy+.36*tongues,17,5)
    ridge=np.abs(.41*curls+.48*tongues+.14*thin)
    flank=.26*np.exp(-((x-.64)/.145)**2)-.18*np.exp(-((x-.31)/.245)**2)
    heat=1.66*(y-.48-flank)+.16*curls+.21*tongues+.047*thin+.085*a
    # Layer hot rims over wider amber tongues, keeping black smoke between.
    heat+=.21*np.exp(-ridge*6)+.08*np.sin(7*ridge)
    scale=np.array([-.44,-.16,-.055,.06,.19,.39,.61,.93,1.5])
    colors=np.array([[8,13,22],[28,23,28],[77,26,12],[154,35,8],[227,67,9],
                     [255,127,17],[255,188,50],[255,240,148],[255,255,238]],dtype='f')/255
    light=np.stack([np.interp(heat,scale,c).astype('f') for c in colors.T],axis=2)
    smoke=turbulence(u*4+.37*b,y*4+.32*a,423,8,.58)
    soot=smooth(.06,.67,.42*smoke+.13*a+.31-1.55*(y-.24))
    underside=sat(.38-.38*smoke+.12*b)
    ambient=rgb(.016,.032,.058)+rgb(.13,.16,.19)*underside[...,None]
    ambient+=rgb(.47,.093,.012)*(sat(.19+1.7*y-.21*smoke)*smooth(.12,.66,y))[...,None]
    light+=soot[...,None]*(ambient-light)
    light+=blur(light,58*h/1440)*rgb(.24,.16,.075)
    light*=1-.58*smooth(.74,1.05,y)[...,None]
    light*=1-.26*((x-.46)**2+(y-.54)**2)[...,None]
    return sat(blur(light,.98*h/1440)+sparks(w,h,610,1030))

def smoke_trail(image):
    h,w=image.shape[:2]
    x,y=grid(w,h)
    # Prevailing wind blows from the roof line to the left.
    noise=turbulence(13*x,9*y,740)
    eddy=turbulence(30*x+.43*noise,22*y+.4*noise,46)
    t=sat((.45-x)/.45)
    centre=.34-.27*np.sqrt(t)+.023*np.sin(9*t)
    width=.013+.072*t
    density=(1.05-abs((y-centre)/width+.32*noise)+.23*eddy)
    sky=smooth(.42,.28,y)*smooth(.455,.399,x)
    mask=blur(sat(density)*sky*(.88-t*.39),4*w/2560)
    tint=rgb(.082,.094,.162)+rgb(.16,.122,.115)*sat(.38+.22*eddy+.23*noise)[...,None]
    return image+(tint-image)*mask[...,None]
