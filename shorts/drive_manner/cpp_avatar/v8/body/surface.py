"""Paint UV islands analytically. Knit loops are encoded in tangent space, not baked light."""
from mesh import *
from export import colors,rough
from PIL import Image
import cv2
cv2.setNumThreads(1)
D=ROOT/'textures'
D.mkdir(exist_ok=True)
SIZE=2048
TAU=np.float32(tau)

class Atlas:
    def __init__(self,name,materials,normals=True):
        self.name=name;self.materials=materials
        self.channels=['color','normal','orm'] if normals else ['color']
        self.rect={}
        self.data={}
        for k,c in zip(self.channels,[(45,44,53),(128,128,255),(255,164,0)]):
            self.data[k]=np.empty((SIZE,SIZE,3),np.uint8);self.data[k][:]=c
    def put(self,tile,x,y,w,h,maps,pad=6):
        # Pixel-space origin at lower left. Leave a gutter for the first mip levels.
        assert x>=pad and y>=pad and x+w+pad<=SIZE and y+h+pad<=SIZE
        for k,(a,b,c,d) in self.rect.items():
            assert x+w<=a or a+c<=x or y+h<=b or b+d<=y,(tile,k)
        self.rect[tile]=(x,y,w,h)
        for key,pixels in zip(self.channels,maps):
            dst=self.data[key]
            dst[y-pad:y+h+pad,x-pad:x+w+pad]=np.pad(np.broadcast_to(pixels,(h,w,3)),((pad,pad),(pad,pad),(0,0)),mode='edge')
    def finish(self,tex,save):
        for p in parts:
            if p.mat not in self.materials:continue
            x,y,w,h=self.rect[p.tile]
            p.uv=[[(float((x+u*w)/SIZE),float((y+v*h)/SIZE)) for u,v in uv] for uv in p.uv]
        paths={}
        for k,pix in self.data.items():
            path=D/(self.name+'_'+k+'.png')
            if save or not path.exists():
                tmp=path.with_suffix('.writing')
                pic=Image.fromarray(np.ascontiguousarray(pix[::-1]))
                # Indexed PNGs keep even the full resolution grain within the mobile budget.
                pic=pic.quantize(colors=128 if k=='normal' else 192,dither=Image.Dither.NONE)
                pic.save(tmp,format='PNG',compress_level=7)
                tmp.replace(path)
            paths[k]=path
        for mat in self.materials:tex[mat]=paths
        self.data.clear()

def coords(w,h):
    return (np.arange(w,dtype=np.float32)[None,:]+.5)/w,(np.arange(h,dtype=np.float32)[:,None]+.5)/h

def wave(x):return np.cos(TAU*x)
def fdist(x):return np.abs(x-np.round(x))
def byte(a):return np.clip(a,0,255).astype('u1')
def albedo(col,f):
    if col in colors:col=colors[col]
    c=np.array(list(bytes.fromhex(col)),dtype=np.float32)
    return byte(np.asarray(f,dtype=np.float32)[...,None]*c+.5)
def maps(col,lum,height,scale,r):
    dy,dx=np.gradient(height)
    dx*=-scale;dy*=-scale
    factor=127/np.sqrt(1+dx*dx+dy*dy)
    n=byte(np.stack([128+factor*dx,128+factor*dy,128+factor],-1)+.5)
    roughness=np.empty_like(n)
    roughness[:,:,0]=255;roughness[:,:,1]=byte(r*255);roughness[:,:,2]=0
    return albedo(col,lum),n,roughness

def knit_tile(w,h,wales,courses,major,col,along=False):
    u,v=coords(w,h)
    if along:u,v=v,u
    # Draw the two inclined legs of each yarn loop. The narrow end of one row
    # passes in front of the shoulders of the previous stitch.
    # A short repeat of yarn tension. Individual rows have a slightly
    # different slant while the two legs still meet at each loop's point.
    count_x,count_y=(18,19) if wales==216 else (8,courses)
    uu,vv=(np.remainder(axis*count,period) for axis,count,period in [(u,wales,count_x),(v,courses,count_y)])
    x=u*wales+.018*wave(vv*3/count_y+uu*5/count_x)+.013*wave(uu*2/count_x-vv*7/count_y)
    f=fdist(x)
    y=v*courses+.043*wave(vv*8/count_y-uu*3/count_x)+.024*wave(uu*4/count_x+vv*9/count_y)
    if major:y+=.050*wave(u*major)
    gap=fdist(y-2.18*f+.036*wave(x))
    thread=np.exp(-(gap/.295)**2)
    edge=np.exp(-(fdist(x+.50)/.104)**2)
    core=np.exp(-(f/.072)**2)
    ply=wave(2*(y-2.18*f)+.072*wave(x*3))
    strands=wave(3*x+1.6*wave(x)-y*2)
    yarn=thread*(.955-.58*edge-.46*core+.064*strands)+.042*ply
    # A wide soft trough threads between the high ribs. The much smaller
    # knitted stitches carry the high-frequency changes of surface normal.
    rib=(.5+.5*wave(u*major))**2.47 if major else 0.
    ridge=(.5-.5*wave(u*major)) if major else 0.
    trim=major==0
    lum=.874+(.489 if trim else .361)*yarn+.055*ridge-.148*rib-.162*edge-.085*core
    height=(.92 if trim else .48)*yarn+.41*ridge-.34*rib-.18*edge-.075*core
    return maps(col,lum,height,.94,.868-.072*thread+.017*ply)

def fabric(tex,save):
    a=Atlas('Yarn',['Knit','Trim'])
    a.put('Bodice / rib knit',16,16,2016,1416,knit_tile(2016,1416,216,152,24,'b12638'))
    for t,y,w,h,loops,courses,major,col in [
            ('Collar / stand',1452,1120,236,112,17,56,'b92a3c'),
            ('Collar / folded binding',1710,1120,144,96,12,0,'222b4b'),
            ('Collar / welt',1872,1120,154,112,11,0,'222c4b')]:
        a.put(t,16,y,w,h,knit_tile(w,h,loops,courses,major,col))
    a.put('Armscye',1160,1452,870,570,knit_tile(870,570,164,12,0,'222e4f',True))
    a.finish(tex,save)

def twill(w,h):
    u,v=coords(w,h)
    a=u*476;b=v*322
    cross=.51*wave(a+.7*b)+.25*wave(b-1.17*a)+.24*wave(b*1.5+a*.5)
    warp=fdist(u*14)
    y=np.clip(((1-v)*682)/672,0,1)
    fold=np.exp(-(warp/(.160+.075*y**1.45))**2)
    gather=np.exp(-(warp/.036)**2)*np.exp(-((y-.045)/.105)**2)
    dip=np.exp(-((v-.024)/.0019)**2)
    seam=dip*(wave(420*u)>-.5)
    lum=1+.036*cross-(.25+.15*y)*fold-.13*gather-.25*np.exp(-y/.028)-.12*dip+.24*seam
    height=.13*cross+.28*seam-.19*dip-.75*fold
    return maps('343953',lum,height,.72,.755+.036*cross-.04*seam)

def skirt_maps(tex,save):
    a=Atlas('Twill',['Skirt','SkirtInner'])
    a.put('Skirt / pressed pleats',16,16,2016,1610,twill(2016,1610))
    u,v=coords(1428,384)
    grain=wave(u*360+v*154)+.4*wave(u*270-v*115)
    a.put('Skirt / inner facing',16,1648,1428,384,maps('22273f',1+.024*grain,.08*grain,.35,.87))
    for k in range(14):
        a.put('Pleat tack %02d'%k,1472+k%7*78,1680+k//7*130,60,100,[(69,74,108),(128,128,255),(255,170,0)])
    a.finish(tex,save)

def skin(tex,save):
    a=Atlas('Porcelain',['Skin','Nail'],False)
    # The palm and each finger have a separate, continuous strip chart.
    for tile,x0,w in [('arm',16,1420),('leg',1456,576)]:
        u,v=coords(w,2016)
        if tile=='arm':
            t=.085*np.exp(-((v-.128)/.052)**2)+.49*np.exp(-((v-.284)/.027)**2)+.11*np.exp(-((v-.45)/.019)**2)
            t=t+.16*np.exp(-((v-.59)/.026)**2)+.64*np.exp(-((v-.92)/.123)**2)+.16*np.exp(-((v-.949)/.055)**2)
            t=t+.115*(1-wave(u))*np.clip((.47-v)/.084,0,1)
        else:
            t=.58*np.exp(-((v-.716)/.081)**2)*(.65+.35*wave(u))+.20*np.exp(-((v-.104)/.055)**2)
        color=np.array([255,230,214],np.float32)+t[...,None]*np.array([0,-13,-9],np.float32)
        if tile=='arm':
            # Two mirrored clavicle hollows, tapering before the deltoid.
            line=.932-.45*v-7.2*v*v
            hollow=np.exp(-((u-line)/.015)**2-((v-.035)/.033)**4)
            color-=hollow[...,None]*np.array([3,15,11],np.float32)
        a.put(tile,x0,16,w,2016,[byte(color+.5)],pad=14)
    # Nails are shallow independent plates, with a thin pale free edge.
    n=Atlas('Pearl',['Nail'],False)
    a.materials=['Skin'];a.finish(tex,save)
    u,v=coords(380,2000)
    f=.94+.045*np.exp(-((u-.5)/.36)**2)+.10*np.exp(-((v-.98)/.085)**2)+.04*np.exp(-((v-.04)/.17)**2)
    col=albedo('ffd2cb',f)
    for i in range(5):n.put('nail'+str(i),16+i*404,24,380,2000,[col])
    n.finish(tex,save)
def paint(save=True):
    tex={}
    fabric(tex,save);skirt_maps(tex,save);skin(tex,save);leather_maps(tex,save)
    return tex

def pebble(w,h,nx=5,ny=5):
    # Use the cells of a jittered lattice to emboss an irregular hairline grain.
    rng=np.random.default_rng(52622)
    gh,gw=48,48
    x,y=coords(gw*nx,gh*ny)
    x=x*gw;y=y*gh
    jitter=rng.random((gh,gw,2),dtype='f')*.91+.04
    u,v=np.int32(x),np.int32(y)
    d1=np.inf;d2=np.inf
    for i in range(-1,2):
        for j in range(-1,2):
            delta=jitter[(v+i)%gh,(u+j)%gw]
            dist=(x-u-j-delta[:,:,0])**2+(y-v-i-delta[:,:,1])**2
            d2=np.minimum(d2,np.maximum(dist,d1))
            d1=np.minimum(d1,dist)
    grain=np.tanh((np.sqrt(d2)-np.sqrt(d1))*4)-.52
    grain+=.16*rng.normal(size=grain.shape)
    return np.tile(grain.astype('f'),(1+h//len(grain),1+w//grain.shape[1]))[:h,:w]

def leather_maps(tex,save):
    a=Atlas('Hide',['Leather','Sole','Belt'])
    def leather(tile,x,y,w,h,col,nx,ny,grain_scale=.23):
        u,v=coords(w,h)
        grain=pebble(w,h,nx,ny)
        shine=0;wear=0;dark=0;thread=0
        r=.47
        if tile=='Vamp and shaft':
            dark=.15*np.exp(-v*28)+.115*np.exp(-(1-v)*47)
            shine=.025*wave(2*u)*wave(1.5*v)
            wear=.075*np.exp(-((v-.146)/.114)**2)*np.exp(-(fdist(u)/.152)**2)
        elif tile in ('Block heel','Welt'):
            ylayer=v*(18 if tile=='Block heel' else 4)
            grain=.23*grain+.5*wave(ylayer+.1*wave(u*2))+.2*wave(2.4*ylayer)
            wear=.065*wave(ylayer+.1*wave(u*2))
            dark=.14*np.exp(-v*12)+.2*np.exp(-(1-v)*20)
            r=.53
            if tile=='Welt':
                thread=.33*np.exp(-((v-.76)/.065)**2)*np.clip(1.2*wave(u*126)+.68,0,1)
        elif tile=='strap':
            grain=.48*grain+.34*wave(201*u+29*v)+.27*wave(201*u-29*v)
            seam=np.minimum(abs(v-.121),abs(v-.679))
            dark=.44*np.exp(-(seam/.019)**2)+.18*np.exp(-((v-.76)/.08)**2)
            thread=.74*np.exp(-(seam/.0102)**2)*np.clip(1.6*wave(u*144)+1.,0,1)
            wear=.09*np.exp(-((seam-.043)/.018)**2)
            r=.426
        elif tile.startswith('Keeper'):
            grain=.5*grain+.27*wave(12*u-26*v)+.25*wave(12*u+26*v)
            seam=np.minimum(abs(u-.379),abs(u-.495))
            dark=.19*np.exp(-(seam/.025)**2)
            wear=.12*np.exp(-((seam-.126)/.045)**2)
        elif tile=='Turned boot top':
            dark=.36*np.exp(-((v-.235)/.043)**2)+.44*(v>.59)
            thread=.69*np.exp(-((v-.235)/.02)**2)*np.clip(1.6*wave(u*72)+.78,0,1)
            wear=.106*np.exp(-((v-.54)/.06)**2)
        elif tile=='Zip tape':
            dark=.5*np.exp(-((u-.5)/.205)**2)
            seam=np.minimum(abs(u-.206),abs(u-.794))
            thread=.56*np.exp(-(seam/.012)**2)*np.clip(1.45*wave(v*43)+.83,0,1)
        elif tile in ('Sole','Heel lift'):
            grain*=.42;r=.66
            wear=.06*wave(31*v)
        lum=1+wear+shine+.121*grain-dark+thread
        height=grain*grain_scale+thread*.87-.78*dark
        a.put(tile,x,y,w,h,maps(col,lum,height,.84,np.clip(r+.035*grain-.14*wear+.26*thread,.24,.96)))
    leather('Vamp and shaft',16,16,1280,1024,'50352f',4,5)
    leather('Turned boot top',16,1056,1280,160,'513530',5,5)
    leather('Block heel',1328,480,704,208,'48302a',4,4)
    leather('Sole',1328,710,400,500,'2e201f',3,4)
    leather('Heel lift',1744,710,280,500,'2e201f',3,4)
    leather('Welt',16,1232,1280,104,'452b25',4,4)
    leather('Zip tape',1328,16,704,448,'3a221d',5,4)
    leather('strap',16,1356,1856,272,'272e49',4,5,.15)
    for j in range(6):
        leather('Keeper '+str(j),16+145*j,1648,124,350,'28304c',4,5)
    for k in range(2):
        for s in (-1,1):
            for j in range(9):
                index=k*18+((s+1)//2)*9+j
                a.put('thread %d %d %d'%(k,s,j),908+index*31,1648,18,72,
                    [(67,76,105),(128,128,255),(255,186,0)])
    for i,t in enumerate(['Toe piping','Side seam','Counter seam','Topstitch','Zip cord -1','Zip cord 1']):
        u,v=coords(123,278)
        c='ad7d60' if t in ('Topstitch','Welt stitching') else '54362e' if t=='Toe piping' else '39231f'
        a.put(t,908+144*i,1744,123,278,[albedo(c,1+.12*wave(v*43)),(128,128,255),(255,163,0)])
    u,v=coords(236,276)
    thread=np.exp(-((u-.5)/.189)**6)*np.clip(wave(v*26)*2+.83,0,1)
    a.put('Welt stitching',1787,1746,236,276,maps('633f33',.81+.39*thread,.33*thread,.86,.5))
    u,v=coords(124,248)
    st=np.minimum(abs(u-.122),abs(u-.878))
    line=np.clip(wave(v*21)*1.74+.76,0,1)*np.exp(-(st/.010)**2)
    a.put('Short tongue',1891,1366,124,248,maps('272e49',1+.055*pebble(124,248)+.55*line-.29*np.exp(-(st/.02)**2),.18*line-.21*np.exp(-(st/.018)**2),.47,.47))
    a.finish(tex,save)
    m=Atlas('Hardware',['Metal'],False)
    keys=sorted(set(p.tile for p in parts if p.mat=='Metal'))
    for i,t in enumerate(keys):
        col='f1bd73' if t in ('frame','pin','hinge') else '64524a' if 'eyelet' in t else '8e6340' if t.startswith('Tooth') else 'ba8758'
        u,v=coords(232,232)
        factor=1+(.035*wave(24*v)+.045*wave(4*u))*(t=='frame')
        m.put(t,16+(i%8)*252,16+(i//8)*252,232,232,[albedo(col,factor)])
    m.finish(tex,save)
