"""DM-023. Run with python3 -B shrine.py (Blender bpy). Coordinates in metres, Y up."""
import sys
sys.dont_write_bytecode = True
from exporter import scene, here
from mesh import (V, np, Y, unit, rgb, node, pose, rx, ry, rz, add, surface,
                  box, tube, beam, cyl, ell, torus, lathe, panel, bez, mat, texture,
                  Random, pi, sin, cos, tau)
from PIL import Image, ImageDraw, ImageFont


sys.path.append(str(here.parent / 'field3d'))
import field
from field import image, pairs
rng = Random(2302)
rand = rng.uniform
noise = np.random.default_rng(2302)
fontfile = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
assets = here.parent/'town3d/.cache/polyhaven'
LEFT, RIGHT, WALK = -21, 9, 12.6

def lettering():
    im=Image.new('RGB',(1680,1200),'#fffdf1')
    draw=ImageDraw.Draw(im)
    def label(t,y,size,fill,x=840):
        font=ImageFont.truetype(fontfile,size,index=0)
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
    label('そのあとは 立入禁止',1070,155,red)
    mat('Notice',diff=image('Notice',im,True),rough=.82,em='666666')
    with node('Sign',(5.2,0,12.55)):
        for x in (-1.62,1.62):
            box('Stone',x,.16,0,.53,.37,.72,.035)
            box('Wood',x,1.99,0,.17,3.98,.17,.012,vertical=True)
        box('Paint',0,2.60,0,4.2,3,.23,.025,'354355')
        for s in pairs:
            with pose(r=ry(pi if s<0 else 0)):
                panel('Notice',0,2.60,.121,4.16,2.96)

    im=Image.new('RGB',(1024,320),'#fffdf1')
    draw=ImageDraw.Draw(im)
    draw.rectangle((5,5,1018,314),outline=red,width=14)
    label('立入禁止',160,230,red,512)
    mat('Stop',diff=image('Stop',im,True),rough=.84,em='666666')

def plate(x,y,z,w):
    with pose((x,y,z)):
        box('Paint',0,0,0,w,.32*w,.034,.006,'862126')
        for s in pairs:
            with pose(r=ry(0 if s==1 else pi)):
                panel('Stop',0,0,.020,w-.012,.32*w-.012)

def doors():
    iron='33343a'
    for s,side in [(-1,'L'),(1,'R')]:
        with node('Post'+side):
            x=s*2.70
            box('Stone',x,.10,11,.38,.25,.39,.025)
            box('Wood',x,.78,11,.252,1.31,.25,.01,'b87e52',vertical=True)
            box('Paint',x,1.45,11,.297,.071,.297,.012,iron)
            for y in (.28,1.09):
                box('Paint',x,y,11,.274,.113,.269,.01,iron)
                box('Paint',s*2.56,y,11,.135,.057,.06,c=iron)
                cyl('Paint',s*2.5,y,11,.037,.188,12,iron,.008)
        with node('Gate'+side,(s*2.5,0,11)):
            for u in (.113,2.423):
                box('Wood',-s*u,.676,0,.129,1.15,.116,.009,'ce9465',vertical=True)
            for y in (.28,1.09):
                box('Wood',-s*1.264,y,0,2.38,.127,.099,.008,'d09c69')
                box('Paint',-s*.046,y,0,.07,.074,.114,.005,iron)
                for f in pairs:
                    box('Paint',-s*.244,y,.061*f,.478,.077,.022,.005,iron)
                for u in (.095,.285,.418,2.423):
                    for f in pairs:
                        ell('Paint',-s*u,y,f*.071,.019,.019,.012,8,4,'947857')
            for i in range(9):
                box('Wood',-s*(.344+.231*i),.679,0,.065,.777,.061,.005,'efbb86',vertical=True)
            box('Wood',-s*1.267,1.194,0,2.456,.095,.137,.008,'edb989')
            box('Paint',-s*2.402,.84,.068,.108,.196,.024,.006,iron)
            with pose((-s*2.402,.817,.103),rx(pi/2)):
                torus('Paint',0,0,0,.059,.01,16,5,iron)
                cyl('Paint',0,.015,-.056,.021,.087,10,iron)
            with node('Plate'+side,(-s*1.345,.722,.058)):
                # A pair of battens secures the notice to the pickets.
                for u in (-.309,.384):
                    box('Wood',u,0,-.058,.047,.32,.089)
                plate(0,0,0,1.38)
                plate(0,0,-.116,1.38)

def bamboo(x,z,length,angle,front=False):
    count=round(length/1.87)
    with pose((x,0,z),ry(angle)):
        for j in range(count+1):
            u=j*length/count
            cyl('Wood',u,.757,0,.084,1.57,9,'91623e')
            cyl('Paint',u,1.545,0,.09,.052,9,'3c352a')
        for y in (.26,.87,1.34):
            tube('Wood',[(0,y,.037),(length,y,.037)],.048,8,'987442')
        n=round(length/(.098 if front else .131))
        for i in range(n):
            u=(i+.5)*length/n
            h=rand(1.374,1.496)
            col=rng.choice(['d2ba75','c2af6d','ecd085','ddbf73','b6a466'])
            cyl('Earth',u,h/2,-.034,.046,h,7,col)
            if front:
                for y in (.39,.96,1.29):
                    cyl('Earth',u,y+rand(-.074,.074),-.034,.048,.023,7,'a68d56')
                if i%4==2:
                    for y in (.26,1.34):
                        for f in pairs:
                            tube('Rubber',[(u-f*.047,y-.058,.055),(u+f*.047,y+.058,.095)],.011,5)
def boundary():
    with node('Fence'):
        bamboo(LEFT,11,-2.86-LEFT,0,True)
        bamboo(2.86,11,RIGHT-2.86,0,True)
        for x in (LEFT,RIGHT): bamboo(x,10.84,21.69,pi/2)
        bamboo(LEFT,-11,30,0)

def banners():
    for name,base,ink in [('Red','#c72522','#fff7e0'),('Ivory','#fff5d8','#be211d')]:
        im=Image.new('RGB',(256,896),base)
        d=ImageDraw.Draw(im)
        font=ImageFont.truetype(fontfile,184,index=0)
        for j,ch in enumerate('初詣'):
            d.text((128,298+220*j),ch,ink,font,anchor='mm')
        for y in (76,90,806,820): d.line((44,y,212,y),ink,5)
        mat(name,diff=image(name,im,True),rough=.87)
    for j,(x,z) in enumerate([(-8.71,11.6),(-4.19,11.62),(8,11.6),(9.9,10),(15.3,10),
                              (9.9,5),(15.3,5),(9.9,0),(15.3,0),(9.9,-5),(15.3,-5)]):
        with pose((x,0,z),ry(.2 if x<0 else -.29)):
            cyl('Stone',0,.106,0,.22,.224,10)
            cyl('Wood',0,1.61,0,.031,3.24,8)
            box('Wood',.324,3.12,0,.87,.036,.04)
            u,v=np.meshgrid(np.linspace(0,1,11),np.linspace(0,1,21))
            for f in pairs:
                p=np.stack((.045+.63*u, .86+v*2.242, .074*u*np.sin(7*v+4*u+j)+.003*f),2)
                surface('Red' if j%2 else 'Ivory',p,np.stack((u if f>0 else 1-u,1-v),2),rev=f<0)
            for y in (1,1.66,2.34,3): box('Cloth',.026,y,0,.097,.046,.019,c='f7edda')
            for u0 in (.082,.353,.62): box('Cloth',u0,3.1,0,.041,.057,.045,c='f7edda')

def gravel():
    a=np.asarray(Image.open(assets/'gravel_floor_03_diff_1k.jpg').convert('L'),dtype=float)
    a=(a-a.mean())/a.std()
    u,v=np.meshgrid(np.arange(1024)/1024,np.arange(1024)/1024)
    wave=v*6+.26*np.sin(u*tau+.57*np.sin(v*tau*2))+.04*np.sin(u*3*tau)
    for k in range(2):
        # Six passes of the broom per tile, each with fine individual grooves.
        stroke=.13*np.cos(tau*wave)+.09*np.sin(9*tau*wave)+.058*np.cos(17*tau*wave)
        light=1+.235*a+k*.43*stroke
        key=['Gravel','Swept'][k]
        im=Image.fromarray((light[...,None]*[183,175,159]).clip(0,255).astype('uint8'))
        image(key,im)
        if not k:
            dz,dx=[np.roll(a,1,i)-np.roll(a,-1,i) for i in (0,1)]
            n=unit(np.stack((dx,-dz,np.full_like(a,6)),2))
            image('Pebbles',Image.fromarray(((n+1)*127.5).astype('uint8')))
        mat(key,diff=key,nor='Pebbles',strength=.66,rough=.94,tile=3.3)
        with node('Closed' if k else 'Open'):
            x,z=np.meshgrid(np.linspace(LEFT,RIGHT,81),np.linspace(11,-11,61))
            shade=(.796-.27*np.exp(-np.minimum(11-abs(z),15-abs(x+6))/.57)
                   +.036*np.sin(x*.65+z*.73)*np.cos(.56*z)+.021*np.cos(x*2.3-z*1.6))
            surface(key,np.stack((x,x*0,z),2),np.stack((x,z),2)/4.2,c=shade[...,None]*V([1,1,1]))
            if k:
                for x0 in (-4.73,-12,8.04):
                    for u in (-.407,.407):
                        box('Wood',x0+u,.87,11.071,.044,.29,.043)
                    plate(x0,.87,11.106,1.22)
                continue
            banners()
            kadomatsu()
            def stalls(start,count):
                for i in range(count+1):
                    u=start+3.2*i
                    for f in pairs:
                        cyl('Wood',u,.123,f*3.1,.052,.26,8)
                        cyl('Paint',u,.215,f*3.1,.053,.056,8,'ef4c23')
                    tube('Earth',[(u,.078,-3.1),(u,.037,0),(u,.078,3.1)],.037,7,'fffefa')
                    if i<count:
                        tube('Earth',[(u,.055,-3.1),(u+3.2,.055,-3.1)],.036,7,'fffefa')
            stalls(-8,5)
            with pose((-17.38,0,-.71),ry(pi/2)): stalls(-9.6,6)
            for i in range(9):
                u=-13.6+2.7*i
                box('Wood',u,.34,-9.8,.091,.72,.091,vertical=True)
                box('Paint',u,.625,-9.8,.094,.067,.094,c='fffaf0')
                if i:
                    tube('Earth',bez([u-2.7,.58,-9.8],[u-1.35,.26,-9.8],[u,.58,-9.8],k=8),.023,6,'fffefa')

def paving(x0,x1,z0,z1,n,m):
    dx,dz=(x1-x0)/n,(z1-z0)/m
    box('Stone',(x0+x1)/2,-.092,(z0+z1)/2,x1-x0,.16,z1-z0,c='736e66')
    for j in range(m):
        edges=[x0]+[x0+(i+.5*(j%2))*dx for i in range(1-j%2,n)]+[x1]
        for a,b in zip(edges,edges[1:]):
            box('Stone',(a+b)/2,-.038,z0+(j+.5)*dz,b-a-.011,.076,dz-.011,c=rand(.59,.96))

def plaza():
    with node('Plaza'):
        # Join the gravel perimeter to the surrounding soil under the fence.
        box('Dirt',-6,-.091,0,30,.134,22,c='ae9a7f')
        box('Dirt',0,-.42,0,190,.742,180,c='9e966e')
        paving(-12,17,11,19,28,13)
        paving(WALK-2.16,WALK+2.16,-14,11,5,38)
        box('Road',0,-.122,22.3,140,.244,6.6,c='aaaab0')
        for z in (19.47,25.13): box('Earth',0,.002,z,135,.004,.103,c='e5e5df')
        for i in range(-10,11): box('Earth',7*i,.002,22.3,3,.004,.105,c='e8e8d9')
        for x in (-31,28):
            box('Stone',x,.015,18.85,21,.23,.26,c='aca9a2')
        box('Stone',0,.03,25.74,100,.23,.28,c='ada99c')

def torii():
    red,cap='e43c18','222933'
    with node('Torii',(WALK,0,14.45)):
        for s in pairs:
            x=2.62*s
            cyl('Stone',x,.15,0,.59,.42,10)
            tube('Paint',[(x,.23,0),(.91*x,6.64,0)],[.318,.255],18,red)
            cyl('Paint',x,.62,0,.346,.7,16,cap)
            cyl('Paint',x,.96,0,.38,.094,16,'414345')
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

def tools():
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
    with node('Manju'):
        lathe('Earth',0,0,0,[(0,-.019),(.029,-.019),(.034,-.016),(.037,-.007),(.036,.004),
                               (.031,.013),(.024,.018),(.015,.021),(.006,.022),(0,.0222)],32,'d6934d')
        for j in range(-1,2):
            tube('Earth',[(.007*j+.0017*sin(t*6),.022-.00065*abs(j)-.0004*(2*t-1)**2,.013*t-.007) for t in np.linspace(0,1,11)],.00125,6,'80391f')
        tube('Earth',bez([-.016,.0203,.006],[0,.0219,.02],[.016,.0203,.006]),.0014,6,'80391f')


def lantern(x,z):
    with pose((x,0,z),ry(pi/4)):
        lathe('Stone',0,0,0,[(0,-.08),(.58,-.08),(.58,.16),(.49,.22),(.46,.29),(.31,.38),
                             (.24,.41),(.23,.5),(.171,.54),(.145,1.26),(.2,1.31),(.2,1.38),
                             (.38,1.44),(.49,1.56),(.49,1.64),(0,1.64)],8,'dad7c8')
        with pose(r=ry(-pi/4)):
            box('Glow',0,1.926,0,.4,.591,.4)
            for a in pairs:
                for b in pairs: box('Stone',a*.236,1.921,b*.236,.102,.625,.102,c='afafa1')
                for i in (-1,0,1):
                    box('Paint',a*.208,1.91,i*.081,.023,.58,.021,c='655445')
                    box('Paint',i*.081,1.91,a*.208,.021,.58,.023,c='655445')
        lathe('Stone',0,0,0,[(0,2.2),(.46,2.2),(.79,2.26),(.8,2.34),(.51,2.394),
                             (.29,2.51),(.13,2.68),(0,2.68)],4,'979d92')
        lathe('Stone',0,2.66,0,[(0,0),(.161,0),(.17,.06),(.09,.09),(.14,.18),(.132,.24),(0,.413)],10,'cbcabc')

def eaves(width,depth,y,rise):
    # Swept corners, projecting bargeboards and a capped ridge.
    w,d=width/2,depth/2
    u,v=np.meshgrid(np.linspace(-1,1,29),np.linspace(0,1,11))
    def high(a,b):
        return y+rise*(1-b)**1.58+.48*a**6*(.32+.68*b)
    for s in pairs:
        with pose(r=ry(pi if s<0 else 0)):
            top=np.stack((u*w,high(u,v),v*d),2)
            surface('Copper',top,rev=True)
            surface('Wood',top-.31*Y,c='773e29')
            rim=top[-1]
            for offset,h,c in [(0,.124,'264b4e'),(.124,.19,'763721'),(.314,.06,'c89853')]:
                surface('Earth',np.stack([rim-Y*(offset+h),rim-Y*offset]),c=c)
            for a in np.linspace(-.985,.985,37):
                t=np.linspace(0,1,11)
                tube('Earth',np.stack([a*w+t*0,high(a,t),t*d],1),.026,5,'628581')
                box('Wood',a*w,high(a,1)-.414,d-.46,.128,.144,.755,c='b2673b')
            for f in pairs:
                edge=top[:,0 if f<0 else -1]
                surface('Cloth',np.stack([edge-.441*Y,edge+.042*Y]),c='84411f')
                tube('Earth',edge+.045*Y,.058,6,'d5b362')
            box('Wood',0,y-.44,d-.91,width-.38,.22,.23,c='8d4127')
    box('Earth',0,y+rise+.115,0,width+.21,.32,.41,c='284644')
    tube('Earth',[(-w-.18,y+rise+.29,0),(w+.18,y+rise+.29,0)],.127,10,'4f7671')
    for s in pairs:
        box('Paint',s*w,y+rise+.144,0,.123,.47,.475,c='c5994b')

def hall():
    mat('Copper','426b69',rough=.63,metal=.19)
    with node('Approach'):
        for z in (17.45,7.53,2.5,-2.5,-7.48,-12.6):
            for s in pairs: lantern(WALK+s*2.795,z)
    with node('Hall',(WALK,0,-20)):
        dark,cedar,gold='7f3821','b76737','dca652'
        box('Stone',0,.29,0,12.2,.698,7.9,c='bcb5a2')
        box('Wood',0,.774,0,12.43,.29,8.24,c=cedar)
        for i in range(6):
            box('Stone',0,.075*(i+1)-.013,5.885-i*.326,4.88,.15*(i+1)+.026,.33,c='e3e2d5')
        box('Earth',0,2.905,-.45,10,4.05,5.97,c='f5e7c9')
        for s in pairs:
            for x in (1.78,4.94):
                for z in (-3.47,2.55,3.662):
                    with pose((s*x,0,z)):
                        cyl('Wood',0,2.878,0,.207,4.02,12,cedar)
                        cyl('Paint',0,1.108,0,.226,.35,12,'36302a')
                        for i in range(3):
                            box('Wood',0,4.04+.229*i,0,.547+.32*i,.211,.57+.23*i,c=cedar)
                        box('Paint',0,4,0,.474,.071,.48,c=gold)
            box('Wood',s*3.368,2.58,2.582,2.84,2.81,.094,c=dark)
            for i in range(15):
                box('Wood',s*(2.09+i*.181),2.74,2.655,.087,2.48,.081,c=cedar,vertical=True)
            for y in (1.49,2.84,3.88):
                box('Wood',s*3.31,y,2.67,2.97,.117,.093,c='df9254')
            box('Wood',s*.823,2.48,2.613,1.62,3.15,.151,c='5b311e',vertical=True)
            for i in range(7):
                box('Wood',s*(.134+i*.229),2.44,2.7,.167,2.84,.045,c='a55632',vertical=True)
            for y in (1.25,2.24,3.6):
                box('Wood',s*.832,y,2.74,1.61,.113,.058,c=dark)
            ell('Paint',s*.174,2.24,2.79,.081,.081,.036,c=gold)
            for i in range(6):
                x=s*(2.554+i*.674)
                box('Wood',x,1.372,3.96,.118,1.01,.139,c=cedar)
                box('Paint',x,1.923,3.96,.146,.135,.159,c='443a30')
            for y in (1.21,1.679):
                box('Wood',s*4.24,y,3.96,3.72,.102,.128,c='be5425')
            for y in (1.43,3.816,4.47):
                box('Wood',s*5.005,y,-.41,.184,.22,6.41,c=cedar)
            for z in (-2,-.5,1): box('Wood',s*5,2.85,z,.187,4.086,.17,c=cedar)
        for y in (3.81,4.609): box('Wood',0,y,3.64,11.26,.214,.288,c=dark)
        for i in range(-12,13):
            box('Wood',i*.433,4.82,2.5,.123,1.682,.291,c=dark)
        box('Earth',0,5.07,0,9.98,1.31,5,c='f2dfba')
        # Close the gables and carry the eaves past the bracket stacks.
        for i in range(4):
            box('Wood',0,5.77+.43*i,0,9.76,.45,4.18-1.04*i,c=dark)
        for x in (-4.94,-1.78,1.78,4.94):
            box('Wood',x,4.89,3.28,.27,.46,2.91,c=cedar)
        eaves(14.8,10.86,5.43,2.79)
        # Bell, plaited rope, folded paper streamers and offering box.
        for j in range(3):
            a=np.linspace(-1,1,95)
            b=23*a+j*tau/3
            tube('Earth',np.stack((4.98*a,3.31+.57*a**2+.073*np.sin(b),3.97+.073*np.cos(b)),1),
                 .092-.051*a**2,7,'dfb668')
        for i in (-3,-2,-1,1,2,3):
            with pose((i*1.31,3.272+.04*i*i,4.047),rz(-.17)):
                for j in range(4):
                    box('Earth',.092*(j%2),-.128*j,j*.009,.184,.152,.011,c='fffef4')
        cyl('Paint',0,3.775,4.303,.021,1.54,8,'38271e')
        ell('Paint',0,3.022,4.303,.265,.25,.265,c=gold)
        torus('Paint',0,2.975,4.303,.272,.038,20,7,gold)
        for j in range(3):
            t=np.linspace(0,1,62)
            b=23*t+j*tau/3
            tube('Cloth',np.stack((.047*np.cos(b),1.268+t*1.57,4.303+.047*np.sin(b)),1),.042,6,
                 'ca3522' if j==0 else 'fff2dc')
        cyl('Wood',0,1.235,4.303,.135,.212,12,cedar)
        lathe('Earth',0,1.16,4.303,[(0,-.42),(.145,-.42),(.073,0),(0,0)],12,'dbaf6a')
        box('Wood',0,1.287,3.377,2.118,.755,.838,c=dark)
        for y in (1.04,1.635): box('Wood',0,y,3.377,2.28,.112,.951,c=cedar)
        for i in range(-7,8): box('Wood',i*.134,1.729,3.377,.072,.084,.81,c=cedar)


def cedar(x,z,h,near):
    r=h*rand(.014,.023)
    start=rand(.18,.43)*h
    color=rgb(rng.choice(['38574b','35554a','445945','426150','405951','2b4d44']))
    with pose((x,0,z)):
        tube('Bark',[(0,-.18,0),(0,.48,0),(0,start,0),(.11,.87*h,0)],
             [r*1.68,r,r*.83,.071],9 if near else 5,'bc9072',caps=False)
        if near:
            for j in range(8):
                a=rand(0,tau)
                y=rand(1.7,start+.35)
                tube('Bark',[(0,y,0),(.68*sin(a),y+rand(-.24,.64),.68*cos(a))],[.098,.024],5,'9a7159')
        tiers,n=(8,30) if near else (5,16)
        for j in range(tiers):
            f=j/tiers
            y=start+f*(h-start)
            width=(1-.82*f)*min(3.18,.193*h)*rand(.83,1.17)
            a=np.arange(n)*tau/n+rand(0,tau)
            b=noise.uniform(.74,1.21,n)
            b[1::2]*=.59
            ring=np.stack((b*width*np.sin(a),y+(.9-b)*.76*width,b*width*np.cos(a)),1)
            top=min(h,y+3.1*(h-start)/tiers)
            p=np.vstack([ring,[0,top,0],[0,y+.08*width,0]])
            faces=[[i,(i+1)%n,n] for i in range(n)]+[[(i+1)%n,i,n+1] for i in range(n)]
            norm=unit(np.vstack([ring-[0,y-.63*width,0],Y,-Y]))
            shade=np.r_[b**1.4,1.43,.23][:,None]*(.71+f*.61)
            add('Earth',p,norm,faces,c=shade*color)
            if not near: continue
            # Drooping, forked sprays break up the outline of each tier.
            i=np.arange(0,n,2)
            mid=ring[i]
            side=np.cross(Y,mid)*.205
            base=V([0,y+.89*width,0])
            tips=(mid-base)*1.13+base
            sprays=np.stack((mid*.44+base*.56,mid+side,tips,mid-side),1)
            idx=(np.arange(len(i))*4)[:,None,None]+V([[0,1,2],[0,2,3]])
            add('Cloth',sprays,norm[i].repeat(4,axis=0),idx,
                c=(shade[i,None,:]*V([.52,.75,1.19,.67])[None,:,None]*color).reshape(-1,3))

def woods():
    mat('Bark',diff=texture('Bark',(assets/'japanese_zelkova_bark_diff_1k.jpg').read_bytes()),tile=2.7)
    with node('Cedars'):
        for x,z,dx,dz,n in [(-25,-14.28,3.21,0,10),(-24.8,-9,0,3.24,9),(20.1,-10,0,3.48,8),
                            (-23,29,3.73,0,14),(2,-22,0,4,3),(21,-25,0,4,4)]:
            for i in range(n):
                u=x+dx*i+rand(-.66,.66)
                v=z+dz*i+rand(-.67,.67)
                cedar(u,v,rand(11,20),True)
                for j in range(7):
                    a=u+rand(-1.8,1.8)
                    b=v+rand(-1.11,1.11)
                    col=rng.choice(['445b3d','59633d','395742','43533c','676d44'])
                    ell('Earth',a,.13,b,rand(.52,1.44),rand(.44,1.62),rand(.6,1.3),8,4,col)
                    if j%3==0: ell('Stone',a+.4,.07,b+.57,.62,.43,.5,7,4,'888681')
        for i in range(40):
            # Smaller evergreen understory behind the clear trunks.
            u=rand(-26,23)
            v=rand(-20,-15) if i%2 else rand(31,36)
            if v<0 and u>3: continue
            cedar(u,v,rand(5,10),False)
        for i in range(269):
            x,z=rand(-49,49),rand(-46,49)
            if (-26<x<22 and -28<z<30) or 17.9<z<27: continue
            cedar(x,z,rand(10,26),False)
        for x,z in [(-19,14),(-15,-12.4),(3,-13),(17,-10),(-10,27.2),(3,27.5),(16,28)]:
            winter_tree(x,z,5)
    with node('Hills'):
        a=np.linspace(0,tau,193)
        for i in range(2):
            r=64+i*26
            high=(12+i*16)*(1+.16*np.sin(a*9+i)+.069*np.cos(22*a)+.043*np.sin(a*33))
            h=np.array([0,.81,.94,1])[:,None]
            p=np.stack([(r-14+14*h)*np.sin(a),h*(high+2)-2,(r-14+14*h)*np.cos(a)],2)
            c=np.where((p[:,:,1]>24)[...,None],rgb('e6e8ef'),rgb(['677e84','869cb5'][i]))
            surface('Earth',p,c=np.broadcast_to(c,p.shape),rev=True)

def winter_tree(x,z,levels):
    def branch(p,v,k):
        q=p+v
        r=.008*1.91**k
        tube('Bark',[p,q],[r,r*.66],6,'946d51',caps=False)
        if k:
            a=rand(0,tau)
            for j in range(3 if k>=3 else 2):
                a+=rand(1.77,2.54)
                branch(q,v*.43+V([cos(a),rand(-.03,.96),sin(a)])*(.307*k),k-1)
    branch(V([x,-.24,z]),V([-.14,3.77,.04]),levels)

def perch():
    with node('Perch',(-6.12,0,12.16)):
        # Root emerges from a stone-edged tree well.
        cyl('Stone',0,.085,0,.71,.176,12,'b8b2a8')
        cyl('Dirt',0,.175,0,.598,.022,12,'59412c')
        tube('Bark',[(0,.14,0),(-.15,1.7,.02),(.02,2.92,0),(-.285,4.69,0),(-.12,6.1,.16)],
             [.34,.246,.185,.136,.058],11,'987055')
        tube('Bark',[(0,2.71,0),(.46,3.09,0),(.84,3.287,0),(1.59,3.287,0),(1.995,3.48,.1)],
             [.131,.098,.034,.034,.009],9,'96724a')
        for a,b in [((.46,3.09,0),(.79,3.74,-.12)),((1.59,3.287,0),(1.8,3.72,-.19))]:
            tube('Bark',[a,b],[.037,.008],7,'987055')
        for i in range(11):
            y=3.21+i*.256
            a=rand(0,tau)
            p=V([-.12 if i<4 else -.22,y,.03])
            for j in range(3):
                q=p+V([cos(a),rand(.28,.94),sin(a)])*(1-.21*j)
                tube('Bark',[p,q],[.091/(1+j),.05/(1+j)],6,'a27c5e')
                for f in pairs:
                    tip=q+V([sin(a)*f,rand(.39,.94),cos(a)*f])*.55
                    tube('Bark',[q,tip],[.027,.006],5,'a87e5d')
                p=q
                a+=rand(-.6,.6)
    with node('Sparrows'):
        for i,angle in enumerate([.94,-.34,-1.1]):
            with node('Sparrow'+str(i+1),(-5.17+.251*i,3.321,12.16),ry(angle)):
                for f in pairs:
                    u=.015*f
                    tube('Earth',[(u,0,0),(u,.034,-.01)],.003,6,'966243')
                    tube('Earth',[(u,-.013,-.029),(u,.002,0),(u,-.008,.026)],.003,6,'97614c')
                ell('Earth',0,.059,0,.043,.043,.063,16,10,'c7a584')
                ell('Earth',0,.054,.023,.039,.037,.045,14,9,'f4e7cb')
                with pose((0,.054,-.052),rx(-.31)):
                    box('Earth',0,0,-.029,.037,.011,.082,.004,'66402c')
                ell('Earth',0,.097,.035,.039,.036,.039,16,10,'faf0da')
                ell('Earth',0,.109,.03,.04,.031,.042,16,10,'864323')
                ell('Earth',0,.076,.061,.02,.016,.012,12,8,'312427')
                tube('Earth',[(0,.098,.063),(0,.093,.093)],[.011,.002],8,'201e1d')
                for f in pairs:
                    ell('Earth',f*.034,.091,.032,.005,.01,.009,9,6,'352627')
                    ell('Earth',f*.029,.105,.058,.008,.008,.008,9,6,'171619')
                    ell('Earth',f*.032,.108,.063,.002,.002,.002,6,4,'ffffed')
                    with pose((f*.034,.063,-.02),rx(-.28)):
                        ell('Earth',0,0,0,.014,.028,.058,12,8,'79432c')
                        for j in range(3):
                            ell('Earth',f*.011,0,-.029+j*.018,.003,.021,.005,8,5,
                                'e3c298' if j%2 else '4d3227')

def extras():
    with node('Broom'):
        cyl('Wood',0,-.224,0,.017,1.461,12,'eaca80')
        for y in (.47,.275,-.127,-.334,-.563,-.701,-.759,-.862):
            cyl('Earth',0,y,0,.019,.015,10,'ad904c')
        for i in range(78):
            a=rand(-1,1)
            z=rand(-.049,.049)
            tube('Earth',[(a*.012,-.704,z*.22),(a*.033,-.823,z*.52),
                          (a*.055,-.944,z*.71),(a*.145,-1.134,z),
                          (a*.214,-1.239+rand(0,.024),z+.01)],
                 [.005,.008,.007,.005,.002],5,rng.choice(['896535','b58c46','977549','d4af63']))
        for y,w in ((-.756,.023),(-.842,.041),(-.943,.06)):
            for j in range(3):
                torus('Rubber',0,y+.008*j,0,w,.005,16,5)
    # Local origin is the midpoint of the underside. Woven rushes with indigo edging.
    with node('Goza'):
        v,u=np.mgrid[:512,:1024]
        light=1+.092*np.sin(v*tau/5.12)+.05*np.sin(u*tau/32)+noise.normal(0,.032,v.shape)
        cloth=light[...,None]*[215,187,116]
        cloth[:,::16]*=.73
        cloth[:,1::16]*=1.06
        for i in (0,990):
            band=cloth[:,i:i+34]
            band[:]=[30,61,67]
            band[:,[3,30]]=[202,169,91]
            band[(abs(u[:,:34]-16)+abs(v[:,:34]%32-16))%13<2]=[115,143,122]
        mat('Rush',diff=image('Rush',Image.fromarray(cloth.clip(0,255).astype('uint8'))),rough=.92)
        box('Earth',0,.005,0,1.6,.01,1,.003,'b5995e')
        with pose((0,.011,0),rx(-pi/2)): panel('Rush',0,0,0,1.6,1)

def kadomatsu():
    # Tied straw, slant-cut bamboo, pine sprigs and winter berries.
    sprig=Random(102)
    for side in pairs:
        with pose((3.07*side,0,11.79)):
            cyl('Earth',0,.21,0,.212,.421,18,'aa813e')
            for a in np.arange(32)*tau/32:
                cyl('Earth',.21*sin(a),.196,.21*cos(a),.021,.384,6,'d9ae61')
            for y in (.07,.12,.293,.329): torus('Rubber',0,y,0,.232,.009,24,4)
            for x,z,h in [(0,-.065,1.36),(.083,.064,1.12),(-.083,.064,.954)]:
                def cut(p):
                    p=p.copy()
                    p[:,:,1]-=p[:,:,2]*1.56*(p[:,:,1]>.51)
                    return p
                lathe('Earth',x,0,z,[(.068,.37),(.068,h-.009),(.064,h),(.054,h),(.054,h-.267),(0,h-.267)],
                      16,'668446',warp=cut)
                lathe('Earth',x,0,z,[(.069,h-.009),(.065,h+.002),(.053,h+.002),(.053,h-.009)],
                      16,'f4df99',warp=cut)
                for y in (.61,.81,1.048):
                    if y<h-.135: cyl('Earth',x,y,z,.071,.019,12,'a8b062')
            for i in range(23):
                a=i*tau/23
                stem=V([sin(a),0,cos(a)])
                p=stem*.11+.39*Y
                v=stem*sprig.uniform(.12,.262)+Y*sprig.uniform(.16,.45)
                tube('Earth',[p,p+v],.009,5,'81603c')
                for j in range(5):
                    q=p+v*(.27+j*.146)
                    tube('Earth',[q,q+v*.435],[.066,.006],6,sprig.choice(['205536','316144','396842','578043']))
                if i%3==0:
                    for j in range(5):
                        ell('Paint',*(p+v+V([sprig.uniform(-.048,.048) for _ in range(3)])),.029,.029,.029,7,4,'ed2619')
            for a in np.arange(6)*tau/6:
                with pose((0,.31,.247),rz(a)):
                    ell('Cloth',0,.042,0,.026,.065,.021,8,5,'c62b1c' if a<3 else 'fff6d6')
            ell('Paint',0,.31,.266,.035,.035,.024,8,4,'f4ce57')

def build():
    field.materials()
    lettering()
    gravel()
    boundary()
    doors()
    plaza()
    torii()
    hall()
    woods()
    perch()
    # Restore the exact random stream at field.py's onsen() call (including mist).
    field.rng.seed(2301)
    field.rng.getrandbits(32*82253)
    field.onsen()
    with node('Props',(0,-6,0)):
        tools()
        field.travel()
        extras()
    scene('shrine')

if __name__=='__main__':
    build()
