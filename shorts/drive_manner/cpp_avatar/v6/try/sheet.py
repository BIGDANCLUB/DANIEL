from PIL import Image, ImageDraw, ImageFont
import glob
fp=[f for f in glob.glob('/usr/share/fonts/**/*',recursive=True) if 'CJK' in f and 'Bold' in f][0]
names={'A':'A　v5・目の高さだけ動画に','B':'B　A＋顔と目を少し調整','C':'C　作りかけの新しい顔'}
def board(rows,out):
    hs=[Image.open(f'.tmp/A_{r}.jpg').height for r in rows]
    S=Image.new('RGB',(3*570+10,90+sum(h+10 for h in hs)),'#f7f5f0'); d=ImageDraw.Draw(S)
    for i,k in enumerate('ABC'):
        x=10+i*570; d.text((x+6,24),names[k],font=ImageFont.truetype(fp,36),fill='#1f2438'); y=90
        for r,h in zip(rows,hs): S.paste(Image.open(f'.tmp/{k}_{r}.jpg'),(x,y)); y+=h+10
    S.save(out,quality=91)
P='/home/user/DANIEL/shorts/release/preview/'
board(['face','bust','slant'],P+'minase_heads_abc_face.jpg'); board(['full','drive'],P+'minase_heads_abc_body.jpg')
