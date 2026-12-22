"""最終稿の新旧カット、検査結果、書き出した静止画・試写とリンクを照合する。"""
from review_tokaido import *
from datetime import datetime
from html.parser import HTMLParser

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets=set()
        self.audio=set()
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('src','href') and v and not v.startswith('#'):
                self.targets.add(v)
            if k=='data-voice':self.audio.add(v)

def verify():
    edition=max(f.stat().st_mtime for f in (ROOT/'graphics/src').glob('*.js'))
    old=json.loads((OUT/'review3/shots.json').read_text(encoding='utf8'))
    shots=read('shots.json')
    assert len(old)==len(shots)==149
    for j,(a,b) in enumerate(zip(old,shots),1):
        for key in ('id','scene','start','end','station','pair','low','lines'):
            assert a.get(key)==b.get(key),(j,key)
    assert len({s['scene'] for s in shots})==37
    assert sum(bool(s.get('low')) for s in shots)==20
    assert sum(bool(s.get('pair')) for s in shots)==8
    checks=read('verify.json')
    audit=read('audit.json')
    assert checks['events']==sum(audit['events'].values())==len(json.loads((OUT/'visual_events.json').read_text('utf8')))
    assert audit['events']['scene_in']==len(shots)
    assert not audit['totals']['errors'] and .9<audit['upperRatio']<1.1
    assert len(checks['cities'])==21 and checks['total']==110283
    assert checks['lines']==len(read('voice.json')['lines'])==175
    text=read('text.json')
    assert not (text['errors'] or text['layout'] or read('positions.json')['hits'] or read('sync.json')['errors'])
    assert all(b['duration']<.5 for b in text['bare'])
    assert text['frames']==read('positions.json')['totals']['frames']==int(np.ceil(TL['duration']*fps))
    assert not any(q['overlaps'] or q['unjoined'] for q in read('buildings.json').values())
    wide=json.loads((ROOT/'graphics/geo/wide.json').read_text('utf8'))
    assert wide['ready'] and wide['tiles']==123 and len(wide['layers'])==6
    assert (ROOT/'geo_raw/wide/READY').is_file()
    for key in ('seek','cuts','light','stills','streets','sweep'):
        q=read('checks.json')[key]
        assert q['ok'] and q['start']>=edition,key
    seek=read('seek.json')
    bad=[r for r in seek if not r['equal']]
    assert not bad,bad
    cuts=read('cuts.json')
    assert len(cuts)==19 and not any(q['pixels'] for q in cuts)
    assert all(.9<q['ratio']<1.1 or q['t']==240 for q in cuts)
    assert not read('streets.json')['differences']
    assert not any(q['pixels'] for q in read('pixels.json'))
    assert all(q['pair'][0]==q['pair'][1] for q in read('pixel_probe.json').values())
    sweep=read('sweep.json')
    assert not sweep['errors'] and sweep['end']==TL['duration']
    light=read('surface.json')
    assert not light['bad'] and len(light['samples'])>=1200
    assert all(q[0]<=22 and 95<=q[2]<=145 and q[3]>=232 and q[6]>=48 for q in light['groups'].values())
    assert len(read('pan.json'))==24
    shots=read('stills.json')
    proof=read('capture.json')
    assert proof['start']>edition and proof['complete']>proof['start']
    assert proof['times']==sorted(set(x['t'] for group in shots.values() for x in group))
    fresh=0
    for t in proof['times']:
        file=f't_{t:07.2f}.png'
        s=OUT/'stills'/file
        f=DEST/'full'/file
        assert s.stat().st_mtime>=proof['start'] and f.stat().st_mtime>=proof['start']
        assert f.stat().st_size==s.stat().st_size
        fresh+=1
    links=Links()
    links.feed((DEST/'index.html').read_text('utf8'))
    assert len(links.audio)==175 and all((OUT/'voice'/(n+'.wav')).exists() for n in links.audio)
    paths={(DEST/p).resolve() for p in links.targets}
    report=(ROOT/'REPORT4.md').read_text('utf8')
    reportlinks=set(re.findall(r'\]\(([^)]+)\)',report))
    paths.update((ROOT/p).resolve() for p in reportlinks)
    missing=[str(p) for p in paths if not p.is_file() or p.stat().st_size==0]
    assert not missing,missing
    motion=read('motion.json')
    timings=read('timings.json')
    cadence=read('cadence.json')
    assert len(timings)==len(motion)==len(cadence)==len(RANGES)
    for i,((a,b),m,r) in enumerate(zip(RANGES,motion,timings),1):
        assert (r['start'],r['end'])==(a,b)
        assert m['n']==r['frames']==round((b-a)*fps)
        assert r==read(f'timing_{i}.json')
        speed=cadence[i-1]
        assert speed['path']==m['path'] and speed['frames']==m['n']
        assert speed['speedCount']==m['n']-len(m['cuts'])-1
        assert (DEST/'peaks'/f'{i}.jpg').is_file()
        path=DEST/'parts'/m['path']
        assert path.stat().st_mtime-r['seconds']>edition and (DEST/'motion.json').stat().st_mtime>=path.stat().st_mtime
        backup=DEST/'before'/m['path']
        if backup.exists():
            prev=OUT/'parts'/m['path']
            assert prev.stat().st_size==backup.stat().st_size and prev.stat().st_mtime==backup.stat().st_mtime
    n=sum(q['n'] for q in motion)
    ms=1000*sum(q['seconds'] for q in timings)/n
    assert ms<=250
    summary=dict(edition=datetime.fromtimestamp(edition).isoformat(),unchangedShots=len(old),scenes=37,
                 full=fresh,byCategory={k:len(v) for k,v in shots.items()},html=len(links.targets),
                 wav=len(links.audio),reportLinks=len(reportlinks),missing=missing,seek=len(seek),cuts=len(cuts),
                 streets=read('streets.json')['frames'],sweep=sweep['frames'],light=len(light['samples']),
                 centers=sum(q['centers'] for q in cadence),frames=n,duplicates=sum(m['duplicates'] for m in motion),ms=round(ms,3))
    save('validated.json',summary)
    print(summary)

if __name__=='__main__':verify()
