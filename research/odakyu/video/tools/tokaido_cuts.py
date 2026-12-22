"""第3版のカット表、代表画、照明の確認。"""
from tokaido_light import stats
from review_tokaido import *
from collections import defaultdict

def collect(c):
    result=c.eval("""(async()=>{
      const {cities,direct}=reviewFrame;
      const {shots}=await import('./src/shots.js');
      const {landmarks}=await import('./src/landmarks.js');
      const {setView}=await import('./src/city.js');
      return [...shots].flatMap(([s,rows])=>rows.map(q=>{
        const tags={},centers={},altitudes={},rejected={};
        for(const name of [q.station,q.pair].filter(Boolean)){
          const a=cities.district(name);
          const chosen=landmarks(a,s,q);
          tags[name]=chosen.slice(1).map(b=>b.text);
          if(chosen[0].clipped)rejected[name]=true;
          const mid=(q.start+q.end)/2;
          const p=a.mainRail.track.getTangentAt(a.mainRail.u);
          setView(a,direct(mid));const x=a.camera.position;
          centers[name]=[x.x,x.y,x.z,p.x,p.z].map(v=>+v.toFixed(2));
          altitudes[name]=[q.start,mid,q.end-.01].map(t=>{
            setView(a,direct(t));return Math.round(x.y-(a.alt?.(x.x,x.z)??0));
          });
        }
        const lines=s.lines.filter(l=>l.end>q.start&&l.start<q.end).map(l=>l.id);
        return {...q,scene:s.id,lines,tags,centers,altitudes,rejected};
      }));
    })()""")
    save('shots.json',result)
    return result

def trial(c,rows,full=False,preview=False):
    js=(ROOT/'tools/review_v5.js').read_text('utf8')
    c.eval(js.replace('await window.renderAt(t);','await window.renderAt(t);reviewFrame.optics.combine(direct(t));'))
    tests=set()
    for r in rows:
        tests.add((r['start']+r['end'])/2)
        if full:tests.update([r['start']+.07,r['end']-.07])
    if 'street' in sys.argv:
        tests={t for q in rows if q.get('low') for t in np.linspace(q['start']+.01,q['end']-.01,9)}
    if full:
        tests.update(np.arange(0,TL['duration'],2.))
        tests.update((l['start']+l['end'])/2 for s in TL['scenes'] for l in s['lines'])
        tests.update([TL['duration'],0,1074.9])
    samples=[];groups=defaultdict(list);bad=[]
    for t in sorted(tests):
        q=c.eval(f'sampleLight({t:.5f})')
        v=stats([q])
        active=next((p for p in rows if p['end']>q[0]),rows[-1])
        key='2分割' if active.get('pair') else (q[4] or '路線図')
        groups[key].append(q);samples.append(q[:7]+v)
        if v[0]>22 or v[2]<95 or v[2]>145 or v[3]<232 or v[6]<48:
            bad.append([q[2],round(t,2),key,v[0],v[2],v[3],v[6]])
        if len(samples)%100==0:print('検査',len(samples),len(bad),flush=True)
    save('surface.json' if full else 'test.json',dict(groups={k:stats(v) for k,v in groups.items()},samples=samples,bad=bad))
    print(len(samples),'うち範囲外',len(bad),bad[:55],flush=True)

def stills3(rows,mode):
    details=[];cities=[];lows=[];maps=[]
    for i,q in enumerate(rows):
        mid=(q['start']+q['end'])/2
        selection=[q['start']+.08,mid,q['end']-.08] if mode=='all' else [mid]
        targets=list(q['tags'])
        if q.get('low') and mode=='low':selection=[q['start']+.2,mid,q['end']-.2]
        if mode=='low' and not q.get('low'):continue
        for t in selection:
            ent=dict(t=round(t,2),id='%03d %s'%(i+1,q['id']),scene=q['scene'],targets=targets)
            details.append(ent)
            if q.get('low') and t==mid:lows.append(ent)
            if not targets:maps.append(ent)
    save('frames_'+mode+'.json',details)
    proof=read('stills.json')
    if mode=='all':
        proof['details']=[dict(q,tag='・'.join(q['targets'] or ['路線図'])+'　'+['頭','中','終'][i%3]) for i,q in enumerate(details)]
        save('stills.json',proof)
    times=sorted({q['t'] for rows in proof.values() for q in rows} if mode=='all' else {q['t'] for q in details})
    capture=times
    selected={n for arg in sys.argv if arg.startswith('refresh=') for n in arg[8:].split(',')}
    if selected:
        assert mode=='all' and 'sheets' not in sys.argv
        def targets(t):
            return next((q['tags'] for q in rows if t<q['end']),rows[-1]['tags'])
        capture=[t for t in times if selected.intersection(targets(t))]
        status=read('capture.json')
        assert times==status['times'] and capture
        status.setdefault('updates',[]).append(dict(stations=sorted(selected),start=time.time(),times=capture))
        save('capture.json',status)
    elif mode=='all' and 'sheets' not in sys.argv:
        save('capture.json',dict(start=time.time(),times=times))
    for j in ([] if 'sheets' in sys.argv else range(0,len(capture),470)):
        print('撮影',j,len(capture),flush=True)
        subprocess.run([sys.executable,'-X','utf8',str(ROOT/'tools/render.py'),'--still',*map(str,capture[j:j+470])],stdout=subprocess.DEVNULL,check=True)
    if mode=='all':
        status=read('capture.json')
        assert times==status['times']
        import shutil
        (DEST/'full').mkdir(exist_ok=True)
        for t in times:
            f=OUT/'stills'/f't_{t:07.2f}.png'
            since=max([status['start']]+[u['start'] for u in status.get('updates',[]) if t in u['times']])
            assert f.stat().st_mtime>=since,f
            shutil.copyfile(f,DEST/'full'/f.name)
        save('capture.json',dict(status,complete=time.time(),count=len(times)))
        sheet(proof['scenes'],'scenes.jpg',6,320)
    for j in range(0,len(details),12):
        sheet(details[j:j+12],f'{mode}_{1+j//12:02}.jpg',3,560)
    if lows:sheet(lows,mode+'_street.jpg',3,552)
    if mode=='all':
        sheet(maps,'geography.jpg',3,560)
        for name in json.loads((ROOT/'graphics/stations.js').read_text('utf8').split(' = ')[-1].strip().rstrip(';')):
            city=name['name']
            options=[(q,r) for q,r in zip(details[1::3],rows) if city==r.get('station') and not r.get('pair') and not r.get('low')]
            def score(item):
                v,r=item
                # 語の主役が隠れない代表画を優先。
                fav=r['id'] in ['W2-3','W1-2','M2-2','OD-2','TJ-4','KW-3','S1-4','AT-0','MD-1','T1-3','T1-5','Y1-1','SN-1','SN-2','SN-2b']
                return len(r['tags'][city])+3*fav+int(r['scene']!='opening')-10*(r['scene']=='defs' and city=='横浜')
            cities.append(max(options,key=score)[0])
        sheet(cities,'cities.jpg',3,624)
        save('cities.json',cities)
    print(len(details),'枚',flush=True)
if __name__=='__main__':
    if 'load' in sys.argv:rows=read('shots.json')
    else:
        with browser() as c:
            rows=collect(c)
            print('カット',len(rows),flush=True)
            if 'trial' in sys.argv or 'light' in sys.argv:trial(c,rows,'light' in sys.argv)
    for mode in ['low','all','middle']:
        if mode in sys.argv:stills3(rows,mode)
