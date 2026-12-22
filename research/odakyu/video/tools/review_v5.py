"""指定の描画環境で光とシークを検査。比較には v4 の同時刻の PNG だけを使う。"""
import csv
import json
import sys
import time
from contextlib import contextmanager
import numpy as np
from render import Chrome, serve, OUT, ROOT

DEST=OUT/'review7'
DEST.mkdir(exist_ok=True)
TL=json.loads((OUT/'timeline.json').read_text(encoding='utf8'))
REP=[2.76,28.29,44,57.05,101.4,132.3,180.4,235.84,264.78,288.79,319.49,329.41,370.43,400.3,451.5,488.25,501.95,551.7,587.38,636.84,675.32,687.46,745.79,832,873,913.73]
TEST=REP+[10,16,61,62,62.5,63,65,108,119,150,194,228,259,286,339,346,431,461,505,576,613,645,667,780,785.21,795,805,811,818,823.63,825,903,910]
METRICS=['P2','P10','P50','P98','P99.5','σ','平均S']
HEAD=['秒','場面','行','差し込み','駅','表示','画素数']
def write(name,columns,rows):
    with (DEST/name).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(columns)
        w.writerows(rows)

@contextmanager
def chrome():
    c=Chrome(TL['width'],TL['height'])
    try:
        c.open(serve()+'?review')
        c.eval((ROOT/'tools'/'review_v5.js').read_text(encoding='utf8'))
        yield c
    finally:
        c.close()

def stats(samples):
    arr=np.array([r[7:] for r in samples]).sum(axis=0)
    h=arr[:256].cumsum()
    n=h[-1]
    s,v,sat,black=arr[-4:]
    p=h.searchsorted(np.array([.02,.1,.5,.98,.995])*n)
    sd=np.sqrt(max(0,v/n-(s/n)**2))
    m=[*p,round(sd,2),round(sat/n,2)]
    lim=[(0,22),(28,55),(95,145),(232,255),(0,252),(52,255),(48,255)]
    fail=' '.join(k for k,x,(a,b) in zip(METRICS,m,lim) if not a<=x<=b)
    return [*m,round(black/n*100,3),fail]

def light(c,test=False):
    times=set(TEST)
    if not test:
        times.update(np.arange(0,TL['duration'],2.0))
        times.update([5.77,62.6,70,82,84,86,112,113.03,113.66,114.95,115.46,119.6,
                      211,223.73,240,389,414,444.46,468,603,603.29,641,652,653.63,
                      821.56,822.58,823.65,823.66,824.2,826.6,898,899.07,901.66,913.7])
        for s in TL['scenes']:
            times.add(s['start'])
            for l in s['lines']:
                times.add(l['start'])
                times.add(round((l['start']+l['end'])/2,4))
            if s['kind']=='station':
                end=s['end'] if s['id']!='p2_otsuka' else s['lines'][-1]['start']
                times.update(round(s['start']+x,4) for x in [1.5,2,2.5,3,4.5])
                times.update(round(end-x,4) for x in [1.25,1.75,2.25,3.85])
        times.add(TL['duration'])
    samples=[]
    start=time.perf_counter()
    for t in sorted(times):
        r=c.eval(f'sampleLight({t})')
        samples.append(r)
        if test: print(t,r[1],r[5],*stats([r]),flush=True)
        if len(samples)%100==0:print(len(samples),round(time.perf_counter()-start,1),flush=True)
    keys=METRICS+['RGB0(%)','範囲外']
    write('test.csv' if test else 'light.csv',HEAD+keys,[r[:7]+stats([r]) for r in samples])
    if test:return
    for details,name in [(False,'scene'),(True,'view')]:
        groups={}
        for r in samples:
            k=(r[1],r[3],r[4],r[5]) if details else (r[1],)
            groups.setdefault(k,[]).append(r)
        rows=[[*k,len(v),sum(r[6] for r in v),*stats(v)] for k,v in groups.items()]
        write('light_'+name+'.csv',(['場面','差し込み','駅','表示'] if details else ['場面'])+['標本数','画素数']+keys,rows)

def seek(c,test=False):
    import hashlib, io
    from PIL import Image
    times=set([2.76,44,62.5,101.4,108,132.3,235.84,400.3,451.5,587.38,636.84,832,913.73])
    if not test:
        times.update(REP)
        for s in TL['scenes']:
            if s['kind']=='station':
                times.add(s['start']+2.45)
                times.add((s['lines'][-1]['start'] if s['id']=='p2_otsuka' else s['end'])-2)
        times.update([0,5.76,5.77,10.63,10.64,28,62.4,63.5,259,286,431,613,645,667,785.21,795,805,811,818,821.58,823.63,823.66,825,829,TL['duration']])
    def read(t):
        shot=c.shot(t,'png')
        return hashlib.sha256(shot).hexdigest(),shot
    forward={t:read(t) for t in sorted(times)}
    print(len(times),'forward',flush=True)
    rows=[]
    for t in sorted(times,reverse=True):
        previous,png=forward[t]
        after,png2=read(t)
        diff,delta=0,0
        if previous!=after:
            a,b=[np.array(Image.open(io.BytesIO(p)),dtype=np.int16) for p in [png,png2]]
            diff,delta=int((a!=b).any(axis=2).sum()),abs(a-b).max()
            print('mismatch',t,diff,delta,np.argwhere((a!=b).any(axis=2))[:2].tolist(),flush=True)
        rows.append([round(t,5),previous,after,diff,delta])
    write('seek_test.csv' if test else 'seek.csv',['秒','順方向PNGのSHA256','逆方向PNGのSHA256','差のある画素','最大階調差'],reversed(rows))

def text_review(c):
    check=c.eval((ROOT/'tools'/'review_text.js').read_text(encoding='utf8'))
    (DEST/'text.json').write_text(json.dumps(check,ensure_ascii=False,indent=2),encoding='utf8')
    fields=['scene','count','strings','pages','width','ratio','at','word','ink','background','alpha']
    write('contrast.csv',fields,[[r.get(k) for k in fields] for r in check['summary']])
    print(check['errors'],min((r.get('ratio',999),r['scene']) for r in check['summary']))

def sun(c):
    rows=c.eval((ROOT/'tools'/'review_sun.js').read_text(encoding='utf8'))
    write('sun.csv',['場面','駅','方位（南から東を正）','仰角','面','日なた','影','倍率'],rows)
    print('最小比',min(r[-1] for r in rows))

if __name__=='__main__':
    with chrome() as c:
        if 'sun' in sys.argv:sun(c)
        elif 'text' in sys.argv:text_review(c)
        elif 'seek' in sys.argv:seek(c,'test' in sys.argv)
        else:light(c,'test' in sys.argv)
