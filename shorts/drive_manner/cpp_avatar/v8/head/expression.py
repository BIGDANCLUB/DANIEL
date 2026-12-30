"""The rest drawing and its related poses, in screen units. Topological IDs stay fixed."""
from mesh import *
VOWELS='aa ih ou ee oh'.split()
BLINK='blink blinkLeft blinkRight'.split()
EMOTION='happy angry sad surprised relaxed scream worried openSmile closedSmile grin smile delight notice press smilingEyes'.split()
LOOK='lookUp lookDown lookLeft lookRight'.split()
KEYS=VOWELS+BLINK+EMOTION+LOOK

# half width, commissure, upper centre, lower centre, bow exponent, teeth depth, tongue fraction
# Keep the original registration as the fixed guide for fairing and UVs.
GUIDE=(17,323.45 if SOFT else 324.5,324.38,325.82,.71,0.,0.)
REST=(GUIDE[0],GUIDE[1]-.0006/S,324.51,325.74,.6,0.,0.)
SMILE_WIDTH=REST[0]*1.12
SMILE_CORNER=REST[1]-.0022/S
CHEEKS={'smile':1.,'closedSmile':1.07,'happy':1.1,'openSmile':1.15,
        'delight':1.23,'smilingEyes':.86}
MOUTH={
 'aa':(15,323.7,315.2,336.4,.53,3.75,.43),
 'ih':(21.5,322.8,321,328.7,.63,3.15,.16),
 'ou':(9.6,325,319.7,331.3,.48,.3,.34),
 'ee':(22.6,322,319,333.1,.62,3.,.42),
 'oh':(12.2,325.2,315.4,335.6,.48,1.64,.49),
 'happy':(22.4,319.1,321.6,333.4,.71,2.1,.66),
 'angry':(17,327,323.4,324.8,.76,0.,0.),
 'sad':(15,327,323.5,324.6,.60,0.,0.),
 'surprised':(10.3,326.45,318.1,333.8,.51,.42,.81),
 'relaxed':(16.2,328.95,328.03,329.14,.67,0.,0.),
 'scream':(23.6,322,310.6,340.7,.53,5.25,.39),
 'worried':(22.25,328.35,320.38,332.43,.49,0.,.97),
 'openSmile':(24.35,321.25,319.05,333.25,.79,2.34,.83),
 'closedSmile':(20.5,318.9,324.38,325.68,.44,0.,0.),
 'grin':(25,319.8,322.3,330.2,.79,5.1,.12),
 'smile':(SMILE_WIDTH,SMILE_CORNER,323.79,325.03,.44,0.,0.),
 'delight':(24.,317.9,321.2,337.6,.72,2.75,.65),
 'notice':(11.2,325.,322.3,328.8,.54,.0,.35),
 'press':(13.,325.5,324.91,325.73,.47,0.,0.),
}
def mouth_pose(state):
    return GUIDE if state is None else MOUTH.get(state,REST)

def lip(u,top,state=''):
    w,corner,a,b,p,_,_=mouth_pose(state)
    t=2*u-1
    f=max(0,1-t*t)
    bow=0
    if state is None or state=='relaxed':
        bow=(.28*ga(t/.19)-.36*ga((abs(t)-.37)/.29))*f
    elif state not in MOUTH:
        bow=(.21*ga(t/.225)-.12*ga((t*t-.19)/.22))*f
        centre=mix(.5*(a+b),corner,t*t*(.69+.31*t**4))+bow
        width=.5*(b-a)*f**.49*(.93+.62*t**6)
        return w*t,centre+(-width if top else width)
    if state=='openSmile':
        return w*t,mix(corner,a if top else b,f**(.68 if top else p))
    if state in ('smile','closedSmile'):
        # The midline is soft through the centre. Let the lift gather at the ends.
        bow=.27*ga(t/.20)*f
        curve=t*t*(.50+.50*t*t)
        width=.5*(b-a)*f**p*(.82+1.86*t**6)
        return w*t,mix(.5*(a+b),corner,curve)+bow+(-width if top else width)
    if state=='worried':
        if top:
            y=a-.82*ga((abs(t)-.61)/.31)+.48*ga(t/.48)
            y=mix(corner,y,min(1.,1.68*f**.56))
        else:
            y=b+.58*ga((abs(t)-.6)/.26)
            y=mix(corner,y,min(1.,1.80*f**.48))
        return w*t,y
    if state=='grin':bow=-1.2*t
    # Extend the centre line to a tangent at the corners. A rounded aperture may close
    # to a very fine line without a fold in the terminal quads.
    mid=.5*(a+b)
    ypos=mix(corner,mid,f if b-a<6 else f**.88)+(.5*(a-b) if top else .5*(b-a))*f**p
    return w*t,ypos+bow

# All lashes use the same lid interpolant as the edge of the skin.
def rim(u):
    # Opposed arcs about the same canthal line. Use a single smooth curve
    # over the pupil so there is no straight segment across the crown.
    base=mix(244.8,240.15,u)+.8*smooth((u-.58)/.42)
    arc=u*(1-u)
    a=base-arc*(65.-32.9*u+7.1*u*u-7.4*u**5)
    b=base+arc*(49.+33*(1-u)**9+54*u**5+4.86*u*u)
    return a,b
lowered=Curve([(0,251.15,251.15),(.095,248.05,255.1),(.245,246.99,258.32),
              (.44,246.84,260.27),(.57,246.31,260.14),(.756,245.13,256.99),
              (.91,243.63,250.28),(1,242.64,242.64)])
def state_of(state,s):
    if state in ('blinkLeft','blinkRight'):
        return 'blink' if (s==1)==(state=='blinkLeft') else ''
    return state
def closed(state):return state in ('blink','closedSmile','smilingEyes','delight')
SMILE_ARCH={'closedSmile':6.3,'smilingEyes':5.7,'delight':7.05}
def eyelid(u,top,state='',s=1,*,rim_only=False):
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
            y=246.1+.45*u-SMILE_ARCH[state]*wave
        return x,y+(-.046 if top else .046)*h
    if SOFT:
        a-=1.17*h
        b+=.34*h
    if state=='relaxed':
        a,b=lowered(u)
        a-=.72*SOFT*h
    elif state in CHEEKS:
        # Ease the upper lash up slightly towards the inner eye. Match the
        # hidden contact edge under it to the rising lower lid so a full
        # additive blink still closes without crossing the two rims.
        lift=CHEEKS[state]*(.00140/S)*wave**2.5
        a-=lift if rim_only else .76*wave*ga((u-.32)/.26)
        b-=lift
    elif state=='grin':
        a+=.72*(1.75*h-1.)
        b+=.72*(-3.65*h-1.)
    elif state in ('surprised','notice','scream'):
        v={'surprised':1.,'notice':.56,'scream':1.24}[state]
        a-=v*(7.4*h-.8)
        b+=v*(2.1*h+.8)
    elif state=='worried':
        slope=5.7*(u-.46)
        a+=slope-4.6*h
        b+=slope+.81*h
    elif state=='sad':
        slope=6.5*(u-.45)
        a+=slope+5.7*h*smooth((1.-u)/.13)
        b+=slope-.61*h
    elif state=='angry':
        t=h*smooth((1.-u)/.16)*smooth(u/.15)
        a+=8.4*(1-u)+3.68*t
        b+=8.4*(1-u)-5.15*t
    return x,a if top else b

# Inner, centre, outer offsets from the reference brow arc.
BROW={
 'blink':(4,4,2),'surprised':(-12,-10,-7),'angry':(22,6,-5),'worried':(-26,-3,6),
 'sad':(-20,5,13),'notice':(-6,-6,-2),'scream':(-16,-9,-3),
 'relaxed':(7,12,6),'smilingEyes':(-2.6,-.4,2.1),'happy':(-5,-2.9,1.2),'openSmile':(-5.5,-3.3,1.),
 'closedSmile':(-4.4,-1.6,2.5),'grin':(1,-4,1),'delight':(-5.3,-3.8,.95),'smile':(-7.4,-3.15,2.45)}
def eyebrow(u,state,s):
    state=state_of(state,s)
    a,b,c=BROW.get(state,(-1.95,-.28,.77))
    dy=a*(1-u)+c*u+(b-(a+c)/2)*sin(pi*u)
    if state=='grin':dy-=1.2*(1-u)*s
    x=20+77*u
    y=208.46-8.89*sin(pi*u)**.86-1.6*u+dy
    w=3.35*(sin(pi*u)**.89)*(.71+.49*u)+.024
    if SOFT:
        y=204.77-4.79*sin(pi*u)**.94-1.95*u+dy
        w=2.69*sin(pi*u)**.76*(1.01-.09*u)*(.99-.46*smooth((u-.68)/.32))+.025
    if state in CHEEKS:
        x-=1.2*(1.-u)
        w*=.9+.1*u
    return x,y,w
