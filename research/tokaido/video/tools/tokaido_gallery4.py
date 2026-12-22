"""今回撮影した静止画だけで、比較と遠景の一覧を作る。"""
from review_tokaido import *
from PIL import Image,ImageDraw,ImageFont
WEST={'茅ケ崎':376.65,'平塚':382.76,'大磯':387.30,'二宮':426.53,'国府津':433.59,
      '鴨宮':412.50,'小田原':398.77,'早川':866.05,'根府川':47.83,'真鶴':931.38,'湯河原':948.24}
def make():
    out=DEST
    shots=read('shots.json')
    report=read('verify.json')['cities']
    capture=read('capture.json')
    source=out/'full'
    face=ImageFont.truetype('C:/Windows/Fonts/meiryob.ttc',24)
    def path(t):
        assert t in capture['times']
        file=f't_{t:07.2f}.png'
        assert (source/file).is_file()
        return file
    def gallery(items,filename,w=720,cols=2,city=False):
        h=round(w*(870/1100 if city else 9/16))
        height=h+49
        canvas=Image.new('RGB',(w*cols,height*((len(items)+cols-1)//cols)),(9,26,41))
        draw=ImageDraw.Draw(canvas)
        for i,(title,f) in enumerate(items):
            x=i%cols*w;y=i//cols*height
            draw.text((x+14,y+6),title,font=face,fill=(169,232,216) if i%2 else (241,244,246))
            with Image.open(f) as a:
                if city:a=a.crop((0,0,1100,870))
                canvas.paste(a.resize((w,h),Image.Resampling.LANCZOS),(x,y+49))
        canvas.save(out/filename,quality=94,subsampling=0)
    pairs=[]
    for name,t in WEST.items():
        stat=report[name]['stats'];file=path(t)
        pairs.extend([(f"{name}　{t:.2f} 秒　追加前　{stat['osm']:,} 棟",out/'before'/file),
                      (f"追加後　{stat['buildings']:,} 棟　地理院から {stat['gsi']:,} 棟",source/file)])
    gallery(pairs,'before_after.jpg',690,2,True)
    def at(index):
        shot=shots[index-1]
        t=round((shot['start']+shot['end'])/2,2)
        return (f"{index:03d}　{shot.get('station','路線図')}　{shot['id']}　{t:.2f} 秒",source/path(t))
    far=[4,57,61,63,66,69,71,73,90,111,112,114]
    gallery(list(map(at,far)),'distant.jpg',620,3,True)
    gallery([at(i+1) for i,q in enumerate(shots) if not q.get('station')],'maps_mid.jpg',640,3)
    gallery([at(i+1) for i,q in enumerate(shots) if q.get('station') in WEST],'west.jpg',596,3)
    assert all((source/path(t)).read_bytes()==(OUT/'stills'/path(t)).read_bytes() for t in capture['times'])
    print('比較',len(pairs)//2,'遠景',len(far),'原寸',len(capture['times']))
if __name__=='__main__':make()
