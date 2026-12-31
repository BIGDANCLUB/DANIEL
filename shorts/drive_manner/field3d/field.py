"""DM-023. Run with python3 -B field.py (Blender bpy). Coordinates in metres, Y up."""
import sys, io
sys.dont_write_bytecode = True
from exporter import scene, here
from mesh import (V, np, X, Y, Z, unit, rgb, node, pose, rx, ry, rz, add, quad, surface,
                  box, tube, beam, cyl, ell, torus, lathe, panel, bez, mat, texture,
                  Random, pi, sin, cos, tau)
from PIL import Image, ImageDraw, ImageFont

rng = Random(2301)
rand = rng.uniform
noise = np.random.default_rng(2301)
pairs = (-1, 1)
def image(name, im, png=False):
    b = io.BytesIO()
    im.save(b, 'PNG' if png else 'JPEG', quality=92, subsampling=0)
    return texture(name, b.getvalue())

def materials():
    for name, key, tile in [('Wood','oak_wood_planks',1.7),('Stone','concrete_floor_01',2.1),
                            ('Tile','grey_roof_tiles',2.4),('Road','asphalt_02',4.5)]:
        f = here.parent / f'town3d/.cache/polyhaven/{key}_diff_1k.jpg'
        mat(name, diff=texture(name, f.read_bytes()), tile=tile, rough=.87)
    mat('Paint', rough=.43, metal=.12)
    mat('Earth', rough=.97)
    mat('Cloth', both=True, rough=.94)
    mat('Steel','b2bec1',.34,.58)
    mat('Rubber','25252b',.85)
    mat('Glow','ffda85', em='ffac5c')
    # Seamless multiscale grain. Gradients in texture space for the clods and fine grit.
    n = 1024
    def grain(k):
        a = noise.standard_normal((k,k)).astype('f')
        a = Image.fromarray(np.pad(a,2,mode='wrap'))
        return np.asarray(a.resize((n,n),Image.Resampling.BICUBIC,box=(2,2,k+2,k+2)))
    h = sum(grain(k)*s for k,s in [(8,.24),(24,.3),(52,.35),(110,.34),(240,.3),(550,.24),(1024,.18)])
    a,b = [np.roll(h,1,i)-np.roll(h,-1,i) for i in (0,1)]
    nor = unit(np.stack((b,-a,np.ones_like(h)),2))
    d = (h*.25+1).clip(.35,1.55)
    image('Grain',Image.fromarray((d[:,:,None]*[182,144,107]).clip(0,255).astype('uint8')))
    image('Bump',Image.fromarray(((nor+1)*127.5).astype('uint8')))
    for name,scale in [('Dirt',.34),('Loam',1.05)]:
        mat(name, diff='Grain', nor='Bump', strength=scale, rough=.96,tile=1.9)

def lettering():
    im=Image.new('RGB',(1680,1200),'#fffdf1')
    draw=ImageDraw.Draw(im)
    def label(t,y,size,fill,x=840):
        font=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc',size,index=0)
        l,b,r,h=draw.textbbox((0,0),t,font=font)
        draw.text((x-(l+r)/2,y-(b+h)/2),t,fill,font=font)
    red,blue='#c82026','#102845'
    draw.rectangle((0,0,1680,1200),outline=blue,width=27)
    draw.rectangle((20,20,1660,263),fill=blue)
    label('初詣',136,196,'white')
    for x in (407,1273):
        for s in pairs:
            draw.line((x,136+s*14,x+285*(1 if x>840 else -1),136+s*14),'#ffd986',7)
    label('臨時駐車場',464,214,blue,595)
    draw.rounded_rectangle((1156,307,1610,614),26,red)
    label('無料',457,204,'white',1383)
    draw.rectangle((23,658,1656,958),'#ffde4b')
    label('1月3日 17時まで',797,194,'#b10d1c')
    label('そのあとは 畑に戻します',1065,130,blue)
    mat('Notice',diff=image('Notice',im,True),rough=.82,em='666666')
    with node('Sign',(-5.2,0,12.55)):
        for x in (-1.62,1.62):
            box('Stone',x,.16,0,.53,.37,.72,.035)
            box('Wood',x,1.99,0,.17,3.98,.17,.012,vertical=True)
        box('Paint',0,2.60,0,4.2,3,.23,.025,'354355')
        for s in pairs:
            with pose(r=ry(pi if s<0 else 0)):
                panel('Notice',0,2.60,.121,4.16,2.96)

def plot():
    with node('Lot'):
        x,z=np.meshgrid(np.linspace(-17,17,137),np.linspace(12,-12,97))
        t=.88+noise.normal(0,.042,x.shape)+.055*np.cos(x*2.6+z*.68)
        for s in pairs:
            t-=.12*np.exp(-((x-s*.82)/.17)**2)*np.clip((z+2)*.7,0,1)
        surface('Dirt',np.stack([x,x*0,z],2),np.stack([x,z],2)/3.3,c=t[...,None]*V([1,1,.99]))
        # Short pegs on the parking lines, high ropes along the back only.
        for z0,z1 in [(-3.1,3.1),(-5.65,-11.65)]:
            for i in range(-5,5):
                x=(i+.5)*3.2
                for z in (z0,z1):
                    cyl('Wood',x,.087,z,.045,.20,8)
                    cyl('Paint',x,.155,z,.046,.035,8,'f75432')
                tube('Earth',[(x,.046,z0),(x,.021,(z0+z1)/2),(x,.046,z1)],.026,7,'fffff6')
                if i<4: tube('Earth',[(x,.04,z0),(x+3.2,.04,z0)],.025,7,'fffff6')
        for s in pairs:
            pts=[(s*x,12) for x in (2.7,6,9.6,13,16.7)]
            pts += [(s*16.7,z) for z in range(9,-13,-3)]
            for i,(x,z) in enumerate(pts):
                box('Wood',x,.393,z,.1,.82,.1,vertical=True)
                box('Paint',x,.726,z,.107,.074,.107,c='faf5e6')
                if i: tube('Earth',bez([a,.62,b],[(x+a)/2,.31,(z+b)/2],[x,.62,z],k=7),.022,7,'fffdfa')
                a,b=x,z
    with node('Plowed'):
        # Single grid, split on exact common samples. Rows run across the exit.
        x,z=np.meshgrid(np.linspace(-17,17,341),np.linspace(12,-12,301))
        edge=np.minimum(17-abs(x),12-abs(z))
        pad=np.maximum(abs(x)-1.6,abs(z)-3.1)
        amp=np.clip(np.minimum(pad,edge)/.21,0,1)
        phase=z+.031*np.sin(2*x+.7*z)+.044*np.sin(.53*x+z)
        crest=.5+.5*np.cos(phase*tau/.81)
        h=amp*np.clip(.019+.187*crest+noise.normal(0,.024,x.shape),.002,.256)
        # Snap z=±3.12 samples to ±3.10 before cutting out the pad.
        z[np.isclose(abs(z),3.12)]=np.sign(z[np.isclose(abs(z),3.12)])*3.1
        h[(abs(z)<=3.1)&(abs(x)<=1.6001)]=0
        p=np.stack((x,h,z),2)
        uv=np.stack((x,z),2)/1.9
        c=(.36+.57*crest+noise.normal(0,.09,x.shape)).clip(.22,1.25)[...,None]*rgb('896d60')
        dz,dx=np.gradient(p,axis=(0,1))
        normals=np.cross(dx,dz)
        def patch(i,j,k,l):
            sl=np.s_[i:j+1,k:l+1]
            surface('Loam',p[sl],uv[sl],c=c[sl],norm=normals[sl])
            stones(p[sl],amp[sl])
        patch(0,300,0,154)
        patch(0,300,186,340)
        patch(189,300,154,186)
        with node('ExitRows'):
            patch(0,111,154,186)
        with node('Pad'):
            flat=p[111:190,154:187].copy()
            xx,zz=flat[:,:,0],flat[:,:,2]
            # Ground pressed by tyres. The edges go slightly dark where loose soil falls back.
            border=np.minimum(1.6-abs(xx),3.1-abs(zz))
            shade=.92-.38*np.exp(-border/.092)-.14*np.exp(-((abs(xx)-.82)/.17)**2)
            shade+=noise.normal(0,.035,xx.shape)
            surface('Dirt',flat,flat[:,:,[0,2]]/3.3,c=shade[...,None]*rgb('f4ebdd'))
    with node('Path'):
        # Match the unaltered boundary exactly. The centre is flat at wheel level.
        q=p[:112,154:187].copy()
        u=q[:,:,0]
        blend=np.clip((abs(u)-1.24)/.36,0,1)
        q[:,:,1]*=blend
        shade=.90-.15*np.exp(-((abs(u)-.82)/.18)**2)+noise.normal(0,.045,u.shape)
        surface('Dirt',q,uv[:112,154:187],c=shade[...,None]*rgb('cea885'))

def stones(p,a):
    # Irregular soil aggregates embedded in the grid, with darker bases.
    # More small lumps near the car, where the close shots cross the ridge.
    x,z=abs(p[:,:,0]),abs(p[:,:,2])
    near=np.maximum(x-1.6,z-3.1)<1.5
    idx=(noise.random(a.shape)<np.where(near,.19,.061))&(a>.98)
    idx[[0,-1],:]=False
    idx[:,[0,-1]]=False
    origin=p[idx]
    n=len(origin)
    ring=np.arange(5)*tau/5
    base=V([[sin(t),0,cos(t)] for t in ring]+[[.11,.86,-.2],[0,-1.1,0]])
    xyz=base*noise.uniform(.62,1.25,(n,7,3))*noise.uniform(.024,.083,(n,1,1))
    f=np.array([[i,(i+1)%5,5] for i in range(5)]+[[(i+1)%5,i,6] for i in range(5)])
    col=noise.uniform(.57,1.1,(n,1,1))*rgb('876256')*V([.77]*5+[1.13,.3])[None,:,None]
    add('Loam',xyz+origin[:,None,:],unit(xyz),f+np.arange(n)[:,None,None]*7,uv=(xyz+origin[:,None,:])[:,:,[0,2]]/.62,c=col.reshape(-1,3))

def roads():
    with node('FarmRoad'):
        # Open ground outside the 34 x 24 footprint, including the ditch bed.
        box('Dirt',0,-.92,0,208,1,196,c='beae87')
        box('Dirt',0,-.22,14,170,.44,4,c='cbc2ac')
        box('Road',0,-.22,19.5,170,.44,7,c='b7b5b5')
        box('Dirt',0,-.23,24.5,170,.44,3,c='d0c28f')
        box('Dirt',0,-.22,-14,170,.44,4,c='c4b78e')
        for s in pairs:
            box('Dirt',18.4*s,-.22,0,2.8,.44,24,c='cabb8e')
            box('Earth',0,.009,19.5+s*3,149.5,.016,.105,c='ece9dc')
            for i in range(20):
                box('Earth',-76+i*8,.006,19.5,3.3,.012,.12,c='f2e7cf')
        # Ditch parallel to Z. Small slab crossings at the two farm roads.
        for x in (19.92,21.08):
            box('Stone',x,-.17,0,.24,.58,24,c='d5d1c5')
        box('Paint',20.5,-.25,0,.94,.045,24,c='518283')
        for i in range(26):
            box('Earth',rand(20.12,20.87),-.225,rand(-11.8,11.8),.023,.01,rand(.14,.5),c='9fc5b4')
        for x,w in [(-50,60.4),(51,59.6)]:
            box('Dirt',x,-.27,0,w,.44,24,c='a78965')
            for i in range(19):
                z=-11+i*1.2
                box('Dirt',x,-.005,z,w,.17,.8,c=rng.choice(['bda270','b9a47c','af8968']))
        for z in (-49,59):
            box('Dirt',0,-.25,z,170,.44,66,c='c5b582')
        # Dry tufts along the verge.
        for i in range(950):
            s=rng.choice(pairs)
            x,z=rng.choice([(s*rand(17,17.46),rand(-12,12)),(rand(-16,16),-rand(12.1,12.5)),
                            (s*rand(3.05,16.9),rand(12.02,12.36)),(rand(19.4,19.8),rand(-12,12)),
                            (rand(-38,38),rand(23.1,24.2))])
            for j in range(4):
                a=rand(0,tau)
                p=V([x+rand(-.08,.08),-.025,z+rand(-.08,.08)])
                u=V([sin(a),0,cos(a)])*.018
                tip=p+[rand(-.13,.13),rand(.09,.33),rand(-.12,.12)]
                add('Cloth',[p-u,p+u,tip],Y,[[0,1,2]],c=rgb(rng.choice(['d1af67','cba464','f6d997','98884a']))*V([[.45],[.5],[1]]))
    with node('Poles'):
        for i in range(7):
            x,z=-56+i*19,23.7
            cyl('Stone',x,5.12,z,.158,10.4,10)
            box('Steel',x,9.9,z,.12,.14,2.66)
            box('Steel',x,7.4,z,.12,.14,1.34)
            for j in range(5):
                box('Paint',x,.76+j*.21,z-.15,.22,.208,.042,c='ffc642' if j%2 else '1d2428')
            for h,d in [(10.15,-1.12),(10.15,0),(10.15,1.12),(7.61,.45)]:
                cyl('Earth',x,h-.07,z+d,.074,.24,8,'ced6cf')
                if i<6: tube('Earth',bez([x,h,z+d],[x+9.5,h-1.21,z+d],[x+19,h,z+d],k=12),.021,5,'282931')

def roof(x,y,z,w,d,rise,base='343541'):
    length=((d/2)**2+rise**2)**.5
    for s in pairs:
        with pose((x,y+rise*.5,z+s*d*.25),rx(s*np.arctan2(rise,d/2))):
            box('Tile',0,0,0,w,.19,length,c='e1e4e7')
            box('Paint',0,-.115,s*(length/2-.035),w,.16,.13,c=base)
        a=V([x+s*(w/2-.38),y,z])
        add('Cloth',[a-Z*d/2,a+Z*d/2,a+Y*rise],s*X,[[0,1,2]],c='d2c5a7')
    tube('Paint',[(x-w/2-.08,y+rise+.09,z),(x+w/2+.08,y+rise+.09,z)],.168,9,base)

def farm():
    with node('Farmhouse',(-25,-.05,-5),ry(1.12)):
        box('Stone',0,.22,0,10,.46,6.2)
        box('Earth',0,2.74,0,9.6,4.72,6,c='e7dfc8')
        roof(0,5.1,0,11.8,8,1.85)
        roof(0,2.86,2.92,11.4,2.65,.48)
        for s in pairs:
            for y in (1.53,4):
                for i in range(4):
                    x=(i-1.5)*2.28
                    box('Wood',x,y,3.02*s,2.09,1.74,.14,c='805945')
                    for t in pairs:
                        box('Paint',x+t*.48,y,3.103*s,.865,1.48,.055,c='526570' if y>2 else '414d50')
                    box('Wood',x,y-.28,3.15*s,1.98,.06,.06,c='674431')
            box('Wood',s*4.7,2.66,3,.17,4.75,.23,c='805539')
        for i in range(5):
            box('Wood',(i-2)*2.44,1.5,3.87,.112,3.1,.112,c='816349')
        box('Wood',0,.3,3.62,10.48,.21,1.2)
    with node('Shed',(-23,-.05,6),ry(2.03)):
        box('Stone',0,1.64,0,6.1,3.32,4.8,c='ede0d0')
        roof(0,3.27,0,7.3,5.94,.92)
        for x in (-1.37,1.37):
            box('Paint',x,1.39,2.43,2.63,2.8,.14,c='6a837c')
            for i in range(16):
                box('Paint',x,.11+i*.166,2.52,2.62,.033,.047,c='98a7a4')
        for i in range(3):
            box('Wood',-3.6,.25+i*.51,2,.93,.5,.83)

def shrine():
    red,cap='e43c18','222933'
    with node('Torii',(6,0,-19)):
        box('Stone',0,.016,2.47,4.4,.12,8)
        box('Stone',0,1.06,-10,16,2.31,6.1)
        for i in range(16):
            box('Stone',0,.025+.069*i,-1.24-i*.39,5,.24+.138*i,.414,c='ece8da')
        for s in pairs:
            x=2.62*s
            cyl('Stone',x,.15,0,.59,.42,10)
            tube('Paint',[(x,.23,0),(.91*x,6.64,0)],[.318,.255],18,red)
            cyl('Paint',x,.62,0,.346,.7,16,cap)
            cyl('Paint',x,.96,0,.38,.094,16,'414345')
            box('Stone',s*2.7,1.12,-7.65,.46,2.34,.53)
            for j in range(4):
                with pose((s*3.66,0,1-j*2.54)):
                    cyl('Stone',0,.11,0,.214,.32,8)
                    cyl('Wood',0,1.78,0,.039,3.65,7)
                    box('Wood',s*.34,3.48,0,.89,.047,.049)
                    u,v=np.meshgrid(np.linspace(.04,.69,7),np.linspace(0,1,12))
                    surface('Cloth',np.stack((u*s,1.12+v*2.33,u*.2*np.sin(8*v+5*u+j)),2),c='d72524' if j%2==0 else 'fff2ce')
            for z in (-.8,-7.38):
                with pose((s*3.05,0,z)):
                    cyl('Stone',0,.69,0,.165,1.41,8)
                    box('Stone',0,1.38,0,.65,.15,.65)
                    box('Glow',0,1.7,0,.46,.52,.46)
                    lathe('Stone',0,2,0,[(0,0),(.66,0),(.29,.25),(.09,.47),(0,.55)],4)
        box('Paint',0,5.12,0,7.35,.39,.31,c=red)
        box('Paint',0,5.75,0,.52,1.03,.38,c=red)
        for y,h,w,c in [(6.34,.31,.71,red),(6.65,.36,.89,cap)]:
            for i in range(-8,8):
                def top(j): return [j*.56,y+.43*(j/8)**4,0]
                beam('Paint',top(i),top(i+1),h,w,c=c)
        for s in pairs: box('Paint',s*2.4,6.08,0,.94,.24,.72,c=red)
        tube('Earth',bez([-2.4,4.99,0],[0,4,0],[2.4,4.99,0]),.064,9,'d5a55c')
        for i in range(-2,3):
            with pose((i*.78,4.47+.052*i*i,.04),rz(.15)):
                for j in range(4):
                    box('Earth',.07*(j%2),-.105*j,0,.146,.118,.016,c='fffef1')
        box('Wood',0,3.31,-10.75,8,2.49,5.3,c='793f28')
        roof(0,4.47,-10.7,10.8,7.93,2.12)
        for x in (-3,-1.25,1.25,3): cyl('Paint',x,3.36,-7.6,.16,2.4,9,red)

def vista():
    with node('Hills'):
        for layer,(radius,H,col) in enumerate([(98,24,'93a9bf'),(74,9,'697f87')]):
            a=np.linspace(0,tau,210)
            top=H*(1+.17*np.sin(a*7+layer)+.095*np.sin(16*a)+.08*np.sin(25*a+layer)+noise.normal(0,.032,a.shape))
            top[-1]=top[0]
            h=np.linspace(0,1,7)[:,None]
            r=radius*(.6+.4*h)+noise.uniform(-4,4,(7,len(a)))
            r[:,-1]=r[:,0]
            p=np.stack((r*np.sin(a),h*(top+2)-2,r*np.cos(a)),2)
            c=(.58+.48*h)[...,None]*rgb(col)
            if not layer: c=np.where((p[:,:,1]>24.5)[...,None],rgb('e2e8f1'),c)
            surface('Earth',p,c=np.broadcast_to(c,p.shape),rev=True)
    with node('Woods'):
        for i in range(417):
            a=i*2.4
            r=rand(36,56)
            x,z=sin(a)*r,cos(a)*r
            if 14<z<25 or (abs(x)<9 and -36<z<-15): continue
            h=rand(3.7,8.5)
            color=rgb(rng.choice(['334a42','465544','374d46','647055','334441']))
            tube('Earth',[(x,-.13,z),(x,h*.51,z)],[.24,.09],5,'504035',caps=False)
            with pose((x,0,z)):
                for j in range(3):
                    width=h*(.275-.048*j)
                    y=h*(.115+.204*j)
                    # Ragged skirt of branches with dark lower edges.
                    t=np.linspace(0,tau,19)+j*.27+a
                    b=noise.uniform(.66,1.13,19)*width
                    b[1::2]*=.67
                    rim=np.stack([b*np.sin(t),y+.41*(width-b),b*np.cos(t)],1)
                    rim[-1]=rim[0]
                    top=[.09,y+h*.49,-.05]
                    verts=np.vstack((rim,top,[0,y+.09,0]))
                    faces=[[k,k+1,19] for k in range(18)]+[[k+1,k,20] for k in range(18)]
                    shades=np.r_[b/width*.6+.23,1.29,.38][:,None]
                    add('Earth',verts,unit(np.vstack((rim-[0,y-width*.38,0],Y,-Y))),faces,
                        c=shades*color*(.73+.17*j))
        for x,z in [(12,-17),(-3,-17),(-8,-20),(-14,-17),(24,9),(27,-6),(-22,26),(13,27),(-12,28)]:
            def branch(p,v,k):
                q=p+v
                tube('Earth',[p,q],[.014*2**k,.009*2**k],5,'625145',caps=False)
                if k:
                    for j in range(3):
                        a=rand(0,tau)
                        branch(q,v*.39+V([cos(a),rand(.15,.8),sin(a)])*(.27*k),k-1)
            branch(V([x,-.28,z]),V([.11,3.5,.08]),4)

def tractor():
    red,scarlet,black='ca1918','ec3520','292e36'
    with node('Tractor',(4.65,0,13.9)):
        with node('Seat',(0,1.13,-.51)):
            box('Rubber',0,-.068,0,.56,.134,.46,.061)
            with pose((0,.168,-.24),rx(-.14)):
                box('Rubber',0,0,0,.54,.47,.123,.059)
                box('Paint',0,.052,-.057,.47,.29,.049,.02,black)
            for s in pairs: box('Rubber',s*.245,.007,-.03,.062,.071,.35,.029)
        box('Paint',0,.87,-.51,.32,.34,.32,.023,black)
        box('Paint',0,.51,0,.58,.43,2.36,.044,black)
        box('Paint',0,.657,-.27,1.10,.12,1.21,.021,red)
        box('Paint',0,.88,.73,.77,.52,1.48,.05,red)
        box('Paint',0,1.18,.76,.836,.415,1.52,.085,scarlet)
        box('Paint',0,1.37,.76,.71,.09,1.34,.04,red)
        box('Paint',0,.945,1.499,.64,.51,.053,.025,'1d2024')
        for i in range(8): box('Paint',0,.742+i*.047,1.53,.59,.018,.03,c='555760')
        box('Paint',0,.55,1.56,.902,.223,.28,.039,black)
        for i in range(-3,4): box('Paint',i*.094,.53,1.70,.062,.198,.07,.017,'41454e')
        for s in pairs:
            box('Paint',.283*s,1.223,1.485,.242,.174,.121,.045,black)
            box('Glow',.283*s,1.223,1.55,.189,.112,.03,.014)
            box('Paint',s*.424,1.245,.74,.012,.039,1.23,c='ffc64e')
            box('Paint',s*.419,1.111,.51,.024,.17,.648,.01,black)
            for i in range(10): box('Steel',s*.435,1.113,.248+i*.057,.012,.141,.014)
            box('Paint',s*.716,1.374,-.702,.54,.081,1.28,.034,red)
            box('Paint',s*.488,1.01,-.721,.055,.72,1.21,.024,scarlet)
            box('Paint',s*.72,1.452,-1.22,.21,.105,.134,.025,'ff8c14')
            box('Paint',s*.418,1.62,-1,.069,1.84,.09,.015,black)
            tube('Steel',[(s*.45,.73,-.19),(s*.42,1.17,-.125)],.019,10)
            ell('Paint',s*.42,1.18,-.125,.039,.052,.04,c='ff9f26')
            box('Paint',s*.625,.433,.146,.305,.058,.44,.019,black)
            box('Steel',s*.516,.55,.14,.047,.257,.29)
            for i in range(5): box('Steel',s*.625,.465,.024+i*.064,.253,.012,.022)
        box('Paint',0,2.54,-1,.91,.094,.09,.014,black)
        tube('Paint',[(.289,1.15,.56),(.289,2.04,.56),(.289,2.12,.659)],.04,10,black)
        cyl('Paint',.289,1.71,.56,.069,.52,14,black,.014)
        tube('Rubber',[(0,.72,.23),(0,1.44,-.087)],.048,14)
        with node('Steering',(0,1.44,-.087),rx(-.34)):
            torus('Rubber',0,0,0,.201,.021,32,9)
            cyl('Paint',0,0,0,.061,.061,16,black,.01)
            for i in range(3):
                with pose(r=ry(i*tau/3)): box('Paint',0,0,.101,.036,.02,.179,.007,black)
        for name,z,r,w in [('Front',1.034,.414,.272),('Rear',-.716,.639,.406)]:
            tube('Paint',[(-.76,r*1.014,z),(.76,r*1.014,z)],.091,12,black)
            for s in pairs:
                with node(name+('L' if s>0 else 'R'),(s*.736,r*1.014,z)):
                    with pose(r=rz(-s*pi/2)):
                        lathe('Rubber',0,0,0,[(r*f,w*k) for f,k in
                            [(.46,-.48),(.7,-.5),(.9,-.44),(.95,-.3),(.95,.3),(.90,.44),(.75,.5),(.46,.48)]],40)
                        for i in range(22):
                            for side in pairs:
                                with pose(r=ry((i+side*.11)*tau/22)):
                                    with pose((0,side*w*.217,r*.944),rz(.51*side)):
                                        box('Rubber',0,0,0,.145*r,.567*w,.118*r,c=.74)
                        cyl('Paint',0,0,0,r*.55,w*1.02,28,'ede6d2',.017)
                        torus('Paint',0,.509*w,0,.497*r,.022,28,7,'e5e1d9')
                        cyl('Paint',0,.52*w,0,.322*r,.061,24,red,.022)
                        cyl('Steel',0,.55*w+.025,0,.131*r,.064,18,b=.01)
                        for i in range(6):
                            a=i*tau/6
                            cyl('Steel',sin(a)*r*.22,.52*w+.033,cos(a)*r*.22,.019,.027,6)

def lantern(x,y,z):
    with pose((x,y,z)):
        cyl('Paint',0,.521,0,.017,.61,7,'36251e')
        lathe('Lantern',0,0,0,[(.102,-.26),(.164,-.21),(.201,-.115),(.203,.12),(.164,.21),(.102,.26)],18)
        for j in range(-5,6):
            torus('Paint',0,j*.04,0,min(.202,.26-abs(j)*.019),.005,16,4,'9e3117')
        for s in pairs: cyl('Paint',0,s*.265,0,.117,.074,12,'302120')

def onsen():
    mat('Lantern','ff4919',em='ff551c')
    mat('Window','ffc677',em='bb7430')
    mat('Pool','5fbabb',rough=.16,metal=.31)
    # Soft translucent plumes, baked into the GLB. Depth-sorted cards per vent.
    v,u=np.mgrid[-1:1:384j,-1:1:256j]
    a=np.zeros_like(u)
    for i in range(84):
        y=rand(-.92,.84)
        x=sin(y*5)*.14+rand(-.19,.19)
        r=rand(.08,.28)*(1.18-.46*y)
        a+=np.exp(-((u-x)**2+(v-y)**2)/r**2)
    rgba=np.full((*a.shape,4),255,'uint8')
    rgba[:,:,3]=(np.minimum(a*.057,.8)*np.minimum(1,(1-abs(v))*5)*(1-u*u)*255).astype('uint8')
    mat('Vapour',diff=image('Mist',Image.fromarray(rgba),True),alpha=.74,both=True,unlit=True)
    with node('Onsen',(300,0,0)):
        box('Stone',0,-.143,-1,18,.21,8)
        for i in range(17):
            for j in range(23):
                box('Stone',(j-11)*.76+.38*(i%2),-.044,-4.77+i*.47,.749,.088,.458,.012,c=rand(.48,1))
        for j in range(-1,2):
            x=5.16*j
            wood=['6b3c29','884b29','553627'][j+1]
            with pose((x,0,-3.65)):
                box('Wood',0,3,-.74,5.135,6,1.42,c=wood)
                for i in range(3):
                    box('Wood',(i-1)*2.42,3,.045,.171,6.13,.21,c='5a3321',vertical=True)
                for y in (1.43,4.48):
                    box('Wood',0,y,0,4.53,2.38,.185,c='45261c')
                    box('Window',0,y,.108,4.34,2.13,.05)
                    for i in range(-10,11):
                        box('Wood',i*.214,y,.15,.081 if i%5==0 else .028,2.26,.068,c='63331d')
                    for i in range(-3,4):
                        box('Wood',0,y+i*.323,.154,4.37,.034,.062,c='5c371e')
                    box('Wood',0,y+1.34,.36,5.14,.183,1.31,c='583222')
                    with pose((0,y+1.56,.51),rx(.29)):
                        box('Tile',0,0,0,5.15,.165,1.49)
                    for i in range(-5,6):
                        box('Wood',i*.455,y+1.237,.49,.083,.118,.89,c=wood)
                for i in range(-13,14):
                    box('Wood',i*.177,3.72,.79,.058,.86,.065,c=wood)
                box('Wood',0,4.14,.79,4.87,.087,.126,c=wood)
                box('Wood',0,3.307,.79,4.87,.102,.126,c=wood)
                for s in pairs:
                    lantern(s*1.94,2.012,.79)
                if not j:
                    box('Wood',0,.075,.38,3.46,.146,.84)
                    box('Wood',0,2.546,.369,3.29,.06,.071)
                    for i in range(-2,3):
                        box('Earth',i*.598,2.125,.365,.574,.838,.048,c='1a3955')
                        box('Earth',i*.598,1.777,.392,.574,.027,.008,c='ede1bf')
                        with pose((i*.598,2.11,.394),rx(pi/2)):
                            torus('Earth',0,0,0,.154,.012,24,5,'fff5db')
                    for i in range(-1,2):
                        tube('Earth',[(i*.064+.019*sin(t*6),2.05+t*.15,.415) for t in np.linspace(0,1,9)],.012,6,'fff2d1')
                else:
                    box('Stone',0,.27,1.095,4.42,.56,1.83,c='655a52')
                    box('Pool',0,.56,1.1,4.14,.043,1.5)
                    for i in range(12):
                        ell('Stone',i*.377-2.07,.57,1.917,.268,rand(.115,.23),.189,9,5,rand(.36,.73))
                    for s in pairs:
                        for i in range(4):
                            ell('Stone',s*2.06,.56,.45+i*.402,.224,.196,.287,9,5,rand(.38,.59))
                    for k in range(4):
                        with node('Steam'+str(j*5+k+5),(k*.978-1.45,.54,.94+rand(-.33,.33)),ry(rand(-.37,.37))):
                            h=rand(2.1,3.7)
                            panel('Vapour',0,h*.5,0,2.33,h)
        for s in pairs:
            with pose((s*1.87,0,-1.13)):
                cyl('Stone',0,.16,0,.327,.32,12)
                for i in range(8):
                    a=i*tau/8
                    cyl('Wood',.216*sin(a),.584,.216*cos(a),.076,.93,10,'e0b47a')
                for y in (.32,.88): torus('Rubber',0,y,0,.284,.021,24,5)
                with node('SteamSmall'+str(s),(0,1,0)):
                    panel('Vapour',0,1.02,0,1.34,2.1)

def tools():
    with node('Hoe'):
        cyl('Wood',0,-.42,0,.0205,1.39,18,b=.004)
        cyl('Paint',0,-1.064,0,.029,.112,16,'454040')
        with pose((0,-1.104,0),rx(.34)):
            box('Paint',0,0,.055,.082,.032,.144,.009,'39393a')
            box('Steel',0,0,.192,.166,.015,.192,.004,c='7a7d7a')
            box('Steel',0,0,.283,.166,.016,.022,.003)
            cyl('Steel',0,.016,.045,.013,.013,6)
    with node('Megaphone'):
        red,ivory='e83823','f8efdb'
        box('Paint',0,.011,0,.048,.171,.054,.014,red)
        box('Rubber',0,.021,.028,.03,.053,.015,.006)
        with pose((0,.145,0),rx(pi/2)):
            lathe('Paint',0,0,0,[(0,-.149),(.059,-.149),(.068,-.13),(.069,-.01),
                                   (.078,.035),(.115,.103),(.142,.147),(.141,.164),
                                   (.127,.16),(.096,.115),(.064,.065),(.038,.034),(0,.029)],32,ivory)
            torus('Paint',0,.158,0,.14,.014,36,8,red)
            cyl('Paint',0,-.128,0,.073,.049,24,red,.007)
            cyl('Rubber',0,.047,0,.033,.046,20,b=.006)
            for i in range(-3,4):
                box('Rubber',0,-.154,i*.012,.066-.005*abs(i),.007,.005)
        tube('Rubber',bez([0,-.044,-.018],[.037,-.263,-.065],[0,-.141,-.143],[0,-.039,-.024],k=22),.004,7)
    with node('Yunomi'):
        lathe('Paint',0,0,0,[(0,-.055),(.029,-.055),(.031,-.047),(.037,-.043),
                                (.042,.047),(.042,.055),(.039,.057),(.036,.055),(.034,.03),(0,.026)],36,'e8efe3')
        cyl('Paint',0,.042,0,.0357,.005,36,'94a33e')
        for y in (-.031,-.026,.038,.045):
            torus('Paint',0,y,0,.042 if y>0 else .0378,.0016,32,5,'254992')
        for i in range(14):
            with pose(r=ry(i*tau/14)):
                ell('Paint',0,.005,.038,.004,.019,.0028,7,6,'335292')
    with node('Mikan'):
        ell('Earth',0,0,0,.041,.033,.041,28,16,'ff8513')
        for i in range(5):
            with pose(r=ry(i*tau/5)):
                ell('Earth',0,.032,.004,.003,.0018,.0056,8,4,'60792e')
        cyl('Wood',0,.034,0,.002,.005,8)
    with node('Manju'):
        lathe('Earth',0,0,0,[(0,-.019),(.029,-.019),(.034,-.016),(.037,-.007),(.036,.004),
                               (.031,.013),(.024,.018),(.015,.021),(.006,.022),(0,.0222)],32,'d6934d')
        for j in range(-1,2):
            tube('Earth',[(.007*j+.0017*sin(t*6),.022-.00065*abs(j)-.0004*(2*t-1)**2,.013*t-.007) for t in np.linspace(0,1,11)],.00125,6,'80391f')
        tube('Earth',bez([-.016,.0203,.006],[0,.0219,.02],[.016,.0203,.006]),.0014,6,'80391f')

def travel():
    with node('Suitcase'):
        navy='244755'
        box('Paint',0,-.342,0,.448,.551,.253,.052,navy)
        box('Rubber',0,-.343,0,.452,.553,.032,.012)
        box('Rubber',0,0,0,.182,.032,.042,.012)
        for s in pairs:
            box('Steel',s*.089,-.04,0,.021,.081,.03,.006)
            for i in range(-3,4):
                box('Paint',i*.05,-.344,s*.127,.021,.441,.017,.008,'416774')
            for x in (-.183,.183):
                box('Rubber',x,-.609,s*.08,.07,.05,.069,.014)
                with pose((x,-.644,s*.08),rz(pi/2)):
                    cyl('Rubber',0,0,0,.032,.048,15,b=.004)
                    cyl('Steel',0,0,0,.017,.053,12)
        box('Paint',-.134,-.186,.145,.089,.117,.008,.003,'e29533')
        tube('Wood',[(-.13,-.128,.145),(-.128,-.076,.093),(-.085,-.033,0)],.006,7)
    for name,primary,secondary in [('BagA','b82832','fce0a2'),('BagB','17596a','ffedd0')]:
        with node(name):
            for s in pairs:
                box('Earth',0,-.258,s*.058,.322,.239,.004,c=primary)
                box('Earth',s*.16,-.258,0,.004,.239,.114,c=secondary)
                box('Earth',0,-.355,s*.061,.318,.017,.003,c=secondary)
                tube('Earth',bez([-.095,-.164,s*.062],[-.08,.062,0],[.08,.062,0],[.095,-.164,s*.062],k=20),.0056,8,secondary)
                for x in (-.095,.095): ell('Paint',x,-.163,s*.061,.01,.01,.004,9,4,secondary)
                with pose((0,-.251,s*.061)):
                    for j in range(5):
                        with pose(r=rz(j*tau/5)):
                            ell('Earth',0,.034,0,.017,.024,.002,10,5,secondary)
                    ell('Earth',0,0,0,.008,.008,.002,9,4,secondary)
            box('Earth',0,-.376,0,.32,.005,.116,c=primary)
            box('Earth',0,-.222,0,.289,.144,.107,c='ffebc8')

def clothes():
    for name in ('BootL','BootR'):
        with node(name):
            def shape(p):
                p=p.copy()
                u=np.clip((.153-p[:,:,1])/.069,0,1)
                p[:,:,2]=p[:,:,2]*(1+u*1.13)+u*.068
                return p
            lathe('Rubber',0,0,0,[(0,.002),(.065,.002),(.067,.012),(.067,.031),(.063,.034),
                                  (.063,.057),(.06,.078),(.059,.09),(.061,.134),(.057,.16),
                                  (.059,.196),(.071,.317),(.073,.381),(.067,.383),(.066,.37),
                                  (.063,.313),(.046,.153),(0,.14)],24,warp=shape)
            for y in (.344,.367): torus('Paint',0,y,0,.072,.004,24,6,'c89841')
            for i in range(11):
                box('Rubber',0,.003,.005+.019*i-.035,.099,.006,.011)
    with node('Tenugui'):
        # Dotted indigo cotton. Front edge above eyebrows, ties meet below chin.
        im=Image.new('RGB',(256,256),'#f9f6e9')
        d=ImageDraw.Draw(im)
        for j in range(4):
            for i in range(4):
                x,y=i*64+16+32*(j%2),j*64+32
                d.ellipse((x-8,y-8,x+8,y+8),'#293e65')
        mat('Towel',diff=image('Towel',im,True),tile=.148,both=True)
        u,t=np.meshgrid(np.linspace(-pi,pi,49),np.linspace(.009,1,23))
        lat=t*(2.23-.98*np.maximum(0,np.cos(u))**2)
        r=np.sin(lat)*(.125+.003*np.sin(11*u)*t)
        p=np.stack((r*np.sin(u),.156*np.cos(lat),1.12*r*np.cos(u)-.018),2)
        surface('Towel',p,rev=True)
        ell('Towel',0,.154,-.018,.013,.003,.013,12,4)
        for s in pairs:
            with pose((0,-.178,.09),rz(s*.42)):
                ell('Towel',0,-.05,0,.021,.064,.014)
            u,t=np.meshgrid(np.linspace(-1,1,13),np.linspace(0,1,22))
            p=np.stack((s*((.119-.038*u**2*(1-t))*(1-t**3)+.002*np.cos(10*u)),
                       -.036-.143*t+.026*u*(1-t),.104*t-.013+(.092-.073*t)*u),2)
            surface('Towel',p)
        ell('Towel',0,-.179,.095,.035,.022,.024,16,8)

def build():
    materials()
    lettering()
    plot()
    roads()
    farm()
    shrine()
    vista()
    tractor()
    onsen()
    with node('Props',(0,-6,0)):
        tools()
        travel()
        clothes()
    scene('field')

if __name__=='__main__':
    build()
