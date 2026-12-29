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

def reference(key,*,centre=CENTRE,span=RANGE,size=SIZE,side_z=.0276,angle_z=.024):
    # For the oblique illustration use one similarity transform about the eyes.
    # Its head tilt, expression and original camera differ from the neutral mesh.
    if key=='front':
        file='orig_faces.png'
        a,b,x,y=1.,0.,317.5,centre+.5
    elif key=='side':
        file='orig_turnaround.png'
        a,b=155/364,0.
        x,y=762.5-a*(side_z/S),9.5+a*(centre-9)
    else:
        file='orig_illust.png'
        theta=math.radians(33.5)
        a,b=.771*cos(theta),.771*sin(theta)
        dx,dy=sin(math.radians(32))*(110.4-angle_z/S),centre-242.2
        x,y=275.7+a*dx+b*dy,185.6+a*dy-b*dx
    im=Image.open(REF/file).convert('RGB')
    x-=(a+b)*span/2
    y-=(a-b)*span/2
    a*=span/size
    b*=span/size
    return im.transform((size,size),Image.Transform.AFFINE,(a,b,x,-b,a,y),Image.Resampling.BICUBIC,fillcolor='white')

def draw_people():
    for v in ['a','b']:
        shots(variant=v,views=VIEWS,size=1000,at=CENTRE,range=RANGE,body=True,
              shadow='pcf',dest='.ab_'+v+'_')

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
    for v in ['a','b']:
        for k in VIEWS:
            (OUT/('.ab_'+v+'_'+k+'.jpg')).unlink()

def match():
    """Additional check with all four front expressions, then the tilted smile."""
    names=['neutral','relaxed','surprised','worried','openSmile']
    views={k:dict(face={k:1}) for k in names[:4]}
    views['openSmile']=dict(angle=21,tilt=5,roll=33.5,z=.074,face={'openSmile':1.,'lookLeft':.80})
    for v in ['a','b']:
        shots(views=views,variant=v,size=724,at=CENTRE,range=RANGE,shadow='pcf',
              body=True,dest='.match_'+v+'_')
    dim,pad,gap,head=454,20,8,112
    grid=Image.new('RGB',(2*pad+dim*3+2*gap,head+(dim+gap)*len(names)+49),'#eef0f6')
    d=ImageDraw.Draw(grid)
    d.text((pad,9),'水無瀬   /   表情と目線',fill='#212640',font=font(31,'Bold'))
    d.text((grid.width-pad,21),'正面 4 表情と、首を傾けた笑顔',font=font(20),fill='#4c5372',anchor='ra')
    for j,(label,shade) in enumerate(zip(['元絵','A','B'],['#515871','#3d547d','#64507a'])):
        x=pad+j*(dim+gap)
        d.rounded_rectangle((x,58,x+dim-1,head-gap),radius=6,fill=shade)
        d.text((x+14,80),label,fill='white',font=font(24,'Bold'),anchor='lm')
    sheets=[Image.open(REF/('orig_'+k+'.png')).convert('RGB') for k in ['faces','illust']]
    for i,name in enumerate(names):
        if i==4:
            # Centre on the eyes at their original tilt. Only apply crop and uniform scale.
            cx,cy,f=278.8,190.1,.771
        else:
            cx,cy,f=317.5+627*(i%2),CENTRE+.5+627*(i//2),1.
        src=sheets[int(i==4)].transform((dim,dim),Image.Transform.AFFINE,
                (f*RANGE/dim,0,cx-f*RANGE/2,0,f*RANGE/dim,cy-f*RANGE/2),Image.Resampling.BICUBIC)
        y=head+i*(gap+dim)
        grid.paste(src,(pad,y))
        for j,v in enumerate(['a','b']):
            x=pad+(j+1)*(dim+gap)
            path=OUT/('.match_'+v+'_'+name+'.jpg')
            with Image.open(path) as photo:
                grid.paste(photo.resize((dim,dim),Image.Resampling.LANCZOS),(x,y))
            path.unlink()
            d.rounded_rectangle((x+7,y+7,x+152,y+36),radius=4,fill='#434967')
            d.text((x+15,y+21),name if i!=4 else '笑顔',font=font(17),fill='white',anchor='lm')
    d.text((pad,grid.height-44),'最下段の A・B は斜め 21°、傾き 33.5°。openSmile 100% に、視線の lookLeft 80% を加えました。',font=font(20),fill='#474c69')
    grid.save(OUT/'reference_poses.jpg',quality=96,subsampling=0)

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
    for step in sys.argv[1:] or ('compare','gaze','poses','match'):
        if step=='compare':
            draw_people()
            compare()
        if step=='match':match()
        if step=='gaze':gaze()
        if step=='poses':poses()
