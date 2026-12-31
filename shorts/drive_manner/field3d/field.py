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
        for z0,z1 in [(-3.1,3.1),(-11.65,-5.65)]:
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
            box('Dirt',0,-.045,0,3.2,.09,6.2,c='f4ebdd')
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
    idx=(noise.random(a.shape)<.063)&(a>.98)
    idx[[0,-1],:]=False
    idx[:,[0,-1]]=False
    origin=p[idx]
    n=len(origin)
    ring=np.arange(5)*tau/5
    base=V([[sin(t),0,cos(t)] for t in ring]+[[.11,.86,-.2],[0,-1.1,0]])
    xyz=base*noise.uniform(.62,1.25,(n,7,3))*noise.uniform(.024,.083,(n,1,1))
    f=np.array([[i,(i+1)%5,5] for i in range(5)]+[[(i+1)%5,i,6] for i in range(5)])
    col=noise.uniform(.57,1.1,(n,1,1))*rgb('523326')*V([.77]*5+[1.13,.3])[None,:,None]
    add('Earth',xyz+origin[:,None,:],unit(xyz),f+np.arange(n)[:,None,None]*7,c=col.reshape(-1,3))

def build():
    materials()
    lettering()
    plot()
    scene('field')

if __name__=='__main__':
    build()
