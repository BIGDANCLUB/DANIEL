"""完成した二つの MP4 の先頭を 0 として、同一フレームを並べる。"""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

out=Path('/home/user/out/drive_manner')
frames=[7,44,80,118,187]
labels=['白線の上','注意する人','運転席の男','車の正面','２つの駐車枠']
font_path=Path(__file__).resolve().parents[1]/'fonts/MPLUSRounded1c-ExtraBold.ttf'
def font(size):
    return ImageFont.truetype(str(font_path),size)

def extract(mode):
    path=out/f'test_{mode}.mp4'
    condition='+'.join(f'eq(n,{i})' for i in frames)
    data=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),
        '-vf',f"select='{condition}',scale=432:768:flags=lanczos",
        '-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'])
    n=432*768*3
    assert len(data)==len(frames)*n
    return [Image.frombytes('RGB',(432,768),data[i:i+n]) for i in range(0,len(data),n)]

sheet=Image.new('RGB',(2312,1916),'#121822')
draw=ImageDraw.Draw(sheet)
draw.text((44,23),'傷を嫌って２台分とめる男',font=font(54),fill='white')
draw.text((2268,46),'同じコマで見比べる　／　30 fps',font=font(31),fill='#c1ccdc',anchor='ra')
for i,(num,label) in enumerate(zip(frames,labels)):
    x=44+448*i
    draw.text((x,111),label,font=font(26),fill='#e5ebf4')
    draw.text((x+432,112),f'{num/30:.2f} 秒  #{num:03}',font=font(22),fill='#afbdce',anchor='ra')
for mode,y,color,caption in [('A',220,'#ffdb46','前回のイラスト　／　旧主人公'),('C',1070,'#67ebcb','今回の３Ｄ　／　水無瀬')]:
    draw.rounded_rectangle((44,y-57,112,y-12),radius=9,fill=color)
    draw.text((78,y-35),mode,font=font(35),fill='#101620',anchor='mm')
    draw.text((131,y-59),caption,font=font(34),fill=color)
    for i,shot in enumerate(extract(mode)):
        sheet.paste(shot,(44+448*i,y))
draw.text((44,1855),'共通の冒頭 6.4 秒から抜粋。Ｃの続きでは、水無瀬が待っている車を示し、その運転席から駐車場が見えます。',font=font(27),fill='#d6deeb')
sheet.save(out/'comparison2.jpg',quality=95,subsampling=0)
