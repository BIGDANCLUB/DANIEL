"""Paint in sRGB and leave direction-dependent highlights to look.mjs."""
from mesh import *
from PIL import Image

BASE={'FaceSkin':'ffe6d6','Hair':'24202e','HairInner':'1c1824','EyeWhite':'fffaf7','Iris':'2b2a3c','EyeShine':'ffffff','Lash':'281b1d','LidLine':'995653','Brow':'594049','MouthIn':'57252e','Tongue':'e97480','Teeth':'fff7f1','Metal':'ffce7d','Gem':'1358b6'}

if SOFT:
    BASE['Brow']='302329'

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
            tint('ffddce',.36*g(x/120,(y-295)/121))
            # The cheek skin carries this diffuse flush when it lifts.
            tint('ff8980',.182*g((r-61)/30,(y-275+.11*(r-61))/17))
            tint('eb8987',.084*g((r-60)/30,(y-256)/5.5))
            tint('d37978',.34*g((r-59)/33,(y-224)/10))
            tint('f59789',.147*g((x-4)/8,(y-288)/11))
            tint('fff7eb',.6*g((x+4)/3.9,(y-282)/8))
            tint('fc998c',.38*g(x/16.6,(y-326)/5.4))
            tint('f88a86',.47*g(x/12.45,(y-328.4)/2.8))
            tint('e07a72',.54*g(x/13.7,(y-325)/2.2))
            tint('ca7972',.138*g(x/7.55,(y-335.5)/2.45))
            tint('fffaf1',.85*g((x+4.15)/2.96,(y-328.9)/.61))
            tint('fff5e2',.62*g((x-2.15)/2.35,(y-328.68)/.59))
            tint('ffede1',.65*g((x-6.48)/.69,(y-328.36)/.43))
            tint('e59486',.53*g((u-.61)/.021,(v-.862)/.052))
            tint('bd605e',.51*g((u-.607)/.011,(v-.875)/.021))
            tint('ffe3da',.27*g((u-.62)/.005,(v-.861)/.023))
            tint('eeb4a6',.65*((v>=.737)&(v<=.759)))
            tint('e79c8f',.67*((v>.759)&(v<=.774)))
            if SOFT:
                # Only the nasal side of the two lid rims. Balance the falloff
                # across both shaders. The rest of the face stays byte exact.
                from eye_paint import feather
                feather(img,r,y,u,v)
        if name=='Iris':
            x,y=2*u-1,2*v-1
            r=np.sqrt(x*x+y*y)
            a0=np.arctan2(y,x)
            fib=(np.sin(63*a0+5*r)+np.sin(111*a0-7*r)+np.sin(56*a0+15*r)*.53+np.sin(143*a0+5*r)*.54)
            fib+=.63*np.sin(22*a0+3*r)+.73*np.sin(37*a0-2*r)
            # The lower crescent must sit above the actual lash, around v=.75.
            # A curved upper shadow and a dark limbal ring frame the radial fibres.
            def ease(t):
                t=np.clip(t,0,1)
                return t*t*(3-2*t)
            tint('26253a',1.)
            tint('55537a',ease((y+.29-.07*x*x)*2.92))
            tint('8987a9',ease((y-.064)*1.88))
            crescent=(1.-ease((r-.652)*4.77))*ease((y-.253+.293*x*x)*6.31)
            tint('9997c7',.86*crescent)
            fib=fib*.55+.42*np.sin(29*a0+5*r)+.33*np.sin(82*a0+3*r)
            img[:]+=(fib*(3.5+8.45*ease(y*3.97))*(1-ease((r-.62)*3.6)))[:,:,None]
            tint('ae94a9',.44*np.exp(-((r-.77)/.084)**2)*ease((y+.14)*4.2))
            tint('1b192a',ease((r-.705)*5.1))
            tint('403547',np.exp(-((r-.943)/.019)**2)*.61)
            tint('12111c',ease((r-.957)*27))
            q=np.hypot(x,y*.788)
            tint('665679',np.exp(-((q-.285)/.116)**2)*.64)
            tint('201932',1.-ease((q-.244)/.076))
            tint('100f1a',1.-ease((q-.216)/.016))
            tint('564967',.87*g((x-.006)/.127,(y-.117)/.094))
            tint('f6c7bf',.62*g(x/.39,(y-.572+.1*x*x)/.083))
            tint('ffeae5',.39*g((x+.03)/.16,(y-.573)/.043))
            tint('eeded1',.24*g((x-.51)/.2,(y+.395)/.109))
            tint('faebfe',.85*(1-ease((np.hypot(x+.054,y+.175)-.029)/.032)))
            tint('fdf3ff',.58*(1-ease((np.hypot(x-.426,y+.277)-.036)/.026)))
        if name=='EyeWhite':
            y=((y-.025)/.864*53-5)/45
            if SOFT:
                # The backplate has the same chart as F1. Locate the shadow
                # under the traced line and feather the nose end into skin.
                from eye_detail import trace, MEDIAL, WIDTH
                from eye_paint import ease
                t=(19.+74.*x-MEDIAL)/WIDTH
                top=np.array([trace(float(q))[0] for q in t[0]],dtype='f')
                depth=y*45.+218.-top
                tint('9d9ab8',.59*(1-ease((depth-4.2)/5.3)))
                tint('777689',.63*(1-ease((depth-3.85)/2.48)))
                tint('eca08b',.28*g((t-.94)/.21,(y-.46)/.29))
                tint('a24936',.56*g((t-1.01)/.106,(y-.461)/.185))
                tint('8a3828',.49*g((t-1.02)/.063,(y-.48)/.119))
                tint('ffe4d4',1.-ease((t-.072)/.198))
                tint('ffdbcd',.28*(1.-ease((t-.082)/.121)))
            else:
                tint('a19eba',np.clip(.97-(y-.236-.294*((x-.5)*2)**2)*3.88,0,.98)+.14*((x-.5)*2)**2)
        if name=='MouthIn':
            r=np.hypot(2*u-1,2*v-1)
            tint('793140',.78)
            tint('4f1e31',.68*g((u-.5)/.35,(v-.75)/.24))
            tint('f99086',.76*g((u-.5)/.154,(v-.5)/.133))
            tint('ac5560',.54*g((u-.5)/.56,(v-.23)/.25))
            tint('c46c6b',.87*np.clip((r-.77)/.22,0.,1.))
        if name=='Tongue':
            t=((u-.017)/.966-.03125)/.9375
            q=2*pi*(v-.017)/.966
            x=np.sin(q)
            tint('b94c61',.88)
            tint('fb9e96',.86*np.exp(-((t-.422)/.278)**2)*(.79+.21*np.cos(q)))
            tint('f9a9a2',.34*g((t-.34)/.16,x/.68))
            tint('a64159',.19*g((t-.123)/.16,x/.075))
            tint('fecbbc',.35*g((t-.272)/.049,(x+.24)/.21))
        if name=='Hair':
            t=u+.005*np.sin(v*5+u*7)
            n=np.sin(t*147)*.45+np.sin(t*286)*.35+np.sin(t*732)*.32+np.sin(t*188)*.6+np.sin(t*468)*.4
            img[:]+=np.round(n*3+2.5*(v-.5))[...,None]
        if name=='Gem':
            # Eight slopes around the stone. V follows the setting, across the
            # crown to the table. Each colour occupies its own padded UV island.
            palette=['204891','193984','123674','19579c','407fc7','468cc0','216fbc','1d4e99',
                     '33549f','194d8a','102657','11437f','2867af','64aff2','1f69b9','1b408b',
                     '164792','2360ba','174597','1654a9','66abdf','418bd0','1c5fc5','1a4685',
                     '1b4c9d','406cb8','1451a1','113779','2d91cb','74c3fa','2a73cf','418ccb',
                     '144994','386abb','244fb1','0b2e78','358cd8','81c9f4','217bd0','378dde',
                     '0f4686','113576','134a9f','143581','397cba','5ba4df','4388cd','104e9f']
            table=np.asarray([list(bytes.fromhex(k)) for k in palette],dtype='f')
            j=np.clip(((x*2-1-.017)/.966*8).astype(int),0,7)
            k=np.clip((((y*2)%1-.017)/.966*6).astype(int),0,5)
            img[:]=np.where((x>.5)[...,None],table[k*8+j],img)
        a[i:i+len(v)]=np.clip(img+.5,0,255).astype('uint8')
    return Image.fromarray(a)
def textures(draft=False):
    dest=HERE/'textures'
    dest.mkdir(exist_ok=True)
    images={}
    for name in ['FaceSkin','Iris','EyeWhite','MouthIn','Tongue','Hair','Gem']:
        if SOFT and name=='Iris':continue
        lid_chart=SOFT and name in ('EyeWhite','FaceSkin')
        stem='Iris_a' if name=='Iris' else name+'_b' if lid_chart else name
        p=dest/(stem+('_draft' if draft else '')+'.png')
        if lid_chart or not p.exists() or p.stat().st_mtime<Path(__file__).stat().st_mtime:
            im=paint(name,768 if draft else 2048)
            if not p.exists() or im.tobytes()!=Image.open(p).tobytes():im.save(p)
        images[name]=p
    if SOFT:
        from eye_paint import texture
        for name in ('Iris','Lash'):
            p=dest/(name+('_draft' if draft else '')+'.png')
            texture(name,768 if draft else 2048).save(p)
            images[name]=p
    return images
