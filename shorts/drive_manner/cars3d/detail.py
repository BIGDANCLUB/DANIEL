"""Front and rear trim. No lettering, badges, or stock assets."""
from mesh import *
from body import edgeY

def plate(c,back,z,y):
    sign=-1 if back else 1
    box('Piano',(0,y,sign*(z-.009)),(.373,.198,.026),.009)
    box('Chrome',(0,y,sign*(z+.004)),(.345,.179,.009),.004)
    box('Plate',(0,y,sign*(z+.009)),(.332,.166,.006),.0028)
    pipe('Plate',[(x,y+t,sign*(z+.012)) for x,t in rect(.322,.156,.012)],.0015,6)
    for s in (-1,1):disc('Satin',(s*.108,y+.063,sign*(z+.013)),Z,.005,.002,12)

def grille(c):
    def gw(y):
        return curve([(.165,.458),(.388,.492),(.696,.583),(.816,.643),(.971,.503),(1.058,.544)],y)
    def pt(x,y,d=0):
        # The centre folds forward. A shallow V continues across all nine courses.
        u=abs(x)/.61
        return (x,y,c.F+.006-.015*(y-.49)-.023*abs(y-.44)-.08*u**1.68-.013*u+d)
    L=lin(0,1,25)
    for s in (-1,1):
        def side(x,y,d=0):return pt(x*s,y,d)
        patch('Void',lin(.183,1.021,39),L,lambda u,y:side(u*gw(y),y,-.006))
        # Gunmetal webs sit behind the machined facets
        for i in range(8):
            def fence(y,u):
                x=gw(y)*((i+.27)/8)+.021*(y-.43)
                return side(x+u,y,-.003)
            patch('Seal',lin(.222,.984,21),[-.007,.009],lambda u,y:fence(y,u))
        # Broad and narrow faces meet at a crisp lip. Slotted ends expose the void.
        for j in range(9):
            # The inserts grow into the upper corners without stretching the centre.
            y=.217+j*.0857
            w=gw(y+.043)-.002
            n=5 if w<.511 else 6
            xs=[(w*i/n)**1.02 for i in range(n+1)]
            for i in range(n):
                x0,x1=xs[i],xs[i+1]
                def lip(u,q,d,skew=0):
                    x=mix(x0,x1,u)+skew
                    crown=.051*(max(0,x)/w)**.932
                    return side(x,y+crown+q,d+.003*u*(1-u))
                # Swept blade, faceted crown and staggered diamond rib.
                def facets(m,rings):
                    for a,b in zip(rings,rings[1:]):
                        grid(m,[[lip(*p) for p in edge] for edge in (a,b)])
                lower=[(0,-.019,-.004),(.56,-.027,-.005),(1,-.017,-.002)]
                heel=[(0,-.010,.017),(.41,-.02,.016),(1,-.009,.013)]
                ridge=[(0,.000,.026),(.442,-.007,.028),(1,.006,.026)]
                fold=[(0,.003,.0265),(.442,-.003,.029),(1,.009,.027)]
                crown=[(0,.008,.023),(.442,.005,.028),(1,.018,.019)]
                upper=[(0,.016,.004),(.605,.021,.011),(1,.028,.004)]
                facets('Graphite',[lower,heel])
                facets('Black nickel',[heel,ridge])
                facets('Chrome',[ridge,fold])
                facets('Bright edge',[fold,crown])
                facets('Black nickel',[crown,upper])
                # A shallow polished diamond catches the sky on only one of its facets.
                l,r=lip(.386,-.002,.0297),lip(1.014,.012,.0283)
                high,low=lip(.927,.026,.018),lip(.934,-.003,.0268)
                apex=lip(.766,.011,.0325)
                for m,a,b in [('Machine',l,high),('Chrome',high,r),('Black nickel',r,low),('Chrome',low,l)]:
                    cap(m,[a,b,apex])
                facets('Graphite',[upper,[(.04,.04,-.003),(.59,.041,.004),(.989,.04,.001)]])
                if j<8 and i<n-1:
                    # The web follows the widening grille towards the next row.
                    w2=gw(y+.0857+.043)-.002
                    n2=5 if w2<.511 else 6
                    dx=(w2*(i+1)/n2)**1.02-x1
                    if abs(dx)>.037:dx=0
                    def rib(u,t,d):return lip(u,.0857*t,d,dx*t)
                    web=[[(.47,.02,.015),(.687,.04,.026),(.883,.078,.015)],
                         [(.669,.427,.015),(.912,.46,.022),(1.053,.484,.007)],
                         [(.828,.847,.011),(1.058,.90,.02),(1.204,.92,.004)]]
                    for a,b in zip(web,web[1:]):
                        grid('Black nickel',[[rib(*p) for p in edge] for edge in (a,b)])
                    # Machined bevel on the slant, with a black plastic brace in its shadow.
                    grid('Chrome',[[rib(u-.061,t,d-.0004),rib(u,t,d+.0025)] for u,t,d in [(.684,.063,.026),(.923,.464,.022),(1.06,.886,.02)]])
                    grid('Graphite',[[rib(.988,.154,.014),rib(.863,.212,.014)],[rib(.952,.56,.013),rib(.671,.813,.013)]])
                if i==n-1:
                    # End tab turns into the perimeter channel instead of ending in midair.
                    grid('Shadow chrome',[[lip(1,q,d),lip(1.051,q+.003,d-.007),lip(1.097,q-.001,-.01)] for q,d in [(-.019,.001),(.001,.026),(.019,.017)]])
            if j!=8:
                # Stepped backing baffles visible in the small gaps.
                for dy in [.035,.052,.069]:
                    grid('Plinth',[[side(x,y+dy+.05*x/w+k,d) for x in lin(0,w,20)] for k,d in [(-.003,-.005),(0,.001),(.003,-.004)]])
        # Outer return and the continuous upper brow
        T=lin(.182,.846,39)
        grid('Piano',[[side(gw(y)+u,y,d) for y in T] for u,d in [(-.013,.021),(-.006,.031),(.008,.033),(.019,.026),(.029,.004),(.036,-.096)]])
        grid('Chrome',[[side(gw(y)+u,y,d) for y in T] for u,d in [(-.006,.03),(-.003,.036),(.006,.036),(.012,.028)]])
        grid('Chrome',[[side((.534+.043*k)*u,.971+.023*u**2+.046*k,d) for u in L] for k,d in [(0,.019),(.074,.024),(.25,.024),(.93,.005),(1,-.004)]])
        grid('Piano',[[side((.577-.02*k)*u,1.017+.023*u*u+.022*k,-.005-.102*k) for u in L] for k in [0,.77,1]])
        grid('Black nickel',[[side((.534+.043*k)*u,.971+.023*u**2+.046*k,d) for u in L] for k,d in [(-.222,.002),(-.203,.015),(-.06,.021),(0,.021)]])
        # The lowest course sits on a piano black, folded plinth.
        grid('Piano',[[side(u*.478,y+.047*u*k,d) for u in L] for y,k,d in [
            (.172,0,-.002),(.181,.01,.004),(.194,.874,.009),(.202,1,.006),(.213,1,-.004)]])
        # Front splitter
        grid('Piano',[[side(u*.594,y,d) for u in L] for y,d in [(.149,-.046),(.157,.013),(.176,.017),(.191,.006),(.196,-.018)]])
        pipe('Chrome',[side(.536*u,.177,.017) for u in L],.007)
    plate(c,False,c.F+.041,.443)

def projector(c,s):
    # Three individually inset optics in a swept-back one piece lens.
    def q(u,t,d=0):
        x=mix(.465,.906,u)+(.062-.06*u)*t
        y=.837+.079*u**1.6+.141*t-.02*t*u
        z=c.F-.048-.055*u-.163*u**3+.01*t
        return (s*x,y,z+d)
    L=lin(0,1,30)
    patch('Piano',lin(-.04,1,11),L,q)
    for i in (0,1):
        grid('Piano',[[q(u,t,d) for u in L] for t,d in [(i,0),(i,-.05),(i,-.084)]])
    grid('Piano',[[q(u,t,d) for t in L] for u,d in [(.992,0),(1,-.012),(1,-.094)]])
    for t0 in (.02,.954):
        grid('Chrome',[[q(u,t0+a,d) for u in L] for a,d in [(-.029,0),(0,.006),(.053,.004)]])
    patch('Lamp shell',lin(.235,.868,6),L,lambda u,t:q(u,t,.0028))
    for i in range(3):
        a=.071+i*.271
        def lamp(x,y,d):return q(a+x+.122,.524+y,d)
        p=rect(.235,.415,.062,5,2)
        # Recessed reflector and machined lower shelf for each of the three cells.
        panel('Black nickel',p,lamp,[(.98,.003),(1,.018),(.963,.02),(.854,.017)],False,False)
        panel('Chrome',p,lamp,[(.869,.018),(.8,.015),(.721,.005)],False,False)
        panel('Optical glass',p,lamp,[(.741,.006),(.71,.01),(.532,.016),(.299,.019),(.113,.020)])
        for j in range(10):
            u=(j-4.5)*.0146
            grid('Machine',[[lamp(u+dx,y,d-.003*(u/.076)**2) for y,d in [(-.124,.018),(-.081,.0185),(-.026,.019)]] for dx in [.0,.0035]])
        for sign in [-1,1]:
            grid('Bright edge',[[lamp(sign*(x+.004*t),t,d) for t in [-.107,.018,.116]] for x,d in [(.077,.009),(.086,.019),(.096,.017)]])
        grid('Projector',[[lamp(u,y,d-.002*(u/.07)**2) for u in lin(-.068,.068,8)] for y,d in [(-.031,.021),(-.008,.0214),(.006,.02)]])
        # Bright return at the bottom edge of the lens.
        pipe('Ribbon',[lamp(x,y,.0205) for x,y in [(-.097,-.06),(-.091,-.131),(-.073,-.157),(.072,-.157),(.092,-.123),(.096,-.067)]],.00183,6)
    for i in range(12):
        u=.873+i*.009
        grid('Satin',[[q(u+x,t,d) for t in [.282,.541,.796]] for x,d in [(0,.01),(.003,.014),(.005,.011)]])
    pipe('LED',[q(u,.165+.06*(1-u),.032) for u in L]+[q(.977,.268,.032),q(.98,.41,.032)],.0058,10)
    pipe('Chrome',[q(u,.865,.029) for u in L],.0036,7)
    part('LightOptics',parent='Car')
    patch('Lens',lin(0,1,9),L,lambda u,t:q(u,t,.027+.006*sin(pi*t)))
    part('Nose')

def duct(c,s):
    # Sculpted wraparound vent. Follow the actual fender at its outer end.
    def pt(x,y,d):
        ax=min(c.x(c.nose,y)-.00075,x)
        zp=c.at(s,ax,y)[2]
        plane=c.F-.098-.389*(x-.65)-.086*max(0,(x-.773)/.17)**2
        return (s*x,y,max(plane,zp+.004)+d)
    p=roundloop([[.532,.218],[.636,.65],[.847,.68],[.876,.255],[.821,.212]], [.034,.033,.031,.039,.022],5,4)
    panel('Body',p,pt,[(1.202,-.089),(1.134,-.006),(1.065,.011),(.969,.019),(.932,.013)],False,False)
    panel('Piano',p,pt,[(.962,.016),(.894,.027),(.816,.021),(.783,.007)],False,False)
    # Vent faces and louvres
    def intake(t,u,d=0):return pt(mix(.579+.09*t,.85-.021*t,u),.24+t*.389+.018*u,.006+d)
    patch('Void',lin(0,1,19),lin(0,1,15),lambda u,t:intake(t,u))
    for k in range(10):
        grid('Graphite',[[intake((.5+k)/10+a,u,d) for u in lin(.02,.936,8)] for a,d in [(-.033,.001),(-.008,.013),(.004,.014),(.028,.001)]])
    # Radiused C channel with a silver inside face, return flange and dark reveal.
    p=roundloop([[.638,.614],[.825,.656],[.838,.288],[.756,.227]],.022,6,4,False)
    def channel(m,xz):
        grid(m,[[pt(x+d,y-t,.027+z) for x,y in p] for d,t,z in xz])
    channel('Chrome',[(-.008,.006,-.009),(-.003,.003,.006),(.007,-.004,.004),(.012,-.008,-.006)])
    channel('Machine',[(.011,-.008,-.006),(.019,-.01,-.014),(.025,-.015,-.034)])
    p=roundloop([[.772,.639],[.811,.641],[.826,.288],[.788,.266]],.015,5,6)
    panel('Machine',p,pt,[(1.054,.017),(1.008,.032),(.931,.041)])
    panel('Black nickel',p,pt,[(.896,.042),(.878,.044),(.803,.045)])
    panel('Ribbon',p,pt,[(.755,.046),(.691,.048)])
    pipe('LED',[pt(.791+.0156*t,.604-.29*t,.049) for t in lin(0,1,16)],.0041)
    for t in lin(0,1,20):
        x,y=.79+.016*t,.606-.295*t
        # Flutes in the optical diffuser continue around the light pipe.
        for sgn in [-1,1]:
            grid('Projector',[[pt(x+sgn*b,y+dy,.0486) for b in [.004,.011]] for dy in [-.00064,.00064]])
    # Broad folded chin spoiler made of stamped plates, joined to the bumper.
    def step(u,t):
        x=.437+u*.449
        y=.169+.025*ease(u/.22)+.064*ease((u-.67)/.33)+t*(.053-.026*u)
        d=.019+.019*ease(u/.124)-.018*ease((u-.46)/.43)+t*.007
        return pt(x,y,d)
    L=lin(0,1,33)
    grid('Body',[[step(u,t) for u in L] for t in [-.204,0,.23,.82,.963,1]])
    grid('Chrome',[[step(u,t) for u in L] for t in [-.16,-.08,.092,.208]])
    grid('Piano',[[step(u,t) for u in L] for t in [.271,.46,.636]])
    grid('Shadow chrome',[[step(u,t) for u in L] for t in [.622,.747,.831]])
    for t in [-.197,1]:
        grid('Body',[[np.array(step(u,t))-Z*d for u in L] for d in [0,.009,.019,.106]])
    for u in [0,1]:
        grid('Body',[[np.array(step(u,t))-Z*d for t in lin(-.2,1,5)] for d in [0,.03,.125]])
    # Chrome lower reveal
    pipe('Machine',[step(u,.973) for u in L],.0044,6)
    pipe('Satin',[pt(x,y,.019) for x,y in roundloop([[.533,.249],[.633,.683],[.814,.706]],.058,8,5,False)],.0038,7)

def round_lamps(c,s):
    x=.519*s
    y=.776
    o=np.array([x,y,c.F-.123])
    A=unit(np.array([.217*s,.12,1]))
    def ring(m,p):spin(m,o,A,p,78)
    ring('Body',[(-.054,.201),(.006,.188),(.027,.176),(.035,.167)])
    ring('Seal',[(.026,.173),(.034,.17),(.034,.161)])
    ring('Chrome',[(.032,.164),(.04,.159),(.044,.144),(.038,.135),(.023,.131)])
    ring('Graphite',[(.023,.136),(.032,.13),(.026,.109),(.018,.076)])
    ring('Machine',[(.028,.128),(.033,.123),(.025,.102),(.017,.089)])
    hoop('Ribbon',o+A*.033,A,.119,.0075,80)
    for j in range(40):
        t=tau*j/40
        spin('Chrome',o,A,[(.031,.112),(.023,.091)],3,False,t,t+.051)
    ring('Chrome',[(.022,.094),(.028,.086),(.038,.073),(.034,.067)])
    disc('Piano',o+A*.031,A,.067,.009,64)
    ring('Crystal',[(.036,.059),(.048,.053),(.055,.038),(.058,.014),(.058,.0001)])
    hoop('Chrome',o+A*.042,A,.061,.0028,64)
    part('LightOptics',parent='Car')
    ring('Lens',[(.041,.145),(.054,.126),(.062,.093),(.066,.061),(.069,.001)])
    part('Nose')
    # Independent indicator with a knurled inner reflector.
    x=.571*s
    o=np.array([x,.38,c.F-.059])
    ring('Body',[(-.044,.095),(.005,.078),(.013,.066),(.011,.061)])
    ring('Chrome',[(.006,.061),(.016,.056),(.011,.045)])
    disc('Crystal',o+.01*A,A,.047,.009,48)
    hoop('Amber',o+.02*A,A,.032,.007,40)
    disc('Amber',o+.019*A,A,.021,.014,32,.006)
    for q in range(16):
        t=tau*q/16
        spin('Chrome',o,A,[(.024,.039),(.021,.046)],2,False,t,t+.163)

def front(c):
    part('Nose',parent='Car')
    if c.v:
        grille(c)
        for s in (-1,1):
            projector(c,s)
            duct(c,s)
            pipe('Seal',[c.at(s,x,.804+.042*ease((x-.616)/.227),.003) for x in lin(.631,.918,24)],.003)
    else:
        for s in (-1,1):round_lamps(c,s)
        def pt(x,y,d):return c.at(1 if x>=0 else -1,abs(x),y,d)
        pipe('Seal',[pt(x,.856+.009*(x/.47)**2,.003) for x in lin(-.395,.395,42)],.0027)
        p=roundloop([[-.486,.472],[.486,.472],[.433,.267],[.263,.225],[-.263,.225],[-.433,.267]],[.082,.082,.076,.061,.061,.076],9,7)
        panel('Body',p,pt,[(1.126,-.002),(1.082,.008),(1.028,.012),(1.002,.01)],False,False)
        panel('Graphite',p,pt,[(1.01,.011),(.986,.013),(.925,.009),(.891,.005)],False,False)
        grid('Void',[[pt(x*.938*t,.35+(y-.35)*.951*t,.004) for x,y in p] for t in lin(.0001,1,8)])
        for x in [-.284,0,.284]:
            pipe('Plinth',[pt(x,y,.011) for y in lin(.251,.447,8)],.009)
        for y in [.313,.382]:
            grid('Graphite',[[pt(x,y+t,d) for x in lin(-.446,.446,31)] for t,d in [(-.011,.008),(-.007,.02),(.005,.02),(.01,.013)]])
            pipe('Satin',[pt(x,y+.004,.019) for x in lin(-.439,.439,24)],.0026)
        plate(c,False,c.F+.046,.353)
        pipe('Graphite',[pt(x,.172+.009*x*x,.001) for x in lin(-.61,.61,37)],.007,7)

def rear(c):
    part('Liftgate',parent='Car')
    v=c.v
    def pt(x,y,d=0):return c.at(-1 if x<0 else 1,abs(x),y,d,True)
    def strip(m,path,r):pipe(m,[pt(x,y,d) for x,y,d in path],r)
    y=.789 if v else .684
    end=.716 if v else .528
    for s in (-1,1):
        line=roundloop([[0,.552],[end-.035,.552],[end,.609],[end,.862],[end-.021,1.103 if v else .95],[end-.059,c.belt(c.tail)]],.026,5,6,False)
        pipe('Seal',[pt(x*s,t,.004) for x,t in line],.0039)
        pipe('Seal',[pt(x*s,.474,.003) for x in lin(0,c.W-.064,25)],.0037)
        # Recessed reflectors, parking sensors
        x=.728 if v else .546
        def ref(u,h,d):return pt((u+x)*s,h+.304,d)
        p=rect(.215 if v else .144,.046,.021,7,5)
        panel('Graphite',p,ref,[(1.081,0),(1.061,.006),(.999,.01)])
        panel('Ruby',p,ref,[(.921,.01),(.849,.015),(.66,.017)])
        for i in (.22,.69):
            o=pt(s*(c.W*i),.419,.002)
            disc('Graphite',o,Z,.014,.004)
            disc('Body',o,Z,.011,.006)
        if v:
            def lamp(u,t,d):return pt(s*u,t,d)
            p=roundloop([[.024,1.174],[.732,1.206],[.881,1.18],[.842,.971],[.677,1.014],[.386,1.067],[.024,1.081]],.024,5,8)
            panel('Piano',p,lamp,[(1.07,-.018),(1.026,.021),(.992,.027)],False,False)
            patch('Garnet',lin(0,1,9),lin(.0,.858,43),lambda x,t:lamp(x,mix(1.086-.114*(x/.858)**2,1.186+.016*x,t),.024))
            for j in range(3):
                strip('TailLED',[(s*x,1.16-.028*j-.058*(x/.858)**3,.036) for x in lin(.001 if j==0 else .455+.055*j,.856,32)],.008)
            grid('Crystal',[[lamp(x,y-.047*(x/.79)**2,d) for x in lin(.517,.813,16)] for y,d in [(1.072,.035),(1.078,.039),(1.091,.036)]])
            # Side corner lamp returns
            for m,ds in [('Garnet',[(-.128,-.6),(.001,-.024)]),('Ruby',[(-.088,-.42),(-.077,-.311)])]:
                patch(m,ds,lin(0,1,24),lambda t,q: (s*(c.x(c.tail+t*.267,1.16)+.006),c.belt(c.tail+t*.267)+q[0]*(1-.83*t)-.013,c.tail+t*.267))
            grid('Chrome',[[pt(s*x,1.061-.092*(x/.826)**2+t,d) for x in lin(0,.843,36)] for t,d in [(0,.001),(.016,.017),(.025,.022),(.032,.009)]])
        else:
            x=.591
            def lamp(u,t,d):return pt(s*(u+x),t+.812,d)
            p=rect(.175,.375,.0874,9,4)
            panel('Seal',p,lamp,[(1.05,-.024),(1.02,.008),(1,.017)])
            panel('Ruby',p,lamp,[(.966,.017),(.926,.03),(.86,.037)])
            pipe('TailLED',[lamp(u*.749,t*.818,.044) for u,t in p],.01)
            for t,m in [(0,'Garnet'),(.082,'Amber'),(-.082,'Ribbon')]:
                o=lamp(0,t,.042)
                disc(m,o,Z,.039,.021,40,.006)
                hoop('Chrome',o-.008*Z,Z,.044,.004,48)
    # Handle lip, plate light and inset
    p=roundloop([[-.302,-.119],[.302,-.119],[.258,.133],[-.258,.133]],.052,6,6)
    panel('Body',p,lambda x,t,d:pt(x,y+t,d),[(1.12,-.01),(1.05,.011),(.94,.014),(.89,.003)],False,False)
    box('Piano',pt(0,y+.132,.017),(.369,.034,.055),.016)
    box('Chrome',pt(0,y+.146,.035),(.397,.027,.04),.012)
    plate(c,True,c.F-.018,y)
    patch('Graphite' if v else 'Body',lin(.165,.248,6),lin(-c.W+.08,c.W-.08,45),lambda x,t:pt(x,t,.011))
    if v:strip('Chrome',[(x,.241,.017) for x in lin(-.861,.861,51)],.008)
    # Lower bumper shadow reveal, inset fins and lines of the rear demister
    for j in range(8):
        t=.161+j*.083
        pipe('Satin',[c.glass(-1 if u<0 else 1,abs(u),t,True,-.001) for u in lin(-.883,.883,34)],.00056,4)
    for s in [-1,1]:
        strip('Seal',[(s*x,.259,.006) for x in lin(.005,c.W*.888,39)],.0035)
        if v:
            for a in [.371,.473,.578]:
                box('Graphite',pt(s*a,.185,.008),(.018,.069,.073),.008)
    # Rear blade, roof spoiler and high stop lamp.
    o=np.array(c.glass(1,0,.108,True,.027))
    disc('Seal',o,Z,.031,.041)
    pipe('Graphite',[o,c.glass(1,.31,.13,True,.043),c.glass(1,.523,.141,True,.03)],[.019,.013,.011])
    pipe('Seal',[c.glass(1,u,.143,True,.011) for u in lin(.21,.82,24)],.01)
    for s in (-1,1):
        patch('Roof',[(.892,.005),(.956,.005),(.986,.07),(.955,.148),(.891,.148),(.875,.12),(.892,.005)],lin(0,1,20),lambda u,q:c.glass(s,u,q[0],True,q[1]*(1-.68*u**4)))
        pipe('Ruby',[c.glass(s,u,.91,True,.15) for u in lin(0,.36,15)],.013)
    if not v:
        ball('Graphite',(0,c.H-.042,-1.128),(.035,.034,.061))
        pipe('Seal',[(0,c.H-.037,-1.128),(0,c.H+.156,-1.253)],[.009,.004],8)
    else:
        ball('Body',(0,c.H-.034,-1.902),(.041,.063,.106),rot(X,.28))
