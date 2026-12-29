"""Paint in sRGB and leave direction-dependent highlights to look.mjs."""
from mesh import *
from PIL import Image

BASE={'FaceSkin':'ffdccb','Hair':'24202e','HairInner':'1c1824','EyeWhite':'fffaf7','Iris':'423e58','EyeShine':'ffffff','Lash':'1c1320','LidLine':'743d3d','Brow':'3e3039','MouthIn':'57252e','Tongue':'e97480','Teeth':'fff7f1','Metal':'ffce7d','Gem':'1358b6'}

def paint(name,size):
    a=np.empty((size,size,3),dtype='uint8')
    for i in range(0,size,128):
        v=(np.arange(i,min(size,i+128),dtype='f')[:,None]+.5)/size
        u=(np.arange(size,dtype='f')[None,:]+.5)/size
        y,x=np.broadcast_arrays(v,u)
        img=np.zeros((*x.shape,3),dtype='f')
        img[:]=list(bytes.fromhex(BASE[name]))
        def tint(col,t):
            f=np.clip(t,0,1)[...,None]
            img[:]+=f*(np.array(list(bytes.fromhex(col)),dtype='f')-img)
        def g(x,y):
            return np.exp(-(x*x+y*y))
        if name=='FaceSkin':
            x,y=(u-.33)*384,v*512
            r=np.abs(x)
            tint('fed1c2',.46*g(x/120,(y-295)/121))
            tint('ff958d',.133*g((r-67)/29,(y-272)/11))
            tint('eb8987',.17*g((r-60)/30,(y-256)/5.5))
            tint('d37978',.34*g((r-59)/33,(y-224)/10))
            tint('f58d82',.4*g((x-4)/10,(y-286)/13))
            tint('fff7eb',.74*g((x+4)/3.6,(y-282)/8))
            tint('fc9485',.42*g(x/18,(y-326)/5.4))
            tint('da6467',.59*g(x/14,(y-325)/2.3))
            tint('bc716c',.22*g(x/7,(y-336)/2.45))
            tint('fffaf1',.84*g((x+4)/2.9,(y-329)/.86))
            tint('e59486',.62*g((u-.61)/.021,(v-.862)/.052))
            tint('bf625c',.52*g((u-.606)/.013,(v-.869)/.018))
            tint('eeb4a6',.65*((v>=.737)&(v<=.759)))
            tint('9f5146',.89*((v>.759)&(v<=.774)))
        if name=='Iris':
            x,y=2*u-1,2*v-1
            r=np.sqrt(x*x+y*y)
            a0=np.arctan2(y,x)
            fib=(np.sin(63*a0+5*r)+np.sin(111*a0-7*r)+np.sin(56*a0+15*r)*.53+np.sin(143*a0+5*r)*.54)
            tint('aaa5c4',(.49+.89*y+.089*fib)*np.exp(-((r-.647)/.6)**2))
            tint('2c2435',.82*np.clip(.41-1.2*y,0,1))
            tint('1b1322',np.clip((r-.79)*6,0,1))
            tint('423349',np.exp(-((r-.84)/.036)**2)*.4)
            tint('2c2335',np.clip((.36-np.hypot(x,y*.76))*10,0,1))
            tint('18111f',np.clip((.262-np.hypot(x,y*.89))*61,0,1))
            tint('f3dac6',.65*g((x-.04)/.38,(y-.67)/.142))
            tint('eee0ce',.61*g((x+.34)/.086,(y+.28)/.105))
            tint('fff8e1',.54*g((x-.29)/.051,(y-.12)/.07))
            tint('716288',.56*g((x+.02)/.13,(y-.156)/.095))
        if name=='EyeWhite':
            y=((y-.025)/.864*53-5)/45
            tint('a6a0b1',np.clip(.99-(y-.235)*3.25,0,.9)+.31*((x-.5)*2)**2)
        if name=='Hair':
            t=u+.005*np.sin(v*5+u*7)
            n=np.sin(t*147)*.45+np.sin(t*286)*.35+np.sin(t*732)*.32+np.sin(t*188)*.6+np.sin(t*468)*.4
            img[:]+=np.round(n*3)[...,None]
        a[i:i+len(v)]=np.clip(img+.5,0,255).astype('uint8')
    return Image.fromarray(a)
def textures(draft=False):
    dest=HERE/'textures'
    dest.mkdir(exist_ok=True)
    images={}
    for name in ['FaceSkin','Iris','EyeWhite','Hair']:
        p=dest/(name+('_draft' if draft else '')+'.png')
        if not p.exists() or p.stat().st_mtime<Path(__file__).stat().st_mtime:
            paint(name,768 if draft else 2048).save(p)
        images[name]=p
    return images
