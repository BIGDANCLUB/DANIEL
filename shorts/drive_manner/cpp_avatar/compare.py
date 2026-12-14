"""Draw an equal-scale inspection sheet. The GLB previews are not retouched."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import sys

quick = '--quick' in sys.argv
dest = Path('.tmp' if quick else 'out')
ref = Image.open('ref_turnaround.webp').convert('RGB')
scale = 1 if quick else 1.5
def px(t):
    return int(round(t * scale))
def font(size, bold=False):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-' +
                              ('Bold' if bold else 'Regular')+'.ttc', px(size), index=0)
navy = '#20253b'
red = '#ac2d40'
grey = '#72788b'
line = '#dce0e7'
def label(p, s, size, color, anchor='lm', bold=False):
    d.text(tuple(px(x) for x in p),s,fill=color,font=font(size,bold),anchor=anchor)
def rule(x, y, end, bottom, color=line, width=1):
    d.line(tuple(px(k) for k in (x,y,end,bottom)),fill=color,width=px(width))
def load(key):
    return Image.open(dest/(key+'.png')).convert('RGB')
def put(src,x0,y0,w,h):
    im.paste(src.resize((px(w),px(h)),Image.Resampling.LANCZOS),(px(x0),px(y0)))
def crop(p, cx, y, w, h, factor):
    return p.crop(tuple(round(z*factor) for z in (cx-w/2,y,cx+w/2,y+h)))

W, H=2320,1216
im = Image.new('RGB',(px(W),px(H)),'white')
d = ImageDraw.Draw(im)
rule(40,46,40,77,red,4)
label((60,59),'水無瀬',30,navy,bold=True)
label((190,62),'原画と 3D モデルの比較',19,navy)
label((W-40,63),'MINASE   /   GLB    01',16,grey,'rm',True)
rule(40,100,W-40,100)
for i,(key,name,cx) in enumerate([('front','正面',284),('side','側面',760),('back','背面',1253)]):
    x=40+i*756
    label((x+8,135),name,18,navy,bold=True)
    label((x+178,136),'原画',15,grey,'mm')
    label((x+546,136),'GLB',15,red,'mm',True)
    p=load(key)
    put(crop(ref,cx,0,360,1024,1),x,165,360,1024)
    put(crop(p,p.width*.5*1032/p.height,4,360,1024,p.height/1032),x+368,165,360,1024)
    if i<2:rule(x+742,120,x+742,H-36)
im.save(dest/'comparison.png')
if not quick:
    im.resize((1740,912),Image.Resampling.LANCZOS).save('.tmp/check.png')
