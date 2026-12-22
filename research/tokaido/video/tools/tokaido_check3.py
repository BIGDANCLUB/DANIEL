"""第4版のカット、表示の対象、出典と棟数を検査する。"""
from review_tokaido import DEST,OUT,TL,ROOT,read,save,json
from tokaido_city import GEO,RAW,stations,terrain,west,supplement
import csv

def ingest(path):
    return json.loads(path.read_text(encoding='utf8'))

def check():
    shots=read('shots.json')
    assert shots[0]['start']==0 and shots[-1]['end']==TL['duration']
    assert all(a['end']==b['start'] for a,b in zip(shots,shots[1:]))
    assert min(q['end']-q['start'] for q in shots)>=1.8
    events=ingest(OUT/'visual_events.json')
    starts=[e for e in events if e['kind']=='scene_in']
    assert len(starts)==len(shots) and all(e['scene']==q['scene'] and abs(e['t']-q['start'])<=.005000001 for e,q in zip(starts,shots))
    all_lines={l['id'] for s in TL['scenes'] for l in s['lines']}
    assert all_lines=={k for q in shots for k in q['lines']}==set(read('screen.json'))
    lows=[q for q in shots if 'low' in q]
    assert {q['station'] for q in lows}==set(stations)-set(west)
    heights=[v for q in lows for v in q['altitudes'][q['station']]]
    assert min(heights)>=40 and max(heights)<=150
    long=[]
    for s in TL['scenes']:
        q=[r for r in shots if r['scene']==s['id']]
        assert q[0]['start']==s['start'] and q[-1]['end']==s['end']
        if s['kind']=='station' and s['end']-s['start']>=20:
            assert 2<=len(q)<=4 and any('low' in row for row in q),s['id']
            long.append(s['id'])
    # 読み上げの対象と街の順序。行内の切り替えだけを取り出す。
    cuts={'1-4':'根府川','SC-2':'東京 早川','MD-1':'茅ケ崎','MD-2':'平塚','MD-3':'大磯',
        'OD-4':'鴨宮','W1-1b':'二宮','W1-1c':'国府津','W1-2':'真鶴 早川 湯河原','W1-2b':'湯河原',
        'W1-3':'熱海','W1-4':'熱海','S2-2':'戸塚 大船 藤沢','M2-4':'茅ケ崎','O2-4':'鴨宮 早川',
        'RC-2':'東京/品川','RC-4':'東京/平塚','RC-6':'鴨宮 二宮','RC-7':'熱海',
        'W2-2':'真鶴 国府津 二宮 湯河原','W2-2b':'真鶴','W2-3':'真鶴','W2-3b':'二宮',
        'W2-5':'湯河原 地図 熱海 湯河原/熱海','W2-6':'湯河原/熱海','R-3':'真鶴',
        'R-3b':'湯河原 国府津 二宮','R-3c':'横浜 平塚/茅ケ崎','R-3d':'小田原','R-3e':'戸塚 新橋',
        'R-3f':'大磯 大磯/熱海','R-4':'藤沢 品川','Z-1b':'東京 川崎 品川','Z-1c':'辻堂','Z-1d':'横浜'}
    for k,v in cuts.items():
        targets=['/'.join(q['tags']) or '地図' for q in shots if q['id']==k]
        assert ' '.join(targets)==v,(k,targets)
    districts={}
    for name,st in stations.items():
        slug=st['slug']
        geo=ingest(GEO/(slug+'.json'))
        stats=geo['stats']
        assert (GEO/(slug+'.glb')).is_file()
        assert stats['buildings']==sum(stats.get(k,0) for k in ('lod1','lod2','osm','gsi'))
        q=[r for r in shots if name in r['tags']]
        assert q
        labels=sorted({a for r in q for a in r['tags'][name]})
        base=dict(slug=slug,tags=labels,shots=len(q),low=sum('low' in r for r in q),stats=stats)
        if name in supplement:
            source={}
            for folder in ('osm_bldg','osm_named'):
                elements=ingest(RAW/folder/(slug+'.json'))
                if folder=='osm_named':elements=elements['elements']
                for e in elements:
                    text=e.get('tags',{}).get('name')
                    if text in labels:
                        source.setdefault(text,[]).append([folder,e['type'],e['id']])
            assert set(source)==set(labels),(name,labels,source)
            assert all(len(r['tags'][name])<=3 for r in q)
            assert not any(any(bad in s for bad in ['交番','ローソン','Lawson','郵便局','神戸屋','庄や','そば処']) for s in labels)
            assert stats['gsi']>0 and sum(stats['vector']['kinds'].values())==stats['gsi']
            base['names']=source
            if name in terrain:
                for suffix in ('.floor','.dem','_terrain.jpg'):
                    assert (GEO/(slug+suffix)).is_file()
        if name in supplement:
            file=RAW/'gsi_bldg'/(slug+'.json')
            base['available']=file.exists()
            if file.exists():base['vectorCount']=len(ingest(file)['buildings'])
        districts[name]=base
    roof=list(csv.reader((DEST/'roofs.csv').open(encoding='utf-8-sig')))[1:]
    assert all(int(r[-1])==0 for r in roof)
    count=sum(q['stats']['buildings'] for q in districts.values())
    report=dict(cities=districts,total=count,shots=len(shots),long=long,low=len(lows),
        heightRange=[min(heights),max(heights)],seconds=sum(q['end']-q['start'] for q in shots if q['tags']),
        minShot=round(min(q['end']-q['start'] for q in shots),3),pairs=sum('pair' in q for q in shots),
        events=len(events),checks=len(cuts),lines=len(all_lines),roofs=len(roof),
        maxError=max(abs(float(r[-3])) for r in roof),rays=sum(int(r[-2]) for r in roof))
    save('verify.json',report)
    print('地区',len(districts),'棟',count,'映像',report['seconds'],'語順',len(cuts),'行',len(all_lines))
def sequence(streets=False):
    """横浜の低空ショットは全コマ、各駅の低空ショットは0.5秒刻みと両端で照合。"""
    from review_tokaido import browser,fps
    from math import ceil
    q=next(x for x in read('shots.json') if x['id']=='Y1-2')
    frames=list(range(ceil(q['start']*fps),ceil(q['end']*fps)))
    if streets:
        frames=[]
        for p in read('shots.json'):
            if not p.get('low'):continue
            a,b=ceil(p['start']*fps),ceil(p['end']*fps)
            frames+=sorted(set([a,b-1,(a+b)//2]+list(range(a,b,fps//2))))
    results={}
    with browser() as c:
        c.eval("""(()=>{const gl=reviewFrame.renderer.getContext(),data=new Uint8Array(1920*1080*4);
          window.recheck=async ts=>{
            const out=[];
            for(const t of ts){
              await renderAt(t);
              gl.readPixels(0,0,1920,1080,gl.RGBA,gl.UNSIGNED_BYTE,data);
              if(gl.getError()||gl.isContextLost())throw Error('読出し失敗 '+t);
              out.push(Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),n=>n.toString(16).padStart(2,'0')).join(''));
            }
            return out;
          }
        })()""")
        for indices in [frames,frames[::-1]]:
            c.eval('renderAt(1116)')
            for i in range(0,len(indices),24):
                group=indices[i:i+24]
                codes=c.eval('recheck('+json.dumps([round(j/fps,5) for j in group])+')')
                for j,code in zip(group,codes):results.setdefault(j,[]).append(code)
            print('走査',indices[0],indices[-1],flush=True)
    diff=[j for j,pair in results.items() if len(set(pair))!=1]
    save('streets.json' if streets else 'sequence.json',dict(frames=len(frames),differences=diff,hashes=results))
    print('前後差',len(diff),[round(x/fps,4) for x in diff[:20]])
if __name__=='__main__':
    import sys
    if 'sequence' in sys.argv:sequence()
    elif 'streets' in sys.argv:sequence(True)
    else:check()
