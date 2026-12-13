"""Build the two cars from art/cars. Local forward is -Y, driver at -X."""
import sys
from math import pi,cos,sin,tau
import bpy
from mathutils import Vector
import stage as S
from stage import mesh,grid,box,pipe,ring,oval,lathe,paint,empty

def palette(v):
    paint('Obsidian' if v else 'Sorbet','080d19' if v else '71dbb1',.47 if v else .17,.21,coat=.28)
    paint('Cream','fff1d7',.1,.23,coat=.3)
    paint('Brightwork','d4e1f2',.86,.16)
    paint('Satin alloy','95a2b5',.68,.23)
    paint('Piano','111421',.3,.21)
    paint('Rubber','1f202b',0,.76)
    paint('Tire','11111b',0,.66)
    paint('Window seal','080f1a',.14,.29)
    paint('Privacy','14233c',.47,.16,alpha=.93,coat=.45)
    paint('Screen','284460',.36,.18,alpha=.67 if v else .39,coat=.32)
    paint('Glass edge','a1c7ed',.38,.18,alpha=.35)
    paint('Leather','3a3240' if v else 'c99367',.03,.56)
    paint('Quilt','5b4950' if v else 'ffdeb0',.03,.54)
    paint('Fluting','ad8258',.42,.32)
    paint('Lamp','d6f3ff',.14,.18,.54)
    paint('Amber lamp','ff9715',.25,.19,.38)
    paint('Stop','d01426',.2,.21,.16)
    paint('Plate','edf3f1' if v else 'ffce29',.07,.38)
    paint('Gauge','42dafa',.12,.23,.8)
    paint('Seat belt','272633')
    paint('Seat latch','8c2024')

def wheel(parent,s,y,v):
    x=s*(W-.096)
    r=.357 if v else .287
    child=empty('Rolling wheel',(x,y,r))
    child['radius']=r
    S.parent=child
    axis=(s,0,0)
    lathe('Tread',(0,0,0),[(-.099,r*.65),(-.11,r*.85),(-.097,r*.95),(-.075,r),(.075,r),(.096,r*.97),(.11,r*.88),(.115,r*.72),(.095,r*.65)],'Tire',48,axis)
    for j in [-.055,0,.055]:
        ring('Tread rib',(s*j,0,0),r-.002,.004,'Rubber',axis)
    d=r*(.73 if v else .68)
    lathe('Rim',(0,0,0),[(.085,d),(.115,d),(.118,d-.018)],'Piano',48,axis)
    ring('Polished lip',(s*.119,0,0),d-.006,.009,'Brightwork',axis)
    ring('Sidewall',(s*.11,0,0),d+.021,.0035,'Rubber',axis)
    for i in range(10 if v else 8):
        a=tau*i/(10 if v else 8)
        if v:
            for q in (-1,1):
                pipe('Split spokes',[(s*.122,.045*cos(a),.045*sin(a)),(s*.13,.16*cos(a+.08*q),.16*sin(a+.08*q)),(s*.119,(d-.01)*cos(a+.22*q),(d-.01)*sin(a+.22*q))],[.016,.011,.007],'Brightwork',7)
        else:
            oval('Petal',(s*.124,.113*cos(a),.113*sin(a)),(.013,.064,.029),'Cream',12,6,(a,0,0))
    lathe('Hub',(0,0,0),[(.119,.06),(.14,.054),(.144,.046)],'Satin alloy',32,axis)
    for i in range(5):
        a=tau*i/5
        oval('Lug',(s*.143,.04*cos(a),.04*sin(a)),(.005,.006,.006),'Brightwork',8,4)
    S.parent=parent

def cabin(v):
    dx,dy,dz=DRIVER
    swy=dy-(.404 if v else .421)
    swz=dz+(1.366 if v else 1.242)
    radius=.206 if v else .153
    box('Floor',(0,.26,.156),(W*1.85,L*1.63,.073),'Tire',.03)
    for s in [-1,1]:
        x=-dx*s
        for y in ([dy,.77,1.75] if v else [dy,.96]):
            z=.665 if v else .67
            w=.56 if v else .49
            box('Plinth',(x,y,.4),(w*.77,.44,.39),'Piano',.055)
            box('Seat cushion',(x,y-.056,z),(w,.5,.142),'Leather',.064)
            box('Bolster',(x,y+.183,z+.32),(w,.15,.625),'Leather',.072,(-.119,0,0))
            box('Quilt panel',(x,y+.133,z+.338),(w*.68,.065,.54),'Quilt',.032,(-.119,0,0))
            for i in (-1,1):
                pipe('Headrest peg',[(x+i*.081,y+.216,z+.55),(x+i*.081,y+.234,z+.729)],.011,'Brightwork')
                pipe('Piping',[(x+i*w*.42,y+.102,z+.084),(x+i*w*.42,y+.163,z+.589)],.005,'Fluting')
            box('Headrest',(x,y+.244,z+.738),(.324,.16,.232),'Leather',.075,(-.13,0,0))
            box('Buckle',(x-s*w*.49,y-.04,z+.088),(.04,.065,.084),'Seat latch',.012)
        for r in (-1,1):
            box('Pedal',(x+r*.075,dy-.675,.29),(.087,.05,.129),'Rubber',.013,(-.52,0,0))
    box('Dashboard',(0,dy-.831,.881),(W*1.79,.426,.322),'Rubber',.07)
    box('Trim',(0,dy-.611,.91),(W*1.75,.03,.03),'Fluting',.012)
    box('Centre console',(0,dy-.1,.566),(.24,.772,.47),'Leather',.042)
    box('Radio',(0,dy-.599,1.004),(.287,.055,.188),'Piano',.021)
    box('Display',(0,dy-.568,1.008),(.249,.008,.143),'Privacy',.003)
    for i in [-1,1]:
        x=dx+.081*i
        z=swz-.048
        oval('Gauge pod',(x,dy-.649,z),(.102,.102,.094),'Rubber')
        ring('Gauge ring',(x,dy-.55,z),.066,.005,'Gauge',(0,1,0))
        pipe('Gauge needle',[(x,dy-.543,z),(x+.04*i,dy-.543,z+.012)],.003,'Lamp')
    centre=Vector((dx,swy,swz))
    axis=Vector((0,1,.265)).normalized()
    pipe('Steering column',[(dx,dy-.81,.848),centre],.049,'Rubber')
    ring('Steering wheel',centre,radius,.019,'Rubber',axis,64)
    for a in (0,pi,pi*1.5):
        e=Vector((cos(a),-.257*sin(a),.966*sin(a)))
        pipe('Wheel spoke',[centre,centre+radius*e],[.032,.018],'Satin alloy')
    oval('Steering pad',centre,(.088,.051,.064),'Piano')
    empty('Driver • frame 25',DRIVER)

def nose(v):
    if v:
        # Tapered grille, each slat rises toward its tips and is folded in depth.
        def edge(z):return .508+(z-.22)*.245
        def front(x,z):return -L-.051+.094*x*x+.011*(z-.5)**2
        grid('Intake',[[(x,front(x,z),z) for x in [edge(z)*i/12 for i in range(-12,13)]] for z in [.155,1.02]],'Window seal')
        for j in range(10):
            z=.202+j*.084
            w=edge(z)
            for s in [-1,1]:
                pipe('Chevron',[(x,front(x,z)-.011,z+abs(x)*.081) for x in [s*w*i/6 for i in range(7)]],.011,'Satin alloy',7)
                for i in range(5):
                    x=s*w*i/5
                    x2=s*w*(i+.96)/5
                    a=z+abs(x)*.081
                    grid('Folded chrome', [[(xx,front(xx,z)-depth,zz) for xx,zz in [(x,a+h),(x2,a+h+.032)]] for depth,h in [(.012,-.021),(.039,.003),(.019,.031)]],'Brightwork',smooth=False)
        for s in (-1,1):
            pipe('Grille surround',[(s*edge(z),front(edge(z),z)-.028,z) for z in [.164,.5,.857,1.025]],.018,'Brightwork')
            x=.817*s
            box('Side vent',(x,-L+.019,.468),(.222,.109,.566),'Piano',.042,(0,-s*.08,0))
            for i in range(5):
                box('Louvre',(x,-L-.039,.274+.09*i),(.157,.02,.019),'Satin alloy',.008)
            pipe('Vertical LED',[(s*.837,-L-.055,.248),(s*.898,-L-.044,.732)],.017,'Lamp')
            pipe('Bumper corner',[(s*.578,-L-.062,.186),(s*.878,-L-.058,.215),(s*.91,-L-.054,.27),(s*.93,-L-.033,.72),(s*.863,-L-.049,.768),(s*.734,-L-.062,.761)],.019,'Brightwork')
            box('Headlight',(s*.784,-L+.033,.934),(.35,.155,.151),'Piano',.048,(0,-s*.073,0))
            for i in range(3):
                box('Projector',(s*(.704+.089*i),-L-.047,.934+i*.006),(.072,.022,.039),'Lamp',.009)
            pipe('Strip',[(s*.63,-L-.062,.863),(s*.894,-L-.056,.878),(s*.951,-L-.012,.917),(s*.958,-L+.27,.969)],.011,'Lamp')
        pipe('Bonnet trim',[(x,front(x,1)-.02,1.022+.024*x*x) for x in [i*.075 for i in range(-12,13)]],.021,'Brightwork')
        pipe('Chin',[(x,front(x,.155)-.012,.162) for x in [-.876,-.572,0,.572,.876]],.019,'Brightwork')
    else:
        box('Lower air intake',(0,-L-.009,.355),(.964,.076,.239),'Piano',.038)
        for z in (.31,.393):
            box('Louvre',(0,-L-.054,z),(.879,.02,.015),'Rubber',.007)
        for s in (-1,1):
            for d,r,bulb in [(0,.172,'Brightwork'),(-.015,.15,'Window seal'),(-.023,.128,'Lamp'),(-.04,.094,'Satin alloy'),(-.056,.073,'Lamp')]:
                oval('Round headlamp',(.516*s,-L+.012+d,.777),(r,.056,r),bulb,32,14)
            oval('Signal',(.592*s,-L-.002,.35),(.051,.03,.051),'Amber lamp')
    for s in (-1,1):
        box('Tail light',(s*W*.865,L-.025,.849),(.165,.108,.378),'Stop',.046)
        box('Reverse light',(s*W*.865,L+.033,.82),(.132,.012,.051),'Lamp',.005)
    for s in (-1,1):
        z=(.497 if v else .339) if s<0 else .556
        y=s*(L+(.111 if v else .07) if s<0 else L+.029)
        box('Plate surround',(0,y,z),(.385,.033,.219),'Satin alloy',.015)
        box('Blank plate',(0,y+s*.021,z),(.351,.012,.19),'Plate',.006)

def car(v):
    global W,L,DRIVER
    sc=S.init()
    palette(v)
    name='Van' if v else 'Kei'
    S.layer(name)
    root=empty(name)
    S.parent=root
    W,L,top,belt=(.985,2.51,1.936,1.102) if v else (.764,1.70,1.739,1.013)
    DRIVER=(-.452,-.50,-.09) if v else (-.352,-.157,-.13)
    m='Obsidian' if v else 'Sorbet'
    roof=m if v else 'Cream'
    fy,ry=(-1.549,1.555) if v else (-1.104,1.087)
    hood=-1.783 if v else -1.13
    tip=-.995 if v else -.725
    tail=L-.22
    post=.056 if v else .285
    hinge=-1.109 if v else -.77
    B=belt-.046
    R=top-.121
    # Independently rounded bonnet, tail and sill. Arches are cut into the sides.
    box('Bonnet',(0,(-L+hood)/2+.08,(belt+.146)/2),(2*W-.041,hood+L+.16,belt-.146),m,.122 if v else .165)
    box('Engine bay',(0,hood+.13,.607),(W*1.66,.31,.84),m,.088)
    box('Cowl',(0,hood+.21,B-.08),(W*1.88,.54,.198),m,.074)
    box('Boot',(0,L-.32,(belt+.146)/2),(2*W-.046,.64,belt-.146),m,.14)
    box('Roof',(0,(tip+tail)/2,top-.074),(2*W-.133,tail-tip+.215,.149),roof,.073)
    box('Headlining',(0,(tip+tail)/2,top-.14),(2*W-.22,tail-tip,.053),'Rubber',.026)
    def bow(x):
        return (1-x*x)*.073
    for front in [True,False]:
        rows=[]
        for j in range(6):
            u=j/5
            z=B+u*(R-B)
            rows.append([(q*(W-.047-.063*u),(hood+(tip-hood)*u-bow(q) if front else L-.073-.147*u+bow(q)),z) for q in [i/10 for i in range(-10,11)]])
        grid('Windscreen' if front else 'Tail glass',rows,'Screen' if front else 'Privacy')
        for j in [0,-1]:
            pipe('Seal',rows[j],.035,'Window seal')
        if front:
            for s in [-1,1]:
                pipe('Wiper',[(s*W*.87,hood-.024,B+.041),(s*W*.44,hood-.072,B+.066),(s*.076,hood-.093,B+.06)],.009,'Rubber')
    for s in (-1,1):
        for y in (fy,ry):
            wheel(root,s,y,v)
        lip=.406 if v else .336
        for start,end,cy in [(-L+.161,hinge,fy),(post,L-.164,ry)]:
            ys=[start,cy-lip]+[cy-lip*cos(pi*i/32) for i in range(33)]+[cy+lip,end]
            zs=[.175,.175]+[lip-.044+lip*sin(pi*i/32) for i in range(33)]+[.175,.175]
            rows=[]
            for y,z in zip(ys,zs):
                rows.append([(s*(W+off-min(1,max(0,(abs(y)-L+.25)/.09))*.038),y,h) for off,h in [(-.055,z),(-.008,z+.012),(.001,z+.026),(.002,z+.061),(.002,B-.123),(.001,B-.05),(-.017,B+.013),(-.065,B+.034)]])
            grid('Quarter panel',rows if s>0 else rows[::-1],m)
            pipe('Wheel arch',[(s*(W+.005),y,z+.019) for y,z in zip(ys[1:-1],zs[1:-1])],.012,m)
            grid('Wheel housing',[[(s*(W-.039),y,z+.022),(s*(W-.261),y,z+.022)] for y,z in zip(ys[1:-1],zs[1:-1])],'Tire')
        box('Skirt',(s*(W-.045),0,.182),(.082,2*(ry-lip),.098),m,.034)
        pipe('Sill inlay',[(s*W,hinge,.202),(s*W,ry-lip,.202)],.012,'Brightwork')
        def side(y,z):
            return (s*(W-.016-.09*(z-B)/(R-B)),y,z)
        for y1,y2 in [(hood,tip),(post,post-.046),(L-.087,tail)]:
            pipe('Pillar',[side(y1,B),side(y2,R+.005)],.064,m if y1!=post else 'Window seal',12)
        for low,high,left,right in [(hood,tip,hinge,tip+.008),(post,post-.046,L-.087,tail)]:
            grid('Fixed glass',[[side(low,B),side(left,B)],[side(high,R),side(right,R)]],'Privacy' if low==post else 'Screen',smooth=False)
        if v:
            pipe('Rear divider',[side(1.29,B),side(1.236,R)],.029,'Window seal')
        for h in [B,R]:
            pipe('Window trim',[side(post if h==B else tip,h),side(L-.083 if h==B else tail,h)],.018,'Brightwork' if v else 'Piano')
        pipe('Quarter trim',[side(hood,B),side(hinge,B)],.019,'Brightwork' if v else 'Piano')
        for y in [post+.228 if v else .891]:
            box('Rear handle',(s*(W+.024),y,B-.132),(.052,.168,.04),roof if not v else 'Brightwork',.019)
        # Construct the opening leaf in car coordinates, then move its pivot.
        start=len(S.group.objects)
        box('Front door',(s*(W-.036),(hinge+post)/2,(B+.205)/2),(.084,post-hinge-.006,B-.199),m,.032)
        box('Door card',(s*(W-.09),(hinge+post)/2,(B+.222)/2),(.052,post-hinge-.078,B-.272),'Leather',.024)
        box('Handle',(s*(W+.024),post-.143,B-.132),(.049,.174,.041),'Brightwork',.02)
        pipe('Shut line',[(s*(W+.004),y,h) for y,h in [(hinge,.997),(hinge,.218),(post,.218),(post,B)]],.005,'Window seal')
        pipe('Belt line',[side(hinge,B),side(post,B)],.02,'Brightwork' if v else 'Piano')
        if not v or s>0:
            grid('Door glass',[[side(hinge,B),side(post,B)],[side(tip,R),side(post-.046,R)]],'Screen')
        pipe('Mirror stalk',[(s*(W-.01),hinge+.01,B+.008),(s*(W+.113),hinge+.032,B+.127)],.034,'Window seal')
        box('Mirror',(s*(W+.166),hinge+.021,B+.158),(.226,.155,.131),roof,.058)
        box('Mirror silver',(s*(W+.166),hinge+.096,B+.158),(.184,.012,.094),'Satin alloy',.006)
        pipe('Repeat lamp',[(s*(W+.097),hinge-.055,B+.148),(s*(W+.228),hinge-.055,B+.148)],.008,'Lamp')
        parts=list(S.group.objects)[start:]
        pivot=empty(name+(' • Driver door' if s<0 else ' • Passenger door'),(s*(W-.031),hinge,0))
        for o in parts:
            o.parent=pivot
            o.location-=pivot.location
        pivot['open_degrees']=-s*64
    cabin(v)
    nose(v)
    S.layer('Studio')
    S.daylight()
    paint('Studio floor','828c9e')
    box('Ground',(0,0,-.036),(160,160,.07),'Studio floor')
    S.camera((-4.61,-8.34,2.14) if v else (-3.11,-5.67,1.91),(0,0,.89),53)
    sc.render.resolution_x,sc.render.resolution_y=1280,800
    S.save(S.HERE/(name.lower()+'.blend'))
    if '--proof' in sys.argv:
        sc.eevee.taa_render_samples=5
        sc.render.resolution_percentage=65
        sc.render.filepath=str(S.WORK/(name+'.png'))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    car(True)
    car(False)
