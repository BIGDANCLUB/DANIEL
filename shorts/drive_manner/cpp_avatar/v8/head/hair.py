"""Crown, face-framing locks and the falling mantle, swept as two-sided lenses."""
from mesh import *
from face import surf,profile

# Cross sections from crown to nape. The fall flattens out over the shoulder blades.
capcurve=Curve([
 (9.,1,-2,-1,-3,5),(12,23,-3,30,-36,3),(20,49,-5,61,-65,-1),
 (32,72,-7,86,-87,-4),(48,92,-8,107,-107,-6),(70,111,-9,124,-126,-8),
 (95,126,-9,139,-144,-9),(119,136,-10,149,-159,-9),(145,142,-11,155,-170,-9),
 (170,146,-11,156,-175,-8),(199,147,-11,152,-178,-7),
 (240,145,-13,145,-179,-5),(275,144,-20,134,-181,-4),(310,144,-31,118,-183,-4),
 (375,146,-52,97,-187,-4),(429,152,-77,80,-192,-3),(505,158,-105,30,-199,-2),
 (610,165,-124,-8,-208,-1),(728,171,-128,-30,-215,0),(810,169,-125,-40,-212,0),
 (869,161,-117,-51,-204,0),(912,142,-106,-53,-188,0),(970,90,-96,-55,-129,0)])
def surface(y,a,dist=0):
    r,z0,f,b,x0=capcurve(y)
    sn,cs=sin(a),cos(a)
    return (x0+(r+dist)*sn,y,z0+((f-z0 if cs>0 else z0-b)+dist)*cs)
def wave(t):
    return sin(pi*sat(t))
def lock(name,fn,K,N,mat='Hair',bone='head',reverse=False,ao=1.,line=.68):
    """A sweep with a closed lenticular section. U runs across each face, V goes to the tip."""
    v=(len(PARTS)*.618034)%1
    m=Mesh(name,mat,bone,flip=reverse,line=line,var=v)
    for i in range(K+1):
        t=i/K
        row=[]
        for j in range(N):
            a=2*pi*j/N
            u=-cos(a)
            w=sin(a)
            p=fn(t,u,w)
            shade=(.33+.67*max(0,w)**.66)*(.68+.32*smooth(t*5))
            row.append(m.v(p,((u+1)/2,t),ao*shade))
        if i:m.span(prev,row)
        else:m.cap(row,fn(0,0,0),(.5,0))
        prev=row
    m.cap(row,fn(1,0,0),(.5,1),True)
    return m
def underlayer():
    m=Mesh('Crown lining','HairInner',ao=.48,line=.3)
    for i in range(19):
        t=i/18
        row=[]
        for j in range(48):
            a=(j/48-.5)*2*pi
            y=13+(95+134*smooth((abs(a)-.27)/1.13)+36*smooth((abs(a)-1.72)/.72)-13)*(1-cos(t*pi/2))
            x,y,z=surface(y,a,-6-17*smooth((y-151)/78))
            row.append(m.v((x,y,z),(j/48,t)))
        if i:m.span(prev,row)
        else:m.cap(row,(3,11,-3),(.5,0))
        prev=row
    def lining(t,u,w):
        y=mix(156,868-74*u*u,t)
        a=u*(1.58-.275*smooth((y-155)/83)*(1-smooth((y-298)/90)))
        return surface(y,pi-a,-16+8*w)
    lock('Silk lining',lining,16,40,mat='HairInner',bone='fall',line=.34,ao=.63)
def bangs():
    # Each row gives y, the two contours in the drawing, and the stand-off from the forehead.
    def fringe(name,keys,depth=4.,K=20,N=10,ao=1.):
        curve=Curve(keys)
        def at(t,u,w):
            y=mix(keys[0][0],keys[-1][0],t)
            l,r,d=curve(y)
            d+=3.0*ga((y-177)/52)*ga((l+r)/124)
            x=mix(l,r,.5+.5*u)
            rad,zc,f,b,xc=capcurve(y)
            cap=zc+(f-zc)*sqrt(max(.002,1-((x-xc)/rad)**2))
            base=surf(x,y)
            z=mix(cap-9,base,smooth((y-65)/78))
            return (x,y,z+d+depth*w*min(1.,(r-l)/12.)*(.4+.6*smooth(t*5)))
        return lock(name,at,K,N,ao=ao)
    # Central bang fans towards the inner corner on the viewer's left.
    fringe('Fringe main',[(47,6,11,9),(58,-6,17,12),(85,-17,24,13),(121,-22,25,12),(157,-23,22,12),(192,-17,14,12),(215,-19,3,13),(234,-26,-12,12),(246,-35,-34.8,9)],5.)
    fringe('Fringe split',[(51,7,11,10),(80,13,29,10),(121,19,35,11),(164,16,32,12),(199,9,24,11),(227,-.5,8,10),(249,-12.3,-12,8)],3.1)
    fringe('Fringe arc',[(48,9,11,9),(72,23,38,10),(102,32,50,10),(143,35,55,11),(175,35,53,12),(201,31,46,13),(222,23,35,12),(242,9,9.2,8)],3.8)
    fringe('Fringe ribbon',[(52,7,10,10),(85,26,32,13),(136,34,39,15),(180,30,36,15),(209,23,27,13),(227,12,14.2,12),(234,5,5.1,10)],1.4,18,6)
    fringe('Part left',[(47,6,10,9),(58,-28,0,10),(85,-57,-15,11),(119,-86,-20,10),(149,-90,-26,11),(181,-88,-59,12),(205,-87,-73,11),(218,-88,-82,9),(230,-90,-89.8,7)],4.8)
    fringe('Sweep left',[(49,4,9,10),(69,-24,-4,13),(102,-45,-14,14),(148,-54,-26,13),(190,-56,-40,12),(213,-64,-50,10),(226,-72,-65,8),(230,-76,-75.8,7)],3.6)
    fringe('Falling left',[(74,-9,-6,12),(118,-23,-13,14),(155,-23,-17,14),(188,-27,-20,14),(219,-34,-29,13),(237,-41,-40.8,8)],1.7,16,6)
    fringe('Part right',[(47,9,13,9),(61,22,52,10),(92,39,69,10),(122,53,81,11),(152,67,87,11),(183,76,91,10),(208,80,87,8),(232,79,79.2,7)],4.5)
    fringe('Thread right',[(78,41,43,11),(109,58,63,13),(150,74,79,13),(191,82,85,12),(221,81,83,10),(236,76,76.2,8)],1.5,16,6)
    fringe('Separation',[(88,5,7,14),(149,8,12,14),(187,4,10,15),(211,-3,2,15),(232,-14,-12,13),(245,-27,-26.9,9)],1.6,16,6)
    for s in (-1,1):
        # Hair combed over each temple, tucked behind the ear.
        for i in range(5):
            def crown(t,u,w):
                q=i+.72*u
                y0=9.7+33*max(0,1-q/4.7)**1.47
                yend=246+i*10
                y=mix(y0,yend,t*t)
                part=mix(3,9,smooth((y0-10)/26))
                a0=math.asin((part-capcurve(y0)[4])/capcurve(y0)[0])
                a1=.906+.175*q
                a=mix(s*a0,a1,1-(1-t)**3.31)
                a+=(.72-.078*i)*smooth((t-.56)/.40)
                a+=.1*smooth((t-.79)/.21)
                d=1.6+4.52*w-6*(1-smooth(t*7))-14*smooth((t-.82)/.18)
                x,_,z=surface(y,s*a,d)
                y-=min(1.,(y-9)/8)*smooth(t*10)*(3.1*w+2.1)*max(0.,1-t*1.23)
                return x,y,z
            lock('Temple.%d.%d'%(s,i),crown,18,8,reverse=s<0)
        def side(name,rows,K,N,thick):
            c=Curve(rows)
            def at(t,u,w):
                y=mix(rows[0][0],rows[-1][0],.5-.5*cos(pi*t))
                x,z,r,q=c(y)
                return (s*(x+r*u+.46*w*thick*min(1,r/3)),y,z-q*u+w*thick*min(1,r/3))
            lock(name+str(s),at,K,N,reverse=s<0)
        off=6 if s<0 else 0
        side('Cheek',[(42,10*s,97,1,.5),(49,39,104,12,6),(70,70,112,16,10),(107,90+off,106,17,13),
            (151,100+off,94,13,14),(200,103+off,74,11,13),(230,101+off,62,8,11),(257,97+off,58,6,8),(278,89+off,61,3.2,5),(296,72+off,78,.08,.14)],25,10,5)
        side('Wisp',[(96,84+off,101,1,1),(154,93+off,105,4,5),(204,95+off,93,3.7,5),
            (242,92+off,88,3,4),(263,87+off,88,2,3),(280,76+off,100,.08,.09)],17,6,2)
        side('Thread',[(105,92+off,92,1,1),(165,107+off,76,3.1,3.3),(212,109+off,46,2.6,3),
            (252,103+off,42,2,2.2),(285,94+off,48,1,1),(302,77+off,61,.045,.04)],18,6,1.5)
        side('Tress',[(77,77+off,104,1,1),(127,108+off,87,5,6),(175,128+off,77,4,6),
            (222,145+off,70,2.1,2.3),(277,154+off,62,1.8,1.6),(313,148+off,46,1,1.2),
            (339,130+off,26,.9,.85),(349,112+off,16,.05,.05)],23,6,1.4)
def lengths():
    # meridians continue over the occiput and fall to a stepped, pointed hem
    for layer,count in [(0,17),(1,12),(2,11)]:
        for j in range(count):
            a0=(j-(count-1)/2)*(3.28/(count-1))
            drift=sin(j*4.5+layer*1.84)
            L=955-58*(abs(a0)/1.7)**1.46-13*(1+drift)-[0,19,23][layer]
            def make(t,u,w):
                y=mix([11,34,164][layer],L,t**[1.6,1.38,1.05][layer])
                end=smooth((t-.8)/.2)
                taper=(.005+.995*smooth(t*6) if layer==1 else 1.)*(.003+.997*(1-sat((t-.78)/.22)**2)**.73)
                width=[.135,.065,.203][layer]*taper
                a=a0+width*u+.017*drift*sin(t*8)+.047*sin(2.7*a0)*sin(pi*t)
                a*=1-.16*smooth((y-124)/133)*(1-smooth((y-265)/105))
                a-=.18*end*(a0/1.66)+.063*end*drift
                d=([0,6.1*smooth(t*4)-2.6,-22][layer]+[8,4.5,10][layer]*w*taper)*(.43+.57*smooth(y/123))
                x,y,z=surface(y,pi-a,d)
                return x+end*4*drift,y,z+13*end*(1+sin(j*8.4))
            lock('Fall.%d.%02d'%(layer,j),make,[24,21,17][layer],[8,6,8][layer],bone='fall',ao=[.97,1,.79][layer])
def make_hair():
    underlayer()
    lengths()
    bangs()
    # Keep the helix clear, including the hidden reverse faces of the folded locks.
    for m in PARTS:
        if not (m.name.startswith(('Temple','Fall','Silk','Crown'))):continue
        for i,(x,y,z) in enumerate(m.p):
            if abs(x)<85 or not 140<y<367:continue
            fac=smooth((y-140)/99)*(1-smooth((y-275)/92))*smooth((abs(x)-85)/30)
            if m.name.startswith('Crown'):
                f=ga((z+10)/44)*fac
                m.p[i]=(x*(1-.109*f),y-7*f,z)
            elif z<42:
                m.p[i]=(x,y,z-fac*51*ga((z+15)/69))
