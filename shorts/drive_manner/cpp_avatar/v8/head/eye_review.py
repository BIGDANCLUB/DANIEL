"""Render B with the actual studio loader and look. Run under nice -n 10."""
import json
from pathlib import Path
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE/'out'
WORK = HERE/'.eye'
REF = HERE/'../../../art/minase_ref/frames'
CAMS = dict(front=0,left=-35,right=35,side=90)
ZOOM = dict(eye=(0,1),other=(0,-1),minus=(-35,-1),near=(35,1),
            far=(35,-1),profile=(90,1),back=(-90,-1))


def render(tag, views, src, size=700, **cfg):
    opts = dict(variant='b', assembled=src, dest='.'+tag+'_', size=size,
                ss=1, glow=.12, shadow='pcf', views=views)
    opts.update(cfg)
    subprocess.run(['node', 'probe.cjs', json.dumps(opts)], check=True, cwd=HERE)


def frame(tag, name):
    return Image.open(OUT/('.'+tag+'_'+name+'.jpg')).convert('RGB')


def zoom(angle, sign, **cfg):
    return dict(x=sign*.039,at=233,z=.074,angle=angle,
                range=111 if abs(angle)==35 and angle*sign>0 else 96,**cfg)


def review(tag, source, **cfg):
    render(tag, CAMS | {k:zoom(*v) for k,v in ZOOM.items()}, source, **cfg)
    sheet = Image.new('RGB',(4*440,3*440),'#ffffff')
    for j,k in enumerate([*CAMS,*ZOOM]):
        sheet.paste(frame(tag,k).resize((438,438),Image.Resampling.LANCZOS),(440*(j%4),440*(j//4)))
    sheet.paste(Image.open(HERE/'../review/eye_target_video.jpg').crop((0,423,315,685))
                .resize((440,366),Image.Resampling.LANCZOS),(1320,917))
    sheet.save(WORK/(tag+'.jpg'),quality=93,subsampling=0)


if __name__=='__main__':
    WORK.mkdir(exist_ok=True)
    review(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else 'head_b.glb')
