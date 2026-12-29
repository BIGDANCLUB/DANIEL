"""The rest drawing and its related poses, in screen units. Topological IDs stay fixed."""
from mesh import *
VOWELS='aa ih ou ee oh'.split()
BLINK='blink blinkLeft blinkRight'.split()
EMOTION='happy angry sad surprised relaxed scream worried openSmile closedSmile grin smile delight notice press smilingEyes'.split()
LOOK='lookUp lookDown lookLeft lookRight'.split()
KEYS=VOWELS+BLINK+EMOTION+LOOK

# half width, commissure, upper centre, lower centre, bow exponent, teeth depth, tongue fraction
REST=(17,323.48 if SOFT else 324.55,324.29,325.86,.65,0.,0.)
MOUTH={
 'aa':(15,323.7,315.2,336.4,.53,3.75,.43),
 'ih':(21.5,322.8,321,328.7,.63,3.15,.16),
 'ou':(9.6,325,319.7,331.3,.48,.3,.34),
 'ee':(22.6,322,319,333.1,.62,3.,.42),
 'oh':(12.2,325.2,315.4,335.6,.48,1.64,.49),
 'happy':(23.4,320.3,322.1,334.3,.75,2.45,.58),
 'angry':(17,327,323.4,324.8,.76,0.,0.),
 'sad':(15,327,323.5,324.6,.60,0.,0.),
 'surprised':(10.2,325.2,316.8,334.7,.53,.5,.51),
 'relaxed':(17.8,323.5,325,326,.67,0.,0.),
 'scream':(23.6,322,310.6,340.7,.53,5.25,.39),
 'worried':(22,329.5,319.6,330.1,.49,1.3,.61),
 'openSmile':(26.5,318.6,317.5,340.3,.74,4.1,.54),
 'closedSmile':(22.3,321.2,325.6,327,.73,0.,0.),
 'grin':(25,319.8,322.3,330.2,.79,5.1,.12),
 'smile':(21.6,321.8,325.,326.4,.78,0.,0.),
 'delight':(24.2,317.9,321.7,338.2,.69,3.3,.41),
 'notice':(11.2,325.,322.3,328.8,.54,.0,.35),
 'press':(13.,325.5,324.91,325.73,.47,0.,0.),
}
def lip(u,top,state=''):
    w,corner,a,b,p,_,_=MOUTH.get(state,REST)
    t=2*u-1
    f=max(0,1-t*t)
    bow=0
    if state not in MOUTH:bow=-.28*ga((abs(t)-.34)/.35)*f
    if state=='worried':bow=(.7*ga(t/.36)-1.85*ga((abs(t)-.64)/.23))*sqrt(f)
    if state=='grin':bow=-1.2*t
    # Extend the centre line to a tangent at the corners. A rounded aperture may close
    # to a very fine line without a fold in the terminal quads.
    mid=.5*(a+b)
    ypos=mix(corner,mid,f if b-a<6 else f**.88)+(.5*(a-b) if top else .5*(b-a))*f**p
    return w*t,ypos+bow

# All lashes use the same lid interpolant as the edge of the skin.
rim=Curve([(0,244.8,244.8),(.055,240.94,248.65),(.18,234.55,252.17),
           (.32,230.86,254.52),(.445,229.52,255.31),(.54,229.74,255.23),
           (.68,230.61,253.68),(.80,232.74,250.23),(.928,235.54,243.24),
           (1,235.85+.0005/S,235.85+.0005/S)])
def state_of(state,s):
    if state in ('blinkLeft','blinkRight'):
        return 'blink' if (s==1)==(state=='blinkLeft') else ''
    return state
def closed(state):return state in ('blink','closedSmile','smilingEyes','delight')
def eyelid(u,top,state='',s=1):
    state=state_of(state,s)
    u=sat(u)
    x=26+61*u
    a,b=rim(u)
    h=max(0.,sin(pi*u))**.74
    wave=sin(pi*u)
    if closed(state):
        if state=='blink':
            y=247.1-3.48*u+7.15*wave
        else:
            y=245.5+1.0*u-9.5*wave
        return x,y+(-.046 if top else .046)*h
    if SOFT:
        a-=1.17*h
        b+=.34*h
    if state=='relaxed':
        a+=2.9+10.6*wave
        b+=2.9-1.25*wave
    elif state in ('happy','grin','openSmile','smile'):
        v={'happy':1.,'grin':.72,'openSmile':.9,'smile':.41}[state]
        a+=v*(1.75*h-1.)
        b+=v*(-3.65*h-1.)
    elif state in ('surprised','notice','scream'):
        v={'surprised':1.,'notice':.56,'scream':1.24}[state]
        a-=v*(7.4*h-.8)
        b+=v*(2.1*h+.8)
    elif state in ('sad','worried'):
        v=1 if state=='worried' else .69
        slope=v*6.6*(u-.45)
        a+=slope+3.65*h*v
        b+=slope-.48*h
    elif state=='angry':
        t=h*smooth((1.-u)/.16)*smooth(u/.15)
        a+=8.4*(1-u)+3.68*t
        b+=8.4*(1-u)-5.15*t
    return x,a if top else b

# Inner, centre, outer offsets from the reference brow arc.
BROW={
 'blink':(4,4,2),'surprised':(-12,-10,-7),'angry':(21,4,-6),'worried':(-24,3,15),
 'sad':(-19,1,10),'notice':(-6,-6,-2),'scream':(-16,-9,-3),
 'relaxed':(5,6,4),'smilingEyes':(1,1,3),'happy':(-1,-4,0),'openSmile':(-1,-3,1),
 'closedSmile':(2,-3,1),'grin':(1,-4,1),'delight':(-3,-6,0),'smile':(0,-1.2,0)}
def eyebrow(u,state,s):
    state=state_of(state,s)
    a,b,c=BROW.get(state,(0,0,0))
    dy=a*(1-u)+c*u+(b-(a+c)/2)*sin(pi*u)
    if state=='grin':dy-=1.2*(1-u)*s
    x=20+77*u
    y=209-10.1*sin(pi*u)**.74-2*u+dy
    w=4.12*(sin(pi*u)**.79)*(.72+.43*u)+.026
    return x,y,w
