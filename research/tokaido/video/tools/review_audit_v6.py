"""確定時刻、旧版の削除分、字幕と視覚イベントを相互照合する。"""
from collections import Counter
import csv
from pathlib import Path
import re
import json

root=Path(__file__).resolve().parents[1]
out=root/'out'/'review8'
def read(p):
    return (root/p).read_text(encoding='utf-8-sig')
def load(p):
    return json.loads(read(p))
def ids(tl):
    return {s['id'] for s in tl['scenes']},{l['id']:l['text'] for s in tl['scenes'] for l in s['lines']}

tl=load('out/timeline.json')
assert json.loads(read('graphics/timeline.js').split('=',1)[1].strip().rstrip(';'))==tl
scenes,lines=ids(tl)
previous,old=ids(load('v5/timeline.json'))
for source,ref in [('script.md',lines),('v5/script.md',old)]:
    pairs=re.findall(r"^- `([A-Z0-9]+-[\w]+)` (.+)$",read(source),re.M)
    assert list(ref.items())==pairs,source
assert [(s['id'],s['title'],s['kind'],s['lines']) for s in load('scenes.json')['scenes']]==[
    (s['id'],s['title'],s['kind'],[q['id'] for q in s['lines']]) for s in tl['scenes']]
removed=(previous-scenes)|(old.keys()-lines.keys())
assert len(scenes)==24 and len(lines)==126 and len(removed)==17
changed={k for k,v in lines.items() if v!=old[k]}
assert len(changed)==22
src=sorted((root/'graphics/src').glob('*.js'))+[root/'graphics/events.js']
files=src+[root/'out/visual_events.json']
for p in files:
    text=read(p)
    for id in removed:
        assert not re.search(r'(?<![\w-])'+re.escape(id)+r'(?![\w-])',text,re.ASCII),(id,p)
calls=[]
for p in src:
    for id,word in re.findall(r"\bat\(\s*'([^']+)'(?:\s*,\s*'([^']*)')?",read(p)):
        assert id in lines and word in lines[id],(p,id,word)
        calls.append((id,word))
events=load('out/visual_events.json')
prev=load('v5/visual_events.json')
kinds=Counter(r['kind'] for r in events)
assert kinds.keys()=={r['kind'] for r in prev}
assert set().union(*(r.keys() for r in events))==set().union(*(r.keys() for r in prev))
assert [r['scene'] for r in events if r['kind']=='scene_in']==[s['id'] for s in tl['scenes']]
assert all(0<=r['t']<=tl['duration'] and r['scene'] in scenes and r['label'] for r in events)
assert all(a['t']<=b['t'] for a,b in zip(events,events[1:]))
assert sum(r['scene']=='defs' and r['kind']=='row_in' for r in events)==5
assert not any('東京' in r['label'] for r in events if r['scene']=='summary' and r['t']<749)
layout=load(out/'layout.json')
assert not layout['issues']
assert Counter(n for d in layout['result'].values() for n in d['names'])==Counter(
    r['label'] for r in events if r['kind']=='landmark_in' and r['dur']==.24)
assert all(2<=r['max']==len(r['names'])<=3 for r in layout['result'].values())
sheets=load(out/'stills.json')
assert set(sheets['changed'])==changed
assert all((root/'out'/'stills'/f't_{t:07.2f}.png').is_file() for t in sheets['times'])
text=load(out/'text.json')
assert not text['errors'] and not any('？' in w or '?' in w for w in text['definitionText'])
assert {id:''.join(q for p in pages for q in p['lines']) for id,pages in text['subtitles'].items()}==lines
def rows(name):
    return list(csv.DictReader(read(out/name).splitlines()))
seek,cuts,roofs,motion=[rows(k+'.csv') for k in ['seek','cuts','roofs','motion']]
assert len(seek)==33 and all(r['一致']=='True' for r in seek)
assert len(cuts)==13 and all(r['差のある画素']=='0' and r['連続描画PNGのSHA256']==r['別起動PNGのSHA256'] for r in cuts)
assert len(roofs)==48 and not any(int(r['遮蔽数']) or float(r['鉛直誤差m'])>.02 for r in roofs)
assert len(motion)==2 and all(r['全画面静止回数']=='0' for r in motion)
sweep=load(out/'sweep.json')
assert sweep['times']==[i/2 for i in range(1610)]+[tl['duration']] and sweep['errors']==0
result=dict(duration=tl['duration'],scenes=len(scenes),lines=len(lines),changed=sorted(changed),
    removed=sorted(removed),staticCalls=len(calls),withWord=sum(bool(q[1]) for q in calls),
    events=len(events),kinds=kinds,first=events[0]['t'],last=events[-1]['t'],
    frames=text['frames'],samples=sum(r['count'] for r in text['summary']),pages=text['pages'],
    stills=sheets['count'],sweep=sweep['frames'],reverse=len(seek),boundaries=len(cuts),
    shots=len(layout['result']),cityFrames=layout['total'],
    multi=sum(r['two'] for r in layout['result'].values()),rays=sum(int(r['視線数']) for r in roofs),
    motion=sum(int(r['コマ']) for r in motion),errors=0)
(out/'audit.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(result)
