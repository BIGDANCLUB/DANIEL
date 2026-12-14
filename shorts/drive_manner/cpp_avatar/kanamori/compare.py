"""Lay out reference art beside actual renders of the exported GLB and VRM."""
from functools import lru_cache
from pathlib import Path
import json
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

OUT = Path('out')
TMP = Path('.tmp')
REF = Path('../../art/kanamori3d')
INK = '#241f29'
MUTED = '#625965'
RUBY = '#a4213d'
GOLD = '#c6974e'
LINE = '#ded9de'
MARGIN = 64


@lru_cache(None)
def font(size, weight='Regular'):
    return ImageFont.truetype(f'/usr/share/fonts/opentype/noto/NotoSansCJK-{weight}.ttc',size,index=0)


def label(draw, xy, caption, size, color=INK, anchor='mm', weight='Regular'):
    draw.text(xy,caption,font=font(size,weight),fill=color,anchor=anchor)


def page(w, h, title, note):
    im = Image.new('RGB',(w,h),'white')
    d = ImageDraw.Draw(im)
    d.rectangle((MARGIN,49,MARGIN+11,119),fill=RUBY)
    d.rectangle((MARGIN,49,MARGIN+11,60),fill=GOLD)
    label(d,(MARGIN+37,81),title,56,INK,'lm','Bold')
    label(d,(w-MARGIN,88),note,32,MUTED,'rm','Medium')
    d.line((MARGIN,158,w-MARGIN,158),LINE,3)
    return im,d


def place(im, path, x, y, w, h, crop=None):
    with Image.open(path) as source:
        area = source.crop(crop) if crop else source
        img = ImageOps.contain(area.convert('RGB'),(w,h),Image.Resampling.LANCZOS)
        im.paste(img,(x+(w-img.width)//2,y+(h-img.height)//2))


def save(im, name):
    im.save(OUT/name,quality=94,subsampling=0)
    print(name,*im.size)


def compare():
    # Front, three-quarter, profile, back. The supplied profile omits arms.
    views = [('正面','front','front','front',(520,0,728,225)),
             ('斜め','angle','three_quarter','oblique',(449,0,675,240)),
             ('横','side','side_no_arms','side',(294,0,592,320)),
             ('後ろ','back','back','back',(521,0,729,225))]
    w,h=3600,2710
    im,d=page(w,h,'金森　原画と立体の比較','各組の左が原画、右が GLB。横向きは原画に合わせて腕を非表示にしています。')
    span=(w-2*MARGIN)//4
    for i,(name,ref,full,face,crop) in enumerate(views):
        x=MARGIN+span*i
        place(im,REF/(ref+'.png'),x+6,190,span//2-12,457,crop)
        place(im,OUT/('face_'+face+'.png'),x+span//2+6,190,span//2-12,457)
        label(d,(x+span//2,681),name,34,RUBY,weight='Bold')
        if i:
            d.line((x,195,x,689),LINE,2)
    d.line((MARGIN,729,w-MARGIN,729),LINE,3)
    for i,k in enumerate((0,1,3,2)):
        name,ref,full,_,_=views[k]
        x=MARGIN+2*span*(i%2)
        y=758+964*(i//2)
        if i%2:
            d.line((x,y,x,y+909),LINE,3)
        for j,(path,kind) in enumerate([(REF/(ref+'.png'),'原画'),(OUT/(full+'.png'),'GLB')]):
            place(im,path,x+10+j*span,y,span-20,858)
            label(d,(x+span//2+j*span,y+899),name+'　'+kind,35,RUBY if j else MUTED,weight='Medium')
    d.line((MARGIN,1698,w-MARGIN,1698),LINE,2)
    save(im,'comparison.jpg')


def expressions(version):
    # This order is shared by the GLB and the VRM runs of render.cjs.
    captions=[
        ('にやにや','基本'),('見下した笑い','happy'),('おどろき','surprised'),
        ('しょんぼり','sad'),('怒り','angry'),('口を閉じる','relaxed'),
        ('まばたき','blink'),('左目を閉じる','blinkLeft'),('右目を閉じる','blinkRight'),
        ('あ','aa'),('い','ih'),('う','ou'),('え','ee'),('お','oh'),
        ('左を見る','lookLeft'),('右を見る','lookRight'),('上を見る','lookUp'),('下を見る','lookDown')]
    w=3128
    note='基本のにやにやと17種類の操作。左右は本人から見た方向です。'
    im,d=page(w,2055,'金森　表情と目線',version.upper()+'　'+note)
    for n,i in enumerate((0,1,2,3,4,5,9,10,11,12,13,6,14,15,16,17,7,8)):
        x=MARGIN+n%6*500
        y=190+n//6*622
        place(im,TMP/f'{version}{i}.png',x+8,y,484,472)
        title,key=captions[i]
        label(d,(x+250,y+509),title,38,INK,weight='Bold')
        if version=='glb' and i==6:
            key='blinkLeft + blinkRight'
        label(d,(x+250,y+556),key,29,RUBY,weight='Medium')
        if n%6:
            d.line((x,y+5,x,y+567),LINE,2)
    for i in range(2):
        y=782+i*622
        d.line((MARGIN,y,w-MARGIN,y),LINE,2)
    save(im,'expressions.jpg')

    im,d=page(2504,1780,'金森　眉・目・口の比較','上段が表情原画、下段が '+version.upper()+' の顔です。')
    for i,(name,k) in enumerate([('face',1),('surprise',2),('sad',3)]):
        x=MARGIN+i*792
        place(im,REF/(name+'.png'),x+24,171,744,744)
        place(im,TMP/f'{version}{k}.png',x+24,931,744,710,(86,140,598,629))
        label(d,(x+396,1695),captions[k][0],43,RUBY,weight='Bold')
        if i:
            d.line((x,196,x,1720),LINE,2)
    save(im,'expression_comparison.jpg')


def poses():
    items=[('drive','ハンドルを握る'),('window','窓から顔を出す'),('one','人さし指を立てる'),
           ('point','指をさす'),('recline','ふんぞり返る'),('down','肩を落とす')]
    w=2828
    im,d=page(w,2600,'金森　動画用の姿勢','VRM 1.0　座席・ハンドル・窓枠は位置を確かめるための見本です。')
    for i,(key,title) in enumerate(items):
        x=MARGIN+900*(i%3)
        y=183+1200*(i//3)
        place(im,OUT/'poses'/(key+'.png'),x+6,y,888,1066)
        label(d,(x+450,y+1094),title,44,INK,weight='Bold')
        label(d,(x+450,y+1149),key,32,RUBY,weight='Medium')
        if i%3:
            d.line((x,y+24,x,y+1157),LINE,2)
    d.line((MARGIN,1363,w-MARGIN,1363),LINE,2)
    save(im,'poses.jpg')
    zoom=[('grip','両手の握り'),('window_close','窓と腕の位置'),
          ('one_close','立てた人さし指'),('point_close','指さしと親指')]
    im,d=page(2508,2620,'金森　手元の確認','VRM 1.0　動画用の姿勢を別の角度から拡大')
    for i,(key,title) in enumerate(zoom):
        x=MARGIN+1190*(i%2)
        y=196+1205*(i//2)
        place(im,OUT/'poses'/(key+'.png'),x+14,y,1162,1070)
        label(d,(x+595,y+1130),title,42,RUBY,weight='Bold')
        if i%2:
            d.line((x,y+22,x,y+1150),LINE,2)
    d.line((MARGIN,1381,2508-MARGIN,1381),LINE,3)
    save(im,'pose_details.jpg')


def lineup():
    v=json.loads((OUT/'height.json').read_text())
    diff=v['differenceCentimetres']
    note=f'髪と靴を含む高さ　身長差は約 {diff:.1f} cm'
    im,d=page(2514,2928,'水無瀬 v2 と 金森 v1',note)
    x,y=220,176
    # The two avatars were rendered together. No fitting or independent scaling.
    with Image.open(TMP/'lineup.png') as source:
        assert source.size==(2210,2600)
        im.paste(source,(x,y))
    base=y+2542
    d.line((166,base,2450,base),'#b6aeb6',2)
    d.line((166,base-2448,166,base),'#ada2ab',3)
    label(d,(143,base-2508),'cm',30,MUTED,'rm','Medium')
    for cm in range(0,181,5):
        py=round(base-cm*13.6)
        main=cm%20==0
        length=54 if main else (35 if cm%10==0 else 19)
        d.line((166,py,166+length,py),RUBY if main else '#bbb2bc',4 if main else 2)
        if main:
            label(d,(145,py),str(cm),33,MUTED,'rm','Medium')
    for cx,name,height in [(537,'水無瀬 v2',v['minaseMetres']),(1607,'金森 v1',v['kanamoriMetres'])]:
        label(d,(x+cx,2797),name,48,INK,weight='Bold')
        label(d,(x+cx,2863),f'約 {height*100:.1f} cm',40,RUBY,weight='Medium')
    save(im,'minase_v2_comparison.png')


if __name__=='__main__':
    if sys.argv[1:]==['vrm']:
        expressions('vrm')
        poses()
        lineup()
    elif not sys.argv[1:]:
        compare()
        expressions('glb')
    else:
        raise SystemExit('Usage: python3 compare.py [vrm]')
