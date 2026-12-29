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
REST=(GUIDE[0],GUIDE[1]-.0006/S,*GUIDE[2:])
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
 'openSmile':(24.3,318.3,318.3,334.25,.70,2.75,.73),
 'closedSmile':(20.5,318.9,324.95,326.36,.78,0.,0.),
 'grin':(25,319.8,322.3,330.2,.79,5.1,.12),
 'smile':(SMILE_WIDTH,SMILE_CORNER,324.67,326.08,.79,0.,0.),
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
    if state not in MOUTH or state=='relaxed':bow=(.28*ga(t/.19)-.36*ga((abs(t)-.37)/.29))*f
    if state in ('smile','closedSmile'):
        # The midline is soft through the centre. Let the lift gather at the ends.
        bow=(.26*ga(t/.18)-.16*ga((abs(t)-.32)/.22))*f
        curve=t*t*(.68+.32*t*t)
        return w*t,mix(a if top else b,corner,curve)+bow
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
rim=Curve([(0,244.8,244.8),(.055,240.94,248.65),(.18,234.55,252.17),
           (.32,230.86,254.52),(.445,229.52,255.31),(.54,229.74,255.23),
           (.68,230.61,253.68),(.80,232.74,250.23),(.928,235.54,243.24),
           (1,235.85+.0005/S,235.85+.0005/S)])
lowered=Curve([(0,251.15,251.15),(.095,248.05,255.1),(.245,246.99,258.32),
              (.44,246.84,260.27),(.57,246.31,260.14),(.756,245.13,256.99),
              (.91,243.63,250.28),(1,242.64,242.64)])
def state_of(state,s):
    if state in ('blinkLeft','blinkRight'):
        return 'blink' if (s==1)==(state=='blinkLeft') else ''
    return state
def closed(state):return state in ('blink','closedSmile','smilingEyes','delight')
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
            arch={'closedSmile':6.3,'smilingEyes':5.7,'delight':7.05}[state]
            y=246.1+.45*u-arch*wave
        return x,y+(-.046 if top else .046)*h
    if SOFT:
        a-=1.17*h
        b+=.34*h
    if state=='relaxed':
        a,b=lowered(u)
        a-=.72*SOFT*h
    elif state in CHEEKS:
        # The visible upper lash and crease stay in place. Match the hidden
        # contact edge under the lash to the lower lid's displacement so a
        # full additive blink still closes without crossing the two rims.
        lift=CHEEKS[state]*(.00128/S)*wave**1.85
        if rim_only:a-=lift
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
 'closedSmile':(-3.6,-1.6,1.9),'grin':(1,-4,1),'delight':(-5.3,-3.8,.95),'smile':(-4.9,-2.1,1.2)}
def eyebrow(u,state,s):
    state=state_of(state,s)
    a,b,c=BROW.get(state,(-1.95,-.28,.77))
    dy=a*(1-u)+c*u+(b-(a+c)/2)*sin(pi*u)
    if state=='grin':dy-=1.2*(1-u)*s
    x=20+77*u
    y=209-10.1*sin(pi*u)**.74-2*u+dy
    w=3.97*(sin(pi*u)**.91)*(.67+.54*u)+.024
    return x,y,w
