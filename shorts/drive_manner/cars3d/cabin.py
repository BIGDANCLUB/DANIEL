from mesh import *

def seat(c,x,y,z,w,front,row,side):
    v=c.v
    c.seats.append({'row':row,'position':side,'hip':[x,y,z],'cushion_top':[x,y-(.0905 if v else .0805),z+.066]})
    h=(.586 if v else .519) if front else (.528 if v else .481)
    depth=.457 if v else .418
    q=y-.109
    # Two rails and a moulded shell under the cushion
    for s in (-1,1):
        box('Graphite',(x+s*w*.31,c.floor+.024,z+.087),(.045,.047,depth+.103),.009,n=2)
        box('Satin',(x+s*w*.31,c.floor+.043,z+.084),(.024,.016,depth+.033),.006,n=2)
    box('Plinth',(x,(q+c.floor)*.5-.025,z+.082),(w*.874,q-c.floor-.018,depth*.958),.052,n=3)
    box('Hide',(x,q-.077,z+.103),(w,.134,depth+.042),.059,n=4)
    box('Fabric',(x,q-(.016 if v else .006),z+.107),(w*.709,.069,depth),.032,n=4)
    for s in (-1,1):
        ball('Hide',(x+s*w*.422,q-.018,z+.087),(w*.117,.067,depth*.545),power=.64,n=32,l=14)
        pipe('Thread',[(x+s*w*.372,q+.033-.029*t**4,z+.087+t*depth*.439) for t in lin(-1,1,22)],.0014,5)
    # Contoured backrest has independent side pads and a stitched centre insert.
    def back(t):return z-(.153 if v else .129)-.168*t+.017*sin(2*pi*t/h)
    def profile(t):
        return curve([(-.069,.9),(.032,1),(.285,.964),(h-.068,.912),(h-.02,.865),(h,.72)],t)
    def at(u,t,d):
        return (x+u*w*profile(t),y+t,back(t)+d)
    T=span([-.069,.014,.096,.265,h-.119,h-.056,h-.025,h-.008,h],4)
    outline=[(-.47,.042),(-.493,.023),(-.5,-.04),(-.479,-.088),(-.438,-.11),(-.373,-.115),(0,-.127),(.373,-.115),(.438,-.11),(.479,-.088),(.5,-.04),(.493,.023),(.47,.042),(.405,.061),(.32,.03),(0,.021),(-.32,.03),(-.405,.061),(-.47,.042)]
    main=[[at(u,t,d) for u,d in outline] for t in T]
    grid('Hide',main)
    cap('Hide',main[0])
    cap('Hide',main[-1])
    def pad(u,t):
        return at(u,t,.041+.009*(1-(u/.335)**2)-.006*ease((t-h+.072)/.07))
    patch('Fabric',T,lin(-.35,.35,12),pad)
    for s in (-1,1):
        grid('Hide',[[at(s*u,t,d-.038*ease((t-h+.122)/.122)+.009*sin(pi*t/h)) for u,d in [(.243,.017),(.284,.062),(.327,.091),(.393,.109),(.445,.101),(.491,.073),(.503,.022),(.459,-.064)]] for t in T])
        pipe('Thread',[at(s*.408,t,.112-.038*ease((t-h+.122)/.122)+.009*sin(pi*t/h)) for t in T],.0014,5)
        if v and row<3:
            # Folded armrest and release
            d=-1 if s<0 else 1
            if abs(x+s*.351)<.386:
                box('Hide',(x+s*(w*.5+.032),y+.133,z+.018),(.092,.075,.392),.036,n=4)
        for a in (.265,.276):
            pipe('Hide',[pad(s*a,t) for t in lin(.003,h-.013,12)],.002,5)
    if v:
        for side0 in [-1,1]:
            for j in range(-2,8):
                P=[(u,j*.081+side0*u*.26) for u in lin(-.28,.28,15)]
                line=[pad(u,t) for u,t in P if -.02<t<h-.03]
                if len(line)>1:pipe('Hide',line,.0017,5)
    else:
        for t in lin(.041,h-.061,6):
            pipe('Hide',[pad(u,t+.033*u*u) for u in lin(-.269,.269,14)],.0015,5)
    # Adjustable padded head restraint on chrome stems
    for s in [-1,1]:
        disc('Plinth',at(.139*s,h,.0),Y,.017,.018,18)
        disc('Machine',at(.139*s,h+.043,.0),Y,.008,.101,16)
    hc=np.array(at(0,h+.139,.036))
    box('Hide',hc,(min(.297,w*.626),.204,.156),.064,rot(X,-.122),5)
    p=rect(min(.251,w*.539),.185,.064,6,2)
    pipe('Thread',[hc+rot(X,-.122)@np.array([u,t,.067-.038*(abs(u)/.151)**4-.022*(t/.109)**4]) for u,t in p],.0015,5)
    if front:
        s=1 if x<0 else -1
        # Belt buckle, adjusters and constraint webbing along the B pillar
        box('Plinth',(x+s*w*.512,y-.039,z+.037),(.043,.086,.066),.012,rot(X,.267),2)
        box('Ruby',(x+s*w*.512,y+.001,z+.049),(.032,.018,.043),.007,rot(X,.267),2)
        for a in [.08,.17]:
            box('Graphite',(x-s*w*.498,q-.118,z+a),(.016,.038,.069),.007,n=2)
            box('Satin',(x-s*w*.514,q-.12,z+a),(.009,.015,.051),.003,n=2)
        path=[c.upper(-s,c.b-.041,.56,-.121),(-s*(c.W-.172),y+.289,c.b-.087),(-s*(c.W-.176),q-.08,c.b+.024)]
        grid('Rubber',[[[a,b,d+e] for e in [-.023,.023]] for a,b,d in path])
        box('Plinth',path[0],(.039,.068,.079),.014,n=2)
        box('Satin',path[1],(.014,.053,.055),.006,n=2)

def door_card(c,s):
    a,b=c.b,c.hinge
    z0,z1=a+.054,b-.067
    def q(z,t,d=0):
        y=mix(c.cut+.034,c.belt(z),t)
        return s*(c.W-.129-d),y,z
    L=lin(z0,z1,22)
    grid('Trim',[[q(z,t,d) for z in L] for t,d in [(0,-.047),(.03,-.012),(.105,.001),(.418,0),(.689,.008),(.852,.007),(.926,.012),(.971,.003),(1,-.007),(1,-.055)]])
    for z in [z0,z1]:
        box('Trim',q(z,.5,-.027),(.065,c.belt(z)-c.cut-.02,.051),.022)
    grid('Hide',[[q(z,t,d) for z in L[1:-1]] for t,d in [(.465,0),(.481,.012),(.684,.021),(.726,.012),(.742,0)]])
    for m,t,r in [('Fascia',.806,.024),('Satin',.768,.005),('Thread',.65,.0016)]:
        grid(m,[[q(z,t+.043*(i/20)**2+dy*r,d*r+.018) for i,z in enumerate(L[1:-1])] for dy,d in [(-1.2,-.4),(-.95,.327),(-.55,.594),(.48,.581),(.91,.36),(1.14,-.47)]])
    mid=mix(a,b,.559)
    box('Hide',q(mid,.49,.036),(.122,.078,(b-a)*.649),.034)
    box('Trim',q(mid-.146,.50,.069),(.054,.079,.219),.026)
    box('Piano',q(mid+.092,.523,.057),(.079,.038,.193),.013)
    for i in range(2):
        for j in range(2):
            box('Plinth',q(mid+.081*i,.55,.038+.033*j),(.026,.016,.059),.006,n=2)
            box('Satin',q(mid+.021+.081*i,.558,.038+.033*j),(.026,.006,.009),.002,n=1)
    seatZ=mix(a,b,.755)
    box('Piano',q(seatZ,.791,.021),(.024,.092,.212),.011)
    pipe('Machine',[q(seatZ+u,t,.046) for u,t in [(-.088,.808),(-.02,.791),(.033,.799),(.083,.837)]],.012,10)
    p=q(z1-.119,.233,.005)
    disc('Plinth',p,X,.108,.008,40)
    hoop('Satin',p,X,.104,.003,44)
    for r in [.035,.045,.055,.065,.075,.084,.091]:
        hoop('Seal',np.array(p)-s*X*.005,X,r,.0026,32,5)
    box('Plinth',q(mid-.235,.205,.023),(.08,.11,.376),.036)
    box('Well',q(mid-.235,.273,.023),(.058,.026,.326),.012)
    box('Ruby',q(z0+.046,.123,.012),(.01,.035,.084),.004,n=2)

def steering(c):
    v=c.v
    r=c.wr
    A=rot(X,c.tilt)
    O=c.wheel
    u,b,d=A.T
    # Split-column, shroud and control stalks
    part('Cockpit')
    disc('Trim',O+d*.137,d,.07,.235,44,.009)
    for s in (-1,1):
        p=O+d*.104+s*u*.175
        pipe('Plinth',[O+d*.12,p+s*u*.018],[.013,.008])
        disc('Trim',p,s*u,.019,.071,22,.005)
        for j in range(2):disc('Satin',p+s*u*(.011-.025*j),s*u,.02,.0028,18)
    part('SteeringWheel',O,'Car',{'axis':d.tolist()})
    # Hand-shaped oval leather rim with thumb bolsters and a flattened heel.
    def point(t,x=0,z=0):
        z+=.003*cos(2*t)
        w=r+x
        return O+u*w*cos(t)+b*w*max(sin(t),-.938)+d*z
    A0=lin(0,tau,113)
    grid('Trim',[[point(t,(.0153+.0012*abs(cos(t))**12)*cos(a),.016*sin(a)) for a in lin(0,tau,16)] for t in A0])
    for i in [-1,1]:
        pipe('Thread',[point(t,-.014,-.008) for t in lin(i*pi,pi*.862+i*pi,58)],.00095,5)
    for t in [.309,pi-.309,pi+.568,tau-.568]:
        pipe('Seal',[point(t,.0167*cos(a),.0165*sin(a)) for a in lin(0,tau,21)],.002,5)
    def p(x,y,t):return O+u*x+b*y+d*t
    def shape(m,outline,lvl):panel(m,outline,p,lvl)
    for s in [-1,1]:
        q=roundloop([[s*x,y] for x,y in [(.02,-.044),(.032,.029),(r*.878,.021),(r*.938,-.034),(.076,-.061)]],.012,5)
        shape('Graphite',q,[(.94,.032),(1,.017),(1,-.012),(.948,-.024)])
        shape('Piano',q,[(.899,-.022),(.842,-.026)])
        pipe('Machine',[p(s*x,y,-.025) for x,y in [(.042,-.047),(.077,-.05),(.127,-.042),(r*.89,-.032)]],.0045,8)
        center=p(.104*s,-.01,-.03)
        disc('Machine',center,d,.021,.007,32)
        disc('Plinth',center-d*.003,d,.018,.008,32)
        disc('Graphite',center-d*.008,d,.01,.005,24)
        for k in range(4):
            t=k*tau/4
            disc('Tick',center-d*.008+(u*cos(t)+b*sin(t))*.014,d,.0016,.001,8)
        for j in range(2):
            box('Trim',p(s*.136,.003-.021*j,-.028),(.021,.015,.009),.003,A,n=2)
            box('Satin',p(s*.136,.003-.021*j,-.033),(.011,.003,.002),.0006,A,n=1)
    q=roundloop([[-.022,-r*.905],[-.056,-.019],[.056,-.019],[.022,-r*.905]],.011,5)
    shape('Machine',q,[(1,.016),(.963,-.009),(.882,-.014)])
    shape('Graphite',q,[(.709,-.016),(.618,-.019)])
    q=roundloop([[-.083,.041],[0,.058],[.083,.041],[.061,-.05],[0,-.073],[-.061,-.05]],.033,7)
    shape('Trim',q,[(.75,.043),(1,.01),(.987,-.027),(.93,-.039),(.75,-.045),(.48,-.047)])
    pipe('Seal',[p(x*.825,y*.825,-.044) for x,y in q],.0017,6)

def instruments(c):
    v=c.v
    # Hooded digital cluster and gauges. Ticks and luminous needles only.
    x=c.wheel[0]
    z=c.wheel[2]+(.317 if v else .289)
    y=c.wheel[1]+(.011 if v else .008)
    A=rot(X,.283)
    u,b,d=A.T
    O=np.array([x,y,z])
    width=.453 if v else .398
    def pt(a,t,q=0):return O+u*a+b*t+d*q
    box('Trim',O+d*.038,(width+.056,.223,.128),.052,A,n=5)
    box('Piano',O-d*.026,(width,.178,.026),.012,A)
    box('LCD',O-d*.038,(width-.024,.161,.013),.005,A)
    path=roundloop([[-width*.559,-.04],[-width*.541,.114],[0,.134],[width*.541,.114],[width*.559,-.04]],.063,7,4,False)
    grid('Trim',[[pt(t,h,j) for t,h in path] for j in [.096,.075,0,-.086,-.101]])
    pipe('Hide',[pt(a,t,-.098) for a,t in path],.006,7)
    g=.068 if v else .062
    for s in [-1,1]:
        center=pt(width*.27*s,.001,-.046)
        disc('Graphite',center,d,g+.005,.011,48)
        disc('LCD',center-d*.006,d,g,.008,48)
        hoop('Machine',center-d*.009,d,g,.0027,64)
        for i,t in enumerate(lin(-pi*.219,pi*1.219,40)):
            ray=u*cos(t)+b*sin(t)
            m='Ruby' if i<=6 else 'Tick'
            pipe(m,[center+ray*(g-p)-d*.011 for p in [.004,.014 if i%5==0 else .009]],.0011 if i%5==0 else .00059,4)
        pipe('Indicator',[center+(u*cos(t)+b*sin(t))*(g-.017)-d*.011 for t in lin(-pi*.179,pi*1.179,39)],.0013,5)
        ray=u*cos(2.17 if s<0 else 3.78)+b*sin(2.17 if s<0 else 3.78)
        pipe('TailLED',[center+ray*k-d*.013 for k in [-.015,g-.006]],[.003,.00077],6)
        disc('Machine',center-d*.012,d,.008,.008,24)
        disc('Trim',center-d*.015,d,.005,.007,18)
        pipe('Tick',[pt(s*a,t,-.048) for a,t in [(.031,-.042),(.017,.009),(.011,.028)]],.0012)
        for i in range(3):
            box('Indicator',pt(.008*s-.007,.044+.006*i,-.047),(.011,.002,.001),.0002,A,1)
    box('Machine',pt(0,-.014,-.047),(.019,.032,.003),.001,A,1)

def screen(c,O):
    v=c.v
    w=.342 if v else .257
    h=.192 if v else .154
    A=rot(X,.21)
    u,b,d=A.T
    def pt(a,y,z):return O+u*a*w+b*y*h+d*z
    box('Trim',O+d*.016,(w+.026,h+.027,.066),.026,A,4)
    box('Machine',O-d*.015,(w+.01,h+.014,.012),.005,A)
    box('Piano',O-d*.02,(w+.007,h+.01,.01),.005,A)
    box('LCD',O-d*.026,(w-.013,h-.017,.004),.0018,A,n=1)
    # Stylised street map, route and secondary status display (entirely procedural)
    for i in range(5):
        a=-.407+.112*i
        pipe('Shadow chrome',[pt(a+y*.13,y,-.029) for y in [-.412,-.084,.404]],.002,5)
    for i in range(5):
        y=-.326+.164*i
        pipe('Shadow chrome',[pt(x,y-x*.074,-.029) for x in [-.441,.138]],.0027,5)
    path=roundloop([[-.11,-.414],[-.181,.016],[.001,-.021],[.017,.13],[-.204,.39]],.03,5,1,False)
    pipe('Indicator',[pt(x,y,-.031) for x,y in path],.0036,7)
    disc('LED',pt(-.136,-.256,-.034),d,.006,.003,16)
    box('Plinth',pt(.312,0,-.03),(.277*w,.833*h,.005),.002,A,1)
    for i in range(3):
        x=.224+i*.085
        disc('Indicator' if i==1 else 'Satin',pt(x,-.241,-.034),d,.009,.003,16)
    for i in range(4):
        box('Satin' if i else 'Tick',pt(.286,.244-.093*i,-.034),(w*[.171,.104,.131,.155][i],.004,.002),.0005,A,n=1)
    for s in [-1,1]:
        o=pt(s*.424,-.478,-.034)
        disc('Machine',o,d,.012,.015,22)
        disc('Graphite',o-d*.008,d,.009,.009,22)

def dash(c):
    v=c.v
    z=c.wheel[2]+(.352 if v else .315)
    y=c.wheel[1]-.054
    a=c.W-.077
    def at(x,h,t):
        return (x,y+h-.022*(x/a)**2,z+t+.076*(x/a)**2)
    # A full-width soft-touch panel rolls down over the glovebox.
    end=c.a0-z
    P=[(-.436,.159),(-.366,.068),(-.206,-.013),(-.164,-.019),(-.116,-.042),(-.078,-.058),(-.025,-.055),(.004,-.047),(.033,-.03),(.056,.012),(.061,.099),(.057,end*.562),(.039,end),(-.012,end+.14),(-.349,end+.14)]
    xs=lin(-a,a,44)
    grid('Trim',[[at(x,h,t) for x in xs] for h,t in P])
    # Upper dashtop follows the base of the curved windscreen.
    for s in [-1,1]:
        grid('Trim',[[mix(np.array(at(a*t*s,.057,end*.56)),np.array(c.glass(s,t,.004))-[0,.014,.028],v) for t in lin(0,1,23)] for v in [0,.4,.9,1]])
        grid('Trim',[[np.array(c.glass(s,t,.004))-[0,.012+d,.025] for t in lin(0,1,23)] for d in [0,.082]])
        box('Trim',(s*(a-.046),y-.162,z+.159),(.146,.397,.301),.049)
    for x in (-a,a):cap('Trim',[at(x,h,t) for h,t in P])
    grid('Fascia',[[at(x,h,t) for x in xs] for h,t in [(-.179,-.025),(-.163,-.04),(-.064,-.069),(-.054,-.057)]])
    for h,t,m in [(-.153,-.048,'Machine'),(.033,-.034,'Thread')]:
        pipe(m,[at(x,h,t) for x in xs],.005 if m=='Machine' else .0013,6)
    # Defogger slots
    for s in (-1,1):
        box('Seal',at(s*.301,.058,end*.679),(.426,.007,.03),.003)
        box('Seal',at(s*(a-.137),.061,.183),(.133,.005,.046),.002)
    def vent(x,w,h,t):
        p=np.array(at(x,h,t))
        box('Machine',p,(w,.069,.064),.021,n=3)
        box('Well',p-.01*Z,(w-.011,.059,.059),.018)
        for j in range(4):
            box('Graphite',p+[0,.012*(j-1.5),-.039],(w-.021,.005,.014),.002,n=1)
        for j in [-1,0,1]:
            box('Seal',p+[j*w*.25,0,-.037],(.005,.056,.013),.002,n=1)
        box('Satin',p+[0,0,-.048],(.036,.008,.008),.003,n=2)
    for x in [a-.088,-a+.088]:
        vent(x if v else x*.97,.14 if v else .094,-.041,-.064)
    vent(.366 if v else .326,.267 if v else .187,-.039,-.064)
    for s in (-1,1):vent(s*.09,.161,-.088,-.103)
    box('Plinth',at(0,-.201,-.074),(.398,.33,.125),.043)
    # Centre climate console
    for s in (-1,1):
        p=np.array(at(s*.122,-.192,-.147))
        disc('Satin',p,Z,.037,.027,36,.005)
        disc('Plinth',p-Z*.011,Z,.032,.028,36,.005)
        hoop('Indicator' if s==1 else 'TailLED',p-Z*.026,Z,.025,.0018,38,5,0,pi*1.454)
        box('Tick',p-Z*.028+Y*.021,(.003,.008,.002),.0008,n=1)
    box('LCD',at(0,-.185,-.131),(.154,.072,.031),.014)
    for j in range(7):
        p=np.array(at((j-3)*.036,-.258,-.139))
        box('Piano',p,(.034,.024,.024),.005,n=2)
        box('Satin',p-[0,.006,.013],(.032,.005,.006),.001,n=1)
        if j%2:box('Indicator',p-[0,-.005,.014],(.011,.003,.002),.0005,n=1)
        box('Indicator' if j<=4 else 'Satin',at((j-3)*.014,-.187,-.148),(.009,.009+j*.003,.004),.001,n=1)
    # Glovebox and ignition ring
    a0=.487 if v else .4
    box('Trim',at(a0,-.251,-.014),(.494 if v else .346,.151,.057),.024)
    box('Seal',at(a0,-.226,-.046),(.143,.036,.016),.007)
    box('Satin',at(a0,-.224,-.054),(.131,.012,.011),.005)
    disc('Machine',at(-.246,-.104,-.082),Z,.022,.016,32)
    disc('Plinth',at(-.246,-.104,-.088),Z,.018,.017,32)
    screen(c,np.array(at(.026,.069,-.058)))
    instruments(c)
    steering(c)

def console(c):
    v=c.v
    y=c.hipY-.038
    z=c.hipZ+.177
    w=.292 if v else .176
    top=y-.074
    length=.983 if v else .787
    box('Trim',(0,(top+c.floor)*.5,z),(w,top-c.floor,length),.044)
    box('Fascia',(0,top,z),(w-.008,.035,length-.026),.017)
    box('Hide',(0,y,z-.251),(w-.006,.133,length*.383),.041)
    pipe('Thread',[(x,y+.066,z-.251+t) for x,t in rect(w-.069,length*.383-.065,.058,6)],.0016,6)
    for s in (-1,1):
        p=np.array([s*.058 if v else 0,top+.019,z+(.031 if v else .019+.064*s)])
        disc('Machine',p,Y,.057,.007,32)
        disc('Well',p+Y*.003,Y,.052,.008,32)
        hoop('Seal',p+Y*.009,Y,.049,.003,32)
        pipe('Machine',[(s*(w*.5-.019),top+.016,z+d) for d in lin(-.051,length*.417,7)],.005,6)
    p=np.array([0,top+.044,z+.292])
    box('Piano',p,(w-.045,.066,.213),.028)
    box('Satin',p+Y*.033,(.074,.009,.132),.004)
    box('Seal',p+Y*.04,(.066,.012,.121),.005)
    pipe('Graphite',[p,p+[0,.146,-.035]],[.043,.019],14)
    box('Trim',p+[0,.146,-.031],(.064,.065,.091),.027,rot(X,-.3),4)
    box('Machine',p+[0,.146,-.071],(.053,.032,.018),.009)
    if v:
        disc('Machine',p+X*.086+Y*.044,Y,.033,.044)
        disc('Graphite',p+X*.086+Y*.064,Y,.031,.016)
    # Pedals
    for i in [-1,1]:
        x=-c.seatX+(.177 if v else .089)*i
        o=(x,c.floor+.107,c.hipZ+(.954 if v else .792))
        box('Seal',o,(.063 if i<0 else .104,.123 if i<0 else .082,.028),.012,rot(X,.371))
        for j in range(-2,3):
            box('Graphite',np.array(o)+rot(X,.371)@np.array([0,.015*j,-.015]),(.057,.005,.003),.001,n=1)

def interior(c,second_row=None):
    v=c.v
    part('Cabin',parent='Car')
    # Floor/build-ups inside the rear quarter panels
    box('Liner',(0,c.floor-.051,-.026),(2*c.W-.199,.102,c.F*2-.408),.029)
    box('Trim',(0,c.floor+.316,c.a0+.02),(2*c.W-.164,.776,.098),.033)
    box('Trim',(0,(c.floor+c.belt(c.d0))/2,c.d0+.046),(2*c.W-.173,c.belt(c.d0)-c.floor,.106),.043)
    for s in (-1,1):
        # Moulded mats with a heel pad
        fc=np.array([s*c.seatX,c.floor+.001,c.hipZ+.602])
        box('Well',fc,(.484 if v else .382,.003,.516),.0012,n=1)
        pipe('Seal',[fc+[x,.001,z] for x,z in rect(.45 if v else .361,.493,.045,6)],.0018,5)
        for za,zb in [(c.d0,c.b-.015),(c.hinge+.01,c.a0+.044)]:
            grid('Trim',[[(s*(c.W-.125),mix(c.floor-.06,c.belt(z),t),z) for z in lin(za,zb,23)] for t in [0,.04,.633,.99,1]])
            grid('Trim',[[c.upper(s,z,0,d) for z in lin(za,zb,25)] for d in [0,-.047,-.098]])
            if za==c.d0:
                pipe('Hide',[(s*(c.W-.134),c.belt(z)-.192,z) for z in lin(za+.013,zb-.039,14)],.028,10)
            else:
                box('Trim',(s*(c.W-.158),c.belt(za)-.359,za+.107),(.141,.699,.246),.033)
                box('Plinth',(s*(c.W-.141),.588,za+.12),(.095,.442,.295),.024)
        box('Seal',(s*(c.W-.122),c.belt(c.hinge)-.369,c.hinge+.008),(.055,.694,.066),.018)
        box('Trim',(s*(c.W-.144),.583 if v else .498,(c.b+c.d0)*.5),(.123,.565 if v else .413,c.b-c.d0),.056)
        box('Plinth',(s*(c.W-.206),c.floor+.167,c.rw),(.238,.342,.813 if v else .667),.089)
        part('Door_R' if s<0 else 'Door_L')
        door_card(c,s)
        part('Cabin')
        seat(c,s*c.seatX,c.hipY,c.hipZ,.569 if v else .466,True,1,'driver' if s<0 else 'passenger')
        x2,y2,z2,w2=second_row or ((.424 if v else .318),c.hipY-.007,c.hipZ-(1.074 if v else .802),.579 if v else .479)
        seat(c,s*x2,y2,z2,w2,False,2,'right' if s<0 else 'left')
        if v:seat(c,s*.321,c.hipY+.041,-1.799,.54,False,3,'right' if s<0 else 'left')
    part('Cockpit',parent='Car')
    console(c)
    # Visors, overhead lights and rearview mirror
    for s in [-1,1]:
        box('Liner',(s*(.407 if v else .327),c.H-.201,c.a1-.176),(.431 if v else .355,.047,.193),.021,rot(Z,-s*.076))
        for z in ([.055,-.755,-1.847] if v else [.095,-.805]):
            pipe('Liner',[(s*(c.W-x),c.H-y,z+t) for x,y,t in [(.186,.151,-.113),(.223,.177,-.084),(.223,.177,.084),(.186,.151,.113)]],.013,8)
    box('Trim',(0,c.H-.175,c.a1-.223),(.222,.063,.269),.027)
    box('Satin',(0,c.H-.209,c.a1-.209),(.166,.02,.101),.009)
    o=np.array([0,c.H-.288,c.a1-.006])
    anchor=np.array(c.glass(1,0,.867))-[0,.031,.099 if v else .122]
    ball('Piano',anchor,(.034,.034,.017),rot(X,-.576))
    pipe('Seal',[o+Z*.019,mix(o,anchor,.57),anchor],.013,12)
    A=rot(Y,.209)
    box('Plinth',o,(.281,.091,.054),.025,A,5)
    box('Mirror',o-A@Z*.027,(.26,.075,.006),.0029,A,3)
    dash(c)
    # Carpeted wheelhouse returns. The inner lip meets the relieved floor.
    part('Houses',parent='Car')
    for w in [c.fw,c.rw]:
        front=w==c.fw
        r=c.R+.018
        ix=c.track-((.273 if v else .205) if front else c.tire*.5+.018)-.001
        for s in [-1,1]:
            z1,z2=w-r,w+r
            top=2*c.R+.018
            def panel_pt(x,y,z):return s*x,y,z
            patch('Well',lin(c.sill,top,4),lin(z1,z2,5),lambda z,y:panel_pt(ix,y,z))
            xs=lin(ix,c.W-.099,8)
            # Match the upper cover to the roof of the well, avoiding a hard outer corner.
            rows=[(c.sill,z1),(c.R,z1),(top-.019,z1),(top,z1+.016),(top,z2-.016),(top-.019,z2),(c.R,z2),(c.sill,z2)]
            grid('Well',[[panel_pt(x,y,z) for x in xs] for y,z in rows])
