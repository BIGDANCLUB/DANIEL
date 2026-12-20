"""DM-004. An original three-box saloon, modelled closed in vehicle coordinates."""
import sys
import math
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'cars3d'))
from mesh import *
from cars import Car, palette, textures
from body import lower
from cabin import door_card, seat, steering, instruments
from detail import plate
from finish import clear_wells
from wheels import running


class Saloon(Car):
    def __init__(self):
        super().__init__('luxury_sedan')
        self.v = True  # use the large chassis hardware, upholstery and tyre moulds
        self.W, self.H, self.F = .961, 1.483, 2.679
        self.R, self.track, self.tire = .362, .812, .265
        self.fw, self.rw = 1.671, -1.458
        self.sill, self.cut, self.floor = .167, .246, .198
        self.seatX, self.hipY, self.hipZ = .438, .478, .019
        self.wheel = np.array([-.438, .825, .470])
        self.wr, self.tilt = .176, .377
        self.nose, self.tail = 2.275, -2.181
        self.a0, self.a1, self.b = 1.046, .337, -.399
        self.c, self.d0, self.d1, self.hinge = -1.441, -1.749, -.989, .906

    def belt(self, z):
        return curve([(-2.2,.943),(-1.63,.990),(-.55,.969),(.98,.932),(1.69,.904),(2.3,.800)],z)

    def top(self, z):
        return self.H-.067-.049*min(1.,((z+.324)/.691)**2)

    def upper(self, s, z, t, out=0):
        w = self.x(z,self.belt(z)) - .126*t - .068*t**3 - .023*ease((t-.88)/.12)
        w -= .037*t*((z+.29)/.89)**2
        return np.array([s*(w+out),mix(self.belt(z),self.top(z),t),z])

    def glass(self, s, u, t, back=False, out=0):
        z = mix(self.d0,self.d1,t) if back else mix(self.a0,self.a1,t)
        x,y,z = self.upper(s,z,t)
        f = 1-u**2.5
        return np.array([x*u,y+f*mix(.037,.067,t),z+(-1 if back else 1)*(f*mix(.098,.062,t)+out)])

    def face(self, s, u, y, back=False, depth=0):
        # Rear datum chosen for the plate of the van at the existing 520 mm offset.
        base = self.tail if back else self.nose
        x = self.x(base,y)*u
        if back:
            profile = [(.16,.119),(.23,.079),(.281,.061),(.31,.029),(.37,0),(.415,.006),
                       (.514,.019),(.558,.04),(.597,.072),(.73,.071),(.871,.057),(.989,.079)]
            d = 2.49725-.145*x*x-curve(profile,y)
        else:
            profile = [(.16,.023),(.20,.001),(.32,.036),(.448,.017),(.556,.028),(.66,.039),(.825,.082)]
            d = self.F-.174*x*x-curve(profile,y)
        k = ease((u-.69)/.31)
        d = mix(d,abs(base),1-sqrt(max(0.,1-k**1.45)))
        return np.array([s*x,y,(-1 if back else 1)*(d+depth)])

    def end(self, x, y, back=False, depth=0):
        return self.at(1 if x>=0 else -1,abs(x),y,depth,back)


def shell(c):
    # The front doors and their mirrors are independent subtrees with real hinge pivots.
    part('Frame',parent='Car')
    for s in (-1,1):
        part('Frame')
        lower(c,s)
        door_card(c,s)
    # Reposition the inherited rear pulls and fuel door on the longer quarter panel.
    import mesh
    for arrays in mesh.scene.parts['Frame'].values():
        for p,n,_,_ in arrays:
            if (np.abs(p[:,0])>.91).all() and (np.abs(p[:,2]-c.b+.137)<.11).all() and p[:,1].min()>.76:
                p[:,2]-=.564
                p[:,1]+=.018
            if (p[:,0]>.88).all() and (np.abs(p[:,2]+1.986)<.096).all() and p[:,1].min()>.87:
                p[:,1]-=.131
                p[:,0]+=.023
    # A dark back plate at each wheel arch is continuous across the steering relief.
    part('Houses',parent='Car')
    for z in (c.fw,c.rw):
        for s in (-1,1):
            box('Well',(s*.49,.459,z),(.056,.61,.81),.074)
            box('Well',(s*.638,.78,z),(.338,.025,.68),.011)
    for rear in (False, True):
        base = c.tail if rear else c.nose
        def edge(u):
            return c.belt(base)+(1-u*u)*(.03 if rear else .013)
        us = lin(0,.68,38)+lin(.69,1,35)
        for s in (-1,1):
            part('Fascia',parent='Car')
            ys = [.167,.22,.26,.281,.31,.35,.37,.38,.415,.47,.514,.558,.60,.69,.741,.793]
            if rear: ys += [.863,.939]
            patch('Paint',span(ys,3)+[None],us,lambda u,y:c.face(s,u,y or edge(u),rear))
            part('Coachwork',parent='Car')
            def deck(u,t):
                # Front and rear shut lines follow the creases pressed into the lids.
                a = c.face(s,u,edge(u),rear)
                b = c.glass(s,u,0,rear)
                q = mix(a,b,t)
                z = mix(base,c.d0 if rear else c.a0,t)
                q[1] += (c.belt(z)-mix(c.belt(base),b[1]-.037*(1-u**2.5),t))*u**2
                q[0] += u*s*(c.x(z,c.belt(z))-mix(abs(c.face(s,1,edge(1),rear)[0]),abs(c.glass(s,1,0,rear)[0]),t))
                peak = u-.54-.247*t
                flute = (.009 if rear else .026)*math.exp(-((peak-.064)/.115)**2)
                q[1] += sin(pi*t)*((.013 if rear else .036)*(1-u**3)+flute*(1-u**8))
                return q
            patch('Body',lin(0,1,33),us,deck)
            pipe('Seal',[deck(.637+.212*t,t) for t in lin(0,1,38)],.003)
            if rear:
                pipe('Seal',[c.face(s,.637,mix(edge(.637),.554,t),True,.001) for t in lin(0,1,39)],.003)
    part('Frame')
    box('Well',(0,.176,.08),(1.61,.059,4.48),.029)


def canopy(c):
    # The front half of each side opening belongs to the door up to the B-pillar.
    for s in (-1,1):
        door = 'Door_R' if s<0 else 'Door_L'
        for rear in (False,True):
            part('Greenhouse',parent='Car')
            glass = lambda u,t:c.glass(s,u,t,rear)
            for a,b,m in [(0,.062,'Piano'),(.062,.937,'Privacy' if rear else 'Windshield'),(.937,1,'Piano')]:
                patch(m,lin(a,b,22),lin(0,.928,31),glass)
            patch('Piano',lin(0,1,31),lin(.928,.952,3),glass)
            patch('Body',lin(0,1,31),lin(.952,1,8),glass)
            pipe('Seal',[glass(.949,t) for t in lin(0,1,35)],.006)
            for y in [0,1]:
                pipe('Seal',[glass(u,y) for u in lin(0,1,36)],.0045)
            if rear:
                for v in lin(.16,.86,12):
                    pipe('Shadow chrome',[glass(u,v) for u in lin(0,.919,30)],.00083,4)
            else:
                z = glass(.47,.047)
                pipe('Trim',[glass(u,.042+.063*(u-.13))+Y*.008 for u in lin(.13,.779,20)],.009)
                pipe('Seal',[glass(.125,.021)+Y*.008,z+Y*.024],.007)
            base,top = (c.d0,c.d1) if rear else (c.a0,c.a1)
            def pane(t,k,d=0):
                a = mix(base,top,t)
                edge = c.b+.029*t
                return c.upper(s,mix(edge,a,k),t,d)
            def bound(t):
                return (.79 if rear else .877)-.121*ease((t-.66)/.32)-.071*(1-ease(t/.19))
            def split(t):
                return .048+.035*t
            for a,b,m in [(0,.072,'Body'),(.072,.883,'Privacy' if rear else 'Glass'),(.883,1,'Body')]:
                part('Greenhouse' if rear else door)
                def at(u,t): return pane(t,mix(split(t),bound(t),u))
                patch(m,lin(a,b,27),lin(0,1,27),at)
                patch('Piano',lin(a,b,23),lin(0,1,5),lambda u,t:pane(t,u*split(t)))
                if not rear:
                    # The A-pillar is on the body. Leave the fixed quarter glass by the mirror.
                    part('Greenhouse')
                patch('Body',lin(a,b,25),lin(0,1,10),lambda u,t:pane(t,mix(bound(t),1.,u)))
            part('Greenhouse' if rear else door)
            for t,r in ((.072,.012),(.883,.009)):
                pipe('Chrome',[pane(t,k,.004) for k in lin(0,bound(t),36)],r,10)
            pipe('Chrome',[pane(t,bound(t),.004) for t in lin(.072,.883,41)],.009,10)
            pipe('Seal',[pane(t,split(t),.002) for t in lin(.07,.89,30)],.007)
            if rear:
                pipe('Piano',[pane(t,.575) for t in lin(.081,.876,30)],.013)
            part('Greenhouse')
            pipe('Trim',[pane(t,0,-.031) for t in lin(0,1,24)],.035,12)
            pipe('Liner',[pane(t,.978,-.022) for t in lin(0,1,25)],.029,12)
        def roof(u,t):
            z=mix(c.d1,c.a1,t)
            p=c.upper(s,z,1)
            p[0]*=u
            p[1]+=.067*(1-u**2.5)
            p[2]+=.062*(1-u**2.5)*(2*t-1)
            return p
        patch('Roof',lin(0,1,41),lin(0,1,29),roof)
        patch('Liner',lin(0,1,21),lin(0,1,23),lambda u,t:roof(u,t)-.028*Y)
        pipe('Seal',[roof(.926,t) for t in lin(0,1,34)],.006)
        pipe('Chrome',[roof(.942,t) for t in lin(0,1,34)],.004)
        pipe('Trim',[roof(1,t)-.012*Y for t in lin(0,1,31)],.022)
    # Raised centre brake strip behind the backlight
    p=c.glass(1,0,.862,True)+np.array([0,-.005,-.004])
    box('Piano',p+[0,-.012,.026],(.37,.036,.071),.013)
    box('Brake strip',p-[0,0,.009],(.321,.016,.011),.005)


def cockpit(c):
    part('Cabin',parent='Car')
    box('Liner',(0,c.floor-.025,.012),(1.72,.05,3.10),.02)
    box('Trim',(0,.527,c.a0),(1.67,.63,.098),.035)
    box('Trim',(0,.578,c.d0+.085),(1.61,.76,.118),.047)
    box('Trim',(0,.948,-1.451),(1.59,.061,.558),.03)
    for s in (-1,1):
        seat(c,s*c.seatX,c.hipY,c.hipZ,.572,True,1,'driver' if s<0 else 'passenger')
        seat(c,s*.427,.455,-.921,.55,False,2,'right' if s<0 else 'left')
        box('Hide',(s*.789,.536,-1.017),(.112,.752,1.24),.043)
        box('Trim',(s*.829,.60,.974),(.103,.66,.138),.041)
        box('Well',(s*.432,.199,.529),(.497,.005,.666),.002)
    part('Cockpit',parent='Car')
    box('Trim',(0,.761,.889),(1.723,.292,.403),.078)
    box('Fascia',(0,.794,.694),(1.623,.059,.024),.011)
    box('Satin',(0,.774,.678),(1.601,.005,.006),.002)
    box('Trim',(0,.34,.118),(.274,.327,1.308),.061)
    box('Hide',(0,.536,-.171),(.271,.115,.548),.044)
    box('Fascia',(0,.494,.385),(.259,.04,.549),.02)
    box('Plinth',(0,.708,.65),(.406,.277,.111),.023)
    box('LCD',(0,.756,.589),(.356,.157,.017),.008)
    box('Machine',(0,.528,.362),(.101,.067,.126),.026)
    box('Piano',(0,.566,.371),(.093,.042,.109),.021)
    for s in [-1,1]:
        disc('Machine',(s*.139,.621,.584),Z,.024,.031)
        disc('Trim',(s*.139,.621,.568),Z,.021,.01)
    box('Piano',(0,1.234,.544),(.273,.077,.04),.019)
    box('Mirror',(0,1.234,.522),(.254,.059,.007),.003)
    pipe('Piano',[(0,1.246,.555),(0,1.294,.570),(0,1.33,.511)],.014)
    instruments(c)
    steering(c)


def trim(c):
    part('Fascia')
    def edge(m, pts, back, height, r):
        pipe(m,[c.end(x,y,back,height) for x,y in pts],r,9)
    # Shallow chrome louvres within a continuous, unbadged dark grille.
    shape=roundloop([(-.46,.711),(.46,.711),(.429,.497),(.382,.435),(-.382,.435),(-.429,.497)],.042,7,12)
    def grille(x,y,d):
        return c.end(x,y,False,d)
    panel('Chrome',shape,grille,[(1.041,-.004),(1.043,.026),(1.011,.034),(.983,.034)],False,False)
    panel('Void',shape,grille,[(.99,.033),(.975,.018),(.7,.017),(.39,.015),(.1,.014)],True,False)
    for i in range(7):
        y=.461+i*.037
        w=.391+.039*ease(i/2.8)+.011*i/6
        for name,d,r in [('Black nickel',.024,.008),('Chrome',.033,.003)]:
            edge(name,[(x,y+.008*(x/w)**2) for x in lin(-w,w,44)],False,d,r)
    for s in [-1,1]:
        def front(x,y,d): return c.end(s*x,y,False,d)
        def back(x,y,d): return c.end(s*x,y,True,d)
        brow=roundloop([(.463,.694),(.792,.769),(.879,.745),(.855,.65),(.724,.595),(.485,.594)],.031,8,6)
        panel('Chrome',brow,front,[(1.02,-.008),(1.021,.012),(1,.021)],False,False)
        panel('Lamp shell',brow,front,[(1,.02),(.977,.023),(.8,.024),(.5,.021),(.1,.018)],True,False)
        for i in range(3):
            x=.528+.111*i
            y=.657+.017*i
            lens=roundloop([(x+a,y+b+.14*a) for a,b in rect(.087,.061,.014,4,2)[:-1]],.001)
            panel('Machine',lens,front,[(1,.026),(1,.044),(.909,.047)])
            panel('Optical glass',lens,front,[(.873,.048),(.803,.051),(.61,.054)])
            panel('Projector',lens,front,[(.58,.055),(.476,.058)])
        edge('LED',[(s*x,.695+.207*(x-.526)) for x in lin(.489,.816,38)],False,.044,.0067)
        edge('Indicator',[(s*x,.612+.172*(x-.609)) for x in lin(.561,.817,41)],False,.042,.0087)
        # Brake duct, with an inset surround and a long taper on the lower intake.
        duct=roundloop([(.61,.254),(.686,.414),(.827,.437),(.83,.234)],.038,7,7)
        panel('Chrome',duct,front,[(1,-.01),(1.02,.018),(1,.027),(.946,.032)],False,False)
        panel('Piano',duct,front,[(.94,.032),(.918,.032),(.6,.029),(.1,.026)],True,False)
        for j in range(3):
            edge('Shadow chrome',[(s*x,.276+j*.048+.019*(x-.7)) for x in lin(.664+j*.021,.804,12)],False,.04,.007)
        edge('Chrome',[(s*x,.226+.009*ease((x-.391)/.3)) for x in lin(0,.611,32)],False,.021,.006)
        # Ruby light blades with two fine brake rails and separate amber sections.
        rear=roundloop([(.269,.819),(.565,.841),(.809,.892),(.886,.868),(.858,.732),(.656,.704),(.373,.716)],.037,9,9)
        panel('Piano',rear,back,[(1.03,-.01),(1.029,.016),(1.021,.023)],False,False)
        panel('Garnet',rear,back,[(1,.017),(.977,.024),(.83,.026),(.632,.027),(.38,.025),(.09,.021)],True,False)
        def rail(x): return .789+.033*(x-.32)+.048*ease((x-.55)/.31)
        for j in range(2):
            edge('Brake strip',[(s*x,rail(x)-j*.029) for x in lin(.321+.027*j,.836,55)],True,.038,.009)
        edge('Stop',[(s*x,rail(x)-.012) for x in lin(.329,.843,55)],True,.033,.020)
        for j in range(10):
            x=.671+.016*j
            edge('Ruby',[(s*x,rail(x)-.033),(s*(x-.01),.741)],True,.036,.004)
        edge('Day running',[(s*x,.733+.026*ease((x-.61)/.208)) for x in lin(.429,.84,54)],True,.043,.009)
        edge('Chrome',[(s*x,.828+.014*ease((x-.18)/.3)+.059*ease((x-.51)/.36)) for x in lin(0,.856,45)],True,.033,.008)
        edge('Seal',[(s*x,.561+.004*(x/.64)**2) for x in lin(0,.577,49)],True,.002,.0033)
        edge('Ruby',[(s*x,.327+.032*ease((x-.61)/.25)) for x in lin(.621,.837,29)],True,.008,.012)
        exhaust=roundloop([(.499,.262),(.752,.269),(.708,.193),(.505,.19)],.025,8,4)
        panel('Chrome',exhaust,back,[(1.02,-.001),(1.011,.023),(.983,.03),(.896,.031)],False,False)
        panel('Void',exhaust,back,[(.896,.031),(.87,.023),(.4,.023)])
        edge('Chrome',[(s*x,.276+.006*(x/.61)**2) for x in lin(0,.784,52)],True,.009,.005)
    intake=roundloop([(-.591,.261),(-.512,.368),(.512,.368),(.591,.261)],.031,8,10)
    panel('Void',intake,grille,[(1,-.005),(1,.012),(.74,.021),(.4,.027),(.112,.031)])
    for j in range(3):
        w=.538-.019*j
        edge('Graphite',[(x,.28+j*.031) for x in lin(-w,w,49)],False,.027,.006)
    plate(c,False,2.695,.409)
    plate(c,True,2.441,.709)


def build(bake):
    c=Saloon()
    scene=init()
    textures(scene)
    palette(c)
    for m in ['Paint','Body','Roof']:
        mat(m,'090B10',.57,.18,1,.048)
    mat('Glass','18202D',.135,.093,.95,.063,.36)
    mat('Windshield','162739',.13,.077,1,.045,.36)
    mat('Privacy','101622',.23,.099,.98,.042,.74)
    mat('Hide','593A33',0,.52,norm='Pebble',scale=.35)
    mat('Fabric','6E4C3C',0,.74,norm='Weave',scale=.24)
    mat('Brake strip','C71822',.19,.233,.81,.06,1,.16)
    mat('Stop','6D0415',.37,.203,.91,.061)
    mat('Day running','9B7355',.45,.196,.83,.06)
    mat('Indicator','CE8033',.4,.25,.88,.08)
    part('Car')
    shell(c)
    canopy(c)
    trim(c)
    running(c,scene)
    # Fluted, broad centre faces over the split-spoke castings.
    part('Wheel_FL')
    for k in range(10):
        def spoke(u,t):
            r=.077+.187*t
            a=k*tau/10+.075*t+u*(.137-.063*t)
            d=.126+.014*sin(t*pi)-.004*u*u
            return [c.track+d,c.R+r*cos(a),c.fw+r*sin(a)]
        patch('Shadow chrome',lin(0,1,15),lin(-1,1,8),spoke)
        patch('Machine',lin(.02,.974,16),lin(-.64,.64,8),lambda u,t:np.add(spoke(u,t),.001*X))
    cockpit(c)
    spec=c.spec()
    spec['model']='luxury_sedan'
    spec['steering_node']='SteeringWheel'
    spec['wheels']['steering_range_deg']=[-25,25]
    spec['wheels']['forward_roll_axis']=[1,0,0]
    spec['seats'].sort(key=lambda a:a['row'])
    scene.extras['Car']=spec
    groups=scene.pack()
    clear_wells(c,groups)
    lo,hi=np.vstack([p for p,n,f,uv in groups.values()]).min(0),np.vstack([p for p,n,f,uv in groups.values()]).max(0)
    spec['bounds_m']=[lo.tolist(),hi.tolist()]
    spec['size_m'][2]=round(float(hi[2]-lo[2]),5)
    directory=HERE/'out'
    directory.mkdir(exist_ok=True)
    os.chdir(HERE.parent/'cars3d')  # shade.cpp and its existing compiler cache
    spec['mesh']=scene.glb(directory/'luxury_sedan.glb',bake,groups)
    (directory/'luxury_seats.json').write_text(json.dumps(spec,indent=2)+'\n')


if __name__=='__main__':
    build('--draft' not in sys.argv)
