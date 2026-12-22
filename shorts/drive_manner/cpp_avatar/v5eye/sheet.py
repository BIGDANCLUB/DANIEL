# 今の v5・案A・案B・動画を、頭の高さをそろえて並べる。目の高さに緑の線。
from PIL import Image, ImageDraw, ImageFont
import glob
T='cpp_avatar/v5eye/.tmp/'
fp=[f for f in glob.glob('/usr/share/fonts/**/*',recursive=True) if 'CJK' in f and 'Bold' in f][0]
F=lambda n: ImageFont.truetype(fp,n)
W,H=560,686; px=861/172*(686/861)       # 1単位あたりの画素
top0=84-86                              # 画面上端の単位
chin={'v5':160.917,'v5_A':160.917,'v5_B':159.4}; top=8.6
cells=[('今の v5','v5'),('A　目の高さだけ動画に','v5_A'),('B　A＋顔と目を少し調整','v5_B')]
S=Image.new('RGB',(W*4+50,90+(H+10)*3),'#f7f5f0'); d=ImageDraw.Draw(S)
ref=Image.open('art/minase_ref/frames/m6_17.jpg').convert('RGB')
def refcell(line):
    k=(chin['v5']-top)*px/354; r=ref.resize((int(ref.width*k),int(ref.height*k)),Image.LANCZOS)
    x=int(334*k-W/2); y=int(71*k-(top-top0)*px); return r.crop((x,y,x+W,y+H))
eye=(top+(chin['v5']-top)*(231/354)-top0)*px
for i,(name,key) in enumerate(cells+[('動画','ref')]):
    x=10+i*(W+10); d.text((x+8,22),name,font=F(36),fill='#1f2438')
    for r,shot in enumerate(['front','slant','smile']):
        y=90+r*(H+10)
        if key=='ref':
            if r==0: im=refcell(True)
            else:
                im=Image.open('art/minase_ref/frames/'+('m3_20.jpg' if r==1 else 'm6_20.jpg')).convert('RGB'); k=max(W/im.width,H/im.height); im=im.resize((int(im.width*k),int(im.height*k))); im=im.crop((0,0,W,H))
        else: im=Image.open(T+key+'_'+shot+'.png').convert('RGB').resize((W,H),Image.LANCZOS)
        S.paste(im,(x,y))
        if r==0: d.line((x,y+eye,x+W,y+eye),fill='#2f9e7d',width=2)
S.save('/tmp/claude-0/s/472038201879/scratchpad/v5eye.jpg',quality=92)
