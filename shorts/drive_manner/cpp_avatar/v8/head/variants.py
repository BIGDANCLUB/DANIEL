"""Reference strips for the two exported GLBs. All model panels use identical cameras."""
from mesh import *
from renders import shots, cards
from PIL import Image,ImageDraw,ImageFont

SIZE=678
RANGE=335
CENTRE=249
VIEWS={'front':0,'side':dict(angle=90,z=.0276),'angle':dict(angle=32,z=.024)}
ANGLES=range(-45,46,15)
POSES=['blink','smilingEyes','worried','surprised']

def font(sz,style='Medium'):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+style+'.ttc',sz,index=0)

def reference(key):
    # For the oblique illustration use one similarity transform about the eyes.
    # Its head tilt, expression and original camera differ from the neutral mesh.
    if key=='front':
        file='orig_faces.png'
        a,b,x,y=1.,0.,317.5,CENTRE+.5
    elif key=='side':
        file='orig_turnaround.png'
        a,b=155/364,0.
        x,y=762.5-a*(.0276/S),9.5+a*(CENTRE-9)
    else:
        file='orig_illust.png'
        theta=math.radians(33.5)
        a,b=.771*cos(theta),.771*sin(theta)
        dx,dy=sin(math.radians(32))*(110.4-.024/S),CENTRE-242.2
        x,y=275.7+a*dx+b*dy,185.6+a*dy-b*dx
    im=Image.open(REF/file).convert('RGB')
    x-=(a+b)*RANGE/2
    y-=(a-b)*RANGE/2
    a*=RANGE/SIZE
    b*=RANGE/SIZE
    return im.transform((SIZE,SIZE),Image.Transform.AFFINE,(a,b,x,-b,a,y),Image.Resampling.BICUBIC,fillcolor='white')

def draw_people():
    for v in ['a','b']:
        shots(variant=v,views=VIEWS,size=1000,at=CENTRE,range=RANGE,body=True,
              shadow='vsm',dest='.ab_'+v+'_')

def compare():
    pad=27
    gap=10
    w=pad*2+SIZE*3+2*gap
    h=132+SIZE*3+gap*2+65
    grid=Image.new('RGB',(w,h),'#eef0f6')
    d=ImageDraw.Draw(grid)
    d.text((pad,11),'水無瀬   /   あごと目の比較',fill='#212640',font=font(34,'Bold'))
    d.text((w-pad,27),'正面、横顔、斜め 32°   ・   A と B は同じ画角と照明',fill='#4c5372',font=font(22),anchor='ra')
    for j,(title,note) in enumerate([('元絵','表情集・三面図・イラスト'),('A','元絵に合わせた丸みと目の開き'),('B','あごを 2.5 mm 短く、目をもう少し大きく')]):
        x=pad+j*(SIZE+gap)
        d.rounded_rectangle((x,74,x+SIZE-1,123),radius=7,fill=['#515871','#3d547d','#64507a'][j])
        d.text((x+16,97),title,fill='#ffffff',font=font(28,'Bold'),anchor='lm')
        d.text((x+SIZE-16,97),note,fill='#ffffff',font=font(21),anchor='rm')
        for i,k in enumerate(VIEWS):
            if j==0:pic=reference(k)
            else:
                path=OUT/('.ab_'+('a' if j==1 else 'b')+'_'+k+'.jpg')
                pic=Image.open(path).convert('RGB').resize((SIZE,SIZE),Image.Resampling.LANCZOS)
            grid.paste(pic,(x,132+i*(SIZE+gap)))
    d.text((pad,h-51),'下段左は傾きを戻した元絵の笑顔です。右の 2 枚は角度を 32° に固定した通常の表情です。',font=font(21),fill='#474c69')
    grid.save(OUT/'compare_ab.jpg',quality=96,subsampling=0)

def gaze():
    for v in ['a','b']:
        opts={v+str(a):dict(angle=a,z=.071) for a in ANGLES}
        shots(views=opts,variant=v,size=890,at=239,range=226,shadow=False,dest='.gaze_')
    cards('gaze_ab.jpg',[(v+str(a),f'{v.upper()}     /    {a:+d}°') for a in ANGLES for v in ['a','b']],
          '.gaze_',2,760,194,'Gaze     /     A and B','Seven cameras     /     Neutral expression     /     Fixation point 1.5 m ahead')

def poses():
    seq=[]
    for v in ['a','b']:
        for angle in [0,-32]:
            views={f'{v}{angle}_{p}':dict(angle=angle,z=.033,face={p:1.}) for p in POSES}
            seq.extend([(name,f'{v.upper()}     /     {angle}°      {p}') for name,p in zip(views,POSES)])
            shots(views=views,variant=v,at=264,range=302,size=620,dest='.morph_',shadow=False)
    cards('morphs_ab.jpg',seq,'.morph_',4,420,370,'Eyelid shapes     /     A and B','Front and three-quarter     /     Full expressions')

if __name__=='__main__':
    for step in sys.argv[1:] or ('compare','gaze','poses'):
        if step=='compare':draw_people()
        if step in ('compare','layout'):compare()
        if step=='gaze':gaze()
        if step=='poses':poses()
