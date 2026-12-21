"""Compact-specific pressed trim, unbranded lamp clusters, hatch and rail covers."""
from mesh import (
    X, Y, Z, ball, box, disc, grid, hoop, lin, mix, np, panel, part, patch, pipe,
    rect, rot, roundloop, spin, unit, pi, sqrt, cos, sin
)
from detail import plate


def sides(c):
    for s, label in [(-1, 'R'), (1, 'L')]:
        part('Frame')
        def at(z, y, d):
            return (s * (c.x(z, y) + d), y, z)
        # Recess and stainless track behind the sliding leaf.
        track = lin(c.tail + .042, c.c - .006, 34)
        for m, levels in [('Seal', [(-.025, .001), (-.021, .006), (.017, .007), (.024, .001)]),
                          ('Machine', [(-.021, .007), (-.015, .011), (-.008, .008)]),
                          ('Body', [(.008, .008), (.013, .015), (.031, .008), (.036, .001)])]:
            grid(m, [[at(z, .952 + y + .027 * (z + 1) ** 2, d) for z in track] for y, d in levels])
        for z in [track[0], track[-1]]:
            box('Piano', at(z, .952 + .027 * (z + 1) ** 2, .005), (.016, .048, .018), .006)
        # Diamond-cut sill with a fine rose-gold return.
        for m, rows in [('Body', [(.159, -.010), (.17, .014), (.199, .021), (.22, .001)]),
                        ('Chrome', [(.181, .018), (.187, .025), (.201, .024), (.209, .014)]),
                        ('Rose', [(.187, .0255), (.192, .026)])]:
            grid(m, [[at(z, y, d) for z in lin(-1.004, .878, 58)] for y, d in rows])
        for a, b, name in [(c.d0 + .012, c.b, 'Frame'), (c.b + .01, c.hinge - .008, 'Door_' + label),
                           (c.hinge, c.a0, 'Frame')]:
            part(name)
            grid('Blade', [[c.upper(s, z, t, d) for z in lin(a, b, 28)] for t, d in
                           [(-.016, .008), (-.004, .014), (.009, .014), (.017, .004)]])
        # Door-mounted indicator repeaters.
        part('Door_' + label)
        z = c.hinge - .056
        y = c.belt(z) + .102
        pipe('Turn_' + label, [(s * (c.W + .104 + u), y - .027 + .035 * u,
                                z + .205 * u + .086 * sqrt(max(.02, .966 - (2 * u / .209) ** 2)) + .011)
                               for u in lin(-.058, .095, 28)], .004, 8)


def nose(c):
    part('Nose', parent='Car')
    def pt(x, y, d=0):
        return c.at(-1 if x < 0 else 1, abs(x), y, d)
    # Upper grille, three individually folded bars and a bottom intake.
    for h, w, y, r in [(.261, .846, .772, .048), (.248, .983, .383, .075)]:
        def seat(a, b, d):
            return pt(a * (1 + .55 * b), y + b, d)
        outline = rect(w, h, r, 7, 12)
        panel('Housing', outline, seat, [(1.06, -.02), (1.029, .011), (1, .019)], False, False)
        panel('Machine', outline, seat, [(1.001, .019), (.986, .026), (.948, .027), (.929, .018)], False, False)
        patch('Void', lin(-.461, .461, 13), lin(-.473, .473, 38), lambda u,t:seat(w*u,h*t,.012))
        for x in np.arange(-w * .44, w * .46, .037):
            pipe('Graphite', [seat(x, t, .016) for t in lin(-h*.405,h*.405,14)], .0033, 6)
        for i in range(-2, 3):
            pipe('Shadow chrome', [seat(x, i * .039, .021) for x in lin(-w*.452, w*.452, 44)], .006, 6)
    for i in range(3):
        def blade(x, y, d):
            return pt(x, .7 + .078 * i + .032 * (x / .39) ** 2 + y, d)
        for m, rows in [('Chrome',[(-.024,.018),(-.016,.044),(-.005,.051),(.019,.042),(.027,.019)]),
                        ('Blade', [(-.009, .05), (-.004, .052), (.002, .0505)]),
                        ('Graphite',[(-.018,.033),(-.016,.045),(-.012,.049)])]:
            grid(m, [[blade(x,y,d) for x in lin(-.362-.023*i,.362+.023*i,53)] for y,d in rows])
    plate(c, False, c.F + .034, .416)
    for s, label in [(-1, 'R'), (1, 'L')]:
        # Two projectors behind a stepped clear shield and a bracket-shaped light guide.
        def lamp(x, y, d=0):
            return pt(s*x, y, d)
        path = roundloop([(.398,.699),(.382,.908),(.67,.953),(.751,.907),
                          (.734,.734),(.666,.686),(.488,.681)], .045, 8, 5)
        panel('Seal', path, lamp, [(1.1,-.023),(1.046,.013),(1.014,.027)], False, False)
        panel('Chrome', path, lamp, [(1.022,.026),(.99,.035),(.952,.036),(.92,.025)], False, False)
        # Gentle cylindrical camber under the lens.
        patch('Housing', lin(0,1,12), lin(.399,.72,25),
              lambda x,t:lamp(x,mix(.699+.035*(x-.5)**2,.899+.044*(x-.398)/.32,t),.024))
        for x, y, radius in [(.472, .801, .062), (.603,.817,.056)]:
            o = np.array(lamp(x,y,.037))
            a = unit(Z + s*X*(.205 if x<.5 else .38))
            disc('Piano', o, a, radius+.011,.026,44,.004)
            spin('Chrome', o, a, [(.007,radius+.005),(.018,radius),(.02,radius-.006),(.009,radius-.014)], 48)
            disc('Blue glass',o+.013*a,a,radius-.012,.011,48)
            spin('Beam',o,a,[(.017,radius-.021),(.025,radius-.029),(.031,.014),(.033,.0004)],44)
            hoop('Blade',o+a*.019,a,radius-.015,.0027,40)
        guide = roundloop([(.408,.868),(.42,.718),(.638,.716),(.697,.756),(.706,.858)],.033,9,8,False)
        pipe('Daylight',[lamp(x,y,.054) for x,y in guide], .0105, 10)
        for x in lin(.437,.675,17):
            box('Turn_'+label,lamp(x,.878+.109*(x-.437),.05),(.012,.021,.01),.002,rot(Y,.26*s),1)
        part('LightOptics',parent='Car')
        patch('Lens',lin(0,1,14),lin(0,1,25),lambda u,t:lamp(.397+.326*u,
              mix(.696+.03*u**6,.893+.042*u,t),.041+.038*sin(pi*u)**.5*sin(pi*t)**.5))
        part('Nose')
        # Recessed bumper corners with a folded bright metal surround and fog projector.
        outline = roundloop([(.5,.285),(.531,.554),(.686,.611),(.738,.576),(.716,.299),(.641,.26)],.053,8,5)
        panel('Body',outline,lamp,[(1.175,-.025),(1.1,.015),(.981,.024)],False,False)
        panel('Piano',outline,lamp,[(1,.025),(.973,.035),(.908,.034)],False,False)
        patch('Housing',lin(0,1,15),lin(0,1,14),lambda u,t:lamp(.522+.026*t+.153*u,
              .299+.243*t+.028*u,.021))
        for y in [.443,.476,.509]:
            pipe('Graphite',[lamp(x,y+.13*(x-.552),.038) for x in lin(.559,.684,19)],.009)
        arr = roundloop([(.542,.55),(.709,.591),(.687,.304),(.613,.279)],.032,7,7,False)
        pipe('Chrome',[lamp(x,y,.042) for x,y in arr],.014,10)
        p = np.array(lamp(.617,.37,.051))
        a = unit(Z+s*.493*X)
        disc('Piano',p,a,.064,.029,44,.006)
        hoop('Machine',p+.014*a,a,.05,.006,48)
        disc('Crystal',p+.014*a,a,.042,.009,44)
        hoop('Daylight',p+.019*a,a,.031,.003,42)
        pipe('Seal',[lamp(x,.63+.024*(x-.402),.004) for x in lin(.41,.764,29)],.0032)
        disc('Satin',lamp(.465,.521,.024),Z,.013,.009,20)
    for m, levels in [('Piano',[(.166,.006),(.186,.026),(.208,.024),(.246,.004)]),
                      ('Chrome',[(.2,.023),(.211,.03),(.22,.027),(.23,.016)])]:
        grid(m,[[pt(x,y+.035*(x/.723)**4,d) for x in lin(-.721,.721,76)] for y,d in levels])


def tail(c):
    part('Liftgate',parent='Car')
    def pt(x,y,d=0):
        return c.at(-1 if x<0 else 1,abs(x),y,d,True)
    def rear(u,t,d):
        return c.glass(1 if u>=0 else -1,abs(u),t,True,d)
    for s,label in [(-1,'R'),(1,'L')]:
        path = roundloop([(0,.529),(.5,.529),(.587,.591),(.58,1.023),(.565,1.092)],.03,6,8,False)
        pipe('Seal',[pt(x*s,y,.003) for x,y in path],.004)
        pipe('Seal',[pt(x*s,.465,.003) for x in lin(.001,.746,38)],.004)
        # Vertical jewel stacks wrap from painted panel to the D pillar.
        def jewel(u,y,d):
            h=max(0,y-1.045)
            return (s*(.663 + u - h*.112),y,
                    -1.81 + .24*u + .165*h + .018*max(0,(y-1.39)/.19)**2 - d)
        def inset(m,w,h,y,r,depth):
            outline=rect(w,h,r,9,5)
            panel(m,outline,lambda u,v,d:jewel(u,v+y,d),
                  [(.94,depth-.075),(1,depth-.017),(.998,depth-.012),(.939,depth-.003),(.82,depth)])
        inset('Piano',.163,1.008,1.09,.069,.05)
        inset('Garnet',.145,.969,1.094,.062,.059)
        for y,h in [(.696,.135),(1.214,.681)]:
            inset('Ruby',.134,h,y,.039,.066)
            pipe('Brake',[jewel(x,y+t,.076) for x,t in rect(.099,h-.034,.036,9,6)],.0102,10)
            for f in np.arange(-h/2+.052,h/2-.042,.039):
                pipe('Brake',[jewel(x,y+f+.112*x,.075) for x in lin(-.035,.035,5)],.009)
        for i,m in [(0,'Ribbon'),(1,'Turn_'+label)]:
            y=.78+i*.061
            inset('Machine',.125,.057,y,.018,.07)
            for x in lin(-.044,.044,7):
                box(m,jewel(x,y,.072),(.011,.037,.014),.004,rot(Y,s*.24),2)
        pipe('Chrome',[jewel(-.077,y,.042) for y in lin(.67,1.502,37)],.005)
        def refl(u,y,d):return pt(s*(.592+u),y+.317,d)
        ref=rect(.21,.054,.026,6,4)
        panel('Piano',ref,refl,[(1.16,0),(1.075,.009),(.976,.012)])
        panel('Ruby',ref,refl,[(.958,.013),(.887,.019),(.773,.02)])
        for x in [.216,.572]:
            disc('Satin',pt(s*x,.41,.003),Z,.015,.007,23)
            disc('Body',pt(s*x,.41,.008),Z,.012,.005,23)
    for m,rows in [('Graphite',[(.165,.006),(.207,.013),(.244,.008)]),
                   ('Chrome',[(.229,.013),(.238,.02),(.246,.018),(.255,.002)]),
                   ('Piano',[(.874,.01),(.91,.027),(.942,.018)]),
                   ('Blade',[(.893,.03),(.916,.046),(.945,.047),(.956,.024)]),
                   ('Machine',[(.951,.032),(.96,.027),(.968,.009)])]:
        grid(m,[[pt(x,y+.023*(x/.571)**2,d) for x in lin(-.567,.567,55)] for y,d in rows])
    outline=rect(.536,.243,.063,8,8)
    panel('Body',outline,lambda x,y,d:pt(x,y+.717,d),[(1.125,0),(1.071,.012),(.98,.014),(.922,-.002)],False,False)
    box('Piano',pt(0,.855,.024),(.369,.036,.061),.012)
    box('Chrome',pt(0,.866,.056),(.399,.024,.019),.009)
    disc('Housing',pt(-.15,.847,.058),Z,.014,.021)
    plate(c,True,c.F-.014,.713)
    for j in range(8):
        pipe('Satin',[rear(u,.161+j*.083,-.001) for u in lin(-.877,.877,48)],.00046,4)
    # Wiper on the driver's half. The adhesive graphic sits on the other side.
    o=rear(0,.103,.03)
    disc('Seal',o,Z,.03,.04)
    pipe('Graphite',[o,rear(-.34,.128,.045),rear(-.516,.142,.035)],[.019,.013,.011])
    pipe('Seal',[rear(u,.143,.012) for u in lin(-.21,-.786,24)],.009)
    for s in (-1,1):
        patch('Roof',[(.894,.003),(.973,.002),(.996,.071),(.969,.151),(.898,.157),(.88,.14),(.894,.003)],
              lin(0,1,28),lambda u,q:rear(s*u,q[0],q[1]*(1-.71*u**4)))
        pipe('Garnet',[rear(s*u,.917,.157) for u in lin(0,.369,19)],.022,10)
        pipe('CentreStop',[rear(s*u,.919,.171) for u in lin(0,.351,22)],.014,10)
    part('Frame')
    ball('Body',(0,c.H-.024,-1.26),(.038,.062,.108),rot(X,.28))
