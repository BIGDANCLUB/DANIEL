"""Preview the actual GLB with one Playwright session at a time."""
from mesh import *
import sys,subprocess,time,json
from PIL import Image,ImageDraw,ImageFont
from compare import comparison
from expression import KEYS

VIEWS={'front':0,'34':34,'side':90,'back':180}
POSE={"turn":{"angle":0,"range":630,"at":305,"pose":{"head":[0.03,-0.57,0.04],"neck":[0,-0.22,0],"leftPendant":[0,0.02,0.22]}},"nod":{"angle":52,"range":625,"at":314,"pose":{"head":[0.29,0.09,0.09],"neck":[0.12,0,0],"rightPendant":[-0.17,0,0],"leftPendant":[-0.2,0,0]}},"swing":{"angle":146,"range":1050,"at":500,"pose":{"HairNape":[0.045,0.09,0.05],"HairMid":[0.06,0.043,0.105],"HairEnds":[-0.065,0.035,0.19],"HairTip":[-0.075,0,0.17]}},"tilt":{"angle":14,"range":430,"at":220,"pose":{"head":[-0.13,-0.16,0.24],"neck":[0,-0.1,0.11],"leftPendant":[0.18,0,-0.31],"rightPendant":[0.18,0,-0.31]},"face":{"openSmile":1}}}
EXPRS=['neutral','blink','blinkLeft','blinkRight',
       'lookLeft','lookRight','lookUp','lookDown',
       'aa','ih','ou','ee',
       'oh','press','notice','relaxed',
       'smile','openSmile','closedSmile','smilingEyes',
       'happy','grin','delight','surprised',
       'sad','angry','worried','scream']
assert set(EXPRS[1:])==set(KEYS)

def shots(**args):
    # Let an already-running render finish on this shared four-core machine.
    while subprocess.run(['pgrep','-r','R,S,D,T,t,W','-x','chrome|chromium|blender|headless_shell|chrome-headless'],stdout=subprocess.DEVNULL).returncode==0:
        time.sleep(1)
    subprocess.run(['timeout','55s','node','probe.cjs',json.dumps(args)],cwd=HERE,check=True)
def cards(file,labels,prefix,cols,width,height,title,subtitle):
    path=Path('/usr/share/fonts/opentype/inter')
    def font(style,size):return ImageFont.truetype(str(path/('Inter-'+style+'.otf')),size)
    display=font('SemiBold',32)
    label=font('Medium',20)
    small=font('Regular',15)
    gap=12
    outer=24
    h=height+41
    w=cols*width+(cols-1)*gap+outer*2
    img=Image.new('RGB',(w,outer+92+math.ceil(len(labels)/cols)*(h+gap)-gap),'#eceef5')
    draw=ImageDraw.Draw(img)
    draw.text((outer,20),title,font=display,fill='#20233c')
    draw.text((outer,60),subtitle,font=small,fill='#636982')
    draw.text((w-outer,34),'MINASE    /    08',anchor='ra',font=label,fill='#3f4870')
    for i,(key,caption) in enumerate(labels):
        x=outer+i%cols*(width+gap)
        y=92+i//cols*(h+gap)
        source=OUT/(prefix+key+'.jpg')
        with Image.open(source) as shot:
            f=shot.width/width
            pad=(shot.height-f*height)/2
            p=shot.crop((0,round(pad),shot.width,round(shot.height-pad))).resize((width,height),Image.Resampling.LANCZOS)
            img.paste(p,(x,y))
        draw.rectangle((x,y+height,x+width-1,y+h-1),fill='#ffffff')
        draw.text((x+13,y+height+8),caption,font=label,fill='#2a2d49')
        draw.text((x+width-12,y+height+11),f'{i+1:02d}',font=small,anchor='ra',fill='#79809c')
        source.unlink()
    img.save(OUT/file,quality=96,subsampling=0)
def expressions(variant='a'):
    for idx in range(0,len(EXPRS),14):
        views={name:dict(face={name:1}) for name in EXPRS[idx:idx+14]}
        shots(views=views,size=568,at=246,range=340,dest='.exp_',shadow=False,variant=variant)
    cards('expressions_b.jpg' if variant=='b' else 'expressions.jpg',[(k,k) for k in EXPRS],'.exp_',4,388,334,
          'Facial expressions     /     '+variant.upper(),'Neutral and 27 targets     /     100% weight     /     Same camera and light')
def images(part):
    if part=='color':
        shots(views=VIEWS,size=1152,ss=1.5,body=(HERE/'../body/body.glb').exists(),shadow='pcf')
        comparison()
    if part=='wire':
        shots(views=VIEWS,size=1380,wire=True)
        shots(views={'face':0,'loops':33},size=1296,at=250,range=292,wire=True,hide='Fringe|Lengths|HairInner|Lash|LidLine|Brow|EyeWhite|Iris|EyeShine')
    if part=='more':
        shots(views={'tip':dict(angle=180,range=1030,at=493),'profile':dict(angle=90,range=1030,at=493),
                     'top':dict(angle=41,tilt=48),'illustration':dict(angle=22,roll=33,tilt=5,face={'openSmile':1,'lookLeft':.47}),
                     'driver':dict(angle=-46,tilt=8,face={'aa':.8})},
              size=925,body=True)
        shots(views={'tip':dict(angle=180,range=1030,at=493),'profile':dict(angle=90,range=1030,at=493)},size=1240,wire=True)
    if part=='expressions':expressions()
    if part=='expressions_b':expressions('b')
    if part=='shadows':
        views={'angle':dict(angle=32,z=.024),'side':dict(angle=90,z=.0276)}
        sequence=[]
        for technique in ('vsm','pcf'):
            shots(views=views,size=784,body=True,range=322,at=256,shadow=technique,dest='.shade_'+technique+'_')
        for key,title in [('angle','32°'),('side','90°')]:
            sequence.extend([(t+'_'+key,t.upper()+'     /     '+title) for t in ('vsm','pcf')])
        cards('shadows.jpg',sequence,'.shade_',2,580,528,'Shadow comparison','Same mesh, light and camera     /     three.js shadow map type')
    if part=='poses':
        shots(views=POSE,size=788,body=True,dest='.pose_')
        cards('motion.jpg',list(zip(POSE,['Head turn','Nod','Hair swing','Tilt and smile'])),'.pose_',2,656,656,
              'Motion checks','Skinned GLB     /     Hair chain, neck and pendants')
    if part=='details':
        eyes={str(v):dict(angle=15,face={'blink':v/100},x=.038,z=.073) for v in (0,35,70,100)}
        shots(views=eyes,at=236,range=112,size=690,shadow=False,dest='.lid_')
        shots(views=eyes,at=236,range=112,size=690,wire=True,wireOnly='^Face$',
              hide='Fringe|Lengths|HairInner|Lash|LidLine|Brow|Iris|EyeShine',dest='.lid_')
        cards('eyelids.jpg',[(k+s,k+'%   '+title) for s,title in [('', 'blink'),('_wire','skin')] for k in eyes],'.lid_',4,452,303,
              'Eyelid movement','Vertex positions from the skinned GLB     /     Original edges of the eyelid     /     Same camera')
        macro={'iris':dict(x=.038,z=.073,angle=9,at=235,range=111),
               'drop':dict(x=.067,z=-.013,angle=28,at=310,range=98),
               'vowel':dict(x=0,z=.09,angle=-46,tilt=8,at=326,range=83,face={'aa':.8}),
               'smile':dict(x=0,z=.09,angle=12,at=330,range=98,face={'openSmile':1})}
        shots(views=macro,size=871,ss=1.25,shadow=False,dest='.mac_')
        cards('details.jpg',list(zip(macro,['Iris and lashes','Sapphire setting','aa    /    80%','openSmile'])),'.mac_',2,660,540,
              'Details','Eyes, earring and mouth     /     GLB close-ups')
if __name__=='__main__':
    for k in sys.argv[1:] or ['color','wire','more','expressions','poses','details']:images(k)
