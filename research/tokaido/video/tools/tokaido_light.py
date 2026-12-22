"""review_v5.js と同じ可視領域で光を測る。"""
from review_tokaido import *
from review_v5 import stats as metrics
def stats(group):return [v.item() if isinstance(v,np.generic) else v for v in metrics(group)]
from collections import defaultdict
if __name__=='__main__':
    (DEST/'trials').mkdir(exist_ok=True)
    # 全線と寄り、陰の多い山と海側の両方を含む、地図の試し撮り。
    if 'map' in sys.argv:
        ts=[0,4,8,10,15.4725,20.84,45.922,52.585,96.402,144.97,272.022,365.498,376.6735,446.0985,487.2555,770.322,817.669,958,1085.516,1140.339]
        selected=[0,8,45.922,958,96.402,376.6735]
        grids=[]
        with browser() as c:
            script=(ROOT/'tools/review_v5.js').read_text('utf8')
            c.eval(script.replace('await window.renderAt(t);','await window.renderAt(t); reviewFrame.optics.combine(direct(t));'))
            for t in ts:
                r=stats([c.eval(f'sampleLight({t:.5f})')])
                print('%9.3f'%t,*r[:4],round(r[6],1))
            for t in selected:
                frame=cv2.imdecode(np.frombuffer(c.shot(t,'png'),'B'),cv2.IMREAD_COLOR)
                grids.append(cv2.resize(frame,(768,432),interpolation=cv2.INTER_AREA))
        grid=np.vstack([np.hstack(grids[i:i+2]) for i in range(0,len(grids),2)])
        cv2.imwrite(str(DEST/'trials'/('hills'+sys.argv[-1]+'.jpg')),grid,[cv2.IMWRITE_JPEG_QUALITY,95])
        sys.exit(0)
    samples=[]
    full='all' in sys.argv
    groups=defaultdict(list)
    ts={0,1.5,3.5,7,11,20,TL['duration']}
    for s in TL['scenes']:
        ts.add((s['start']+s['end'])/2)
        if full:
            ts.update(np.arange(s['start'],s['end'],2.))
            ts.update((l['start']+l['end'])/2 for l in s['lines'])
    if 'terrain' in sys.argv:
        ts={q[0] for q in read('surface.json')['samples'] if q[5]!='街'}
    with browser() as c:
        script=(ROOT/'tools/review_v5.js').read_text('utf8')
        # 左側にも表がかかる scale を含めて地表自体を検査するモード。
        if 'surface' in sys.argv:script=script.replace('await window.renderAt(t);','await window.renderAt(t); reviewFrame.optics.combine(direct(t));')
        c.eval(script)
        for t in sorted(ts):
            q=c.eval(f'sampleLight({t:.5f})')
            samples.append(q)
            if q[5]=='移行':key='移行'
            elif q[5]=='地図':key='路線図'
            else:key=q[4]
            groups[key].append(q)
    data={'groups':{k:stats(v) for k,v in groups.items()},'samples':[r[:7]+stats([r]) for r in samples]}
    save('trials/terrain.json' if 'terrain' in sys.argv else 'surface.json' if 'surface' in sys.argv else 'light.json' if full else 'quick.json',data)
    for k,v in data['groups'].items():print(k,v)
