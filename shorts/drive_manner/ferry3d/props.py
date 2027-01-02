from build import *

def morph(name,key,at,move):
    # Keep the same vertex order as the material slots sent to Blender.
    targets=[]
    for (o,m),chunks in S.objects.items():
        if o==name:
            for i,chunk in enumerate(chunks):
                p=chunk[0]
                targets.append(move(p) if i>=at.get((o,m),0) else p)
    keys[name]={key:np.concatenate(targets)}

def goat():
    fur="fff3d9";honey="ae602f";hoof="47332c";pink="eb947f"
    F="Fleece";mat(F,rough=.91)
    with node("Goat"):
        ell(F,0,.459,-.015,.208,.238,.416,32,18,fur)
        ell(F,0,.501,-.238,.211,.217,.208,28,14,fur)
        tube(F,[(0,.56,-.389),(0,.616,-.487),(0,.739,-.54),(0,.764,-.528)],[.064,.07,.044,.005],12,fur)
        for s in sides:
            for k in sides:
                with pose((s*.116,0,k*.264+s*.026)):
                    ell(F,0,.405,0,.085,.156,.113,16,10,fur)
                    tube(F,[(0,.415,0),(0,.296,-k*.03),(0,.22,-k*.034),(0,.112,0),(0,.056,0)],[.079,.062,.049,.032,.039],14,fur)
                    tube(F,[(0,.143,-k*.009),(0,.112,0),(0,.058,0)],[.037,.033,.041],14,honey)
                    for j in sides:
                        with pose((j*.021,0,.012),ry(j*.09)):
                            box(E,0,.036,0,.04,.072,.113,.018,hoof)
        mark={k:len(v) for k,v in S.objects.items()}
        tube(F,[(0,.481,.208),(0,.547,.327),(0,.637,.414),(0,.732,.484)],[.162,.156,.124,.127],22,fur)
        with pose((0,.613,.389),rx(.73)):
            cyl(E,0,0,0,.152,.047,28,teal,.004)
            for h in [-.022,.022]:torus(E,0,h,0,.151,.004,30,5,gold)
            ring(N,0,-.038,.157,.022,.004)
            lathe(E,0,-.044,.164,[(.047,-.07),(.046,-.061),(.036,-.044),(.028,-.012),(0,0)],18,gold)
            ell(K,0,-.11,.164,.012,.016,.012)
        ell(F,0,.773,.522,.174,.184,.182,32,18,fur)
        ell(F,0,.715,.632,.136,.124,.127,28,16,fur)
        for i in range(-2,3):
            tube(F,[(i*.014,.643,.631),(i*.017,.556,.64),(i*.023,.486+abs(i)*.023,.599)],[.031,.026,.003],9,"f3d5ab")
        ell(F,0,.69,.715,.111,.078,.063,24,12,"ffd6b9")
        ell(E,0,.708,.77,.046,.026,.019,20,10,"673c35")
        for s in sides:
            ell(K,.022*s,.708,.787,.009,.007,.005,10,6)
            tube(E,bez([0,.68,.776],[s*.041,.648,.77],[s*.074,.679,.756],k=9),.003,6,hoof)
            with pose((s*.125,.793,.626),ry(s*.73)):
                if s<0:ell(F,0,0,-.031,.079,.093,.049,24,12,honey)
                ell(E,0,0,.007,.039,.048,.024,24,12,"301f18")
                ell(E,0,-.005,.022,.033,.029,.011,20,10,"85461e")
                ell(K,0,.001,.03,.026,.012,.007)
                ell(E,-.014,.018,.032,.011,.012,.005,c="ffffff")
                ell(E,.013,.006,.037,.004,.004,.003,c=ivory)
                ell(F,.005,-.061,-.009,.036,.014,.01,c=pink)
            with pose((.139*s,.862,.497),rz(-s*1.26)@rx(-.28)):
                ell(F,0,.085,0,.068,.146,.041,24,12,fur)
                ell(F,0,.104,.026,.048,.099,.022,20,10,pink)
            horn=bez([.083*s,.879,.493],[.104*s,1.036,.47],[.119*s,1.072,.367],k=13)
            tube(F,horn,np.linspace(.048,.005,13),14,"bc874d")
            for j in range(3,11,2):rod(horn[j],horn[j+1],.052-.00365*j,"795034",E,12)
        for j in range(5):
            with pose((.038*(j-2),.912,.591),rz((j-2)*.31)@rx(.61)):
                ell(F,0,0,0,.052,.053,.076,c=fur)
        base=V([0,.512,.268])
        def lower(p):
            q=(p-base)@rx(1.452).T+base
            return q
        morph("Goat","graze",mark,lower)
        print("goat low",keys["Goat"]["graze"].min(0))

def gull():
    with node("Gull"):
        ell(E,0,0,0,.091,.103,.263,24,14,ivory)
        ell(E,0,.083,.199,.089,.098,.104,24,12,ivory)
        tube(E,[(0,.07,.256),(0,.072,.34),(0,.053,.397)],[.038,.028,.004],12,gold)
        ell(E,0,.045,.36,.02,.014,.022,c=red)
        for s in sides:
            ell(K,s*.071,.108,.251,.017,.018,.015)
            ell(E,s*.081,.115,.257,.007,.007,.006,c=ivory)
            tube(E,[(.051*s,-.055,-.137),(.051*s,-.069,-.24),(.054*s,-.057,-.289)],[.011,.013,.023],8,gold)
        for i in range(-3,4):
            with pose((0,0,-.155),ry(i*.127)):
                ell(E,0,.012,-.095,.042,.012,.146,12,6,ivory)
        mark={k:len(v) for k,v in S.objects.items()}
        for s in sides:
            t,u=np.meshgrid(np.linspace(0,1,40),np.linspace(0,tau,17))
            x=.042+t*.708
            y=.095*np.sin(pi*t)+.028*np.sin(u)*(1-t*.84)
            z=.058*np.sin(4*t)-.137*t*t+.148*np.cos(u)*(1-t**3)
            surface("Livery",np.stack([x*s,y,z],2),c=np.where((t>.79)[...,None],rgb(navy),rgb("d4e0eb")))
            for j in range(14):
                k=j/15
                with pose((s*(.122+.617*k),.082*sin(pi*k),-.081-.135*k**2),ry(-s*(.16+.81*k))):
                    ell(E,0,0,-.033,.041,.009,.114-.05*k,12,5,"243143" if j>9 else "eff1ed")
        def lift(p):
            q=p.copy();q[:,1]+=.52*(np.abs(p[:,0])/.78)**1.45
            return q
        morph("Gull","flap",mark,lift)

def hand():
    with node("Wand"):
        cyl(B,0,0,0,.021,.169,18,1,.004)
        for j in range(8):torus(K,0,-.066+j*.018,0,.021,.002,16,5)
        cyl(E,0,.085,0,.031,.041,16,gold)
        cyl("Ruby",0,.286,0,.026,.379,24,1,.009)
        cyl(K,0,.482,0,.028,.022,18,1,.004)
        disc("Ruby",0,.038,.021,.009,.006)
        tube(B,bez([0,-.07,0],[0,-.231,.115],[.01,-.211,-.109],[0,-.07,0],k=22),.003)
    with node("Toothpick"):
        tube("Clay",[(0,0,z) for z in [0,.015,.058,.064]],[.0001,.00105,.00106,.00071],12,"eac288")
        for z in [.055,.059]:disc("Clay",0,0,z,.0011,.0008,"af7b44")
    with node("Slip"):
        art("Receipt",860,1200,"fff6d9",[(.5,.09,65,"波しらべフェリー",teal),(.5,.228,89,"乗船券 ・ 片道",navy),(.5,.363,52,"凪かご港  →  こはく枝島",navy),(.5,.509,61,"車１台 ＋ 運転手１人",navy),(.5,.681,114,"20,000 円",red),(.5,.818,47,"車両航送運賃（税込）",navy),(.5,.911,34,"No. 027-0196",teal)],teal)
        box("Paper",0,0,-.0004,.131,.183,.0008,c="fff6d9")
        panel("Receipt",0,0,.00015,.131,.183)
    with node("Chock"):
        for x in [-.103,.103]:
            quad(B,(x,0,0),(x,.156,.227),(x,.031,.264),(x,0,.264))
        for a,b,c,d in [(0,0,.156,.227),(.156,.227,.031,.264),(.031,.264,0,.264)]:
            quad("Livery",(-.104,a,b),(-.104,c,d),(.104,c,d),(.104,a,b),gold)
        for z in [.062,.118,.18]:rod((-.103,.688*z,z),(.103,.688*z,z),.008,m=K)
if __name__=="__main__":
    setup()
    goat()
    gull()
    hand()
    scene("props")
