from birds import *
from random import Random
Z=.51
PEG=.272
SMALL=.098
BIG=.182

def front(s,r,peg=1,plug=False,bark=False):
    m=s.mat('ffbb69','d5854b',.9,9) if not bark else s.mat('a16244','71403b',.9,9)
    if r<.003:
        s.box((0,.018,.39),(.6,.036,.78),m)
    else:
        # Tunnel and outer face share the exact circle, including the four corner rays.
        a=np.sort(np.r_[np.linspace(0,2*pi,97)[:-1],[np.arctan2(z,x)%(2*pi) for z in (-Z,.78-Z) for x in [-.30,.30]]])
        c,b=np.cos(a),np.sin(a)
        edge=np.minimum(.30/np.maximum(1e-7,abs(c)),np.where(b>0,.78-Z,Z)/np.maximum(1e-7,abs(b)))
        def ring(d,y):
            return np.stack([d*c,np.full_like(c,y),Z+d*b],1)
        for y in (0,.036):
            s.surface(np.array([ring(r,y),ring(edge,y)]),m)
        s.surface(np.array([ring(r,0),ring(r,.036)]),s.mat('b96136','834330',.82,10))
        s.surface(np.array([ring(edge,0),ring(edge,.036)]),m)
    stain=s.mat('e89651' if not bark else '804539',width=0,lit=.34)
    for x,z,h in [(-.248,.53,.19),(.212,.57,.13),(.189,.142,.084),(-.176,.12,.045),(-.201,.281,.075),(.268,.34,.08)]:
        a=np.linspace(-1,1,19)
        s.line(np.stack([x+.006*np.sin(4*a),a*0-.001,z+h*a],1),.003*(1-a*a)+.0001,stain)
    for x,z in [(-.234,.184),(.226,.375)]:
        s.oval((x,-.001,z),(.013,.002,.033),stain)
        s.oval((x,-.003,z),(.008,.002,.023),m)
    if not bark:
        for i in (-1,1):
            for z in (.046,.742):
                s.oval((i*.266,0,z),(.012,.005,.012),s.mat('c2794a','91482b',.4,11))
    if peg>0:
        dowel(s,peg)
    elif plug:
        s.oval((0,-.002,PEG),(.032,.004,.032),stain if plug==True else s.mat('522535'))
    s.peg=s.origin+s.transform@vec(0,-.13,PEG) if peg else None

def dowel(s,k=1):
    s.cylinder((0,0,PEG),(0,-.233*k,PEG),.032,s.mat('f39947','b45531',.84,11),32)
    s.oval((0,-.233*k,PEG),(.033,.009,.033),s.mat('ffcf75','f3963f',.7,12),n=32)
    for i in (1,2):
        a=np.linspace(0,2*pi,28)
        s.line(np.stack([.011*i*np.cos(a),a*0-.243*k,PEG+.011*i*np.sin(a)],1),.0016,s.mat('db8437',width=0,lit=.83))

def house(s,r=SMALL,roof=1,vents=1,peg=1,clean=True,door=0,cut=False,drain=True,plug=False,cap=True):
    pine=s.mat('f5a55c','ba633b',.94,3)
    trim=s.mat('c1723e','893d32',.78,10)
    brass=s.mat('ffca56','b26738',.68,12)
    slate=s.mat('24998d','13576b',.94,15)
    if cut!='front':front(s,r,peg,plug)
    s.box((0,.46,.39),(.6,.04,.78),pine)
    s.box((0,.24,.019),(.602,.48,.038),trim)
    if drain:
        for x in (-.178,.178):
            for y in (.132,.344):
                for z in (-.001,.039):
                    s.oval((x,y,z),(.028,.028,.002),s.mat('482333',width=.45,lit=.8))
    for i in (-1,1):
        if cut=='side' and i==1: continue
        with at(s,(i*.282,.238,.754),rx(0)@ry(-door if i==1 else 0)):
            s.box((0,0,-.344),(.036,.404,.744),pine)
            if vents:
                for j in (-1,0,1):
                    for sign in (-1,1):
                        s.oval((sign*.018,.104*j,-.065),(.004,.03*vents,.03*vents),s.mat('582c37','382438',.55,10),n=28)
            if clean and i==1:
                for j in (-1,1):
                    s.box((.02,.15*j,-.007),(.01,.055,.082),brass)
                    s.cylinder((.028,.15*j-.032,0),(.028,.15*j+.032,0),.014,trim)
                s.oval((.024,0,-.643),(.031,.037,.026),brass)
    if cap:
        d=.48+.209*roof
        y=.48-d/2
        s.box((0,y,.808+roof*y*.26),(.61+.09*roof,d,.056),pine if roof==0 else slate,tilt=.26*roof)
        if roof:
            s.box((0,y,.775+roof*y*.26),(.683,d-.01,.018),trim,tilt=.26*roof)
            s.box((0,.24,.77+.24*roof*.26),(.6,.48,.024),pine,tilt=.26*roof)
            for i in (-1,1):
                v=np.array([[i*.3,.48,.78],[i*.3,0,.78],[i*.3,.48,.78+.48*.26*roof]])
                s.mesh(v,np.array([[i,0,0]]*3),np.array([[0,1,2]]),pine)
            s.box((0,.472,.78+.24*.26*roof),(.60,.018,.48*.26*roof),pine)
    
def pole(s,cone=1):
    steel=s.mat('b2cfd9','627a92',.9,3)
    s.cylinder((0,.24,-4),(0,.24,0),.059,steel,32)
    s.box((0,.24,-.022),(.29,.24,.044),steel)
    if cone:
        a=np.linspace(0,2*pi,73)[:-1]
        def ring(r,z):return np.stack([r*np.cos(a),.24+r*np.sin(a),a*0+z],1)
        rad=.062+1.02*cone
        z=-.36-.58*cone
        s.surface(np.array([ring(rad,z),ring(.065,-.36)]),s.mat('44b6ae','22637b',.94,14))
        s.surface(np.array([ring(rad,z),ring(rad,z-.032)]),steel)
        s.cylinder((0,.24,-.39),(0,.24,-.29),.086,steel)

def nest(s,p=(0,.239,.04),k=1,eggs=0,babies=0,t=0,old=False):
    rng=Random(12)
    with at(s,p,I,k):
        moss=[s.mat(a,b,.51,1) for a,b in [('a2b652','686737'),('8d9a44','56452d'),('d7b267','8f5031'),('ffe7b5','bd8551')]]
        s.oval((0,0,.047),(.231,.186,.054),moss[2],n=32)
        for j in range(3):
            for i in range(21):
                a=2*pi*(i+j*.38)/21
                s.oval(((.182-j*.013)*cos(a),(.145-j*.012)*sin(a),.05+.031*j+rng.random()*.012),(.04,.069,.032),moss[2 if old else rng.choice([0,1,2]) if j<2 else 3],rz(a)@rx(.24*sin(8*a)),n=12)
        for i in range(eggs):
            a=i*2*pi/6
            x,y=(0,0) if i==6 else (.092*cos(a),.083*sin(a))
            s.oval((x,y,.133),(.041,.039,.056),s.mat('fff7df','eac3b5',.67,4),ry(.42*cos(a)),n=24)
            for j in range(5):
                q=rng.random()*2*pi
                s.oval((x+.022*cos(a)+.021*cos(q),y+.021*sin(q),.18),(.003,.003,.003),moss[2],n=8)
        for i in range(babies):
            chick(s,((i-1)*.10,0,.1),.95,.5+.5*sin(10*t+2*i),pi-.32*(i-1))
