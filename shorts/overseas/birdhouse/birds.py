"""BH-004. Z up, bills point along local Y. Positions on the feet."""
import sys, os
from pathlib import Path
from math import pi, sin, cos, sqrt
from contextlib import contextmanager
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
W = HERE.parents[2]/'_work/overseas/birdhouse'
OUT = W.parent/'out'
LOOK = W/'look'
FRAMES = W.parent/'frames_bh'
for folder in [W,LOOK,OUT,FRAMES,W/'voice']:
    folder.mkdir(exist_ok=True,parents=True)
sys.path.append(str(HERE.parent/'doghouse'))
from look import Scene,Camera,vec,rx,ry,rz,axes,I,globe,lattice,LIGHT,unit
from sheets import title,TEAL,CREAM
BIRD_STYLE = "A"

def ease(x,a=0,b=1):
    u=max(0,min(1,(x-a)/(b-a)))
    return u*u*(3-2*u)

@contextmanager
def at(s,p,R=I,k=1):
    o,T=s.origin,s.transform
    s.origin=o+T@p
    s.transform=T@R*k
    try: yield
    finally:s.origin,s.transform=o,T

def pod(s,a,b,r,m,flat=1):
    d=np.subtract(b,a)
    s.oval(np.add(a,b)/2,(r,r*flat,np.linalg.norm(d)*.5+r*.42),m,axes(d),24)

def tuft(s,p,d,r,m):
    q=np.linspace(0,1,9)
    s.line(p+np.outer(q,d)+np.outer(np.sin(pi*q),[0,0,-.004]),r*(1-q**1.45)+.0002,m,12)

def eyes(s,i,p,angle,size,mood,blink=0):
    dark=s.mat('211524',width=0,lit=1,group=71,cast=False)
    light=s.mat('ffffff',width=0,lit=1,group=71,cast=False)
    iris=s.mat('301d2c',width=0,group=71,lit=1,cast=False,alt='ac5734')
    q=np.linspace(-1,1,19)
    with at(s,p,rz(-angle*i),size):
        if mood in ('sleep','happy') or blink>.78:
            s.line(np.stack([q,.18-.13*q*q,(.44 if mood=='happy' else -.21)*(1-q*q)],1),.047+.087*(1-q*q),dark)
        else:
            with at(s,(0,0,0),np.diag([1,1,1-blink])):
                s.oval((0,0,0),(1,.39,1.055),iris,n=32,mask=-globe(32)[:,2]-.416)
                s.oval((0,.078,.065),(.86,.34,.87),dark,n=28)
                for x,y,z,r in [(.31,.396,.37,.284),(-.31,.395,-.26,.127),(.071,.313,-.707,.07)]:
                    s.oval((x,y,z),(r,.066,r),light)
        if mood in ('angry','worried','surprise'):
            h={'angry':.8,'worried':1.28,'surprise':1.42}[mood]
            slope={'angry':.34,'worried':-.28,'surprise':0}[mood]
            s.line(np.stack([.68*i*q,.34-.04*q*q,h+slope*q+.115*(1-q*q)],1),.049+.063*(1-q*q),s.mat('996448' if mood!='angry' else '231626',width=0,lit=1))

def bird(s,p=(0,0,0),yaw=pi,t=0,k=1,style=BIRD_STYLE,mood='',tilt=0,turn=0,nod=0,fly=None,puff=0,chirp=0,tuck=0,headonly=False):
    sp=style=='S'
    fluff=style=='C'
    w,h,e,b={'A':(.091,.075,.023,.097),'B':(.106,.094,.031,.078),'C':(.093,.073,.021,.106),'S':(.089,.075,.019,.102)}[style]
    body=s.mat('ad6740' if sp else '8497ac','784338' if sp else '566081',1.08,1,alt='f8ddae' if sp else 'ffda9d',altshadow='d29d79')
    wing=s.mat('9c5435' if sp else '70859d','663435' if sp else '485471',.92,5,alt='efc286' if sp else 'd7e3eb',altshadow='abaac5')
    cap=s.mat('392f3e' if sp else '2d2b40','221e31',1.1,71,alt='fff9ed',altshadow='e6c7b9',warm=.65)
    bib=s.mat('30283b','211c2f',.9,71)
    milk=s.mat('fff6e1','eec5a4',.94,1)
    feet=s.mat('c67b54','894459',.72,11)
    beak=s.mat('81565a','382638',.65,7,lit=.28)
    blush=s.mat('ff998b',width=0,lit=.94,cast=False,group=71)
    breathe=sin(5*t)*.002
    blink=max(0,1-abs((t+.82)%3.2-1.6)/.085)
    with at(s,p,rz(yaw),k):
        if not headonly:
            for i in (-1,1):
                with at(s,(.032*i,0,.009+tuck*.067),rx(-tuck*1.1)):
                    pod(s,(0,0,0),(0,-.01,.054),.008,feet)
                    for j in (-1,0,1):
                        pod(s,(0,-.008,.001),(j*.014,.022-.005*abs(j),-.001),.006,feet)
            with at(s,(0,-.012,.112+breathe),rx(.74*tuck)):
                for i in (-1,0,1):
                    s.oval((i*.018,-.128,-.014),(.021,.082,.012),wing,rz(i*.125)@rx(.22+.11*sin(6*t)))
                g=globe(48)
                s.oval((0,0,0),(b+.009*puff,.107,.088+.01*puff),body,n=48,mask=g[:,1]-.04)
                # The bib is a colour boundary on the breast, never a separate solid.
                X,Y,H=globe(80).T
                fringe=.074*np.cos(24*X)+.13*abs(X)
                patch=np.minimum.reduce([.48+.19*H-abs(X),H-.018-fringe,Y-.1])
                breast=s.mat('fff6e1','eec5a4',.94,1,alt='2d2b40',altshadow='211e31')
                s.oval((0,.042,-.002),(.077,.071,.082),breast,n=80,mask=patch)
                for i in (-1,1):
                    if fluff:
                        for j in range(5):
                            tuft(s,[i*.071,.029,.024-.013*j],[i*(.05-j*.003),.015,-.022-j*.002],.018,milk)
                    with at(s,(i*(b-.029),.01,.035),ry(-i*(.095 if fly is None else 1.75+.93*fly))@rx(-.63 if fly is None else -.18)):
                        for j in range(3):
                            y=.009-.026*j
                            r=.106+.02*j if fly is None else .187-.014*j
                            s.oval((i*.012,y,-r*.51),(.018,.032,r*.53),wing,rx(.04-.19*j),n=24,mask=-globe(24)[:,2]-.69)
                        s.oval((i*.018,.001,-.044),(.027,.058,.064),wing,n=32,mask=-abs(globe(32)[:,2]+.37)+.097)
        hc=(0,.036+.058*tuck,.188+breathe-.066*tuck+(.012 if style=='B' else 0)+(.012 if mood=='surprise' else 0))
        with at(s,hc,rz(turn)@ry(tilt)@rx(nod)):
            start=len(s.verts)
            g=globe(64)
            x,y,z=g.T
            mask=np.minimum(.185-z+.125*x*x,y+.64)
            scarf=np.minimum.reduce([-.248-z,.16+(-z-.25)*.65-abs(x),y-.05])
            if sp:
                cap=s.mat('a24e2c','6a3231',1.08,71,alt='ffebcf',altshadow='e6c8ae')
                # Split chestnut crown and charcoal throat at the equator.
                f=lattice(33,64)
                lower=z[f].max(axis=1)<.01
                s.mesh(g*[w,.082,h],g,f[~lower],cap,mask)
                s.mesh(g*[w,.082,h],g,f[lower],s.mat('2d2b40','221e31',1.08,71,alt='ffebcf',altshadow='e6c8ae'),np.minimum(mask,-scarf))
                s.oval((0,.008,.021),(.066,.078,.058),s.mat('a6a6ae','7f7482',1,71),n=44)
            else:s.oval((0,0,0),(w,.082,h),cap,n=64,mask=np.minimum(mask,-scarf))
            for i in (-1,1):
                if fluff:
                    for j in range(4):
                        tuft(s,[i*.067,.014,.002-j*.012],[i*(.043-.003*j),.011,.012-j*.007],.015,milk)
                    tuft(s,[.009*i,0,.058],[.027,-.019,.03],.014,bib)
                # Cheek colour lies on the ellipsoid.
                a,q=np.mgrid[0:1:5j,0:2*pi:26j]
                ang=i*(.807+.195*a*np.cos(q))
                lat=-.424+.084*a*np.sin(q)
                s.surface(np.stack([(w+.001)*np.sin(ang)*np.cos(lat),.083*np.cos(ang)*np.cos(lat),(h+.001)*np.sin(lat)],-1),blush)
                eyes(s,i,(i*w*.501,.071,-.003),.514,e*(1.08 if mood=='surprise' else 1),mood,blink)
            op=max(chirp,1 if mood=='surprise' else .54 if mood=='happy' else 0)
            if op:
                s.oval((0,.089,-.023),(.014,.011,.012*op),s.mat('e36e69',width=0,lit=.95))
            for i in (1,-1):
                a=globe(28)
                v=a*[.016,.021 if not sp else .027,.007]
                v[:,0]*=1-.61*a[:,1]
                s.mesh(v@rx(i*.4*op).T+[0,.092,-.016+i*(.002+.008*op)],a,lattice(15,28),beak)
            s.oval((.003,.1,-.009+.01*op),(.005,.003,.002),s.mat('be9991',width=0,lit=1))
            s.heads=getattr(s,'heads',[])+[np.concatenate([v[:,:3] for v in s.verts[start:]])]

def chick(s,p,k=1,op=1,yaw=pi):
    with at(s,p,rz(yaw),k):
        down=s.mat('f8cc83','d08c65',1,1,alt='fff4d6',altshadow='ffdbaf')
        s.oval((0,0,.025),(.042,.044,.037),down)
        with at(s,(0,.01,.064+.012*op),rx(.3*op)):
            start=len(s.verts)
            s.oval((0,0,0),(.052,.045,.044),down,n=32,mask=.06-globe(32)[:,2])
            tuft(s,(0,0,.03),(.012,-.011,.029),.01,down)
            for i in (-1,1):
                eyes(s,i,(i*.028,.038,.003),.61,.01,'happy' if op>.68 else '')
            s.oval((0,.048,-.012),(.023,.012,.004+.02*op),s.mat('8b3446','5d2036',.55,12))
            for i in (-1,1):
                s.oval((0,.049,-.012+i*(.004+.017*op)),(.027,.019,.006),s.mat('ffb82e','ef7031',.52,5),rx(i*.45*op))
            s.heads=getattr(s,'heads',[])+[np.concatenate([v[:,:3] for v in s.verts[start:]])]

def raccoon(s,p=(0,0,0),yaw=pi,k=1,t=0,reach=None,tilt=0):
    gray=s.mat('a79b97','796f7e',1,1,alt='fff1d7',altshadow='e3c8b9')
    mask=s.mat('4a4050','352b40',.88,71,alt='c6afa0',altshadow='928393')
    cream=s.mat('fff0cf','e3bd9e',.98,71)
    with at(s,p,rz(yaw),k):
        for i in range(9):
            q=i/8
            s.oval((.22+.48*q,-.12,.18-.06*sin(q*pi)+.14*q*q+.047*sin(t*5)*q),(.129,.091,.103-.02*q),mask if i%2==0 else gray,ry(-.6*q))
        s.oval((0,0,.316),(.277,.246,.315),gray,n=44,mask=globe(44)[:,1]-.63)
        for i in (-1,1):
            s.oval((i*.155,.078,.059),(.091,.145,.059),mask)
            a=vec(i*.196,.089,.42)
            b=vec(i*.247,.218,.256+.02*sin(5*t)) if reach is None else reach[i]
            pod(s,a,b,.068,gray)
            s.oval(b,(.066,.078,.076),mask)
            for j in (-1,0,1):
                s.oval(b+[j*.034,.045,-.041],(.022,.04,.042),mask)
        with at(s,(0,.082,.626),ry(tilt)@rx(-.09)):
            start=len(s.verts)
            s.oval((0,0,0),(.32,.243,.242),gray,n=48,mask=-globe(48)[:,2]-.24)
            for i in (-1,1):
                s.oval((i*.218,0,.171),(.097,.058,.101),cream)
                s.oval((i*.218,.035,.171),(.078,.038,.077),mask)
                R=rz(-.47*i)@ry(.35*i)
                s.oval((i*.158,.189,.004),(.161,.047,.108),cream,R,n=32)
                s.oval((i*.155,.197,-.018),(.163,.051,.099),mask,R,n=32)
                eyes(s,i,(i*.129,.244,.002),.42,.054,'',max(0,1-abs(t%2.7-1.3)/.09))
                s.oval((i*.196,.226,-.074),(.032,.011,.014),s.mat('ec8c80',width=0,lit=.93),rz(-i*.6))
            s.oval((0,.224,-.092),(.119,.079,.078),cream)
            s.oval((0,.293,-.066),(.059,.035,.036),mask)
            s.oval((.012,.323,-.05),(.018,.005,.008),cream)
            s.line([(-.045,.298,-.111),(0,.307,-.123),(.045,.298,-.108)],.006,mask)
            s.heads=getattr(s,'heads',[])+[np.concatenate([v[:,:3] for v in s.verts[start:]])]
