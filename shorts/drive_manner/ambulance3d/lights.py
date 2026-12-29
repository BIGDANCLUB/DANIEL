"""Folded roof lenses, dual horns, front fascia, mirrors and rear combination lamps."""
from body import *

def node(role,k,p,banks=(),parent='World'):
    # Positions of scattering sprites are stored relative to the light pivot.
    part(role+'_'+k,p,parent,role=role,side=k,
         emitters=[dict(p=[round(a-b,6) for a,b in zip(q,p)],n=list(n),width=w) for q,n,w in banks])

def roof_lens(s,back=False):
    """Unrolled horizontal distance u curves around the corner and along the side."""
    def project(u,y,d=0):
        a=.601 if back else .629
        b=.925 if back else .978
        t=max(0,min(1,(u-a)/(b-a)))*pi/2
        k=(y-2.119)/.35
        x=min(u,a)+((.245 if back else .225)-.027*k+d)*sin(t)
        if back:
            z=-2.674+.019*(min(a,u)/a)**2+.036*k+.257*(1-cos(t))+max(0,u-b)-d*cos(t)
        else:
            z=2.084-.039*(min(a,u)/a)**2-.121*k-.26*(1-cos(t))-max(0,u-b)+d*cos(t)
        return s*x,y,z
    return project

def pod(f,back):
    # Upper reflector rolls toward the roof. A full-depth red return is visible
    # in the bird's eye shots; the optical face uses a separate translucent shell.
    length=1.535 if not back else 1.29
    start=.024 if not back else .357
    bottom=2.126 if not back else 2.136
    high=2.447 if not back else 2.393
    def fade(u):
        return max(0,(u-.9)/(length-.9))
    def wrapped(u,y,d):
        t=fade(u)
        return f(u,y+(2.248-y)*(.59*t*t),d-.029*t**3)
    us=seq(start,length,steps(48,14))
    # Draw all exposed returns using the normals of the unrolled cross section.
    profile=[('Gasket',bottom-.012,-.143),('Gasket',bottom-.012,.001),
             ('Blackout',bottom-.004,.009),('Garnet',bottom+.011,.019),
             ('Ruby',bottom+.02,.02),('Ruby',bottom+.035,.016),
             ('Ruby',high-.047,.015),('Ruby',high-.026,.021),
             ('Ruby',high-.011,.013),('Ruby',high+.005,-.01),
             ('Ruby',high+.016,-.047),('Ruby',high+.019,-.151),
             ('Ruby',high+.016,-.281),('Garnet',high-.012,-.393)]
    if back:
        profile=profile[:-1]
    if car.far:
        profile=[profile[i] for i in (0,2,4,7,9,-1)]
    def shape(u,y,d):
        weight=1-.72*min(1,max(0,(u-.526)/.328))
        return wrapped(u,y,d*weight if d<-.04 else d)
    for (m,y,d),(_,y1,d1) in zip(profile,profile[1:]):
        v=[shape(u,h,q) for h,q in [(y,d),(y1,d1)] for u in us]
        car.add(m,v,strips(len(us),2),mirrored(wrapped,.5,2.2,.01))
    for u,reverse in ((start,True),(length,False)):
        v=[shape(u,y,d) for _,y,d in profile]
        car.add('Ruby',v,[tuple(range(len(v)))],mirrored(wrapped,.5,2.2,.01)^reverse)
    u0=.37 if back else .238
    lo=bottom+.041
    hi=high-.049
    if car.far:
        panel('Lamp core',wrapped,u0,length-.056,lo+.018,hi-.006,.029,13,2)
        return
    panel('Garnet',wrapped,u0-.015,length-.025,lo-.004,hi+.004,.019,44,3)
    # Two banks of moulded TIR optics, a horizontal light pipe and vertical prisms.
    for a,b,count in ((u0,.608,4 if not back else 3),(.63,.949,4),(.969,length-.05,6 if not back else 4)):
        pitch=(b-a)/count
        for i in range(count):
            u=a+(i+.5)*pitch
            h=(hi-lo)/2
            for j in range(2):
                y=lo+h*(j+.5)
                slab('Ruby',wrapped,u,y,.023,pitch-.003,h-.006,.016,.012,0,3)
                slab('Lamp core',wrapped,u,y,.032,pitch-.013,h-.014,.019,.018,.004,3)
                slab('Flare',wrapped,u,y,.043,pitch*.58,h*.31,.008,.009,.002,2)
                for a0 in (-.34,.34):
                    slab('Reflector',wrapped,u+pitch*a0,y,.043,.004,h*.68,.007)
    for y in (lo-.003,(lo+hi)/2,hi+.003):
        pipe('Lamp core',wrapped,[(u,y) for u in seq(u0,length-.03,42)],.006,7,.049)
    for i,u in enumerate(seq(u0-.009,length-.018,63)):
        pipe('Ruby',wrapped,[(u,lo-.015),(u,hi+.014)],.00185,4,.054)
    panel('Ruby lens',wrapped,u0-.012,length-.012,lo-.017,hi+.017,.055,56,4)
    for y in (lo-.017,hi+.017):
        panel('Ruby lens',lambda u,d,t:wrapped(u,y+t,d),u0-.012,length-.012,.012,.055,0,48)
    for u in (u0-.012,length-.012):
        panel('Ruby lens',lambda d,y,t:wrapped(u+t,y,d),.012,.055,lo-.017,hi+.017,0,1,3)
    pipe('Garnet',wrapped,[(u,high+.017) for u in seq(.354,length-.113,29)],.004,6,-.128)

def pa():
    # Centre PA grille. Both horns are modelled through the grille right up to the throat.
    f=axes((0,2.274,2.072),v=(0,1,-.351),d=(0,.063,1))
    part('Speaker',f(0,0,.058),'Lightbar')
    slab('Paint',f,0,0,-.056,.491,.351,.311,.06,.034,7)
    slab('Gasket',f,0,0,.087,.463,.266,.048,.053,.019,7)
    slab('Graphite',f,0,0,.106,.442,.249,.035,.048,.009,7)
    slab('Intake',f,0,0,.12,.413,.215,.022,.038,.007,6)
    if car.far:
        for i in range(6):
            slab('Satin',f,0,(i-2.5)*.031,.144,.381,.012,.026)
        return
    bezel('Alloy',f,0,0,.129,.447,.254,.049,.009,.007,7)
    for s,k in SIDES:
        x=s*.099
        spun('Graphite',f,x,0,[(.036,.132),(.051,.137),(.068,.151),(.086,.161),(.089,.162)],48)
        spun('Satin',f,x,0,[(.089,.159),(.092,.164),(.092,.168),(.088,.17),(.085,.165)],48)
        disc('Gasket',f,x,0,.136,.039,.012,36,.004)
        disc('Alloy',f,x,0,.144,.022,.021,32,.004)
        for a in (-1,1):
            disc('Seal',f,s*.198,.09*a,.131,.009,.011,18,.001)
            disc('Alloy',f,s*.198,.09*a,.137,.005,.003,6)
        # Side pockets and stanchions. The slots between the vanes are open.
        for a in (.033,.171):
            slab('Gasket',f,s*a,0,.154,.009,.183,.044,.004,.003)
    for i in range(-4,5):
        y=i*.0214
        w=.397-.018*(abs(i)/4)**3
        slab('Seal',f,0,y,.172,w,.010,.028,.004,.003,3)
        slab('Graphite',f,0,y+.003,.186,w-.009,.005,.004,.002)
    slab('Graphite',f,0,0,.182,.014,.198,.015,.006,.003)
    # White moulding bridging the lamps above the windshield.
    part('Coachwork')
    slab('Paint',f,0,.015,-.194,.457,.306,.474,.075,.042,7)

def lightbar():
    part('Lightbar',(0,2.117,1.754))
    for s,k in SIDES:
        f=roof_lens(s)
        banks=[(f(.458,2.268,.082),(0,0,1),.63),
               (f(.786,2.273,.073),(s*.707,0,.707),.494),
               (f(1.197,2.272,.071),(s,0,0),.49)]
        node('BeaconRoof',k,f(.457,2.26,.029),banks,'Lightbar')
        pod(f,False)
        b=roof_lens(s,True)
        banks=[(b(.511,2.258,.077),(0,0,-1),.54),
               (b(.82,2.259,.074),(.87*s,0,-.5),.44)]
        node('BeaconRear',k,b(.57,2.248,.022),banks)
        pod(b,True)
        f=flank(s)
        node('BeaconSide',k,f(-.435,2.244,.024),[(f(-.435,2.244,.074),(s,0,0),.413)])
        repeater(f,-.435,2.244,.324,.119)
        part('Coachwork')
        for z in (-1.46,.496):
            slab('Seal',f,z,2.239,.004,.318,.104,.033,.04,.011,nv=3)
            slab('Alloy',f,z,2.239,.022,.302,.092,.023,.034,.009,nv=3)
            slab('Prism',f,z,2.239,.037,.266,.063,.018,.029,.007,nv=3)
            if not car.far:
                for i in range(-4,5):
                    disc('Headlamp',f,z+.028*i,2.239,.049,.011,.009,12,.002)
    pa()

def repeater(f,x,y,w,h,z=0):
    slab('Gasket',f,x,y,z+.016,w+.024,h+.022,.045,.028,.009,nv=3)
    slab('Chrome',f,x,y,z+.033,w+.012,h+.012,.02,.024,.007,nv=3)
    slab('Garnet',f,x,y,z+.044,w,h,.028,.024,.006,nv=3)
    if car.far:
        slab('Lamp core',f,x,y,z+.061,w-.008,h-.008,.025,.015)
        return
    n=6
    for i in range(n):
        x1=x+(i-(n-1)/2)*(w-.018)/n
        slab('Lamp core',f,x1,y,z+.056,(w-.027)/n,h-.019,.017,.012,.004,3)
        for a in (-1,1):
            disc('Flare',f,x1,y+a*h*.185,z+.069,h*.121,.009,12,.002)
    slab('Ruby lens',f,x,y,z+.056,w+.003,h+.002,.045,.024,.007,nv=4)
    for t in seq(x-w*.45,x+w*.45,25):
        pipe('Ruby',f,[(t,y-h*.397),(t,y+h*.397)],.0013,4,z+.079)

def mirrors(s,k):
    part('Door_'+k)
    f=flank(s)
    z=2.104
    slab('Gasket',f,z,1.347,.02,.182,.202,.072,.039,.019)
    tube('Seal',[f(z,1.372,.033),f(z,1.362,.128),f(z+.028,1.414,.181)],.041,10)
    # Large commercial mirror with a separate wide-angle lower section.
    mirror=axes((s*1.079,1.523,2.131),u=(s,0,-.186),d=(-.186*s,0,-1))
    slab('Gasket',mirror,0,0,-.001,.195,.321,.148,.056,.035,6)
    slab('Paint',mirror,0,.008,-.05,.203,.308,.113,.058,.046,6)
    slab('Obsidian',mirror,0,-.002,.062,.196,.319,.042,.05,.014,6)
    slab('Mirror',mirror,0,.031,.083,.163,.213,.015,.036,.006,5)
    slab('Mirror',mirror,0,-.109,.083,.155,.055,.013,.019,.005)
    if not car.far:
        bezel('Seal',mirror,0,.033,.094,.176,.231,.041,.006,.007,5)
        pipe('Gasket',mirror,[(x,-.081) for x in (-.082,.082)],.005,6,.089)
    node('SignalSide',k,mirror(0,-.014,-.108),parent='Door_'+k)
    slab('Seal',mirror,0,-.018,-.103,.178,.037,.021,.017,.004)
    slab('Indicator',mirror,0,-.017,-.115,.166,.018,.013,.008,.005)
    if not car.far:
        slab('Indicator',mirror,.094,-.018,-.048,.017,.021,.123,.008,.004)
        slab('Lens',mirror,0,-.018,-.118,.167,.022,.024,.01,.005)

def plate(f,y,z):
    slab('Gasket',f,0,y,z,.383,.217,.051,.014,.006,nu=4)
    slab('Alloy',f,0,y,z+.024,.357,.186,.011,.009,.003,nu=4)
    slab('Plate',f,0,y,z+.032,.331,.167,.012,.008,.003)
    if not car.far:
        for a in (-1,1):
            disc('Satin',f,a*.104,y+.06,z+.041,.006,.006,10,.001)

def projector(f,x,y,d,r):
    if car.far:
        disc('Headlamp',f,x,y,d,r,.04,12)
        return
    for m,curve in [
        ('Satin',[(1,-.024),(1,-.008),(.96,-.002),(.89,0)]),
        ('Chrome',[(.9,-.006),(.91,.001),(.85,.006),(.75,.008),(.71,.004),(.67,-.012)]),
        ('Projector',[(.7,-.011),(.66,-.009),(.57,.001),(.45,.008),(.31,.014),(.16,.017)])]:
        spun(m,f,x,y,[(u*r,d+h) for u,h in curve],36)
    disc('Headlamp',f,x,y,d+.016,r*.23,.007,24,.002)
    for a in (.73,.925):
        pipe('Headlamp',f,[(x+r*a*cos(t),y+r*a*sin(t)) for t in seq(.05,pi-.05,16)],.002,5,d+.005)

def head(s,k):
    f=offset(face,sx=s)
    # Asymmetric outer corners wrap from the nose onto the short wing.
    shape=lambda u,v,d:f(u+.089*(v-.827),v+.063*(u-.634),d)
    node('Headlight',k,shape(.631,.817,.051))
    for m,z,w,h,b in [('Gasket',.019,.388,.26,.045),('Chrome',.026,.376,.246,.027),
                      ('Graphite',.039,.357,.225,.026)]:
        slab(m,shape,.632,.832,z,w,h,b,.032,.008,nu=6)
    slab('Blackout',shape,.627,.837,.054,.332,.181,.029,.022,.009,nu=6)
    for u,r in ((.548,.073),(.695,.061)):
        projector(shape,u,.823,.089,r)
    slab('Day running',shape,.622,.925,.085,.313,.017,.022,.008,.005,nu=7)
    slab('Chrome',shape,.622,.743,.074,.315,.016,.017,.008,.004,nu=5)
    if not car.far:
        slab('Lens',shape,.632,.832,.084,.362,.224,.071,.031,.018,5,nu=9)
    node('SignalFront',k,shape(.784,.824,.062))
    slab('Indicator',shape,.789,.824,.084,.023,.14,.027,.009,.006)
    # Cast corner reflector and repeater.
    corner=fillet(s,True)
    us=seq(.031,1.406,steps(14,4))
    grid('Gasket',corner,us,[.732,.958],.009)
    grid('Chrome',corner,us,[.744,.948],.016)
    grid('Graphite',corner,us,[.756,.935],.02)
    grid('Indicator',corner,us,[.782,.922],.026)
    if not car.far:
        for t in us:
            pipe('Prism',corner,[(t,.798),(t,.903)],.0018,5,.027)
        grid('Lens',corner,us,[.75,.935],.033)
    part('Headlight_'+k)
    slab('Gasket',f,.694,.446,.008,.236,.172,.033,.052,.009)
    slab('Graphite',f,.694,.446,.021,.211,.144,.019,.044,.007)
    projector(f,.692,.442,.036,.054)
    if not car.far:
        slab('Lens',f,.692,.442,.059,.12,.119,.019,.054,.008)
        for y in (.37,.529):
            slab('Chrome',f,.695,y,.024,.175,.011,.016,.005,.003)

def grille():
    part('Fascia')
    # Recessed multi-slat grille. The opening narrows at the lower chrome edge.
    f=lambda u,y,d:face(u*(1+.29*(y-.813)),y,d)
    for m,z,w,h,dp,r in [('Gasket',.009,.908,.349,.031,.032),('Chrome',.027,.89,.331,.03,.032),
                         ('Intake',.043,.836,.284,.022,.023)]:
        slab(m,f,0,.805,z,w,h,dp,r,.008,nu=16,nv=4)
    if not car.far:
        for i in range(-16,17):
            slab('Seal',f,i*.0243,.803,.059,.006,.257,.014)
    for i in range(4):
        y=.695+i*.069
        slab('Graphite',f,0,y,.064,.825,.036,.034,.01,.006,nu=14)
        slab('Chrome',f,0,y+.01,.081,.824,.012,.019,.004,.003,nu=16)
    for s,k in SIDES:
        node('BeaconGrille',k,f(s*.268,.805,.126),[(f(s*.268,.805,.178),(0,0,1),.414)])
        repeater(f,s*.268,.805,.224,.105,.083)
    part('Fascia')
    # Lower radiator, bumper lip, unlettered plate and parking sensors.
    g=lambda x,y,d:face(x*(1-.71*(y-.421)),y,d)
    slab('Gasket',g,0,.423,.011,1.155,.232,.031,.049,.011,nu=12,nv=4)
    slab('Intake',g,0,.423,.025,1.114,.202,.019,.042,.007,nu=12,nv=4)
    for y in (.352,.401,.45,.499):
        slab('Graphite',g,0,y,.039,1.075,.019,.021,.007,.003,nu=16)
    if not car.far:
        for x in seq(-.483,.483,12):
            slab('Seal',g,x,.423,.031,.016,.182,.031,.007)
        for x in (-.758,-.457,.457,.758):
            disc('Satin',face,x,.577,.004,.014,.011,16,.003)
            disc('Paint',face,x,.577,.01,.01,.004,16)
        pipe('Gasket',face,[(x,.612) for x in seq(-.823,.823,28)],.004,7,.002)
        pipe('Satin',face,[(x,.301) for x in seq(-.729,.729,28)],.007,8,.006)
    plate(axes((0,0,2.76)),.44,.059)
    for s,k in SIDES:
        head(s,k)
        mirrors(s,k)

def tail(s,k):
    f=offset(rear,sx=s)
    part('Fascia')
    # Rear lamp tower: running lamps, turn lens, reversing optic and lower stop lamp.
    slab('Gasket',f,.803,.879,.032,.149,.71,.082,.048,.013,nu=3,nv=7)
    slab('Garnet',f,.803,.879,.067,.137,.694,.054,.041,.013,nu=3,nv=7)
    slab('Alloy',f,.803,.858,.092,.129,.268,.027,.018,.006)
    slab('Prism',f,.803,.79,.108,.109,.098,.02,.014,.007)
    if not car.far:
        for i in range(5):
            slab('Chrome',f,.803,.753+.018*i,.119,.102,.004,.006)
    node('SignalRear',k,f(.803,.925,.114))
    slab('Indicator',f,.803,.925,.112,.116,.112,.031,.019,.009)
    node('Brake',k,f(.803,1.117,.115))
    for y,h in ((.638,.153),(1.098,.203)):
        slab('Stop',f,.803,y,.094,.127,h,.038,.026,.009)
        if not car.far:
            for i in range(3):
                for j in range(4):
                    slab('Brake strip',f,.803+.032*(i-1),y+.202*h*(j-1.5),.115,.023,.018,.006,.004)
        else:
            slab('Brake strip',f,.803,y,.117,.093,.028,.012)
    c=fillet(s,False)
    us=seq(.537,1.396,steps(7,3))
    grid('Garnet',c,us,[.581,1.196],.01)
    grid('Stop',c,us,[.592,.718],.014)
    grid('Stop',c,us,[1.0,1.187],.014)
    part('SignalRear_'+k)
    grid('Indicator',c,us,[.861,.98],.015)
    if not car.far:
        part('Fascia')
        slab('Ruby lens',f,.803,1.099,.113,.137,.219,.039,.031,.012)
        slab('Ruby lens',f,.803,.637,.113,.137,.174,.039,.03,.012)
        slab('Lens',f,.803,.857,.126,.133,.241,.03,.023,.009)

def aft():
    for s,k in SIDES:
        tail(s,k)
    part('Liftgate')
    plate(rear,.702,.024)
    node('Brake','C',rear(0,2.031,.038),parent='Liftgate')
    slab('Garnet',rear,0,2.022,.024,.481,.045,.036,.022,.009,nu=9)
    slab('Brake strip',rear,0,2.022,.045,.452,.023,.021,.011,.005,nu=8)
    part('Fascia')
    # Bumper step, inset retroreflectors and reversing sensors.
    slab('Gasket',top,0,-2.733,.463,1.377,.223,.062,.051,.021)
    slab('Graphite',top,0,-2.751,.495,1.311,.172,.017,.036,.007)
    slab('Alloy',front,0,.45,-2.843,1.261,.019,.011,.008,.004)
    for s,k in SIDES:
        slab('Seal',rear,s*.706,.376,.013,.215,.064,.022,.026,.007)
        slab('Reflector',rear,s*.706,.376,.028,.193,.047,.02,.019,.006)
        if not car.far:
            for x in (.302,.538):
                disc('Graphite',rear,s*x,.385,.009,.015,.017,16,.003)
                disc('Paint',rear,s*x,.385,.017,.012,.006,14)
            for j in range(6):
                pipe('Prism',rear,[(s*(.63+.025*j),.36),(s*(.645+.025*j),.391)],.0015,4,.039)
    if not car.far:
        for i in range(-21,22):
            slab('Seal',top,i*.029,-2.754,.504,.016,.123,.009,.006,.003,2)
        # Small trailer-style work lights under the rear roof lip.
        for s,k in SIDES:
            slab('Gasket',rear,s*.191,2.23,.014,.227,.115,.046,.028,.011)
            slab('Alloy',rear,s*.191,2.23,.036,.206,.099,.028,.021,.008)
            slab('Prism',rear,s*.191,2.23,.052,.177,.075,.025,.012,.009)
            for i in range(-2,3):
                disc('Headlamp',rear,s*.191+i*.031,2.23,.065,.013,.011,16,.002)

def lights():
    lightbar()
    grille()
    aft()

