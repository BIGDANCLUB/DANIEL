"""試写の隣接コマを追い、移動量が変わった箇所・輝度変化のピーク前後を一覧化する。"""
from review_tokaido import *
from PIL import Image,ImageFont,ImageDraw
cv2.setNumThreads(2)

def process(j):
    a,b=RANGES[j]
    n=round((b-a)*fps)
    path=DEST/'parts'/f'range_{a:07.2f}_{b:07.2f}.mp4'
    film=cv2.VideoCapture(str(path))
    assert film.isOpened() and int(film.get(cv2.CAP_PROP_FRAME_COUNT))==n
    cuts={int(np.ceil((q['start']-a)*fps-1e-8)) for q in read('shots.json') if a<q['start']<b}
    # 計測窓は本文パネルや字幕を外した街の中央。カードは右上の地図。
    region=(1152,18,1890,390) if j==4 else (44,302,1044,752)
    x,y,r,s=region
    yy,xx=np.mgrid[12:(s-y)//2-12:20,12:(r-x)//2-12:20].astype('f')
    seed=np.stack((xx,yy),-1).reshape(-1,1,2)
    prev=None;old=None;changes=[];speeds=[];still=[]
    for i in range(n):
        ok,frame=film.read()
        assert ok,(path,i)
        current=cv2.cvtColor(cv2.resize(frame[y:s,x:r],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
        if not i or i in cuts:
            prev=current;old=None
            continue
        if np.array_equal(prev,current):still.append(i)
        moved,good,error=cv2.calcOpticalFlowPyrLK(prev,current,seed,None,winSize=(15,15),maxLevel=3,
                criteria=(cv2.TERM_CRITERIA_COUNT|cv2.TERM_CRITERIA_EPS,13,.025))
        ok=good[:,0].astype(bool)
        delta=2*(moved-seed)[:,0,:]
        if np.any(ok):speeds.append(np.median(np.linalg.norm(delta[ok],axis=1)))
        if old is not None:
            d,valid=old
            joint=valid&ok
            if joint.sum()>=len(seed)*.25:
                # 同じ画面内の測定位置で、前後の移動ベクトルの差を原寸画素で集計。
                changes.append((i-1,float(np.median(np.linalg.norm((delta-d)[joint],axis=1)))))
        old=delta,ok
        prev=current
    film.release()
    peak=max(changes,key=lambda row:row[1])
    q=lambda v:np.percentile(v,[50,95,99,100]).round(5).tolist()
    result=dict(path=path.name,frames=n,speedCount=len(speeds),centers=len(changes),sites=len(seed),
                speed=q(speeds),change=q([x for i,x in changes]),peak=round(a+peak[0]/fps,5),still=still)
    save(f'cadence_{j+1}.json',result)
    print(result,flush=True)

def gallery():
    rows=[read(f'cadence_{j+1}.json') for j in range(5)]
    motion=read('motion.json')
    labels=['冒頭','前半の西側','後半の西側と湯河原','順位発表','最後のカード']
    directory=DEST/'peaks'
    directory.mkdir(exist_ok=True)
    font=ImageFont.truetype('C:/Windows/Fonts/meiryob.ttc',24)
    sheet=[]
    for j,(v,m) in enumerate(zip(rows,motion)):
        path=DEST/'parts'/m['path']
        assert path.name==v['path'] and (DEST/f'cadence_{j+1}.json').stat().st_mtime>=path.stat().st_mtime
        video=cv2.VideoCapture(str(path))
        a,b=RANGES[j]
        grid=Image.new('RGB',(3*628,4*392),(9,26,41))
        g=ImageDraw.Draw(grid)
        for i,(title,t) in enumerate([('隣接コマ差',m['shotMaxTime']),('移動量の変化',v['peak']),
                                      ('明滅した小領域の割合',m['peakFlashTime']),('平均輝度の二階差',m['maxPulseTime'])]):
            index=max(1,min(v['frames']-2,round((t-a)*fps)))
            y=i*392
            g.text((12,y+3),f"{labels[j]}　{title}が最大のコマとその前後　中央は {a+index/fps:.4f} 秒",font=font,fill=(231,244,247))
            video.set(cv2.CAP_PROP_POS_FRAMES,index-1)
            for k in range(3):
                ok,frame=video.read()
                assert ok
                pic=Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))
                grid.paste(pic.resize((628,353),Image.Resampling.LANCZOS),(628*k,y+38))
        video.release()
        grid.save(directory/f'{j+1}.jpg',quality=93,subsampling=0)
        sheet.append(np.asarray(grid.resize((942,784),Image.Resampling.LANCZOS)))
    save('cadence.json',rows)
    Image.fromarray(np.vstack(sheet)).save(DEST/'peaks.jpg',quality=91,subsampling=0)
if __name__=='__main__':
    for arg in sys.argv[1:] or ['1','2','3','4','5','gallery']:
        if arg=='gallery':gallery()
        else:process(int(arg)-1)
