"""Compose reference and camera sheets from the PNGs produced by the renderer."""
from PIL import Image, ImageDraw, ImageFont, ImageOps
from pathlib import Path
import json
from functools import lru_cache

OUT=Path('out')
TMP=Path('.tmp')
REF=Path('ref')
ink='#1a3032'
fg='#213538'
muted='#536967'
line='#d5ded6'
mint='#a4d7bc'
paper='#ffffff'
soft='#f8f6f0'
green='#285744'

@lru_cache(maxsize=32)
def font(size,bold=False):
    weight='Bold' if bold else 'Regular'
    return ImageFont.truetype(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{weight}.ttc',size,index=0)

def label(board,x,y,s,size=30,color=fg,bold=False,anchor='lm'):
    d=ImageDraw.Draw(board)
    d.text((int(x),int(y)),s,font=font(size,bold),fill=color,anchor=anchor)

def board(w,h,title,desc,number):
    page=Image.new('RGB',(w,h),paper)
    d=ImageDraw.Draw(page)
    d.rectangle((0,0,w,159),fill=ink)
    d.rectangle((42,33,48,127),fill=mint)
    label(page,77,57,title,48,'white',True)
    label(page,78,116,desc,24,'#d8e8de')
    label(page,w-46,55,'喫茶 葉あかり   /   店員',30,mint,True,'rm')
    label(page,w-46,115,f'DM–001      /      V1      /      {number:02}',22,'#e7f1ea',False,'rm')
    return page

def tile(page,path,x,y,w,h,fill=None):
    with Image.open(path) as src:
        img=src.convert('RGBA')
        if fill:
            ImageDraw.Draw(page).rectangle((x,y,x+w-1,y+h-1),fill=fill)
        img=ImageOps.contain(img,(w,h),Image.Resampling.LANCZOS)
        page.paste(img,(x+(w-img.width)//2,y+(h-img.height)//2),mask=img)

def save(page,name):
    page.save(OUT/(name+'.jpg'),quality=95,subsampling=0,optimize=True)

def vertical():
    w=520;h=round(w*16/9)
    page=board(5*w+4*16+88,190+h+106,'ショートの画角','『傷を嫌って ２台分とめる男』より、店員の４つのせりふと配膳の動き。',1)
    for i,(name,n,caption) in enumerate([
        ('Window','10','あの、白線の上の黒いお車…'),
        ('Bow','12','先に停め直しをお願いします'),
        ('No','14','お取り置きは、できません'),
        ('Carry','17','両手で運ぶ'),
        ('Place','17','お待たせしました〜')]):
        x=44+(w+16)*i
        tile(page,TMP/f'scene_{name}.png',x,190,w,h)
        label(page,x,190+h+30,n+'   /   '+name,22,green,True)
        label(page,x,190+h+72,caption,30,fg,True)
    save(page,'scenes')

def views():
    page=board(2400,2020,'全身と顔の４方向','腕を下ろした立ち姿と、同じ向きの顔。Tポーズは別の画像で比較できます。',2)
    for i,(name,labeltext) in enumerate(zip(['front','oblique','side','back'],['正面','斜め前','横','後ろ'])):
        x=40+586*i
        tile(page,TMP/f'stand_{name}.png',x,195,562,1188,soft)
        label(page,x+281,1422,labeltext,34,fg,True,'mm')
        tile(page,OUT/f'face_{name}.png',x,1467,562,531)
    save(page,'views')

def references():
    page=board(2848,1778,'全身の原画と３Ｄ','各方向の左が生成した原画、右がVRMのTポーズ。足元をそろえて比較しています。',3)
    d=ImageDraw.Draw(page)
    for i,(name,caption) in enumerate(zip(['front','oblique','side','back'],['正面','斜め前','横','後ろ'])):
        x=42+(i%2)*1406
        y=194+(i//2)*790
        d.rectangle((x,y,x+1357,y+62),fill='#eef3ed')
        label(page,x+24,y+31,caption,29,green,True)
        label(page,x+344,y+30,'原画',26,muted,True,'mm')
        label(page,x+1020,y+30,'３Ｄ',26,muted,True,'mm')
        d.line((x+679,y+64,x+679,y+755),line,2)
        # Normalise solely by the drawn figure height and preserve the aspect.
        top,bottom={'front':(17,1237),'oblique':(17,1384),'side':(20,1516),'back':(15,1233)}[name]
        for j,path in enumerate([REF/f'{name}.png',OUT/f'{name}.png']):
            a=Image.open(path).convert('RGB')
            t,b=(top,bottom) if not j else (25,a.height-24)
            k=651/(b-t)
            img=a.resize((round(a.width*k),round(a.height*k)),Image.Resampling.LANCZOS)
            page.paste(img,(x+339+679*j-img.width//2,y+742-round(b*k)))
        d.line((x,y+754,x+1357,y+754),line,2)
    save(page,'comparison')
    face=board(2040,1485,'笑顔の原画と３Ｄ','分け目、目尻、口角と襟の形。右は正面から撮ったVRMです。',4)
    for i,(p,text) in enumerate([(REF/'face.png','原画'),(OUT/'portrait.png','３Ｄ')]):
        x=42+i*988
        tile(face,p,x,190,970,1202)
        label(face,x+485,1430,text,37,fg,True,'mm')
    save(face,'face_comparison')

def emotions():
    page=board(2348,2443,'表情と口の形','上２段は表情とまばたき。下２段は母音と目線です。左右は店員本人から見た向きです。',5)
    entries=[('smile','基本の笑顔'),('bow','お辞儀'),('troubled','こまり笑い'),('firm','きっぱり'),('smilingEyes','笑った目'),
             ('happy','うれしい'),('relaxed','穏やか'),('blink','まばたき'),('blinkLeft','左目を閉じる'),('blinkRight','右目を閉じる'),
             ('aa','あ'),('ih','い'),('ou','う'),('ee','え'),('oh','お'),
             ('lookLeft','左を見る'),('lookRight','右を見る'),('lookUp','上を見る'),('lookDown','下を見る'),('press','唇を合わせる')]
    for i,(name,title) in enumerate(entries):
        x=42+i%5*456
        y=192+i//5*560
        tile(page,TMP/f'ex_{name}.png',x,y,440,484)
        label(page,x+4,y+517,title,29,fg,True)
        label(page,x+433,y+517,'初期値' if name=='smile' else name,22,muted,False,'rm')
    save(page,'expressions')

def movement():
    page=board(2368,2540,'接客の動き','ひとつの動作を左から右へ。窓を示すしぐさや、笑顔のまま首を横に振る様子を確かめられます。',6)
    actions=[('Window','10   窓の外を示す',[.26,.9,1.35,2.31]),('Bow','12   お辞儀',[.52,1.31,1.79,2.33]),
             ('No','14   首を横に振る',[.15,.49,.84,1.18]),('Place','17   皿を置いて手を引く',[.21,1.13,1.65,2.41])]
    for row,(name,title,times) in enumerate(actions):
        y=180+row*584
        label(page,44,y+32,title,34,green,True)
        for j,t in enumerate(times):
            x=44+j*574
            label(page,x+552,y+32,f'{t:.2f} 秒',23,muted,False,'rm')
            tile(page,TMP/f'{name}{j}.png',x,y+74,558,487)
    save(page,'motion')
    page=board(2296,2132,'両手で運んで、テーブルへ','上は歩く姿と皿を持つ手。下は腰を落として皿を置き、両手を離すまでの流れです。',7)
    for i in range(4):
        tile(page,TMP/f'Carry{i}.png',40+i*288,191,276,536,soft)
    tile(page,OUT/'plate_close.png',1200,191,1056,536)
    for i in range(5):
        x=40+i*447
        tile(page,TMP/f'profile{i}.png',x,759,428,661,soft)
        label(page,x+214,1458,f'{[.2,.75,1.3,1.68,2.21][i]:.2f} 秒',25,muted,False,'mm')
    for i,text in enumerate(['皿を下ろす','着地','左右に離す','両手を引く']):
        x=40+i*556
        tile(page,TMP/f'rim{i}.png',x,1513,548,349)
        label(page,x+274,1905,text,29,fg,True,'mm')
    d=ImageDraw.Draw(page);d.line((45,1974,2251,1974),line,2)
    label(page,44,2040,'17　「お待たせしました〜」',40,green,True)
    label(page,2251,2040,'Carry   /   2.0 秒　　　 Place   /   2.5 秒',29,muted,False,'rm')
    save(page,'service')

def lineup():
    sizes=json.loads((OUT/'height.json').read_text())
    page=board(2420,2215,'水無瀬、店員、金森','３人のVRMを同じ床に置き、同じカメラで撮影。身長は靴底から髪の先までです。',8)
    tile(page,TMP/'lineup.png',0,160,2420,1900)
    for i,(k,title,v) in enumerate([('minase','水無瀬','V3'),('staff','喫茶 葉あかり の店員','V1'),('kanamori','金森','V1')]):
        x=1210+(i-1)*738
        label(page,x,2104,title,40,fg,True,'mm')
        label(page,x,2167,f'{v}    /    {sizes[k]["heightCm"]:.1f} cm',32,green,True,'mm')
    save(page,'lineup')

if __name__=='__main__':
    vertical()
    views()
    references()
    emotions()
    movement()
    lineup()
