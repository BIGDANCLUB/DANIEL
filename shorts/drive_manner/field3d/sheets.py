"""Render the GLB in one WebGL canvas, then lay out the contact sheets."""
import json, subprocess, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

os.chdir(Path(__file__).resolve().parent)
def font(size):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', size, index=0)

def sheet(file, title, labels, width, cols):
    subprocess.run(['node','probe.cjs',json.dumps(dict(ids=list(labels),w=width))],check=True)
    margin, top, h = 18, 66, width*5//8
    pitch = h+52
    canvas=Image.new('RGB',(margin+(width+margin)*cols, top+pitch*(len(labels)//cols)), '#172331')
    d=ImageDraw.Draw(canvas)
    d.text((margin,top//2),'DM-023',font=font(24),anchor='lm',fill='#ffcc53')
    d.text((135,top//2),title,font=font(24),anchor='lm',fill='white')
    for i,(key,label) in enumerate(labels.items()):
        x,y=margin+(i%cols)*(width+margin),top+i//cols*pitch
        with Image.open(f'.tmp/view{key}.jpg') as frame:
            canvas.paste(frame,(x,y))
        d.text((x,y+h+20),f'{i+1:02}',font=font(17),anchor='lm',fill='#ffcc53')
        d.text((x+36,y+h+20),label,font=font(18),anchor='lm',fill='#f2f2ed')
    canvas.save('out/'+file+'.jpg',quality=94,subsampling=0)

sheet('overview','臨時駐車場に 停めっぱなしの男　／　初詣の畑',{
    0:'元日　入口と鳥居',1:'臨時駐車場　白いひもと杭',
    2:'上空　残された一台分',3:'耕した畑　うねと土のかたまり',
    5:'畑側から見た看板',6:'農道　トラクター',
    7:'温泉街　湯けむりと石だたみ',4:'最後の場面　道までならした土'},640,2)
sheet('angles','畑を囲む8方向　／　カメラの位置',{
    23:'+Z　入口側',24:'+X・+Z',25:'+X　用水路側',26:'+X・−Z',
    27:'−Z　鳥居側',28:'−X・−Z',29:'−X　農家側',30:'−X・+Z'},480,2)
sheet('details','小物と衣装　／　持ち手と形の確認',{
    12:'旅行かばん',13:'紙ぶくろ A',14:'紙ぶくろ B',15:'くわ',
    16:'メガホン',17:'手ぬぐい',18:'左の長ぐつ',19:'右の長ぐつ',
    20:'湯のみ',21:'みかん',22:'温泉まんじゅう',9:'畑の縁の寄り'},400,3)
