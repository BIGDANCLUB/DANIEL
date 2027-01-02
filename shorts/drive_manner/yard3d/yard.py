"""DM-026. Nine through bays, entry at -Z, plaza to the north (+Z)."""
from build import *
from plants import branch_atlas,tree,hedge
import cv2

R=Random(260)
C,K,E,P,N="Concrete","Graphite","Enamel","Powder coat","Nickel"
teal="13655e"
blue="084799"
white="fffdf1"
red="c7442e"
dark="213943"
def lettering(name,text,bg,fg=white,w=1024,h=192):
    im=Image.new("RGB",(w,h),"#"+bg)
    d=ImageDraw.Draw(im)
    d.text((w/2,h*.46),text,"#"+fg,font(min(int(w*.906/len(text)),int(h*.794)),"Black"),anchor="mm")
    ink(name,im,rough=.4)

def sign_art():
    im=Image.new("RGB",(1280,1152),"#"+blue)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((23,23,1256,1128),69,outline="white",width=22)
    d.rounded_rectangle((207,154,818,503),14,fill="white")
    d.polygon([(856,246),(973,246),(1076,390),(1076,565),(856,565)],"white")
    d.polygon([(891,279),(957,279),(1030,386),(891,386)],"#"+blue)
    d.rectangle((186,529,951,569),"white")
    for x in [309,484,928]:
        d.ellipse((x-89,482,x+89,660),"#"+blue)
        d.ellipse((x-68,504,x+68,640),"white")
    d.text((640,845),"大型車専用","white",font(222,"Black"),anchor="mm")
    ink("TruckOnly",im,rough=.38)
    im=Image.new('RGB',(1024,1024),'#fffbe8')
    d=ImageDraw.Draw(im)
    for i in range(60):
        a=tau*i/60
        def point(r):return 512+r*sin(a),512-r*cos(a)
        d.line([point(464 if i%5 else 415),point(482)],"#182934",7 if i%5 else 18)
        if not i%5:
            x,y=point(342)
            d.text((x,y-7),str(i//5 or 12),"#172834",font(114,"Black"),anchor="mm")
    ink('Dial',im,em='fffbe8',glow=.14)
    lettering("Meals","定食","bd4a2d",w=284)
    lettering("Gifts","名物","16655b",w=284)
    lettering("Food","食堂  かぜの椀","944226")
    lettering("Store","売店  木のしずく",teal)
    lettering("Toilet","トイレ   WC","225479")
    lettering("Main","みどり路  サービスエリア",dark,w=1536)
    lettering("Small","Ｐ  普通車",blue,w=640)
    lettering("Tea","お 茶","326755",w=396)
    lettering("Cold","つめたい","0f699f",w=534)
    lettering("Noodle","そば ・ うどん","a4452f",w=847)
    lettering("Souvenir","おみやげ","176551",w=550)

def paving():
    # A patch of pavement repeats every three bays. Scuffs and porous oil bleed
    # are integrated into the albedo to keep low-angle shots free of z fighting.
    rng=np.random.default_rng(2601)
    w,h=1050,3200
    def noise(nx,ny):
        a=rng.standard_normal((ny,nx),dtype='f')
        return cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)
    x=np.linspace(-5.25,5.25,w,dtype='f')[None,:]
    z=np.linspace(16,-16,h,dtype='f')[:,None]
    dust=noise(w,h)
    base=79+noise(20,51)*3+noise(122,343)*4+noise(502,1520)*6+dust*12
    drive=Image.fromarray(np.uint8(np.clip(base[:1024,:1024,None]+[-3,0,3],9,255)))
    wear=noise(325,44)
    for cx in [-3.5,0,3.5]:
        drift=.05*noise(1,8)+.009*noise(1,24)
        for s in [-1,1]:
            lane=x-cx+.986*s+drift
            base-=np.exp(-lane**2*9)*(10+wear*2)
            path=lane+.2*noise(1,5)+s*.042*np.maximum(0,-z-11)**2
            base-=np.clip((.153-abs(path))*49,0,1)*np.maximum(0,8+6*noise(1,15)+3*wear)*(1+.25*np.sin(path*144))
        for zz in [-12,-5,5,11]:
            offx,offz=cx+R.uniform(-.29,.29),zz+R.uniform(-1.4,1.4)
            for j in range(10):
                u,v=R.gauss(offx,.143),R.gauss(offz,.23)
                i,k=int((u+5.25)*100),int((16-v)*100)
                a,b=slice(k-59,k+60),slice(i-59,i+60)
                r=R.uniform(.018,.213)
                dst=((x[:,b]-u)**2+.7*(z[a]-v)**2)/r**2
                base[a,b]-=np.clip(1.16-dst+wear[a,b]*.29+dust[a,b]*.14,0,1)*R.uniform(13,39)
    for j in range(39):
        u,v=R.randrange(w),R.randrange(h)
        theta=R.uniform(-pi,pi)
        for k in range(R.randint(6,38)):
            a=theta+R.uniform(-.93,.93)
            xx,yy=int(u+cos(a)*14),int(v+sin(a)*14)
            cv2.line(base,(u,v),(xx,yy),R.uniform(25,51),R.choice([1,1,2]))
            if R.random()<.14:cv2.line(base,(u,v),(u+R.randint(-32,32),v+R.randint(-32,32)),49,1)
            u,v=xx,yy
    im=Image.fromarray(np.uint8(np.clip(base[...,None]+[-3,0,3],9,255)))
    ink("Asphalt",im,rough=.92,ao=0)
    ink("Drive",drive.resize((768,768)),tile=10.24,rough=.91,ao=0)
    for m,word in [("Large","大型"),("Marking",""),("Direction","↑")]:
        mask=Image.new('L',(768,512),0 if word else 255)
        d=ImageDraw.Draw(mask)
        if word=='大型':d.text((384,224),word,255,font(366,"Black"),anchor='mm')
        if word=='↑':d.polygon([(384,3),(745,189),(485,189),(485,505),(283,505),(283,189),(23,189)],255)
        mask=np.array(mask)
        a=rng.normal(218,19,mask.shape)
        a+=cv2.resize(rng.normal(0,13,(65,96)),(768,512))
        mask[a<159]=0
        ink(m,Image.fromarray(np.uint8(np.clip(np.stack([a,a,a-6,mask],2),0,255))),png=True,cut=.43,rough=.88,ao=0)

def road():
    with node('TruckBays'):
        sheet('Asphalt',[0,0,0],[31.5,0,0],[0,0,-32],(36,41),fit=True)
        # Preserve metres of detail when tiled across the nine lanes.
        S.objects[S.name,'Asphalt'][-1][3][:,0]*=3
        for x,z,w,d in [(0,-29,120,26),(0,33,120,34),(-37.875,0,44.25,32),(37.875,0,44.25,32)]:
            sheet('Drive',[x,0,z],[w,0,0],[0,0,-d],(int(w),int(d)),c=1.02)
        for i in range(10):
            x=(i-4.5)*3.5
            sheet('Marking',[x,.003,0],[.139,0,0],[0,0,-32],(1,16))
            for s in [-1,1]:
                for side in [-1,1]:
                    if 0<=i+(side-1)/2<=8:
                        plane('Marking',x+side*.328,.0035,s*15.922,.578,.145)
        for i in range(-4,5):
            with pose((i*3.5,0,0),ry(pi)):
                for z in [-10.25,12.8]:plane("Large",0,.004,z,2.625,2.471)
                plane("Direction",0,.004,-14.37,1.36,2.346)
                for s in [-1,1]:plane('Marking',1.407*s,.004,0,.529,.115)
        for s in [-1,1]:
            with pose((s*21,0,0),ry(pi if s<0 else 0)):
                for z in [-9,2,13]:plane("Direction",0,.003,z,1.85,3.55)
            for z in [-24,21]:
                with pose((s*10,0,z),ry(pi/2*s)):plane("Direction",0,.003,0,1.88,3.718)
        for i in range(11):plane("Marking",-17.9,.003,16.72+i*.934,3.87,.417)
    with node("SmallLot"):
        for s in [-1,1]:
            for z in [-10,4,16]:
                for i in range(10):
                    x=s*(27.55+i*2.85)
                    plane("Marking",x,.003,z,.114,5.56)
                    if i==9:continue
                    plane("Marking",x+s*1.426,.003,z+2.721,2.736,.12)
                    for off in [-.59,.59]:
                        box(C,x+s*1.426+off,.066,z+1.889,.625,.131,.172,.02)
            with pose((s*26,0,19.23),ry(pi)):
                cyl(N,0,1.667,0,.077,3.33)
                box(K,0,2.844,0,2.42,.806,.09,.044)
                panel("Small",0,2.844,.05,2.38,.774)
    instances("ParkedBlue",[(31.825,0,3.7,pi),(-46.075,0,-10.3,pi),(40.375,0,15.7,pi)],lambda:parked("426581"))
    instances("ParkedPearl",[(-37.525,0,15.7,pi),(43.225,0,-10.3,pi)],lambda:parked("ebebdd"))
    with node("SignLarge",(-5.25,0,-16.95),ry(pi)):
        box(C,0,.126,0,.553,.252,1.481,.074)
        cyl(N,0,3.365,0,.105,6.73,24)
        for j in range(3):cyl(E,0,.436+.206*j,0,.109,.091,20,"f6a322")
        cyl(K,0,.268,0,.205,.033,20)
        for j in range(6):cyl(N,.16*cos(j*tau/6),.296,.16*sin(j*tau/6),.018,.033,6)
        box(N,0,5.618,.129,2.854,2.578,.116,.057)
        panel("TruckOnly",0,5.618,.19,2.82,2.538)
        for y in [4.752,6.478]:
            box(K,0,y,.05,2.451,.094,.061)
            cyl(N,0,y,0,.135,.146)
    with node('Clock',(-7.72,4.48,26.89),ry(pi)):
        cyl(K,0,-2.615,-.134,.159,3.61,24)
        cyl(N,0,-4.18,-.134,.245,.357)
        disc(K,0,0,-.12,1.171,.26,n=80,b=.037)
        disc(E,0,0,.014,1.106,.027,white,n=80)
        ring(N,0,0,.023,1.119,.031,n=80)
        a=np.linspace(0,tau,97)
        x,y=np.cos(a),np.sin(a)
        add("Dial",np.stack([x*1.095,y*1.095,x*0+.036],1),Z,[(0,j,j+1) for j in range(1,95)],np.stack([.5+x*.5,.5-y*.5],1))
        for m,z,h,w,col in [('HourHand',.065,.617,.108,dark),('MinuteHand',.113,.888,.069,red)]:
            with node(m,(0,0,z)):
                box(E,0,h/2-.065,0,w,h+.13,.031,.014,c=col)
        disc(K,0,0,.144,.101,.042)
        disc(N,0,0,.168,.042,.014)

def vending():
    box(E,0,.967,0,1.108,1.886,.81,.04,c=R.choice([red,"f4f4e7","147188"]))
    box(K,0,1.284,-.405,1.006,1.075,.046,.016)
    box('Light',0,1.297,-.428,.926,.979,.014)
    box(K,0,.246,-.406,.747,.223,.064,.022)
    box(N,0,.255,-.446,.618,.091,.018)
    for i in range(3):
        y=.995+i*.312
        box(N,0,y-.105,-.471,.955,.065,.121)
        for j in range(7):
            x=-.391+.13*j
            col=R.choice(["185286","e0552b","97b349","513624","ebbe34","8cded1","228368"])
            cyl(E,x,y+.037,-.465,.046,.212,10,col)
            cyl(N,x,y+.156,-.465,.033,.029,10)
            cyl(E,x,y+.037,-.465,.047,.045,10,white)
            box(K,x,y-.111,-.532,.094,.032,.014)
            box('Light',x,y-.109,-.541,.054,.019,.007,c="71e8f5")
    box(K,.315,.583,-.441,.292,.226,.049,.022)
    box(N,.318,.604,-.469,.216,.027,.018)
    box("Light",.318,.551,-.469,.166,.038,.019,c="70df8c")
    with pose((-.161,.589,-.412),ry(pi)):panel("Cold",0,0,0,.496,.155)

def bench():
    for i in range(5):box("Wood",0,.43,.09*i-.18,1.978,.073,.082,.01,c="ce996e")
    for i in range(3):box("Wood",0,.582+.131*i,.216+.016*i,1.978,.117,.062,.011,c="ce996e")
    for s in [-1,1]:
        x=s*.756
        box(K,x,.226,0,.064,.421,.347,.019)
        beam(K,(x,.393,.167),(x,.894,.283),.052)
        tube(K,[(x,.423,-.161),(x,.623,-.16),(x,.623,.234)],.023)

def window_display():
    # Shallow shop displays behind blue-grey reflections.
    for k in range(4):
        im=Image.new("RGB",(360,544),"#1e3945")
        d=ImageDraw.Draw(im)
        for j in range(5):
            x=R.randint(0,330)
            d.rectangle((x,0,x+41,544),"#354f55")
            d.rectangle((x+6,68,x+24,495),"#4a5c56")
        for y in [44,119]:
            d.rounded_rectangle((61,y,309,y+8),3,"#f5daa4")
        for y in [279,352,425]:
            for i in range(12):
                x=i*30+4
                h=R.randrange(24,55)
                d.rectangle((x,y-h,x+22,y),R.choice(["#ad854b","#9d6548","#b3a07d","#c6ac64","#829980","#954b34"]))
                d.rectangle((x,y-19,x+21,y-10),"#cebb98")
            d.rectangle((0,y,359,y+8),"#4c4945")
            d.rectangle((0,y+9,359,y+14),"#948b73")
        d.rectangle((0,441,359,543),"#394549")
        d=ImageDraw.Draw(im,"RGBA")
        d.polygon([(0,109),(359,140),(359,300),(0,276)],(164,196,222,54))
        d.rectangle((0,0,359,543),(35,61,74,89))
        ink("Display"+str(k),im,rough=.224,metal=.23,em="fff4d6",glow=.19)

def plaza():
    window_display()
    with node("Plaza"):
        box(C,0,.036,34,108,.173,15,.022,step=2)
        for x in range(-53,55,2):box(C,x,.079,26.473,1.989,.159,.289,.013)
        for i in range(104):
            x=i-51.5
            box(P,x,.128,27.922,.987,.018,.352,c="e7b544")
        for i in range(3):
            box(P,0,.139,27.822+.098*i,104,.01,.023,c="f9cd54")
        for i in range(5):v=-13+6*i;box(P,v,.566,26.78,.099,.904,.103,.026,c="ead9b1")
    with node("Hall",(0,.123,32.15)):
        box('Plaster',0,2.755,6.93,52,5.51,13.8,step=2,c="fff6e4")
        box("Brick",0,1.836,.02,52.1,3.546,.34,step=1.6,c="d5bda3")
        box("Wood",0,3.745,-1.083,53,.29,3.397,step=2)
        box(P,0,3.79,-2.762,53.1,.36,.14,.018,c=dark)
        box(P,0,5.619,6.903,53.1,.28,15.26,.035,c=teal)
        box(N,0,5.489,-.693,53,.12,.161)
        for j in range(23):
            x=(j-11)*2.204
            box(K,x,1.779,-.188,2.145,3.243,.113,.015)
            box("Reflect",x,1.798,-.249,2.029,3.086,.014,c=R.choice(["456773","3d5863","35505b"]))
            if 5<=j<=21 and j not in [10,18]:
                with pose((x,1.798,-.261),ry(pi)):panel("Display"+str(j%4),0,0,0,2.022,3.076)
            for y in [.9,2.772]:box(N,x,y,-.285,2.072,.052,.09)
            if j in [3,10,18]:
                box(P,x,1.432,-.33,.057,2.71,.089,c=white)
                for s in [-1,1]:box(E,x+s*.15,1.141,-.401,.043,.488,.062,c=white)
            if j%3==0:
                cyl(P,x-1.1,1.83,-2.413,.105,3.66,14,c="ddcfc1")
                cyl(K,x-1.1,.239,-2.413,.157,.47,12)
            box('Light',x,3.578,-1.11,1.359,.039,.19)
        for x,name,w in [(-18,"Toilet",6.7),(-2,"Store",8.7),(15,"Food",8.3)]:
            box(P,x,4.706,-.03,w+.114,1.245,.26,.054,c=dark)
            with pose((x,4.706,-.166),ry(pi)):panel(name,0,0,0,w,1.15)
        box(P,-2,6.454,.314,15.83,2.066,.31,.073,c=dark)
        with pose((-2,6.467,.143),ry(pi)):panel("Main",0,0,0,15.49,1.873)
        for x,m in [(-2.9,"Gifts"),(1.6,"Gifts"),(11.1,"Meals"),(17.34,"Meals")]:
            with pose((x,0,-1.84),ry(pi)):
                box(C,0,.082,0,.537,.164,.393,.028)
                cyl(K,-.251,1.214,0,.022,2.41)
                tube(K,[(-.251,2.395,0),(.303,2.395,0)],.018)
                x0,y=np.meshgrid(np.linspace(-.219,.283,21),np.linspace(.753,2.358,25))
                f=np.sin(x0*25+y*3)*.022+np.cos(y*6+x0*9)*.018
                surface("Cotton",np.stack([x0,y,f],2),c=teal if m=="Gifts" else red)
                for i in range(2):
                    with pose((.036,1.356+i*.449,.046)):panel(m,0,0,0,.448,.333)
        for x in [-25,-12,6,24]:
            for i in range(9):box("Wood",x+i*.133,1.822,-.42,.079,3.595,.145,c="b88864")
        for x,m in [(-6,"Souvenir"),(2.1,"Tea"),(13.2,"Noodle"),(19.8,"Noodle")]:
            with pose((x,2.427,-.386),ry(pi)):panel(m,0,0,0,2.052,.626)
        for x in [-22.58,-9.23,7.93,22.6]:
            for i in range(2):
                with pose((x+1.171*i,0,-.84)):vending()
        for x in [-20,-5.5,3,12,18]:
            with pose((x,0,-3.55)):bench()
        for x in [-18,-7,7,18]:
            box(K,x,5.803,6,4.334,.17,3.129)
            for i in range(3):
                u=x-1.4+i*1.4
                box(N,u,6.391,6,1.354,.968,1.8,.032)
                cyl(K,u,6.895,6,.57,.064,20)
                for k in range(6):
                    with pose((u,6.94,6),ry(pi*k/6)):box(N,0,0,0,1.094,.016,.021)

def parked(color):
    box(E,0,.647,0,1.743,.756,3.983,.223,c=color)
    box(K,0,1.104,-.232,1.544,.829,2.517,.321)
    box(E,0,1.446,-.232,1.436,.184,2.073,.086,c=color)
    for a in [-1,1]:
        for b in [-1,1]:
            with pose((a*.793,.324,b*1.232),rz(pi/2)):
                cyl("Rubber",0,0,0,.324,.209,14)
                cyl(N,0,0,0,.221,.219,14)
            box(E,a*.591,.705,b*1.984,.384,.161,.043,.016,c=red if b<0 else white)
        box(K,a*.772,1.172,-.225,.059,.411,.116)
        box(E,a*.847,1.038,.619,.213,.127,.142,.051,c=color)
        box(K,0,.558,a*1.983,.752,.224,.042)
        box(E,0,.56,a*2.009,.341,.163,.011,c=white)

def lamp():
    cyl(C,0,.294,0,.239,.588,14,b=.03)
    cyl(N,0,4.747,0,.108,8.853,14)
    for s in [-1,1]:
        tube(N,[(0,8.789,0),(.44*s,9.331,0),(1.355*s,9.503,0)],.06,8)
        box(K,1.507*s,9.541,0,.979,.159,.493,.066)
        box('Light',1.507*s,9.471,0,.725,.063,.394,.026)
    cyl(K,0,9.136,0,.139,.292)

def perimeter():
    with node("Barrier"):
        for z in [-34.6,-40.7]:
            box(C,0,.51,z,157,1.12,.482,step=2)
            for i in range(-25,26):
                box("Noise",i*3,2.234,z,2.969,2.54,.138,c=R.uniform(.85,1))
                box(N,i*3-1.5,2.246,z,.124,2.719,.25)
            for i in range(7):box(N,0,1.062+i*.412,z+.078,153,.035,.044)
            box(N,0,3.542,z,153,.128,.223)
        for x in range(-64,65,4):
            box(C,x,.432,-31.685,.136,.887,.131)
            box(E,x,.908,-31.685,.186,.141,.164,c="ffaa38")
        for h in [.416,.729]:box(N,0,h,-31.594,132,.156,.125)
    with node("Horizon"):
        plane("Grass",0,-.098,0,380,380)
        for layer in range(3):
            a,t=np.meshgrid(np.linspace(0,tau,363),np.linspace(0,1,16))
            r=63+layer*31+t*26+2*np.cos(19*a+2*t)+1.7*np.sin(33*a+4*t)
            height=9+layer*9+np.sin(8*a+layer)*2.7+np.cos(13*a-1.2*layer)*1.6+np.cos(31*a+layer)*.8+.52*np.sin(57*a)
            y=height*t-1.8+np.sin(95*a+t*4)*.42+np.sin(131*a-3*t)*.29
            c=rgb(["486953","56756e","6e8493"][layer])*(.89+.13*np.cos(19*a+2*t)+.08*np.sin(33*a+4*t)+.12*np.sin(94*a)+.14*t)[...,None]
            surface("Hill",np.stack([r*np.sin(a),y,r*np.cos(a)],2),rev=True,c=c)
    pts=[]
    for s in [-1,1]:
        for j in range(8):
            x,z=s*17.8,-13.6+j*3.8
            box(C,x,.102,z,1.864,.207,3.8,.045)
            box("Grass",x,.22,z,1.516,.059,3.73)
            if j%2==0:pts.append((x,.229,z,R.random()*tau))
            with pose((x,.236,z)):hedge(0,0,0,1.13,3.56,.826,j+34)
        pts+=[(s*57,.014,z,R.random()*tau) for z in range(-28,45,5)]
        pts+=[(s*x,.13,28.55,R.random()*tau) for x in [15.5,27,31,36,42,47,51]]
        pts+=[(s*x,.014,-32.89,R.random()*tau) for x in range(3,63,6)]
        pts+=[(s*x,.014,47,R.random()*tau) for x in range(3,63,6)]
    for j in range(4):
        instances("Tree"+str(j),pts[j::4],lambda:tree(0,0,0,6.74+j*.67,60+j,1.25))
    instances("Forest",[(61*sin(i*.08),-.07,61*cos(i*.08),i*.73) for i in range(79)],lambda:tree(0,0,0,9.1,12,1.59,True))
    instances('Lamp' ,[(s*x,0,z,0) for s in [-1,1] for x,z in [(17.8,-9.8),(17.8,9.2),(25,-15),(25,12),(34,-24),(48,24),(13,-31)]],lamp)

def main():
    start()
    S.materials.pop('Leaf')
    branch_atlas()
    for m,src,size,scale in [(C,'concrete_floor_01',768,2.2),('Plaster','white_plaster_02',512,2.4),('Brick','brick_wall_09',512,3),('Wood','oak_wood_planks',512,1.82),('Bark','japanese_zelkova_bark',512,1.3),('Noise','concrete_block_wall',512,3.25)]:
        photo(m,src,size,scale)
    mat("Grass","728c51",.9)
    mat("Hill",rough=1,ao=0)
    mat("Light","fff4df",.23,em="ffeacd",glow=.45)
    mat("Reflect",rough=.183,metal=.49)
    sign_art()
    paving()
    road()
    plaza()
    perimeter()
    scene("yard")
if __name__=="__main__":main()
