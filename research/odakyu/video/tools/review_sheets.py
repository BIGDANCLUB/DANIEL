"""指定の比較用静止画を並べる。入力 PNG、参考画像とも変更しない。"""
from PIL import Image, ImageDraw, ImageFont, ImageOps
from review_v5 import OUT, ROOT, DEST, TL, REP

fontfile='C:/Windows/Fonts/NotoSansJP-VF.ttf'
def font(size,weight=700):
    f=ImageFont.truetype(fontfile,size)
    f.set_variation_by_axes([weight])
    return f

def still(t,archive=False):
    source=OUT/('stills_v4' if archive else 'stills')/f't_{t:07.2f}.png'
    return Image.open(source).convert('RGB')

def finish(page,name):
    page.save(DEST/(name+'.jpg'),quality=96,subsampling=0)

white='#f5f8ff'
mint='#b4f786'
paper='#0e1929'
blue='#b1c7db'
ref=ROOT/'retention'/'ref'
tabata=Image.open(ref/'ref_page_0004s.jpg').convert('RGB')
sky=tabata.crop((410,144,794,432))
overview=Image.open(ref/'ref_overview_150s.png').convert('RGB')

def compare(name,rows,full=False):
    w=560
    h=315 if full else 420
    strip=h+50
    page=Image.new('RGB',(3*w+64,62+len(rows)*strip),paper)
    dr=ImageDraw.Draw(page)
    for j,label in enumerate(('参考映像　田端・広域','第 4 版','第 5 版')):
        dr.text((16+(16+w)*j,6),label,fill=mint if j==2 else white,font=font(27,800))
    for i,(label,t,view) in enumerate(rows):
        y=52+strip*i
        dr.line((16,y,3*w+48,y),fill='#374861',width=1)
        dr.text((16,y+4),label+'　'+f'{t:.2f} 秒',fill=white,font=font(21))
        source=overview if view=='map' else tabata.crop((13,54,795,494)) if full else sky
        for j,im in enumerate([source,still(t,True),still(t)]):
            if j and not full:im=im.crop((0,65,1060,860))
            page.paste(ImageOps.fit(im,(w,h),method=Image.Resampling.LANCZOS),(16+(16+w)*j,y+39))
    finish(page,name)

def proof(name,shots,cols=3):
    w,h=576,324
    count=(len(shots)+cols-1)//cols
    sheet=Image.new('RGB',((w+10)*cols+10,(h+52)*count+10),paper)
    dr=ImageDraw.Draw(sheet)
    for i,(label,t) in enumerate(shots):
        x,y=10+i%cols*(w+10),i//cols*(h+52)
        dr.text((x,y+7),f'{t:06.2f}    '+label,font=font(20),fill=blue)
        sheet.paste(still(t).resize((w,h),Image.Resampling.LANCZOS),(x,y+43))
    finish(sheet,name)

if __name__=='__main__':
    compare('compare_1',[('大崎',101.4,''),('大崎　ThinkPark Tower',108,''),
        ('秋葉原',132.3,''),('日暮里',180.4,''),('品川',235.84,'')])
    compare('compare_2',[('新大久保',400.3,''),('東京　丸の内駅舎',431,''),
        ('大塚',501.95,''),('有楽町',587.38,''),('渋谷',613,'')])
    compare('compare_3',[('前半　増減率の表',57.05,'map'),('後半　中立の柱',329.41,'map'),
        ('大崎への降下',62.60,'map'),('渋谷　乗り換えの断面',636.84,''),
        ('総括　広域',900,'map'),('最後のカード',913.73,'map')],True)
    pairs=[]
    for scene,t in zip(TL['scenes'],REP,strict=True):
        assert scene['start']<=t<scene['end'],scene['id']
        pairs.append((scene['id'],t))
    pairs.insert(pairs.index(('p2_shibuya',636.84)),('p2_shibuya　駅前',613))
    for j in range(3):
        proof(f'scenes_{j+1}',pairs[9*j:9*(j+1)])
    page=Image.new('RGB',(1738,1461),paper)
    draw=ImageDraw.Draw(page)
    for i,(station,t) in enumerate(zip(['大崎','秋葉原','日暮里','品川','新大久保','東京','大塚','有楽町','渋谷'],
            [108,132.3,180.4,235.84,400.3,431,501.95,587.38,613])):
        x=14+i%3*574
        y=6+i//3*483
        draw.text((x,y),station,font=font(26,800),fill=white)
        draw.text((x+556,y+3),f'{t:.2f} 秒',anchor='ra',font=font(21),fill=blue)
        tile=still(t).crop((0,65,1060,860)).resize((560,420),Image.Resampling.LANCZOS)
        page.paste(tile,(x,y+43))
    finish(page,'check')
    proof('flight',[(label,t) for label,times in [('大崎　降下',[61,62,62.5,63,64,65]),
        ('大崎　上昇',[112,113.03,113.66,114,114.95,115.46])] for t in times])
    proof('reveal',[(label,t) for label,times in [('第 2 位から第 1 位へ',[821.56,822.58,823.63,823.65,823.66,824.20]),
        ('大崎',[825,826.60,832]),('最後のカード',[901.66,910,913.73])] for t in times])
