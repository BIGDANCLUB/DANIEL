"""DM-023 v3. python3 -B extra.py. All construction coordinates in metres, Y up."""
import io
import os
import runpy
import shutil
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
TOWN = HERE.parents[1] / 'town3d'
sys.path.insert(0, str(TOWN))
from mesh import (V, X, Y, Z, np, node, pose, rx, ry, rz, unit, rgb, surface,
                  box, tube, beam, cyl, ell, torus, lathe, panel, mat, texture,
                  pi, sin, cos, tau)
from PIL import Image, ImageDraw, ImageFont

SIDES = (-1, 1)
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
IRON, GOLD = '303139', 'ffbf50'
CEDAR, OAK, DARK = 'cf7943', 'edac66', '8f4328'


def materials():
    for name, key, tile in [('Wood','oak_wood_planks',1.7), ('Stone','concrete_floor_01',2.1)]:
        f = TOWN / f'.cache/polyhaven/{key}_diff_1k.jpg'
        mat(name, diff=texture(name, f.read_bytes()), tile=tile, rough=.87)
    # The platform finish is lighter and cooler than the shrine paving.
    tile = Image.open(TOWN/'.cache/polyhaven/concrete_floor_01_diff_1k.jpg').convert('L')
    data = io.BytesIO()
    tile.resize((512,512)).point(lambda x: 105+.54*x).save(data,'JPEG',quality=90)
    mat('Platform',diff=texture('Platform',data.getvalue()),tile=1.7,rough=.8)
    mat('Paint', rough=.43, metal=.12)
    mat('Metal', rough=.32, metal=.46)
    mat('Brass', rough=.30, metal=.32)
    mat('Cloth', rough=.94)
    mat('Rubber', '21232b', .85)


def ink(im, text, x, y, size, color):
    draw = ImageDraw.Draw(im)
    font = ImageFont.truetype(FONT, size, index=0)
    a,b,c,d = draw.textbbox((0,0), text, font=font)
    draw.text((x-(a+c)/2,y-(b+d)/2), text, color, font=font)


def print_mat(name, im):
    data = io.BytesIO()
    im.save(data, 'PNG')
    mat(name, diff=texture(name,data.getvalue()), rough=.7, em='525252')


def stud(x,y,z,r, color=GOLD):
    with pose((x,y,z),rx(pi/2)):
        cyl('Brass',0,0,0,r,r*.55,10,color,.002)


def chest():
    im = Image.new('RGB',(512,256),'#472319')
    ink(im,'賽銭',256,128,210,'#ffdc7d')
    print_mat('OfferingText',im)
    with pose((0,0,-.98)):
        for s in SIDES:
            box('Wood',s*.585,.086,0,.152,.172,.59,.011,DARK)
            box('Metal',s*.585,.034,0,.166,.068,.604,.006,IRON)
        box('Wood',0,.415,0,1.35,.55,.552,.01,'69331e')
        for j in range(3):
            box('Wood',0,.294+.128*j,0,1.354,.125,.596,.004,CEDAR)
        for y,w,h,d in [(.175,1.46,.105,.65),(.671,1.47,.105,.656)]:
            box('Wood',0,y,0,w,h,d,.012,OAK)
            for s in SIDES:
                box('Metal',s*(w/2-.094),y,0,.195,h+.004,d+.013,.006,IRON)
                for f in SIDES:
                    stud(s*(w/2-.094+f*.059),y,d/2+.007,.013)
        for s in SIDES:
            box('Wood',s*.632,.426,0,.118,.418,.639,.006,OAK,vertical=True)
            for y in (.296,.55):
                stud(s*.632,y,.32,.017,IRON)
            box('Wood',0,.771,s*.312,1.50,.107,.079,.009,OAK)
            box('Wood',s*.708,.77,0,.08,.105,.56,.008,CEDAR)
        box('Rubber',0,.725,0,1.34,.012,.56)
        for i in range(-6,7):
            with pose((i*.104,.774,0),rz(.42)):
                box('Wood',0,0,0,.054,.077,.56,.005,OAK)
        box('Wood',0,.42,.309,.61,.328,.038,.009,DARK)
        box('Brass',0,.42,.33,.556,.288,.016,.006,GOLD)
        panel('OfferingText',0,.42,.339,.534,.266)


def bell_frame():
    for side in SIDES:
        x = side*1.17
        box('Stone',x,.12,-.74,.405,.24,.61,.028,'b5ac9c')
        box('Wood',x,1.922,-.74,.20,3.44,.21,.014,CEDAR,vertical=True)
        for y,h in [(.36,.24),(3.18,.075)]:
            box('Metal',x,y,-.74,.223,h,.232,.009,IRON)
            stud(x,y,-.621,.023)
        for i in range(2):
            box('Wood',x,3.3+.144*i,-.64,.34+.24*i,.148,.47+.25*i,.01,OAK)
        beam('Wood',(x,2.91,-.74),(.56*side,3.56,-.74),.112,.137,.006,DARK)
        box('Wood',x,3.6,-.69,.236,.19,1.03,.01,CEDAR)
        box('Brass',x,3.6,-.179,.21,.154,.026,.005,GOLD)
    box('Wood',0,3.605,-.41,3.36,.184,.191,.012,DARK)
    box('Wood',0,3.735,-.65,3.56,.115,.86,.012,CEDAR)
    for side in SIDES:
        box('Metal',side*1.595,3.604,-.41,.17,.19,.20,.006,IRON)
        stud(side*1.595,3.6,-.306,.03)
        for i in range(10):
            def edge(j):
                return (side*.19*j,3.823+.148*(j/10)**4,-.65)
            beam('Paint',edge(i),edge(i+1),.10,1.10,c='325957')
            box('Wood',side*(i+.5)*.184,3.759+.148*((i+.5)/10)**4,-.65,.076,.093,1.02,c=OAK)
    box('Metal',0,3.492,-.41,.17,.08,.17,.013,IRON)
    with pose((0,3.416,-.41),rz(pi/2)):
        torus('Metal',0,0,0,.068,.018,24,8,IRON)


def offering():
    with node('Offering',(12.6,0,-12.5)):
        chest()
        bell_frame()
        with node('Bell',(0,3.36,-.41)):
            with pose(r=rx(pi/2)):
                torus('Brass',0,0,0,.079,.022,32,10,GOLD)
            cyl('Brass',0,-.105,0,.101,.065,24,'cd8634',.01)
            ell('Brass',0,-.408,0,.336,.312,.336,48,32,GOLD)
            for h,r,t,color in [(-.39,.344,.034,'ffc961'),(-.342,.329,.011,'975325'),
                                (-.438,.335,.01,'a55c27'),(-.162,.204,.01,'ffda83')]:
                torus('Brass',0,h,0,r,t,48,8,color)
            # Two dark sound holes joined by the slit around the underside.
            for s in SIDES:
                with pose((0,-.408,0),ry(pi if s<0 else 0) @ rx(.492)):
                    cyl_pos = (0,0,.331)
                    with pose(cyl_pos,rx(pi/2)):
                        cyl('Rubber',0,0,0,.052,.012,28)
                        torus('Brass',0,0,0,.053,.0065,32,8,'cd8335')
            tube('Rubber',[(0,-.408-.312*sin(t),.336*cos(t)) for t in np.linspace(.49,pi-.49,50)],.012,8)
            cyl('Brass',0,-.719,0,.083,.081,24,'c68437',.012)
            with node('Rope',(0,-.745,0)):
                t = np.linspace(0,1,132)
                for k in range(4):
                    a = 8.8*pi*t + k*pi/2
                    p = np.stack((.038*np.cos(a),-1.398*t,.038*np.sin(a)),1)
                    tube('Cloth',p,.031,14,'cd231a' if k%2 else 'fff4d9',flute=.045,twist=26)
                for y in (-.036,-1.365):
                    for j in range(4):
                        torus('Cloth',0,y-.013*j,0,.067,.008,24,6,'efbb63')
                cyl('Wood',0,-1.476,0,.116,.176,12,OAK,.009)
                for y in (-1.41,-1.54):
                    cyl('Metal',0,y,0,.12,.022,12,'a45c29')
                lathe('Cloth',0,0,0,[(0,-1.851),(.121,-1.85),(.064,-1.547),(0,-1.544)],24,'bd7730')
                for j in range(32):
                    a = j*tau/32
                    v = X*cos(a)+Z*sin(a)
                    tube('Cloth',[.061*v-1.55*Y,.082*v-1.672*Y,.127*v-(1.86+.009*sin(j*5))*Y],
                         [.012,.015,.014],6,['efbb66','ffe2a2','d59843'][j%3])


def chain():
    # Centre line wraps both stiles, resting on the two iron pulls.
    half = [(.028,.829,.138),(.056,.874,.138),(.082,.911,.129),
            (.117,.911,.124),(.149,.906,.117),(.174,.9,.092),
            (.18,.898,.053),(.18,.894,-.042),(.17,.89,-.074),
            (.141,.886,-.091),(0,.878,-.091)]
    path = V(half + [(-x,y,z) for x,y,z in half[-2::-1]])
    length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    pitch = length[-1]/24
    def at(s):
        return V([np.interp(s,length,v) for v in path.T])
    for j in range(25):
        p = at(j*pitch)
        u = unit(at((j+.48)*pitch)-at((j-.48)*pitch))
        # Tip the links through the two tight bends around each pull.
        side = 1 if j<12 else -1
        i = min(j,24-j)
        if i in (1,2,3):
            u = rz(side*(-.09 if i==1 else .45)) @ u
        if i in (8,10):
            u = ry(side*(i-9)*.18) @ u
        v = unit(np.cross(u,Y))
        angle = -pi/2 if j%2 else (-.35 if i==2 else 0)
        v = v*cos(angle)+np.cross(u,v)*sin(angle)
        points = []
        for s in (1,-1):
            for t in np.linspace(-pi/2,pi/2,11):
                points.append(p+s*((pitch*.345+.0185*cos(t))*u+.0185*sin(t)*v))
        tube('Metal',points+[points[0]],.0063,10,'9298a0',caps=False)


def lock():
    with node('Lock',(0,0,11)):
        with pose((0,.0188,0)):
            chain()
        # Shackle passes through the two end links.
        with pose((0,.7267,.138)):
            arch = [(-.028,.066,0)] + [(.028*sin(a),.104+.028*cos(a),0)
                    for a in np.linspace(-pi/2,pi/2,29)] + [(.028,.066,0)]
            tube('Metal',arch,.0085,16,'d5dde1')
            for s in SIDES:
                cyl('Rubber',s*.028,.075,0,.011,.009,20)
            box('Brass',0,.037,0,.106,.074,.05,.009,'ffc348')
            for y in (.009,.065):
                box('Brass',0,y,0,.1064,.003,.0504,.0014,'bb772e')
            for s in SIDES:
                with pose((0,.037,.025*s),ry(0 if s>0 else pi)):
                    with pose(r=rx(pi/2)):
                        cyl('Brass',0,0,0,.025,.004,40,'dd8a2d',.001)
                        torus('Brass',0,.002,0,.024,.0016,36,8,'ffdc80')
                        cyl('Rubber',0,.002,-.007,.0094,.003,32)
                    surface('Rubber',[[[-.008,-.018,.0036],[.008,-.018,.0036]],
                                      [[-.004,.005,.0036],[.004,.005,.0036]]])
                    for x in (-.04,.04):
                        stud(x,0,0,.003,'ffe699')


def station_sign():
    with node('StationSign',(8.58,0,14.3)):
        box('Stone',0,.083,0,.385,.166,.406,.024,'c1bcae')
        box('Wood',0,1.056,0,.142,1.864,.142,.008,CEDAR,vertical=True)
        for y in (.229,1.372,1.965):
            box('Metal',0,y,0,.16,.074,.16,.006,IRON)
        for s in SIDES:
            name = 'WalkFront' if s==1 else 'WalkBack'
            im = Image.new('RGB',(1536,448),'#fff4d4')
            d = ImageDraw.Draw(im)
            d.rectangle((9,9,1526,438),outline='#245253',width=12)
            # The arrow points east (+X) from either side.
            offset = 0 if s==1 else 392
            ink(im,'駅',212+offset,215,282,'#17393e')
            ink(im,'徒歩3分',735+offset,227,185,'#17393e')
            x = 768+s*511
            d.rounded_rectangle((x-161,64,x+161,384),42,'#c53823')
            d.polygon([(x+s*u,224+v) for u,v in
                       [(-115,-33),(7,-33),(-45,-91),(13,-119),(124,0),
                        (13,119),(-45,91),(7,33),(-115,33)]],'#fff9e4')
            print_mat(name,im)
            with pose((0,1.664,0),ry(0 if s==1 else pi)):
                box('Wood',0,0,.109,1.635,.504,.087,.013,OAK)
                panel(name,0,0,.154,1.524,.4445)
                for f in SIDES:
                    stud(f*.786,0,.152,.015,IRON)
        for s in SIDES:
            box('Wood',s*.594,1.664,0,.096,.405,.144,.006,DARK,vertical=True)
        box('Wood',0,1.925,0,1.718,.057,.356,.008,DARK)


def train():
    mat('Enamel', rough=.28, metal=.08)
    mat('Glass', rough=.23, metal=.22)
    mat('Headlight', 'fff5cf', em='ffedbd')
    navy, jade, orange = '12364a','008e94','ff8b4a'

    # A rounded rectangular section narrows and drops towards the cab.
    # Trim and curved glazing use the same parameterisation as the shell.
    def shell(x,a,offset=0):
        x,a = np.broadcast_arrays(x,a)
        t = np.clip((x-1.1)/6.48,0,1)
        taper = (1-t**4)**.4
        drop = t*t*(3-2*t)
        def power(v):
            return np.sign(v)*abs(v)**(.58+.36*t)
        z = (1.58*taper+offset)*power(np.cos(a))
        y = 1.11-.71*drop+((1.88-1.19*drop)*taper+offset)*power(np.sin(a))
        return np.stack((x,y,z),-1)

    def tint(v):
        return np.where((v>.58)[...,None],rgb('86c2d2')*v[...,None]**2,
                        rgb('19374d')+v[...,None]*rgb('37637a')*.48)

    x = np.r_[np.linspace(-8,1.1,20),np.linspace(1.12,7.54,84),7.57,7.579,7.58][None,:]
    a = np.linspace(-pi,pi,121)[:,None]
    p = shell(x,a)
    surface('Enamel',p,c='fafbf6')
    end = p[:,0]
    surface('Enamel',np.stack([end,np.broadcast_to([-8,1.11,0],end.shape)]),c='c1cbd0')
    for s in SIDES:
        def patch(m,xx,aa,d,c):
            surface(m,shell(xx,aa,d)*[1,1,s],c=c,rev=s<0)
        # Paired waist stripes rise behind the cab then converge near the prow.
        xx=x[:,:-5]
        k=np.clip((xx-.5)/6.9,0,1)
        mid=-.18+.115*np.sin(k*pi)-.085*k**3
        for lo,hi,c in [(-.087,.075,jade),(.09,.119,orange),(-.12,-.09,navy)]:
            patch('Enamel',xx,mid+np.linspace(lo,hi,8)[:,None]*(1-.8*k),.006,c)
        patch('Metal',xx,np.linspace(-1.25,-.57,18)[:,None],.004,'485967')

        def pane(cx,w,low,high,border=.014):
            u,v = np.meshgrid(np.linspace(-1,1,7),np.linspace(0,1,21))
            # Map rounded outlines in metres onto the non-planar body.
            for inset,d,c in [(0,.016,navy),(border,.023,tint(v))]:
                h=low+inset+(high-low-2*inset)*v
                rad=min(.13,w/4)
                y=np.maximum(0,rad-(high-low-2*inset)*np.minimum(v,1-v))
                dx=w/2-inset-rad+np.sqrt(np.maximum(0,rad**2-y**2))
                aa=np.arcsin(((h-1.11)/1.88)**(1/.58))
                patch('Glass',cx+dx*u,aa,d,c)

        for i in range(6):
            pane(-7.4+1.08*i,.775,1.145,1.98,.045)
        pane(.74,.58,1.17,1.98,.046)
        with pose((-.72,0,1.58*s),ry(0 if s==1 else pi)):
            box('Paint',0,1.19,-.024,1.045,2.22,.102,.043,'415768')
            box('Enamel',0,1.19,.018,1.,2.171,.066,.03,'e3edee')
            box('Rubber',0,1.485,.043,.54,1.084,.064,.031)
            box('Glass',0,1.485,.075,.47,1.014,.018,.008,'274c61')
            box('Metal',.365,.986,.061,.067,.308,.032,.009,'6e8485')
            for h,ht,col in [(.323,.226,jade),(.491,.035,orange)]:
                box('Enamel',0,h,.052,.985,ht,.007,c=col)
            box('Metal',0,.09,.052,.982,.053,.032,c='8a9297')
        # Slanted lamp housings, two warm running lights per side.
        u,v = np.meshgrid(np.linspace(0,1,33),np.linspace(0,1,11))
        for lo,hi,off,m,c in [(0,1,.014,'Glass',navy),(.24,.41,.023,'Headlight',1),(.57,.74,.023,'Headlight',1)]:
            b=lo+(hi-lo)*v
            patch(m,5.3+u*1.53+.22*b,.13+.108*u+(b-.5)*(.05+.22*np.sin(pi*u)**.6),off,c)
    # Single wraparound windscreen and a dark perimeter gasket.
    u,v = np.meshgrid(np.linspace(0,1,31),np.linspace(-1,1,67))
    for margin,d in [(0,.016),(.04,.033)]:
        side=v*(1-margin)
        xx=1.88+.3*side**2+margin*3+u*(3.19-1.42*side**4-6*margin)
        aa=pi/2+side*(1.46-.17*u)
        color=navy if not margin else tint(1-abs(v)*.76-u*.18)
        patch_pos=shell(xx,aa,d)
        surface('Glass',patch_pos,c=color)
        # Close the rim where the windscreen stands proud of the shell.
        inner = shell(xx,aa,-.004 if not margin else .012)
        for edge in (0,-1):
            surface('Glass',np.stack([patch_pos[edge],inner[edge]]),c=navy,rev=edge==0)
            surface('Glass',np.stack([patch_pos[:,edge],inner[:,edge]]),c=navy,rev=edge==-1)
    for x0 in (-6.85,-5.3,1.32,2.87):
        for s in SIDES:
            with pose((x0,-.76,s*.72),rx(pi/2)):
                cyl('Metal',0,0,0,.409,.164,28,IRON,.02)
    for x0 in (-6.075,2.095):
        box('Metal',x0,-.65,0,2.65,.52,1.93,.08,IRON)


def bench(x):
    with pose((x,0,.29)):
        for s in SIDES:
            box('Metal',s*.72,.197,0,.095,.394,.136,.014,'566775')
            box('Metal',s*.72,.036,0,.172,.072,.58,.012,IRON)
        box('Metal',0,.358,0,2.31,.116,.266,.019,'596874')
        for i in range(4):
            u=(i-1.5)*.584
            c='e98449' if i in (1,2) else 'edab4f'
            box('Paint',u,.45,0,.562,.096,.505,.044,c)
            with pose((u,.7,-.248),rx(-.19)):
                box('Paint',0,0,0,.562,.545,.102,.047,c)
                for j in (-1,0,1):
                    box('Paint',j*.099,.139,.051,.073,.019,.008,.003,'934325')
        for s in SIDES:
            tube('Metal',[(s*1.17,.4,.152),(s*1.17,.634,.152),
                          (s*1.17,.639,-.244),(s*1.17,.354,-.18)],.024,10,'75828a')


def platform_clock():
    with pose((-1.63,2.82,-.71)):
        for x in (-.112,.112):
            box('Metal',x,.585,0,.031,.706,.046,c=IRON)
        with pose(r=rx(pi/2)):
            cyl('Metal',0,0,0,.321,.111,40,IRON,.012)
            cyl('Paint',0,.057,0,.291,.009,40,'fffce3')
        for i in range(12):
            with pose(r=rz(i*pi/6)):
                box('Paint',0,.246,.065,.018,.048,.008,c=IRON)
        for a,h in [(1.08,.149),(-.82,.232)]:
            with pose(r=rz(a)):
                box('Paint',0,h/2,.071,h*.141,h,.01,c=IRON)
        stud(0,0,.08,.022,'ed5732')


def trip():
    with node('Trip',(600,0,0)):
        # Far side windbreak behind the rails.
        box('Metal',0,-.1,-5.76,16,2.52,.11,c='879da6')
        for j in range(-8,9):
            box('Metal',j*.985,.44,-5.68,.069,3.52,.092,c='7d8a96')
            if j<8:
                box('Paint',j*.985+.4925,1.666,-5.725,.983,1.062,.053,c='9cbacc')
        for y in (1.14,2.2):
            box('Metal',0,y,-5.69,16,.066,.109,c='657587')
        with pose((0,0,-4)):
            train()
            box('Stone',0,-1.34,0,16,.13,3.58,c='777d83')
            for i in range(26):
                box('Stone',i*.615-7.7,-1.245,0,.18,.112,2.36,c='9099a0')
            for s in SIDES:
                box('Metal',0,-1.18,s*.72,16,.033,.122,c='7f827b')
        # Continuous deck below tile joints. The trackside edge is z=-2.29.
        box('Stone',0,-.654,.145,16,1.24,4.87,c='656871')
        for i in range(24):
            for j in range(8):
                box('Platform',-8+(i+.5)*2/3,-.022,-2.29+(j+.5)*.609,.66,.044,.603,
                    c=['dadde2','e0dfe1','dcdadb'][(i+2*j)%3])
        box('Paint',0,.002,-2.101,16,.004,.097,c='fffde6')
        for i in range(40):
            x=-7.8+i*.4
            box('Paint',x,.004,-1.61,.396,.008,.362,c='ffc21a')
            for j in range(5):
                for k in range(4):
                    cyl('Paint',x+.077*(j-2),.01,-1.61+.079*(k-1.5),.016,.006,7,'ffdb51')
        mat('LightTube','fff7de',em='fff9ea')
        box('Paint',0,3.84,.036,16,.185,4.995,c='c4cbd0')
        for z in np.linspace(-2.35,2.42,24):
            box('Metal',0,3.738,z,16,.032,.049,c='848d92')
        for z in (-2.39,.24,2.4):
            box('Metal',0,3.635,z,16,.238,.129,.014,'435664')
        for x in (-7.45,-3.35,3.35,7.45):
            box('Metal',x,1.78,.22,.225,3.56,.294,.014,'afbfc8')
            box('Metal',x,.247,.22,.277,.494,.332,.012,'3b5264')
            box('Paint',x,1.34,.22,.23,.139,.303,c='047a82')
            box('Metal',x,3.511,0,.205,.229,4.96,c='60717a')
            for s in SIDES:
                beam('Metal',(x,2.725,.22),(x,3.46,.22+s*1.13),.106,.146,.005,'8594a0')
        for x in (-5.4,-1.6,1.6,5.4):
            for z in (-1.22,1.54):
                box('Metal',x,3.666,z,2.72,.132,.267,.014,'859098')
                box('LightTube',x,3.587,z,2.62,.049,.178,.014)
        bench(-4.97)
        bench(4.97)
        platform_clock()
        im=Image.new('RGB',(512,256),'#133246')
        d=ImageDraw.Draw(im)
        d.rectangle((0,0,224,255),'#07888a')
        ink(im,'2',110,128,216,'white')
        # Front-view train pictogram.
        d.rounded_rectangle((294,32,440,182),32,'white')
        d.rounded_rectangle((311,52,423,115),9,'#133246')
        for x in (322,412):
            d.ellipse((x-11,133,x+11,155),'#133246')
            d.line((x,170,x+(-26 if x==322 else 26),223),'white',12)
        d.line((319,202,415,202),'white',9)
        print_mat('TrackNumber',im)
        with pose((1.63,2.82,-.71)):
            for x in (-.37,.37):
                box('Metal',x,.585,0,.036,.706,.046,c=IRON)
            box('Metal',0,0,0,1.19,.62,.096,.025,IRON)
            panel('TrackNumber',0,0,.05,1.14,.57)


def key_box():
    im=Image.new('RGB',(256,256),'#ffdc88')
    ink(im,'鍵',128,127,216,'#392321')
    print_mat('KeyLabel',im)
    im=Image.new('RGB',(512,512),'#fffef3')
    for j,ch in enumerate('123456789＊0＃'):
        ink(im,ch,(j%3+.5)*512/3,(j//3+.5)*128,104,'#182330')
    print_mat('KeyDigits',im)
    with node('KeyBox'):
        for s in SIDES:
            for f in SIDES:
                cyl('Rubber',.154*s,.012,.11*f,.023,.024,16,b=.003)
        box('Paint',0,.185,0,.436,.33,.328,.024,'334955')
        box('Metal',0,.186,.164,.407,.303,.012,.005,'a6b5ad')
        box('Rubber',0,.186,.17,.394,.29,.011,.005)
        box('Paint',0,.186,.177,.378,.275,.023,.01,'506e7a')
        for y in (.106,.265):
            box('Metal',-.197,y,.181,.039,.061,.02,.004,'202932')
            cyl('Metal',-.193,y,.191,.014,.072,20,'abc3c6',.004)
            cyl('Metal',-.193,y,.191,.0145,.007,20,IRON)
        for x in (-.162,.162):
            for y in (.068,.301):
                stud(x,y,.189,.0056,'d6ded9')
        # Inset brass plate, combination keys and four indicator lamps.
        box('Brass',-.084,.262,.19,.141,.099,.008,.004,'d59843')
        panel('KeyLabel',-.084,.262,.195,.092,.092)
        for x in (-.142,-.026):
            stud(x,.262,.195,.005,IRON)
        box('Rubber',.091,.187,.193,.144,.226,.022,.009)
        box('Metal',.091,.266,.204,.116,.039,.005,.002,'69827d')
        box('Paint',.091,.266,.207,.106,.03,.004,.001,'132c2f')
        for i in range(4):
            stud(.091+(i-1.5)*.023,.266,.209,.005,'86ffbd')
        for j in range(12):
            col,row=j%3,j//3
            x,y=.091+.041*(col-1),.218-.0365*row
            box('Paint',x,y,.209,.036,.031,.014,.004,'e2dcc8')
            uv=[((col+a)/3,(row+b)/4) for a,b in [(0,1),(1,1),(1,0),(0,0)]]
            panel('KeyDigits',x,y,.2163,.03,.026,uv=uv)
        with pose((-.084,.137,.19),rx(pi/2)):
            cyl('Rubber',0,0,0,.064,.016,32,b=.004)
            cyl('Metal',0,.009,0,.058,.013,32,'c9d6d6',.003)
            cyl('Metal',0,.021,0,.046,.018,32,'303d46',.003)
            for j in range(3):
                with pose(r=ry(j*tau/3+.2)):
                    box('Metal',0,.034,.033,.018,.022,.072,.008,'cbd2cf')
            cyl('Metal',0,.036,0,.025,.03,24,'99a4ab',.005)
            cyl('Brass',0,.052,0,.016,.006,24,GOLD,.002)


def build():
    # exporter.py sets cwd, HOME and its scratch/output directories relative to
    # its own file. Run a temporary copy here to keep the parent set read-only.
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        script = shutil.copy(HERE.parent/'exporter.py',tmp)
        try:
            export = runpy.run_path(script)
            materials()
            offering()
            lock()
            station_sign()
            trip()
            key_box()
            export['scene']('extra')
            file = Path(tmp)/'out/extra.glb'
            assert file.stat().st_size <= 15_000_000
            out = HERE/'out'
            out.mkdir(exist_ok=True)
            file.replace(out/'extra.glb')
        finally:
            os.chdir(HERE)


if __name__ == '__main__':
    build()
