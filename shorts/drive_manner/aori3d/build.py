"""DM-006. Build a level, uninterrupted stretch of boulevard in +Z facing coordinates."""
import io
import json
import os
import struct
import subprocess
import sys
from contextlib import redirect_stdout
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'oneway3d'))
sys.dont_write_bytecode=True
os.chdir(HERE)
from geometry import (Random, V, X, Y, Z, beam, box, cyl, export, lathe, mat, node, np,
                      palette, panel, photo, pi, pose, ry, sheet, surface, tube, noise, pic)
from PIL import Image
from plants import branch_atlas, tree, hedge, flower
from roadbed import surfacing
from blocks import shop, storefronts, plasters
from pavement import cover, drains

# Outer through lane at X=0. The other carriageway is beyond the planted median.
layout={'units':'m','forward':'+Z','up':'+Y','left':'+X','lanes':[0,-3.5],
        'oncoming':[-8.25,-11.75],'dash':{'paint':4,'gap':6,'centres':[-1.75,-10]},
        'parkSign':[8.95,1.885,1.34],'parkName':'あおば公園','entranceZ':[3.45,9.25],
        'bay':{'curbX':5.65,'fullWidthZ':[-19,16]},'length':445}
rng=Random(606)


def curb(z):
    return np.interp(z,[-36,-19,16,33],[2.38,5.65,5.65,2.38])


def streets():
    with node('Boulevard'):
        box('Cement',-5,-.28,-25,220,.428,480,c=.67)
        # Continuous UV set on the whole street, plus a separate aggregate normal map.
        x,z=np.meshgrid(np.linspace(-14.2,5.71,48),np.linspace(190,-255,204))
        uv=np.stack([(x+1.75)/8,z/24],2)
        uv[:,:,0]=np.where(x<-5.82,(-x-6.5)/8,uv[:,:,0])
        surface('Asphalt',np.stack([x,x*0,z],2),uv,uv2=np.stack([x,z],2)/2.64)
        for center in layout['dash']['centres']:
            for k in range(-25,19):
                sheet('Painted stripe',(center,.0024,k*10+.4),X*.15,-Z*4,sub=(1,4),offset=(.25,.18*k))
        for center in [-13.55,-6.36,-5.39]:
            sheet('Painted stripe',(center,.0026,-32.5),X*.149,-Z*445,sub=(1,222))
        # White outer edge follows the widened bay. No arrows, crossings or stop bars.
        z=np.linspace(190,-255,891)
        surface('Painted stripe',[[[curb(a)+d,.0026,a] for d in [-.69,-.54]] for a in z])
        for z in [-157,-121,-83,-51,-27,-3.6,14,36,61,87]:
            cover(.035,z)
            cover(-8.19,z+3)
    for start in range(-255,190,25):
        end=min(190,start+25)
        with node('Median_'+str(start)):
            box('Cement',-5.875,.051,(start+end)/2,.623,.25,end-start,c=.84)
            box('Block',-5.875,.162,(start+end)/2,.421,.053,end-start,c=.51)
            for j in range(start,end,5):
                hedge(-5.875,.173,j+2.45,.27,4.92,.475,j+461)
                cyl('Rail',-5.875,.359,j,.031,.441,9)
                for d in [-.036,.036]:
                    box('Stud',-5.875,.575,j+d,.106,.12,.018,.005)
        for s in [-1,1]:
            with node(f'Walk_{s}_{start}'):
                zz=np.arange(end,start-.25,-.5)
                rims=curb(zz) if s>0 else zz*0-14.15
                x=np.column_stack([rims+s*d for d in [0,.027,.185,1.32,2.36,3.22,3.55,6.88,18.4]])
                z=np.broadcast_to(zz[:,None],x.shape)
                y=np.full_like(x,.127)
                y[:,0]=.106
                surface('Sidewalk',np.stack([x,y,z],2),np.stack([x,z],2)/3.04,rev=s<0)
                surface('Cement',[[[v,h,a] for a,v in zip(zz,rims)] for h in [-.012,.107]],rev=s<0)
                if start>110 or end<-182: continue
                for j in range(start,end):
                    a=j+.5
                    edge=curb(a) if s>0 else -14.15
                    slope=curb(j+1)-curb(j) if s>0 else 0
                    with pose((edge,0,a),ry(np.arctan(slope))):
                        box('Cement',s*.103,.107,0,.154,.047,.993*(1+slope**2)**.5,c=rng.uniform(.77,1.03))
                        box('Cement',-s*.156,-.017,0,.31,.044,.994*(1+slope**2)**.5,c=rng.uniform(.57,.78))
                        if j%13==5: drains(-s*.147,0)
                        if j%2==0:
                            box('Cement',s*1.84,.119,0,3.29,.02,.01,c=.48)
                        if s>0 and -50<a<42:
                            for off in [-.25,.25]:
                                box('Paint',1.705,.13,off,.294,.012,.496,c='c59440')
                                for r in [-.104,-.035,.035,.104]:
                                    box('Paint',1.705+r,.139,off,.031,.009,.47,c='efc15f')


def streetlight(x,z,s):
    with node(f'Streetlight_{s}_{z}', (x,.13,z),ry(-s*pi/2)):
        lathe('Iron',0,0,0,[(.156,0),(.145,.23),(.096,.38),(.068,7.084),(0,7.095)],14)
        tube('Iron',[(0,6.37,0),(0,6.787,.4),(0,6.98,.86),(0,6.966,2.14)],.055)
        box('Zinc',0,6.949,2.195,.48,.146,1.025,.048)
        box('White',0,6.878,2.252,.394,.024,.818,.012)
        cyl('Zinc',0,.335,0,.121,.057)
        cyl('Ivory',0,1.164,0,.102,.055)


def blocks():
    storefronts()
    # Only the shop modules of DM-005. Street layout, setbacks and horizon are local.
    for s in [-1,1]:
        x=6.45 if s>0 else -18.15
        for k in range(-14,11):
            z=k*12.4+.5
            if s>0 and abs(z)<36: continue
            with node(f'Shop_{s}_{k}',(x,.126,z),ry(-s*pi/2)):
                shop(rng.uniform(10.98,11.98),rng.uniform(7.3,9.4),rng.choice([1,2,2,3,4]),(k*7+4*s)%12,-10<k<6)
        for i,z in enumerate(range(-167,118,11)):
            if s>0 and -30<z<30:continue
            x=curb(z)+.866 if s>0 else -15.03
            with node(f'Verge_{s}_{i}'):
                tree(x,.144,z,rng.uniform(5.69,8.45),882+i+s*41,.91,z<-28 or z>30)
                box('Grate',x,.13,z,1.16,.044,2.02)
                for d in [-1,1]:
                    box('Cement',x+d*.618,.168,z,.092,.122,2.27)
                    box('Cement',x,.168,z+d*1.084,1.182,.122,.09)
                    hedge(x,.159,z+.72*d,.73,.515,.49,i*31+d)
        for z in range(-165,136,33):
            if s>0 and z==0:continue
            streetlight(curb(z)+.44 if s>0 else -14.65,z,s)
        with node('Horizon_'+str(s)):
            for k in range(-18,14):
                for row in [0,1]:
                    x=(20.9 if s>0 else -32.7)+s*17*row
                    if s>0 and abs(k)<3:x+=25
                    z=k*12.41+rng.uniform(-.69,.69)
                    levels=rng.randint(2,7)
                    h=levels*3.07
                    with pose((x,0,z),ry(-s*pi/2)):
                        box('Plaster',0,h*.5,0,11.51,h,10.65,c=rng.choice(plasters))
                        box('Cement',0,h,0,11.84,.327,10.96)
                        box('Iron',2,h+.59,1,3.4,1.08,2.57)
                        for j in range(levels):
                            y=1.59+j*3.07
                            box('Tint',0,y,0,11.543,1.21,10.67)
                            box('Rail',0,y-.64,0,11.88,.17,10.955)
                            for d in [-4.5,-1.5,1.5,4.5]:
                                box('Plaster',d,y,5.36,.55,1.48,.33,c=.78)


def sign():
    data=subprocess.check_output(['ffmpeg','-v','error','-i','aoba.svg','-f','image2pipe','-vcodec','png','-'])
    mat('Aoba enamel',diff=pic('Aoba lettering', np.asarray(Image.open(io.BytesIO(data)).convert('RGB')), png=True),rough=.46,em='ffffff',glow=.21)
    with node('AobaPark',layout['parkSign'],ry(-pi/2-.129)):
        box('OakDark',0,0,0,3.719,1.067,.188,.048)
        box('Zinc',0,0,.088,3.627,.968,.031,.012)
        box('Iron',0,0,.11,3.583,.925,.029,.009)
        panel('Aoba enamel',0,0,.128,3.544,.886)
        box('Grate',0,.552,0,3.834,.091,.316,.023)
        for s in [-1,1]:
            box('OakDark',1.594*s,-.892,-.083,.186,1.853,.246,.014)
            box('Block',s*1.594,-1.554,-.088,.36,.436,.378,.025)
            box('Iron',s*1.593,-1.317,-.083,.217,.11,.276,.012)
            for y in [-.387,.387]:
                with pose((s*1.732,y,.128),ry(pi/2)):
                    box('Zinc',.002,0,0,.018,.032,.032,.008)


def bench(x,z,yaw):
    with pose((x,.128,z),ry(yaw)):
        for s in [-1,1]:
            box('Iron',.705*s,.214,0,.085,.429,.331,.023)
            box('Iron',.705*s,.021,0,.162,.042,.424,.012)
            tube('Iron',[(s*.705,.438,.22),(s*.705,.438,-.23),(s*.705,.867,-.333)],.038)
            tube('Iron',[(s*.705,.423,.14),(s*.705,.624,.14),(s*.705,.624,-.29)],.024)
        for i in range(5):
            box('OakDark',0,.464,(i-2)*.101,1.918,.057,.088,.012)
        for i in range(3):
            box('OakDark',0,.618+.108*i,-.233-.027*i,1.9,.094,.045,.009)


def play_area():
    # Unoccupied swing frame and timber play tower, well inside the park.
    with node('Swings',(18,.14,1.6),ry(-1.24)):
        for s in [-1,1]:
            for dz in [-1.28,1.28]:
                beam('Paint',(s*2,0,dz),(s*1.72,2.94,0),.119,c='2b8a90')
            beam('Paint',(s*1.94,.87,-.914),(s*1.94,.87,.914),.093,c='2b8a90')
            for dx in [-.32,.32]:
                tube('Zinc',[(s*.834+dx,2.86,0),(s*.834+dx,.449,0)],.015)
            box('Paint',s*.834,.432,0,.691,.069,.271,.022,c='d57438')
        beam('Paint',(-1.96,2.902,0),(1.96,2.902,0),.16,c='e8ae34')
    with node('Slide',(22,.14,11.63),ry(-1.05)):
        for a in [-1,1]:
            for b in [-1,1]:
                cyl('OakDark',a*.679,1.488,b*.679,.085,2.976)
            box('Paint',a*.68,2.18,0,.104,.71,1.44,.031,c='318277')
            tube('Paint',[(a*.415,1.94,.616),(a*.415,1.696,1.188),(a*.415,.422,3.18),(a*.415,.372,3.85)],.116,c='e98930')
            beam('Iron',(a*.421,0,-1.87),(a*.421,1.757,-.562),.096)
        for k in range(6):box('Paint',0,.224+.285*k,-1.687+.205*k,.853,.051,.21,c='d18b3a')
        box('OakDark',0,1.689,0,1.44,.137,1.48)
        lathe('Paint',0,0,0,[(1.209,2.921),(1.226,2.992),(.054,3.876)],8,c='b75740')
        for x in [-.421,0,.421]:
            tube('Metal',[(x,1.7,.646),(x,1.506,1.188),(x,.243,3.18),(x,.208,3.85)],.021)
        surface('Zinc',[[[x,y,z] for x in [-.4,.4]] for y,z in [(1.71,.644),(1.525,1.188),(.259,3.18),(.215,3.85)]], rev=True)


def park():
    g=np.random.default_rng(668)
    values=132+noise(g,768,768,71)*12+noise(g,768,768,16)*8+g.normal(0,18,(768,768))
    mat('Lawn',diff=pic('Clover',values[:,:,None]*V([.784,1.067,.446])),tile=4.2)
    mat('Green rail','35594d',.45,.38)
    with node('Garden'):
        box('Lawn',25.56,.043,0,33.31,.188,65,step=1.85)
        box('Cement',25.61,.099,6.35,33.573,.089,5.79,c='ead7b4',step=1.51)
        for z in np.arange(3.52,9.3,.332):
            box('Cement',11.566,.143,z,5.325,.005,.015,c=.49)
        for s in [-1,1]:
            z=6.35+s*3.02
            box('Block',9.312,.794,z,.827,1.398,.863,.026)
            box('Cement',9.312,1.527,z,.926,.115,.938,.027)
            box('Green rail',9.312,1.621,z,.383,.087,.387,.013)
            box('Lamp',9.312,1.8,z,.286,.34,.281,.015)
            box('Green rail',9.312,1.991,z,.381,.067,.382,.014)
            # Curved staggered steel gates and small reflectors.
            for x,offset in [(9.925,1.934),(11.31,.411)]:
                a=6.35+s*offset
                tube('Green rail',[(x,.13,a-.594),(x,.876,a-.594),(x,.981,a-.51),
                      (x,1.019,a-.426),(x,1.019,a+.426),(x,.981,a+.51),(x,.876,a+.594),(x,.13,a+.594)],.044,12)
                cyl('Stud',x,.794,a-.594,.046,.056)
                cyl('Stud',x,.794,a+.594,.046,.056)
            box('Block',11,.197,z,4.074,.178,.196,.012)
            bench(16.88,z+s*.352,pi if s>0 else 0)
        for a,b in [(-32,2.92),(9.77,32)]:
            box('Block',9.477,.248,(a+b)/2,.36,.299,b-a)
            for z in np.arange(a,b,1.77):
                cyl('Green rail',9.455,.793,z,.048,.917,10)
                cyl('Zinc',9.455,1.24,z,.055,.052,10)
            for h in [.578,.99,1.145]:
                tube('Green rail',[(9.455,h,a),(9.455,h,b)],.029)
            for z in np.arange(a,b-1.2,1.345):
                hedge(9.859,.172,z+.63,.76,1.33,1.01,rng.randrange(3313))
        for i in range(165):
            z=rng.choice([rng.uniform(-10,2.67),rng.uniform(9.93,15.45)])
            flower([rng.uniform(9.125,9.39),rng.uniform(.531,.798),z],rng,rng.choice(['fff5c9','fb9585','eb7497']))
    for row,x in enumerate([11.98,16.27,21.87,27.45,34.23,40.25]):
        for i,z in enumerate(np.arange(-30,33,6.3)):
            if 2<z<10 or (row in (1,2) and -3<z<13):continue
            with node(f'ParkTree_{row}_{i}'):
                tree(x+rng.uniform(-1.1,1.1),.163,z+rng.uniform(-1.4,1.4),
                     rng.uniform(6.24,10.66),842+row*26+i,1.16,row>1 or abs(z)>16)
    sign()
    play_area()


def main():
    Path('.tmp').mkdir(exist_ok=True)
    Path('out').mkdir(exist_ok=True)
    palette()
    photo('Brick','brick_wall_09',2.77,'fff9ee',.48,1024)
    surfacing()
    branch_atlas()
    streets()
    blocks()
    park()
    with redirect_stdout(io.StringIO()):
        export('.tmp/aori.glb',0 if '--draft' in sys.argv else 32)
    data=Path('.tmp/aori.glb').read_bytes()
    end=20+int.from_bytes(data[12:16],'little')
    doc=json.loads(data[20:end])
    doc['asset']['generator']='DM-006 / Aoba Park'
    doc['nodes'][0]['extras']=layout
    js=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode()
    js+=b' '*(-len(js)%4)
    out=Path('out/aori.glb')
    out.write_bytes(struct.pack('<4sIIII',b'glTF',2,20+len(js)+len(data)-end,len(js),0x4e4f534a)+js+data[end:])
    print(out,out.stat().st_size,'bytes')


if __name__=='__main__':
    main()
