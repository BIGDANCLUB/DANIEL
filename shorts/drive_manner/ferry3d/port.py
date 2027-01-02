from build import *
from diner import diner
import cv2
R=Random(270)
def quay():
    r=np.random.default_rng(274)
    n=1536
    def field(a,b):
        return cv2.resize(r.normal(size=(b,a)).astype("f"),(n,n),interpolation=cv2.INTER_CUBIC)
    base=94+field(16,16)*4+field(375,375)*5+field(n,n)*14
    salt=field(6,8)+.24*field(32,47)+.09*field(256,256)
    base+=np.clip(2*(salt-1.2),0,1)*21
    base+=np.exp(-((salt-1.31)*16)**2)*15
    x=np.arange(n)[None,:]*9.6/n
    for u in [1.6,4.8,8]:
        for s in sides:
            path=x-u+s*.88+.065*field(1,5)
            base-=np.exp(-6*path**2)*(11+field(41,8)*4)
    for i in range(28):
        u,v=R.randrange(n),R.randrange(n)
        a=R.random()*tau
        for _ in range(R.randrange(7,31)):
            b=a+R.uniform(-.95,.95)
            xx,yy=int(u+cos(b)*16),int(v+sin(b)*16)
            cv2.line(base,(u,v),(xx,yy),R.uniform(34,72),R.choice([1,2,3]))
            u,v=xx,yy
    ink("Asphalt",Image.fromarray(np.clip(base[...,None]+[-2,0,4],0,255).astype('uint8')),tile=9.6,rough=.92,ao=0)
    for i in range(6):
        im=Image.new("RGBA",(320,448),(245,242,222,0))
        d=ImageDraw.Draw(im)
        if i:d.text((160,184),str(i),"#f3f1e6",font(480,"Black"),anchor="mm")
        else:d.polygon([(160,6),(310,183),(201,137),(201,444),(119,444),(119,137),(10,183)],"#f4f4ee")
        a=np.array(im);a[r.random(a.shape[:2])<.021,3]=0
        ink("Marking" if not i else "Number"+str(i),Image.fromarray(a),png=True,cut=.5,ao=0)
    with node("Queue"):
        box(D,0,-3,-53,104,5.97,106,c="929796")
        sheet("Asphalt",(0,0,-53),104*X,-106*Z,offset=(.5,0))
        for i in range(6):
            x=8-i*3.2
            box("Paper",x,.002,-44,.14,.004,64,c="e1dfce")
            if i<5:
                u=x-1.6
                box("Paper",u,.003,-12,3.19,.006,.27,c="eff1df")
                for z in [-74,-52,-33,-18]:
                    for k,m in [(0,"Number"+str(i+1)),(3,"Marking")]:
                        with pose((u,.009,z+k),ry(pi)):plane(m,0,0,0,1.36,2.27)
        for s in sides:
            for i in range(43):
                box(P,s*(4.41+i*1.1),.063,-.22,1.095,.157,.41,c=gold if i%2 else "292d31")
            for x in [6,13,21,32,45]:
                bollard(x*s,-.99)
                ring(B,x*s,-1.34,.156,.601,.19)
                for k in sides:rod((s*x+k*.39,-.81,.18),(s*x+k*.59,-.16,0),.036,m=K)
            for i in range(9):
                box(N,s*9.95,.004,-4.8-9*i,.35,.01,8.99)
                for j in range(45):box(K,s*9.95,.011,-.4-9*i-j*.2,.274,.006,.129)
            for i in range(11):
                with pose((s*13.61,0,-9-2.21*i)):box(E,0,.007,0,4,.014,.58,c=ivory)
    with node("Mooring"):
        for s in sides:
            for j in range(2):
                tube("Rope",bez([s*(13+.138*j),.32,-1],[s*11,-.93,2.71],[s*(8-.27*j),2.23,6],k=15),.074,10,twist=31,flute=.086,teeth=3)
                torus("Rope",s*13,.27+.11*j,-.99,.208,.066,21)

def signs():
    blue="07489e"
    art("Board",1800,732,blue,[(.5,.295,194,"乗船待ちの車 専用",ivory),(.5,.759,104,"乗船券をお持ちの方のみ","fff0a7")],ivory,rough=.47)
    art("Tickets",1200,210,teal,[(.5,.44,144,"乗 船 券 売 場",ivory)])
    art("Restaurant",1552,250,"b83824",[(.5,.46,139,"浜ごはん   潮まど",ivory)])
    art("Terminal",2048,248,navy,[(.5,.44,155,"凪かご港   フェリーのりば",ivory)])
    art("Information",716,200,navy,[(.5,.45,116,"待 合 室",ivory)])
    art("PayAboard",1800,732,blue,[(.5,.29,244,"乗船待ち専用",ivory),(.5,.753,124,"先着順・船内払い","fff0a7")],ivory,rough=.47)
    art("Parking",1024,231,teal,[(.5,.43,142,"一般駐車場 →",ivory)],ivory)
    for k,label in [("OneLeft","あと１台"),("Full","満 車")]:
        art(k,960,420,red,[(.5,.44,211,label,ivory)],ivory)
    with node("Capacity",(-3.31,0,-4.4)):
        for u in [-.92,.92]:
            cyl(N,u,1.31,0,.068,2.62)
            box(K,u,.073,0,.382,.146,1.07)
        board("OneLeft",0,2.16,-.071,2.66,1.164)
        board("Full",0,2.16,.071,2.66,1.164,0)
    with node("Visitor",(-10,0,-30)):
        cyl(N,0,1.74,.06,.079,3.48)
        board("Parking",0,2.97,-.06,3.62,.82)
    with node("SignQueue",(5.89,5.36,-27)):
        board("Board",0,0,-.24,5.4,2.196,c="c7d2d7",d=.191)
        panel("PayAboard",0,0,-.046,5.4,2.196)
        cyl(N,3.01,-2.12,.148,.146,6.48)
        for y in [-.726,.726]:
            rod((-2.47,y,.12),(3.11,y,.12),.096,m=N)
            for x in [-2.12,0,2.12,3.01]:
                box(P,x,y,.042,.144,.327,.27,.01,"b4c6ca")
        beam(N,(3.01,-1.99,.12),(.71,-.73,.12),.15)
        box(D,3.01,-4.96,.148,.73,.8,.73,.046)
        for i in range(6):cyl(E,3.01,-4.5+.132*i,.148,.163,.132,18,[gold,"313434"][i%2])
    with node("Terminal",(-18,0,-36),ry(pi/2)):
        box(D,0,.075,0,39,.15,10)
        box(E,0,3.31,-1.49,36,6.32,8,.068,ivory)
        box(P,0,3.94,3.2,37,.21,3.65,.043,navy)
        box(P,0,6.5,-1.25,37,.31,9.1,.09,teal)
        for i in range(-8,9):
            x=i*2.05
            for y in [1.6,5.31]:
                box(N,x,y,2.54,2.03,2.78 if y<2 else 1.78,.143)
                box(G,x,y,2.61,1.947,2.63 if y<2 else 1.62,.049)
                box(E,x,y-.14,2.66,2,.057,.036,c=ivory)
                if y<2:box(P,x,y,2.678,.052,2.727,.069,c=ivory)
            if i%3==0:
                cyl(P,x,1.93,4.56,.125,3.86,12,ivory)
                cyl(E,x,.52,4.56,.142,.702,12,teal)
        for x,name in [(-12,"Restaurant"),(0,"Information"),(12,"Tickets")]:
            board(name,x,3.399,4.994,7.3,1.19,0)
            with pose((x,0,3)):
                for s in sides:
                    box(P,s*3.66,.43,.57,.451,.56,1,.05,navy)
                    for j in range(5):ell("Leaf",s*3.66,.776,j*.188+.18,.32,.341,.242,9,5,R.choice(["51934d","44763b"]))
                for j in range(6):
                    box(W,2,.56,.11+.083*j,2.38,.067,.074)
                for u in [1,3]:box(K,u,.33,.29,.111,.44,.39)
        board("Terminal",0,7.58,2.48,19,2.24,0)
        for i in range(-2,3):
            box(E,-12+i*1.16,2.616,2.849,1.132,.768,.085,c="ab3b28")
            box("Cotton",-12+i*1.16,2.361,2.896,1.132,.052,.01,c=ivory)
    with node("Street"):
        for s in sides:
            for z in [-4,-20,-40,-61,-78]:
                x=s*11.23
                cyl(N,x,4.72,z,.117,9.44)
                cyl(P,x,.59,z,.214,1.18,12,navy)
                for k in sides:
                    rod((x,9.3,z),(x+1.45*k,9.3,z),.054,m=N)
                    box(P,x+1.45*k,9.31,z,.967,.173,.504,.046,navy)
                    box("Light",x+1.45*k,9.208,z,.823,.061,.379)
            for x,z in [(4,-2),(4.95,-5),(6.94,-8),(9,-11),(9,-15),(9,-18),(9,-24),(9,-30),(9,-44),(9,-61),(9,-76)]:
                box(B,x*s,.033,z,.435,.066,.435,.018)
                lathe(E,x*s,0,z,[(.174,.054),(.035,.72),(0,.72)],14,"ef3817")
                for h in [.26,.48]:
                    lathe(E,x*s,0,z,[(.188-h*.209,h),(.169-h*.209,h+.092)],14,ivory)

def cargo():
    with node("Freight"):
        for j in range(3):
            for i in range(6):
                for h in range(1+int(i%3==0)+int(i==0)):
                    with pose((26+6.26*j,1.31+h*2.61,-5-2.61*i)):
                        c=R.choice(["176979","b24327","326094","ca7831","d0c8ae"])
                        box(P,0,0,0,6,2.58,2.46,.047,c)
                        for k in range(27):box(P,-2.82+.216*k,0,0,.083,2.4,2.52,c=c)
                        for k in sides:
                            box(P,-3.032,0,k*.585,.061,2.37,1.113,c=c)
                            for v in [.261,.822]:box(N,-3.11,0,k*v,.054,2.39,.06)
        with pose((16.4,0,-8.9),ry(-1.97)):
            box(E,0,.79,-.08,1.51,1.03,2.67,.165,gold)
            box(K,0,1.23,-.17,1.43,.18,2)
            box(B,0,1.63,-.68,.72,.673,.195,.061)
            box(B,0,1.397,-.48,.728,.16,.69,.048)
            for s in sides:
                for z in [-.926,.734]:
                    with pose((.726*s,.433,z),ry(pi/2)):
                        disc(B,0,0,0,.428,.305,b=.041)
                        disc(E,0,0,0,.244,.327,gold)
                        disc(K,0,0,0,.119,.37)
                    box(K,.633*s,1.87,z,.091,1.497,.105)
                box(K,.59*s,1.56,1.284,.14,3.12,.132)
                box(K,.54*s,.157,2.17,.166,.102,1.97)
            box(K,0,.65,1.43,1.372,1.09,.145)
            box(E,0,2.643,-.084,1.47,.147,2.19,.041,gold)
            cyl("Ruby",.44,2.814,-.81,.106,.222,14)
    with node("Horizon"):
        for i in range(42):
            a=i*2.4
            r=R.uniform(230,405);h=R.uniform(23,81)
            if cos(a)>.89:h*=.44
            with pose((sin(a)*r,-4,cos(a)*r),ry(a)):
                t,u=np.meshgrid(np.linspace(0,tau,40),np.linspace(0,1,14))
                w=(1-u**1.55)*(1+.044*np.sin(t*13+u*7))
                surface("Livery",np.stack([w*142*np.cos(t),u*h*(1+w*.17*np.sin(t*6+u)),w*81*np.sin(t)],2),c=rgb(R.choice(["406874","425f5a","41685a","537767"]))*(.65+.45*u[...,None]),rev=True)
        for x in range(16,48,8):
            box(D,x,4,-80,7.99,8,32)
            box(P,x,8,-80,8,.34,32,c=teal)

if __name__=="__main__":
    setup()
    quay()
    signs()
    cargo()
    diner()
    scene("port")
