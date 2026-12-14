from mesh import *

def wheel(c,o):
    v,R,W=c.v,c.R,c.tire*.5
    r=.282 if v else .186
    def lathe(m,profile,N=100,solid=False):
        spin(m,o,X,profile,N,solid)
    # Carcass and bead. The tread terraces have radiused shoulders and four grooves.
    shoulder=[(-.74*W,R-.001),(-.78*W,R-.002),(-.87*W,R-.006),(-.938*W,R-.013),(-.981*W,R-.024),(-W,R-.036),(-1.005*W,R-.046),(-1.001*W,r+.032),(-.989*W,r+.025),(-.965*W,r+.017),(-.959*W,r+.014),(-.95*W,r+.008),(-.934*W,r),(-.887*W,r-.011)]
    for s in [1,-1]:
        lathe('Sidewall',[(a*s,b) for a,b in shoulder],112)
    lathe('Well',[(-.89*W,r-.009),(.89*W,r-.009)],80)
    for f,b in [(.024,.001),(.03,.00072),(.012,.001),(.049,.0008),(.052,.00055)]:
        d=.968 if f<.02 else 1 if f>.028 else .99
        lathe('Rubber',[(W*d-.001,r+f-b),(W*d+b,r+f),(W*d-.001,r+f+b)],104)
    # Slightly raised, text-free diagonal sidewall texture.
    for k in range(192):
        a=k*tau/192
        pts=[o+X*1.008*W+d*(Y*cos(a+da)+Z*sin(a+da)) for d,da in [(r+.032,0),(r+.044,.016),(r+.044,.023),(r+.032,.007)]]
        cap('Rubber',pts)
    for f in [.012,.019,.026,.05]:
        d=.959 if f<.017 else .987 if f<.022 else 1.004
        lathe('Sidewall',[(d*W-.0009,r+f-.0019),(d*W+.001,r+f-.0003),(d*W+.0013,r+f+.0004),(d*W-.0008,r+f+.0016)],104)
    P=[(-.75*W,R-.0015),(-.70*W,R)]
    for j in (-.54,-.18,.18,.54):
        x=W*j
        P+=[(x-.006,R),(x-.005,R-.0017),(x-.003,R-.008),(x+.003,R-.008),(x+.005,R-.0017),(x+.006,R)]
    P+=[(.70*W,R),(.75*W,R-.0015)]
    spin('Tread',o,X,P,144,tex=True)
    for s in (-1,1):
        # Alternating shoulder cuts
        for j in range(74):
            a=tau/74*j
            patch('Rubber',[(.57,R),(.74,R-.00052),(.856,R-.004),(.938,R-.012),(.98,R-.022)],[-.011,.011],lambda t,p:o+X*W*s*p[0]+(Y*cos(a+t+.108*p[0])+Z*sin(a+t+.108*p[0]))*p[1])
    # Brake disc, hub bell and recessed barrel
    lathe('Graphite',[(-.78*W,r-.013),(-.816*W,r-.025),(.84*W,r-.025),(.96*W,r-.015),(.988*W,r-.006),(.956*W,r+.006)],88)
    lathe('Machine',[(.926*W,r+.006),(.966*W,r+.005),(.98*W,r+.003),(.979*W,r-.004),(.958*W,r-.009)],112)
    lathe('Chrome',[(.976*W,r-.002),(.984*W,r-.005),(.975*W,r-.007)],112)
    lathe('Rotor',[(.16*W,.703*r),(.19*W,.721*r),(.404*W,.72*r),(.426*W,.699*r)],72,True)
    for rad in (.491,.52,.564,.624,.669,.697):
        lathe('Satin',[(.427*W,rad*r),(.427*W,rad*r+.0014)],72)
    lathe('Graphite',[(.42*W,.5*r),(.469*W,.484*r),(.49*W,.387*r),(.777*W,.365*r)],64,True)
    for i in range(30):
        a=tau*i/30
        disc('Plinth',o+X*.431*W+.62*r*(Y*cos(a)+Z*sin(a)),X,.003,.001,6,.0002)
    def spoke(a,profile):
        # Each spoke has a curved, milled face flanked by two dark returns.
        def pt(t,da,depth,width,f,d):
            f0=a+da
            return o+X*(depth*W+d)+r*t*(Y*cos(f0)+Z*sin(f0))+width*f*(Z*cos(f0)-Y*sin(f0))
        for m,cols in [('Shadow chrome',[(-.87,-.027),(-1,-.007),(-.98,-.003),(-.88,0),(.88,0),(.98,-.002),(1,-.008),(.87,-.027)]),('Machine',[(-.76,0),(-.65,.001),(.42,.0018),(.685,.0005),(.74,.0001)]),('Chrome',[(-.81,-.001),(-.79,.0005),(-.71,.0015)])]:
            grid(m,[[pt(*q,f,d) for f,d in cols] for q in profile])
    if v:
        for k in range(10):
            a=tau*k/10
            # Paired spokes flare out to each side and pick up the diamond-cut perimeter.
            for s in [-1,1]:
                spoke(a,[(t,s*d+.09*(t-.34),x,b) for t,d,x,b in [
                    (.231,.032,.885,.014),(.307,.099,.934,.016),
                    (.423,.143,1.018,.0155),(.56,.182,1.048,.0141),
                    (.736,.217,1.031,.0136),(.889,.244,.972,.0149),(.969,.242,.947,.02)]])
            def fork(t,b,w):
                return o+X*(W*w)+(cos(a+b)*Y+sin(a+b)*Z)*t*r
            grid('Graphite',[[fork(t,b*.131,z) for b in (-1,0,1)] for t,z in [(.26,.82),(.32,.853),(.43,.87),(.513,.819)]])
            pipe('Chrome',[fork(t,b,z) for t,b,z in [(.333,-.073,.939),(.371,.003,.93),(.34,.088,.943)]],.002,6)
    else:
        for k in range(8):
            a=tau*k/8
            def fn(x,y,d):return o+X*d+Y*(cos(a)*x-sin(a)*y)+Z*(sin(a)*x+cos(a)*y)
            p=roundloop([[.03,-.012],[.128,-.043],[.168,-.038],[.168,.038],[.128,.043],[.03,.012]],.022,6)
            panel('Graphite',p,fn,[(1,.044),(1.04,.072),(.993,.079)])
            panel('Machine',p,fn,[(.972,.078),(.946,.081),(.871,.086),(.805,.0865)])
            panel('Roof',p,fn,[(.807,.086),(.758,.088),(.541,.091),(.38,.092)])
    rr=.078 if v else .057
    lathe('Shadow chrome' if v else 'Machine',[(.64*W,rr),(.797*W,rr+.011),(.847*W,rr+.009),(.924*W,rr-.001),(.927*W,rr-.005),(.905*W,rr-.010)],64,True)
    for i in range(5 if v else 4):
        a=(i+.25)*tau/(5 if v else 4)
        p=o+rr*.709*(Y*cos(a)+Z*sin(a))
        cr=.0149 if v else .0104
        spin('Graphite',p,X,[(.88*W,cr*1.17),(.942*W,cr*1.03),(.95*W,cr),(.912*W,cr*.857)],24)
        disc('Well',p+X*.917*W,X,cr,.002,20)
        disc('Machine',p+X*.943*W,X,.0096 if v else .0072,.0084,6,.0016)
        disc('Chrome',p+X*.943*W+X*.0042,X,.0067 if v else .0046,.001,14,.0004)
    lathe('Satin',[(.928*W,rr-.006),(.941*W,rr-.005),(.94*W,rr-.004)],56)
    lathe('Piano',[(.927*W,rr-.008),(.932*W,rr-.006)],56)
    disc('Chrome',o+X*.947*W,X,.032 if v else .026,.012,48,.003)
    disc('Graphite' if v else 'Roof',o+X*(.947*W+.005),X,.028 if v else .022,.007,48,.002)
    valve=o+X*.886*W+Y*.892*r+Z*.145*r
    disc('Rubber',valve,X,.005,.025,12)
    disc('Graphite',valve+X*.011,X,.0054,.009,12)

def running(c,scene):
    for label,z in [('F',c.fw),('R',c.rw)]:
        for s,d in [(1,'L'),(-1,'R')]:
            suf=label+d
            o=np.array([c.track*s,c.R,z])
            parent=part(('Steer_' if label=='F' else 'Axle_')+suf,o,'Car')
            # Caliper is attached to the upright and never rolls with the tyre.
            h=1 if label=='R' else -1
            box('Satin',o+[s*.029,.025,c.R*.413*h],(.065,.134 if c.v else .099,.06),.017,rot(X,h*.18))
            box('Graphite',o+[s*.067,.025,c.R*.413*h],(.011,.091,.05),.005,rot(X,h*.18))
            disc('Well',o-s*X*.147,X,.054,.217,20)
            roll=part('Roll_'+suf,o,parent,{'radius':c.R})
            outer=part('Wheel_'+suf,o,roll)
            if s<0:scene.turn[outer]=True
            if suf=='FL':wheel(c,o)
            else:scene.reuse[outer]='Wheel_FL'
