from PIL import Image, ImageDraw, ImageFont
import glob,sys
fp=[f for f in glob.glob('/usr/share/fonts/**/*',recursive=True) if 'CJK' in f and 'Bold' in f][0]
F=lambda s:ImageFont.truetype(fp,s)
names=['今の版','① 目を3mmずつ寄せる','② 4.5mmずつ＋口を少し上げる']
def board(rows,out,ref):
    c=3+bool(ref); S=Image.new('RGB',(c*570+10,90+650*len(rows)),'#f7f5f0'); d=ImageDraw.Draw(S)
    if ref:
        d.text((16,26),'動画の水無瀬',font=F(34),fill='#1f2438')
        for i,(n,box) in enumerate(ref):
            a=Image.open('../../../art/minase_ref/frames/'+n+'.jpg').convert('RGB'); k=a.height/900
            S.paste(a.crop([int(v*k) for v in box]).resize((560,640)),(10,90+650*i))
    for i in range(3):
        x=10+(i+bool(ref))*570; d.text((x+6,26),names[i],font=F(34),fill='#1f2438')
        for j,r in enumerate(rows): S.paste(Image.open(f'.tmp/g{i}_{r}.jpg'),(x,90+650*j))
    S.save(out,quality=92)
P='/home/user/DANIEL/shorts/release/preview/'
board(['face','three'],P+'minase_v6_gather_face.jpg',[('m6_17',(140,40,508,460)),('m3_20',(0,60,525,660))])
board(['smile','worried','scream','side','blink'],P+'minase_v6_gather_expr.jpg',None)
