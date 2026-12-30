"""Render B with the actual studio loader and look. Run under nice -n 10."""
import json
from pathlib import Path
from uuid import uuid4
import subprocess
from argparse import ArgumentParser
from expression import KEYS, LOOK
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE/'out'
REF = HERE/'../../../art/minase_ref/frames'
PREFIX=''
CAMS = dict(front=0,left=-35,right=35,side=-90)
ZOOM = dict(eye=(0,1),other=(0,-1),minus=(-35,-1),near=(35,1),
            far=(35,-1),profile=(90,1),back=(-90,-1))


def render(tag, views, src, size=700, **cfg):
    opts = dict(variant='b', assembled=src, dest='.'+PREFIX+tag+'_', size=size,
                ss=1, glow=.12, shadow='pcf', views=views)
    opts.update(cfg)
    subprocess.run(['node', 'probe.cjs', json.dumps(opts)], check=True, cwd=HERE)


def frame(tag, name):
    return Image.open(OUT/('.'+PREFIX+tag+'_'+name+'.jpg')).convert('RGB')


def zoom(angle, sign, **cfg):
    return dict(x=sign*.039,at=233,z=.074,angle=angle,
                range=111 if abs(angle)==35 and angle*sign>0 else 96,**cfg)


INK = '#252538'
PIGMENT = '#994937'
MUTED = '#5d6076'


def label(canvas, xy, text, size=23, color=INK, bold=False):
    weight = 'Bold' if bold else 'Regular'
    font = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-'+weight+'.ttc',size)
    ImageDraw.Draw(canvas).text(xy,text,fill=color,font=font,anchor='lm')


def page(width, height, title, caption):
    canvas=Image.new('RGB',(width,height),'#faf9f7')
    label(canvas,(30,43),title,32,INK,True)
    label(canvas,(width-29-len(caption)*22,44),caption,21,MUTED)
    ImageDraw.Draw(canvas).line((30,82,width-30,82),fill='#cfc9c7',width=2)
    return canvas


def paste(canvas,image,x,y,w,h):
    canvas.paste(image.resize((w,h),Image.Resampling.LANCZOS),(x,y))


def save(canvas,name):
    canvas.save(OUT/('eyes_'+name+'_b.jpg'),quality=96,subsampling=0)


def video(tag):
    video=Image.open(HERE/'../review/eye_target_video.jpg')
    shots=[('single',(1619,441,1859,606)),('m1',(0,438,312,653)),('m3',(0,26,302,234))]
    sheet=page(1764,1334,'水無瀬　目元とまつ毛','元動画の順は上から m6、m1、m3')
    for i,txt in enumerate(['元動画','案 B　F1','案 B　'+tag]):
        x=30+i*572
        label(sheet,(x,112),txt,24,PIGMENT if i==2 else INK,True)
        for j,(name,box) in enumerate(shots):
            image=video.crop(box) if i==0 else frame(('start','final')[i-1],name).crop((0,139,876,742))
            paste(sheet,image,x,142+j*397,560,385)
    save(sheet,'video')


def angles(tag):
    sheet=page(1792,1395,'水無瀬　案 B　'+tag,'元動画と共通 look での描画')
    shots=[('m6_24',(147,121,579,553),'正面','front','eye'),
           ('m1_21',(0,36,544,580),'−35°','left','minus'),
           ('m3_21',(12,11,505,504),'+35°','right','near'),
           ('m1_09',(33,10,621,598),'横　−90°','side','back')]
    for j,(ref,box,text,face,eye) in enumerate(shots):
        x=30+j*436
        label(sheet,(x,111),'元動画　'+ref,21,MUTED)
        paste(sheet,Image.open(REF/(ref+'.jpg')).crop(box),x,138,424,424)
        label(sheet,(x,596),text,25,PIGMENT,True)
        paste(sheet,frame(tag,face),x,628,424,424)
        paste(sheet,frame(tag,eye).crop((0,78,700,588)),x,1060,424,309)
    save(sheet,'angles')


def steps(tags):
    sheet=page(1792,1318,'水無瀬　目元の調整','正面と横　／　各段は同じカメラ位置')
    for i,tag in enumerate(tags):
        x=30+(i%4)*436
        y=92+(i//4)*603
        label(sheet,(x,y+29),tag,24,PIGMENT if i==len(tags)-1 else INK,True)
        for j,key in enumerate(('eye','profile')):
            image=frame(tag,key)
            w,h=image.size
            assert w==h and w>=424,(tag,key,image.size)
            crop=image.crop((0,round(.24*h),w,round(605*h/700)))
            paste(sheet,crop,x,y+56+268*j,424,264)
    save(sheet,'steps')


def motion(tag,src):
    names=['neutral']+KEYS
    render(tag,{k:dict(at=233,range=204,face={} if k=='neutral' else {k:1}) for k in names},src,510)
    sheet=page(1792,1659,'水無瀬　案 B　'+tag,'通常顔と全 27 モーフ')
    for i,k in enumerate(names):
        x,y=30+i%4*436,87+i//4*221
        label(sheet,(x,y+24),k,20,INK,True)
        paste(sheet,frame(tag,k).crop((0,142,510,349)),x,y+44,424,172)
    save(sheet,'poses')


def gaze(tag,src):
    expressions=[('通常',{}),('伏し目',{'relaxed':1.}),('驚き',{'surprised':1.}),
                 ('笑顔',{'smile':1.}),('まばたき 50%',{'smile':1.,'blink':.5}),
                 ('まばたき 100%',{'smile':1.,'blink':1.})]
    looks=['中央','上','下','左','右']
    views={}
    for i,(_,expr) in enumerate(expressions):
        for j,key in enumerate(['']+LOOK):
            views[f'case{i}_{j}']=zoom(0,1,face=expr|({key:1} if key else {}))
    render(tag,views,src,421)
    sheet=page(1854,1536,'水無瀬　案 B　'+tag,'表情と視線　／　左右は本人から見た向き')
    for j,k in enumerate(looks):
        label(sheet,(191+328*j,115),k,22,PIGMENT,True)
    for i,(name,_) in enumerate(expressions):
        y=145+228*i
        label(sheet,(22,y+106),name,19,INK,True)
        for j in range(5):
            paste(sheet,frame(tag,f'case{i}_{j}').crop((0,99,421,387)),191+328*j,y,320,219)
    save(sheet,'gaze')


def main():
    global PREFIX
    PREFIX='eyes-'+uuid4().hex+'-'
    parser=ArgumentParser()
    parser.add_argument('--base',type=Path,help='Archived F1.glb in this folder for the source comparison')
    parser.add_argument('--tag',default=(HERE/'READY.md').read_text().strip())
    args=parser.parse_args()
    tag=args.tag
    src='head_b.glb'
    render(tag,CAMS|{k:zoom(*v) for k,v in ZOOM.items()},src)
    angles(tag)
    if args.base:
        cameras=dict(single=zoom(0,1),
                     m1=dict(x=-.039,z=.075,at=236,range=92,angle=-17,roll=14,tilt=3,
                             face={'smile':.87,'lookRight':.28}),
                     m3=dict(x=-.038,z=.075,at=237,range=85,angle=19,roll=-17,tilt=-5,
                             face={'smile':.27,'lookLeft':.58}))
        render('start',cameras,str(args.base.resolve().relative_to(HERE)),876)
        render('final',cameras,src,876)
        video(tag)
    motion(tag,src)
    gaze(tag,src)
    for f in OUT.glob('.'+PREFIX+'*.jpg'):
        f.unlink()


if __name__=='__main__':main()
