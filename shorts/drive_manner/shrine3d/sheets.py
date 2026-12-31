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
    for key in labels:
        Path(f'.tmp/view{key}.jpg').unlink()


sheet('overview','初詣　／　臨時駐車場に停めっぱなしの男　　v2',{
    0:'元日　開いた木戸と初詣ののぼり',1:'砂利の広場　白いひもと杭で区切った駐車枠',
    2:'閉門　中央の奥が車の位置',3:'広場から見た門と石だたみの先の道路',
    4:'入口の大看板　幅 4.2 m × 高さ 3.0 m',5:'夕方　砂利に残るほうき目',
    6:'温泉街　湯けむりと石だたみ',7:'参道　鳥居の向こうに社殿'},704,2)
sheet('details','小物と門の動き　／　撮影用の補足',{
    9:'門を半分開いたところ',8:'看板の裏面',10:'社殿と石どうろう',
    11:'枝のスズメ',12:'ござ',13:'竹ぼうき',14:'旅行かばん',15:'紙ぶくろ A',
    16:'紙ぶくろ B',17:'メガホン',18:'温泉まんじゅう',19:'竹垣と木戸の札'},368,3)
