"""Rear left seat insert, with a fixed shell, webbing, folded blanket and hood."""
from mesh import (
    X, Y, Z, ball, box, cos, disc, ease, grid, hoop, lin, mat, mix, np, part,
    patch, pi, pipe, rot, sin, tau
)


def nursery(c):
    x,y,z,w = c.second_row
    y -= .0805
    def p(a,b,d):
        return np.array([x+a,y+b,z+d])
    for name,col in [('Shell','262838'),('Harness','282936'),('Buckle','cb3835'),
                     ('Denim','344859'),('Padding','658997'),('Cloud','f1ebd9'),
                     ('Quilt','f1a746'),('Binding','fff0c2'),('Apricot','ef8156'),
                     ('Knit','aed4cb'),('Dusk','1f2d38'),('Sleeper','e9b493')]:
        mat(name,col,.01,.53 if name=='Shell' else .87,
            norm=None if name in ('Shell','Sleeper','Buckle') else 'Weave',scale=.25)
    part('ChildSeat',parent='Car',info={'row':2,'side':'left','facing':'+Z','cover':'closed'})
    for s in (-1,1):
        box('Graphite',p(s*.139,.024,.019),(.028,.027,.268),.008)
        box('Shell',p(s*.139,.027,-.089),(.045,.049,.088),.012)
        box('Knit',p(s*.139,.048,-.056),(.029,.011,.023),.004)
    box('Shell',p(0,.06,.142),(.451,.117,.435),.048,n=5)
    box('Denim',p(0,.129,.176),(.427,.103,.453),.048,rot(X,-.084),5)
    box('Padding',p(0,.176,.171),(.362,.075,.411),.036,rot(X,-.12),4)
    box('Shell',p(0,.405,.032),(.424,.681,.119),.058,rot(X,-.174),5)
    box('Denim',p(0,.438,.09),(.416,.648,.112),.055,rot(X,-.174),5)
    box('Padding',p(0,.557,.082),(.328,.305,.12),.052,rot(X,-.174),5)
    for s in (-1,1):
        ball('Shell',p(.196*s,.418,.135),(.049,.324,.14),rot(X,-.24),32,18,.66)
        ball('Denim',p(.169*s,.436,.146),(.063,.311,.146),rot(X,-.23),32,18,.67)
        ball('Padding',p(.14*s,.553,.145),(.049,.129,.158),rot(X,-.174),28,16,.62)
        ball('Denim',p(.179*s,.197,.257),(.067,.094,.168),rot(X,.12),28,16,.73)
        pipe('Knit',[p(s*.231,.18+.375*t,.368-.129*t+.027*sin(t*pi)) for t in lin(0,1,37)],.003)
        disc('Machine',p(s*.237,.52,.116),X,.054,.024)
        disc('Shell',p(s*.251,.52,.116),X,.042,.011)
        disc('Padding',p(s*.257,.52,.116),X,.02,.007)
    box('Shell',p(0,.058,.364),(.171,.056,.033),.014)
    box('Padding',p(0,.062,.381),(.083,.02,.008),.004)
    # A fully covered head under the hood. No facial features on the hidden surface.
    part('SleepingChild',parent='ChildSeat')
    ball('Dusk',p(0,.609,.183),(.112,.119,.115),n=40,l=22)
    ball('Cloud',p(0,.364,.23),(.114,.16,.095),rot(X,-.21),36,22,.78)
    for s in (-1,1):
        ball('Knit',p(s*.106,.382,.252),(.052,.101,.05),rot(X,-.28),n=28)
        ball('Cloud',p(s*.067,.242,.335),(.065,.065,.129),rot(X,.08),n=28)
        ball('Knit',p(s*.075,.182,.44),(.048,.097,.05),rot(X,-.338))
    part('FivePointHarness',parent='ChildSeat')
    # Both shoulder straps follow the onesie all the way to a central latch.
    for s in (-1,1):
        pts = [p(s*a,b,d) for a,b,d in [
            (.077,.482,.13),(.072,.49,.23),(.069,.463,.29),(.06,.425,.317),
            (.049,.37,.327),(.023,.325,.331),(.012,.308,.339)]]
        grid('Harness',[[v+X*e for e in [-.019,.019]] for v in pts])
        for u in [-.017,.017]:
            pipe('Padding',[v+X*u+.001*Z for v in pts],.0013,5)
        box('Denim',p(s*.059,.427,.32),(.049,.088,.02),.009,rot(X,-.37)@rot(Z,-s*.15))
        pipe('Harness',[p(.181*s,.214,.226),p(.113*s,.266,.325),p(.024*s,.302,.338)],.015)
    pipe('Harness',[p(0,.187,.361),p(0,.293,.344)],.019)
    box('Shell',p(0,.301,.345),(.082,.064,.029),.013)
    box('Buckle',p(0,.301,.362),(.042,.031,.01),.004)
    part('Blanket',parent='ChildSeat')
    # Quilted lap blanket. The leading hem curls forward above the small socks.
    def quilt(u,t,d=0):
        a=u*(.168+.023*sin(pi*t)-.022*t)
        b=.324-.038*t-.098*ease((t-.54)/.46)-.076*u**4+.013*cos(u*2*pi)*sin(t*pi)
        b+=.004*sin(t*19+2*u)+.012*cos(u*4.8*pi+.6*t)*t
        return p(a,b+d,.351+.15*t-.006*sin(12*u)+d*t)
    patch('Quilt',lin(0,1,34),lin(-1,1,64),quilt)
    for t in [0,1]:
        pipe('Binding',[quilt(u,t) for u in lin(-1,1,59)],.009,10)
    for u in [-1,1]:
        pipe('Apricot',[quilt(u,t) for t in lin(0,1,31)],.006)
    for i in range(6):
        for j in range(3):
            u,t=-.84+i*.31+.107*(j%2),.176+.317*j
            star=[quilt(u+.072*sin(a)*r,t+.079*cos(a)*r,.002)
                  for a,r in [(i*pi/5,1 if i%2==0 else .464) for i in range(11)]]
            grid('Binding',[[quilt(u,t,.0027)]*len(star),star])
    for s in (-1,1):
        # Ankle ribbing, heel, contrast toe, and an embroidered sleeping bear.
        foot=p(s*.079,.116,.491)
        B=rot(Y,s*.176)@rot(X,-.175)
        def local(a,b,d):return foot+B@np.array([a,b,d])
        ball('Cloud',foot,(.043,.053,.07),B,32,18,.81)
        ball('Knit',local(0,0,.044),(.043,.052,.033),B,32,18,.87)
        for h in [.029,.041,.052]:
            hoop('Cloud',local(0,h,-.021),B@Y,.042,.0058,28)
        for a in [-1,1]:
            ball('Cloud',local(.024*a,.026,.067),(.012,.012,.006),B,n=14)
        ball('Cloud',local(0,.002,.076),(.029,.026,.004),B,n=22)
        for a in [-1,1]:
            ball('Dusk',local(.012*a,.006,.08),(.0027,.003,.002),B,n=10)
        ball('Apricot',local(0,-.003,.08),(.004,.003,.002),B,n=10)
    part('Sunshade',parent='ChildSeat')
    # Segmented fabric awning, with a turned-down valance and a dark lining.
    def cover(a,t,d=0):
        r=.236+d+.005*sin(t*4*pi)**2
        return p(r*sin(a),.515+(.227+.094*sin(pi*t)-.119*t**4+d)*cos(a),
                 -.078+.477*t+.023*cos(a)*sin(pi*t))
    aa=lin(-pi/2,pi/2,54)
    tt=lin(0,1,48)
    for m,d in [('Denim',0),('Dusk',-.004)]:
        patch(m,tt,aa,lambda a,t:cover(a,t,d))
    for t in [0,.25,.5,.75,1]:
        pipe('Knit' if t==1 else 'Padding',[cover(a,t,.001) for a in aa],.008 if t==1 else .004)
    for a in [-pi/2, pi/2]:
        pipe('Denim',[cover(a,t) for t in tt],.009)
    def flap(a,t):
        v=cover(a,1)
        return v-Y*(.02+.068*cos(a)**2)*t+Z*(.012*t+.005*sin(9*a)*t)
    patch('Denim',lin(0,1,12),aa,flap)
    pipe('Knit',[flap(a,1) for a in aa],.006)
    for a in lin(-1.35,1.35,30):
        pipe('Cloud',[flap(u,.765)+Z*.001 for u in [a,a+.044]],.00085,5)
