"""第6版。既設のローカル Chrome、render.py と同一の画面で測る。"""
import csv
import hashlib
import json
import sys
import time
from pathlib import Path
import numpy as np
from review_v5 import OUT, ROOT, TL, chrome

DEST = OUT/'review8'
DEST.mkdir(exist_ok=True)
def save(name,value):
    (DEST/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf8')
def table(name,records):
    with (DEST/name).open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f).writerows(records)

def inspect(mode,c):
    data=c.eval((ROOT/'tools'/f'review_{mode}.js').read_text(encoding='utf8'))
    save(mode+'.json',data)
    if mode=='layout':
        print('投影',data['total'],len(data['result']))
        for key,q in data['issues'].items():print(key,q['n'],round(q['first'],3),round(q['last'],3))
    else:
        print(data['errors'],data['frames'],data['pages'])

def sweep(c):
    times=[i/2 for i in range(int(TL['duration']*2)+1)]+[TL['duration']]
    start=time.perf_counter()
    for j in range(0,len(times),100):
        part=times[j:j+100]
        result=c.eval("""(async()=>{
          for(const t of """+json.dumps(part)+""")await renderAt(t);
          const gl=reviewFrame.renderer.getContext();
          gl.finish();
          return [window.__error,gl.getError(),gl.isContextLost()];
        })()""")
        assert result==[None,0,False],(part[0],result)
        print('renderAt',part[-1],round(time.perf_counter()-start,1),flush=True)
    save('sweep.json',dict(times=times,frames=len(times),errors=0,seconds=time.perf_counter()-start))

def seek(c):
    times=[0,5.77,23.8,28.1,60,82.9,99.7,129,151,185,220,229,265,332,366,413,
           427.47,485,519,539,584,605,687,694,701,709,715,719.37,719.38,726,743,767,804.641]
    def sha(t):return hashlib.sha256(c.shot(t,'png')).hexdigest()
    forward={t:sha(t) for t in times}
    rows=[[t,forward[t],sha(t)] for t in reversed(times)]
    table('seek.csv',[['秒','順方向SHA256','逆方向SHA256','一致']]+[[t,a,b,a==b] for t,a,b in reversed(rows)])
    print('順逆',len(rows),'不一致',[t for t,a,b in rows if a!=b],flush=True)

def motion():
    from review_motion import motion as measure
    frames=[]
    summary=[]
    for a,b in [(0,20),(711.375,727.375)]:
        f,s=measure(a,b)
        frames+=f
        summary+=s
        print(*s[0])
    table('motion.csv',[['始点','終点','コマ','範囲','差平均','差P95','差最大','最大時刻','全画面静止回数','末尾60回の変化回数','最終変化画素','単発反転画素の合計','単発反転率(%)']]+summary)
    table('motion_frames.csv',[['始点','秒','範囲','全画面の差','範囲内の差','変化画素','直前のコマの単発反転画素','範囲の画素数']]+frames)

def film():
    """試写の MP4 自体から、カットの両側と移動中の絵を抜き出す。"""
    import cv2
    from PIL import Image,ImageDraw,ImageFont
    picks=[(0,20,[0,154,346,347,471,638,639,754,944,1033,1034,1199]),
           (711.375,727.375,[0,208,355,356,479,480,521,578,645,749,857,959])]
    w,h=480,270
    page=Image.new('RGB',(4*(w+10)+10,6*(h+42)+10),'#0e1929')
    draw=ImageDraw.Draw(page)
    font=ImageFont.truetype('C:/Windows/Fonts/NotoSansJP-VF.ttf',20)
    for row,(a,b,frames) in enumerate(picks):
        v=cv2.VideoCapture(str(OUT/'parts'/f'range_{a:07.2f}_{b:07.2f}.mp4'))
        for i in range(frames[-1]+1):
            assert v.grab()
            if i not in frames:continue
            ok,bgr=v.retrieve()
            assert ok
            j=frames.index(i)
            x=10+(w+10)*(j%4)
            y=4+(row*3+j//4)*(h+42)
            draw.text((x,y),f'{a+i/TL["fps"]:07.3f} 秒　試写 {row+1}　#{i:04}',font=font,fill='#b4f786')
            page.paste(Image.fromarray(cv2.cvtColor(cv2.resize(bgr,(w,h),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB)),(x,y+35))
        v.release()
    page.save(DEST/'motion.jpg',quality=95,subsampling=0)

if __name__=='__main__':
    import runpy,review_v5
    review_v5.DEST=DEST
    modes=sys.argv[1:]
    if 'motion' in modes:motion()
    if 'film' in modes:film()
    if 'cuts' in modes:runpy.run_path(str(ROOT/'tools'/'review_cuts.py'),run_name='__main__')
    if set(modes)-{'cuts','motion','film'}:
        with chrome() as c:
            for mode in modes:
                if mode=='sweep':sweep(c)
                if mode=='seek':seek(c)
                if mode in ('layout','text'):inspect(mode,c)
