"""A miniature working dial in metres, viewed along -Z. Local +Y is twelve."""
import assets
from common import Image, ImageDraw, ImageFont, np, pic, mat, node, pose, rx, rz, tube, torus, box, cyl, pi, tau, sin, cos, surface

scale=1.8/1224


def dial():
    n=1024
    yy,xx=np.mgrid[-1:1:complex(n),-1:1:complex(n)]
    angle=np.arctan2(yy,xx)
    rad=np.hypot(yy,xx)
    val=np.clip(1-.4*rad+.32*np.cos(2*angle+.2)+.032*np.cos(angle*517)+.037*np.sin(rad*197),.45,1.4)
    im=Image.fromarray((val[:,:,None]*np.array([28,46,62])).astype("uint8"))
    d=ImageDraw.Draw(im)
    f=ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",122)
    for j in range(4):
        x=512+326*sin(j*pi/2)
        y=501-326*cos(j*pi/2)
        d.text((x,y),str(j*3 or 12),font=f,anchor="mm",fill="#fff4d1")
    mat("Midnight",diff=pic("Sunburst",im,quality=99),rough=.29,metal=.18,em="ffffff",glow=.21)
    mat("Gold","efb04a",.21,.79,coat=.38)
    mat("Shade","84511f",.33,.55)
    mat("Satin","fff0bd",.28,.46,em="ffde96",glow=.34)
    mat("Lume","fffcea",.36,.07,em="fff2da",glow=.41)
    mat("Scarlet","fb4f2c",.21,.26,em="ff2910",glow=.4)
    with node("Dial",scale=scale):
        with pose(r=rx(pi*.5)):
            cyl("Shade",0,-.39,0,15.66,.72,80)
            torus("Gold",0,.04,0,15.12,.66,90,11)
            torus("Satin",0,.42,0,14.62,.137,90,7)
        a=np.linspace(0,tau,100)
        surf=np.array([[[r*cos(t),r*sin(t),0] for t in a] for r in [14.99,0]])
        surface("Midnight",surf,uv=.5+surf[:,:,[0,1]]*[1/30,-1/30],norm=[0,0,1])
        for i in range(60):
            with pose(r=rz(tau*i/60)):
                if i%5:
                    box("Satin",0,13.42,.168,.108,.94,.12)
                else:
                    length=1.57 if not i%15 else 2.96
                    box("Gold",0,14.14-length/2,.182,.91,length,.27,.104)
                    box("Lume",0,14.14-length/2,.332,.427,length-.42,.09,.033)
        with node("Hour"):
            box("Gold",0,3.78,.68,1.91,10.1,.33,.141)
            box("Lume",0,4.67,.88,1.073,7.52,.114,.05)
        with node("Minute"):
            box("Gold",0,5.67,1.23,1.123,13.46,.349,.138)
            box("Lume",0,6.518,1.431,.633,11.174,.105,.04)
        with node("Second"):
            box("Scarlet",0,4.62,1.745,.325,18.317,.211,.081)
            tube("Scarlet",[(0,-3.26,1.605),(0,-3.26,1.9)],.675,17)
        tube("Gold",[(0,0,.11),(0,0,2.05)],1.185,28)
        tube("Lume",[(0,0,2.035),(0,0,2.179)],.571,19)
    assets.save("gold_watch",{"front":"+Z","twelve":"+Y","radius":.0232,
             "unit":"metre","hands":["Hour","Minute","Second"]})


if __name__=="__main__":
    dial()
