"""Reassemble the actual B head and compare it with original reference frames."""
from pathlib import Path
import subprocess, json, os, sys, math, argparse
from PIL import Image, ImageDraw, ImageFont
from eye_review import HERE, OUT, REF, label, paste, page, PIGMENT, MUTED, INK
from expression import KEYS, LOOK

WORK=HERE/'.eye'
ASSEMBLED=WORK/'fit.vrm'
ANGLES={'front':0,'left':-32,'right':32}
CLOSE={'eye':(0,1),'minus':(-32,-1),'near':(32,1)}
# Face boxes and the centres and tilt of the three close-up crops.
SHOTS=[
    ('m6_24',(96,61,610,575),'正面','front','eye',(426,361,109,2.)),
    ('m1_21',(0,4,638,642),'−32°','left','minus',(164,395,146,-15.4)),
    ('m3_22',(0,0,594,594),'+32°','right','near',(124,243,136,17.0))]

def join():
    subprocess.run([sys.executable,'assemble.py',str(ASSEMBLED),'../head/head_b.glb'],
                   cwd=HERE.parent/'merge',check=True)

def render(tag,views,size=808,file=ASSEMBLED):
    opts=dict(variant='b',assembled=str(file.relative_to(HERE)),eyeScratch=True,
              dest=tag+'_',size=size,ss=1,glow=.12,shadow='pcf',views=views)
    subprocess.run(['node','probe.cjs',json.dumps(opts)],cwd=HERE,check=True)

def close(angle=0,sign=1,face=None):
    return dict(angle=angle,x=sign*.0374,z=.074,at=230,range=101,face=face or {})

def frame(tag,key):
    return Image.open(WORK/(tag+'_'+key+'.jpg')).convert('RGB')

def reference(source,cx,cy,width,turn=0.,ratio=1.4):
    # Uniform magnification only. Level the eye line of the video stills.
    im=Image.open(source).convert('RGB')
    a=math.radians(turn)
    sx=math.cos(a)*width/808
    sy=math.sin(a)*width/808
    h=round(808/ratio)
    matrix=(sx,-sy,cx-404*sx+h/2*sy,sy,sx,cy-404*sy-h/2*sx)
    return im.transform((808,h),Image.Transform.AFFINE,matrix,Image.Resampling.BICUBIC)

def model_eye(tag,key):
    return frame(tag,key).crop((0,155,808,732))

def compare(tag):
    w=1760
    sheet=page(w,1310,'水無瀬　'+tag+'　目の輪郭','本編の髪・体・共通 look　／　拡大は動画の傾きを補正')
    for j,(name,box,angle,portrait,eye,reg) in enumerate(SHOTS):
        y=90+404*j
        src=REF/(name+'.jpg')
        for x,txt in [(24,'元動画　'+name),(390,tag+'　'+angle),
                      (762,'元動画　目元'),(1254,tag+'　'+angle)]:
            label(sheet,(x,y+23),txt,23,PIGMENT if x in (390,1254) else MUTED,True)
        paste(sheet,Image.open(src).crop(box),24,y+46,356,356)
        paste(sheet,frame(tag,portrait),390,y+46,356,356)
        paste(sheet,reference(src,*reg),762,y+46,482,344)
        paste(sheet,model_eye(tag,eye),1254,y+46,482,344)
    sheet.save(WORK/(tag+'_compare.jpg'),quality=96,subsampling=0)
    sheet.resize((1320,983),Image.Resampling.LANCZOS).save(WORK/(tag+'_small.jpg'),quality=94,subsampling=0)

def inspect(tag):
    views=ANGLES|{k:close(*v) for k,v in CLOSE.items()}
    views['both']=dict(at=229,range=212,z=.074)
    for k,face in [('blink',{'blink':1}),('half',{'blink':.5}),('happy',{'smilingEyes':1})]:
        views[k]=close(face=face)
    render(tag,views)
    compare(tag)

if __name__=='__main__':
    WORK.mkdir(exist_ok=True)
    (WORK/'tmp').mkdir(exist_ok=True)
    os.environ.update(TMPDIR=str(WORK/'tmp'),PYTHONDONTWRITEBYTECODE='1',XDG_CACHE_HOME=str(WORK/'tmp'))
    tag=(HERE/'READY.md').read_text().strip()
    join()
    inspect(tag)
