"""Procedural summer verge, tree canopies and suburban valley."""
from common import *
r=Random(741)
rng=np.random.default_rng(6746)


def leaves():
    # Grow compound foliage, not a photograph on a flat horizon.
    n=768
    leaf=np.zeros((n,n,4),np.uint8)
    for k in range(77):
        t=r.random()*tau
        d=.42*sqrt(r.random())
        x=.5+d*cos(t)
        y=.5+d*sin(t)
        light=(1-y)*.68+r.random()*.32
        scale=r.uniform(.6,1)
        for j in range(184):
            a=r.random()*tau
            rad=r.random()**.49*scale
            u=x+rad*.107*cos(a)
            v=y+rad*.099*sin(a)
            lum=(.43+light*.82-.28*sin(a))*r.uniform(.58,1.27)
            col=tuple(int(c*lum) for c in (82,112,44))+(255,)
            cv2.ellipse(leaf,(int(u*n),int(v*n)),(r.randint(4,12),r.randint(3,7)),int(a*57),0,360,col,-1)
    mat('Summer foliage',diff=pic('Branches',leaf,png=True),both=False,cut=.36,cast=False,ao=0)
    # Seedheads and loose grass clumps at the base of the guardrail.
    blade=np.zeros((256,512,4),np.uint8)
    for i in range(420):
        x=int(r.triangular(17,490,255))
        length=r.uniform(32,238)*(.5+.43*sin(x*pi/510)**2)*sin(x*pi/510)
        dx=r.uniform(-70,70)
        y=256-length
        g=r.uniform(.51,1.19)
        colour=r.choice([(142,146,51),(101,126,46),(170,153,84),(82,100,36)])
        pts=np.int32([(x-3,256),(x+dx*.32,y+.31*length),(x+dx,y),(x+dx*.32+3,y+.32*length),(x+3,256)])
        cv2.fillConvexPoly(blade,pts,tuple(int(c*g) for c in colour)+(255,))
    blade[:,:,:3]=(blade[:,:,:3]*np.linspace(1,.62,256)[:,None,None]).astype('uint8')
    mat('Tall grass',diff=pic('Seed heads',blade,png=True),both=False,cut=.45,cast=False,ao=0)
    g=noise(rng,1024,1024,2)*11+noise(rng,1024,1024,16)*9+noise(rng,1024,1024,98)*14
    gr=original('gravel_floor_03').mean(2,dtype='f')
    g+=.55*(gr-gr.mean())
    mat('Grass',diff=pic('Sward',np.stack([105+g,116+g,54+g*.89],2)),tile=3.92,ao=0)
    mat('Trunk','494031',.88)
    mat('Slope','85965c',.93,ao=0)


def tree(x,y,z,h,near):
    shape=r.uniform(.44,.96)
    w=shape*h
    c=rgb(r.choice(['dbffd7','a5c4c0','fded96','81b597','b7db9b','b1bcaf']))
    if near:
        tube('Trunk',[(x,y-.4,z),(x,y+h*.33,z),(x-.054*h,y+h*.61,z)],[h*.03,h*.023,h*.007],7)
    for j in range(6 if near else 1):
        if j:
            a=j*tau/5
            q=V((x+.252*w*sin(a),y+r.uniform(.42,.73)*h,z+.252*w*cos(a)))
            radius=w*r.uniform(.48,.69)
            height=h*r.uniform(.32,.53)
            tube('Trunk',[(x,y+h*.277,z),q],[h*.015,h*.004],5)
        else:
            q=V((x,y+.67*h,z))
            radius=w*.85
            height=h*.76
        for k in range(3):
            a=k*pi/3+r.uniform(-.2,.2)
            side=V((sin(a),0,cos(a)))
            vertical=unit(V([cos(a)*r.uniform(-.63,.64),1.,sin(a)*r.uniform(-.55,.55)]))
            cc=np.stack([c*.45,c*.51,c,c*.91])
            u=side*radius*.5
            v=vertical*height*.5
            # Up-biased normals prevent adjacent leaves from turning black at card crossings.
            quad('Summer foliage',q-u-v,q+u-v,q+u+v,q-u+v,c=cc,norm=Y)
            quad('Summer foliage',q+u-v,q-u-v,q-u+v,q+u+v,c=cc,uv=((1,1),(0,1),(0,0),(1,0)),norm=Y)


def grass():
    for side in (0,1):
        with node('Verge'+str(side),(0 if not side else -9.5,0,0),ry(pi*side)):
            xx=V([6.72,6.79,7.1,7.7,8.7,9.2,9.6,10,12,14,16,17,18,19,24,32,48,84,152,330,630])
            yy=V([-.03,.008,.007,.005,.005,.002,-.01,-.08,-1.24,-2.56,-3.8,-4.25,-4.45,-4.45,-4.51,-4.6,-4.6,-4.7,-4.9,-6,-7])
            zz=np.r_[580,217,np.linspace(216,-216,161),-217,-580]
            pts=V([[(x,y+(r.uniform(-.25,.25) if 10<x<18 else 0),z) for x,y in zip(xx,yy)] for z in zz])
            cols=np.interp(xx,[6.72,6.87,7.45,9,16,19,48,630],[.25,.5,.9,1,.76,.56,.88,.56])
            c=np.repeat(np.broadcast_to(cols,(len(zz),len(xx)))[:,:,None],3,2)
            surface('Grass',pts,uv=pts[:,:,[0,2]]/3.79,c=c)
            for i in range(2760 if not side else 230):
                x=r.uniform(6.78,13)
                z=r.uniform(-69,80)
                y=np.interp(x,xx,yy)
                h=r.uniform(.09,.38) * (.63 if 7.1<x<9.15 else 1)
                with pose((x,y-.039,z),ry(r.random()*pi)):
                    for a in [0,pi*.5,pi,pi*1.5]:
                        with pose(r=ry(a)):
                            quad('Tall grass',(-h,0,0),(h,0,0),(h,h,.05),(-h,h,.05),c=.8,norm=Y)
            for i in range(380):
                x=r.uniform(13,37)
                z=r.uniform(-214,214)
                if -11<z<33 and x<24 and i%3:continue
                near=abs(z)<91 and x<26
                tree(x,np.interp(x,xx,yy)-.46,z,r.uniform(4.6,12),near)
            for i in range(290):
                x=r.uniform(31,122)
                tree(x,-5,r.uniform(-269,269),r.uniform(7,18),False)


def skyline():
    mat('Ridges','819b8d',.96,ao=0,both=True,cast=False)
    mat('Town','ffffff',.82,ao=0)
    mat('Balconies','c3bcad',.57,.07,ao=0)
    mat('Inlets','435260',.4,.22,ao=0)
    mat('Distant roof','4d5c66',.58,.29,ao=0,both=True)
    with node('Horizon'):
        for k,rad in enumerate([286,440,623]):
            t=np.linspace(0,tau,431)
            zscale=1.73 if k==0 else 1.44
            g=12+21*k+16*np.sin(t*4+1.1*k)**2+17*np.sin(t*7-1.27*k)**2+11*np.sin(t*21+k)**2+6*np.sin(t*32+k)**2
            g+=rng.normal(0,2.3,len(t))
            g[0]=g[-1]
            pts=[]
            colors=[]
            for f in np.linspace(0,1,10):
                d=rad+f*46+13*np.cos(t*18+k+f**2)+6*np.sin(t*32+f*3)
                pts.append(np.stack([np.sin(t)*d,g*f-19,np.cos(t)*d*zscale],1))
                shade=(.28+.2*f+.17*np.cos(t*18+k+f**2)+.076*rng.normal(size=len(t))).clip(.18,.91)
                colors.append(shade[:,None]*V([.72,.98,.78]))
            surface('Ridges',pts,c=colors)
        for i in range(236):
            x=r.choice([-1,1])*r.uniform(48,127)-5
            z=r.uniform(-209,210)
            w,d=r.uniform(7,16),r.uniform(6,14)
            levels=r.choice([2,2,3,3,4,5,7,9,10])
            h=levels*2.89
            with pose((x,-4.63,z),ry(pi*.5*r.choice([-1,1])+r.uniform(-.15,.15))):
                c=r.choice(['d2c5b5','acada7','aba599','a39386','d1ccbd','f3eee7'])
                box('Town',0,h/2,0,w,h,d,c=c)
                box('Distant roof',0,h,0,w+.45,.34,d+.48)
                if levels>3:
                    box('Town',w*.26,h+.84,0,w*.31,2,d*.29,c=c)
                for k in range(levels):
                    box('Inlets',0,1.45+2.89*k,0,w*.93,1.7,d+.23)
                    box('Balconies',0,.6+2.89*k,0,w+.12,.91,d+1.06)
                for j in (-.42,-.21,0,.21,.42):
                    box('Town',w*j,h*.5,0,.27,h,d+.86,c=c)


def landscape():
    leaves()
    grass()
    skyline()
