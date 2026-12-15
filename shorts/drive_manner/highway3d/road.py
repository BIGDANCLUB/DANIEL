"""A divided expressway, 432 m of usable straight plus a distant run-out."""
from common import *
from landscape import landscape

rng=np.random.default_rng(241)
r=Random(216)


def pavement():
    # UV0 is for long wear, tar lines, road paint and patch seams. UV1, for aggregate.
    w,h=2048,6144
    x=(np.arange(w,dtype='f')/w*11.5-4.75)[None,:]
    z=(np.arange(h,dtype='f')/h*40)[:,None]
    gray=original('clean_asphalt',size=1024).mean(2,dtype='f')
    grain=np.tile((gray-gray.mean())*.87,(6,2))
    gray=original('asphalt_04').mean(2,dtype='f')
    base=np.tile((gray-gray.mean())*.43,(6,2))
    base+=grain+83+noise(rng,w,h,56,230)*3+noise(rng,w,h,6,120)*2
    base+=np.where(x<0,1.4,0)+np.where(x>3.5,4,0)
    base-=np.exp(-((x-6.65)/.33)**2)*26+np.exp(-((x+4.3)/.4)**2)*32
    base-=np.exp(-((x-3.31)/.026)**2)*11+np.exp(-((x+.19)/.025)**2)*7
    # Polished centres with a darker deposit either side of the tyre tracks.
    for center in (-1.75,1.75):
        for offset in (-.76,.76):
            a=x-center-offset-.047*np.sin(.31416*z+offset+center)
            base-=np.exp(-(a/.32)**2)*13-np.exp(-(a/.13)**2)*7
        base-=np.exp(-((x-center)/.43)**2)*5
    for _ in range(48):
        px=r.uniform(-4,6)
        pz=r.uniform(1,38)
        pts=np.int32([[(px+4.75+r.gauss(0,.013)+.003*k)*w/11.5,
                         (pz+.052*k)*h/40] for k in range(r.randrange(6,40))])
        cv2.polylines(base,[pts],False,r.uniform(26,63),r.choice((1,2)))
    # Worn markings. The 8 m dashes repeat every 20 m.
    paint=(abs(x-3.5)<.09)|(abs(x+3.5)<.08)|((abs(x)<.08)&((z+4)%20<8))
    flake=noise(rng,w,h,1.7)+noise(rng,w,h,6)*.44
    base[paint]=np.where(flake[paint]<-1.92,base[paint]+19,
        200+grain[paint]*1.2+flake[paint]*11)
    arr=np.stack((base*1.01,base*1.006,base*.986),2)
    pic('Surface',arr,93)
    arm=original('clean_asphalt','arm').copy()
    arm[:,:,2]=0
    mat('Asphalt',diff='Surface',nor=pic('Chippings',original('clean_asphalt','nor_gl',2048),94),
        arm=pic('Aggregate',arm),second=True,strength=.85,rough=.94,ao=0,cast=False)
    with node('Road'):
        for k in (0,1):
            with pose((-9.5*k,0,0),ry(k*pi)):
                xx,zz=np.meshgrid(np.linspace(-4.75,6.75,24),np.linspace(216,-216,217))
                xyz=np.stack([xx,np.zeros_like(xx),zz],2)
                surface('Asphalt',xyz,np.stack([(xx+4.75)/11.5,zz/40],2),
                    uv2=np.stack([xx/2.36,zz/2.36],2),norm=Y)
                for d in (-1,1):
                    # Keep the vanishing point continuous beyond the ends of the detailed stretch.
                    xx,zz=np.meshgrid([-4.75,6.75],[d*400+184,d*400-184])
                    surface('Asphalt',np.stack([xx,np.zeros_like(xx),zz],2),
                        np.stack([(xx+4.75)/11.5,zz/40],2),uv2=np.stack([xx/2.36,zz/2.36],2),norm=Y)
    gr=original('asphalt_02').mean(2,dtype='f')
    pic('Resurfaced',np.stack([gr*.63+5,gr*.63+6,gr*.64+7],2))
    mat('Repair',diff='Resurfaced',rough=.88,nor='Chippings',tile=2.36,cast=False,ao=0)
    mat('Tar','302f2d',.55,cast=False)
    mat('Line stud','dcdcd4',.29,.34)
    mat('Bead','fcfffa',.25,em='d6e2d0',glow=.42)
    with node('Maintenance'):
        for x,z,w,l in [(4.43,-5.3,.88,2.13),(5.28,13.8,2,1.3),(-1.65,5,2.45,4.6),
                      (.94,-16.7,1.26,2.6),(2.15,27.4,1.5,4.23),(5.55,45,1.2,1.38),
                      (2.44,-54.5,1.08,1.46),(-1.83,-35.88,2.91,5.21)]:
            with pose((x,.001,z),ry(r.uniform(-.035,.035))):
                sheet('Repair',(0,0,0),X*w,-Z*l,sub=(4,6),c=r.uniform(.7,1))
                p=V([(a*w*.5,.0004,b*l*.5) for a,b in [(-1,1),(1,1),(1,-1),(-1,-1),(-1,1)]])
                for a,b in zip(p,p[1:]):
                    pts=np.linspace(a,b,22)+rng.normal(0,[.005,0,.004],(22,3))
                    tube('Tar',pts,.006,5)
        for z in range(-204,210,20):
            for x in (0,3.5,-3.5):
                box('Line stud',x,.006,z,.095,.013,.093,.004)
                box('Bead',x,.008,z-.046,.064,.009,.004)


def barriers():
    photo('Cast concrete','concrete_floor_01',3.2,'e5e6e4',.35)
    photo('Absorber','concrete_block_wall',3.6,'dededb',.29)
    # Mildly oxidised steel, dirt blooms follow the rolled profile.
    g=174+noise(rng,1024,256,22,5)*5+noise(rng,1024,256,2)*6+noise(rng,1024,256,116,41)*7
    mat('Galvanised',diff=pic('Zinc',np.stack((g,g+1,g+1),2)),metal=.43,rough=.45,tile=1.7,both=True)
    mat('Post','999c9c',.5,.42)
    mat('Steel','d4d6d2',.32,.83)
    mat('Base','494e50',.56,.6)
    mat('Reflector','ee820b',.24,.28,em='ed5105',glow=.23)
    mat('Enamel','e6e5d8',.38,.2)
    mat('Bolt','8c8b83',.38,.81)
    mat('Wall seam','454846',.72)
    mat('Upper polycarbonate','70878d',.25,.18,alpha=.55,both=True)
    with node('Divider',(-4.75,0,0)):
        # Cross section of the central concrete barrier.
        profile=V([(-.52,0),(-.52,.17),(-.256,.53),(-.187,1.05),(-.17,1.07),(.17,1.07),(.187,1.05),(.256,.53),(.52,.17),(.52,0)])
        for a,b in zip(profile,profile[1:]):
            v=np.linspace(a,b,3)
            p=V([[(x,y,z) for x,y in v] for z in np.linspace(216,-216,161)])
            surface('Cast concrete',p,rev=False,c=np.tile(np.interp(v[:,1],[0,.2,.7,1.1],[.33,.6,.96,1])[:,None],(len(p),3)))
        for z in range(-216,217,6):
            for s in (-1,1):
                beam('Wall seam',(s*.256,.53,z),(s*.187,1.051,z),.012,.019,.0)
            if not z%12:
                cyl('Base',0,1.15,z,.028,.17,8)
                tube('Enamel',[(0,1.28,z-.027),(0,1.28,z+.027)],.099,14)
                tube('Reflector',[(0,1.28,z-.029),(0,1.28,z+.029)],.079,14)
    for side in (0,1):
        with node(['Rail','OppositeRail'][side],(0 if not side else -9.5,0,0),ry(pi*side)):
            box('Cast concrete',6.62,.049,0,.31,.102,432,step=4)
            # W beam, folded lips, lap joints, two carriage bolts at each stanchion.
            pro=V([(6.57,.397),(6.535,.409),(6.461,.445),(6.45,.47),(6.46,.496),
                   (6.532,.558),(6.533,.588),(6.46,.65),(6.45,.673),(6.461,.7),(6.54,.733),(6.573,.742)])
            for j,z in enumerate(range(-216,216,4)):
                near=not side and -64<=z<=72
                p=V([[(x,y,d) for x,y in pro] for d in [z,z+.032,z+3.98,z+4]])
                surface('Galvanised',p,rev=True,c=V([np.tile([c],(len(pro),3)) for c in [.46,.95,.95,.65]]))
                cyl('Post',6.651,.435,z,.068,.765,14 if near else 8)
                box('Post',6.584,.558,z,.12,.265,.09)
                if near:
                    cyl('Enamel',6.651,.816,z,.071,.032,16,b=.006)
                    for dy in (.469,.671):
                        tube('Bolt',[(6.438,dy,z),(6.458,dy,z)],.024,10)
                        tube('Steel',[(6.43,dy,z),(6.44,dy,z)],.017,6)
                if j%4==0:
                    cyl('Enamel',6.615,.96,z,.025,.41,8)
                    tube('Enamel',[(6.615,1.14,z-.028),(6.615,1.14,z+.028)],.103,14)
                    tube('Reflector',[(6.615,1.14,z-.03),(6.615,1.14,z+.03)],.082,14)
            for z in range(-216,216,4):
                if (-52<=z<80 and not side) or (side and 24<=z<104):continue
                h=3.67+(.53 if side else 0)
                box('Absorber',7.42,h/2,z+2,.19,h,3.98)
                box('Post',7.39,h*.5+.53,z,.354,h+1.1,.15)
                box('Base',7.212,h*.5+.53,z,.01,h+1.1,.22)
                box('Upper polycarbonate',7.42,h+.515,z+2,.035,1.03,3.97)
                for y in [1.1,2.23,h,h+1.05]:
                    box('Post',7.337,y,z+2,.16,.075,4)


def fittings():
    lettering('Exit','出口  2 km',(1536,456),'#f3fffa','#00764d',216,True)
    mat('Guide',diff='Exit',rough=.52)
    mat('Lamp','ebeddf',.35,.3)
    mat('Optics','c9d5d3',.21,.6)
    with node('Fittings'):
        for z in [-164,-61,58,175]:
            with pose((0,0,z)):
                for x in [-4.75,6.99]:
                    cyl('Post',x,3.9,0,.148,7.8,12)
                    cyl('Base',x,.3,0,.187,.6,12)
                    for y in (6.15,7.44):
                        cyl('Steel',x,y,0,.177,.31,12)
                for y in (6.15,7.44):
                    tube('Post',[(-4.75,y,0),(6.99,y,0)],.095,12)
                for i in range(12):
                    x=-4.75+i*11.74/12
                    tube('Post',[(x,6.15 if i%2 else 7.44,0),(x+.981,7.44 if i%2 else 6.15,0)],.046,7)
                box('Post',1.36,6.85,-.248,6.11,1.84,.11,.028)
                with pose((1.36,6.85,-.305),ry(pi)):
                    panel('Guide',0,0,.002,6.07,1.8)
                for x in (-1.54,-.51,1.01,2.49,4.22):
                    box('Steel',x,6.85,-.147,.08,1.77,.1)
        for i,z in enumerate(range(-207,208,36)):
            for k in (0,1):
                with pose((7.06 if k==0 else -16.56,0,z+14*k),ry(k*pi)):
                    cyl('Base',0,.41,0,.193,.82,10)
                    tube('Post',[(0,.2,0),(0,8.94,0),(-.06,9.31,0),(-.25,9.59,0),(-.68,9.78,0),
                         (-1.34,9.9,0),(-3.19,10.17,0)],[.136,.076,.073,.068,.064,.061,.05],12)
                    with pose((-3.48,10.17,0),rz(-.079)):
                        box('Post',0,0,0,1.01,.167,.471,.071)
                        box('Optics',-.12,-.083,0,.62,.052,.382,.019)
                        for x in (-.26,-.13,0,.13):box('Lamp',x,-.11,0,.105,.01,.32)


if __name__=='__main__':
    pavement()
    barriers()
    fittings()
    landscape()
    save('highway',0,dict(length=432,laneX=[1.75,-1.75],shoulderX=5.05,grassX=8.15))
