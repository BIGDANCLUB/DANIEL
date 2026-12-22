"""headless Chrome で実際の場面とモーションを読み、効果音用の時刻を書き出す。"""
import json
from collections import Counter
from review_tokaido import TL, browser as chrome, OUT

def dump(c):
    rows=c.eval("""(async()=>{
      const {visualEvents}=await import('./src/visual-events.js');
      return window.VISUAL_EVENTS=visualEvents(window.reviewFrame.cities);
    })()""")
    expected=c.eval("""(async()=>[...(await import('./src/shots.js')).shots].flatMap(([s,qs])=>qs.map(q=>[s.id,Math.round((q.start+1e-9)*100)/100])))()""")
    assert [[e['scene'],e['t']] for e in rows if e['kind']=='scene_in']==expected
    assert all(0<=r['t']<=TL['duration'] and r['label'] and r.get('dur',1)>0 for r in rows)
    assert all(a['t']<=b['t'] for a,b in zip(rows,rows[1:]))
    assert all('dur' in r for r in rows if r['kind'] in ('ascend','descend','line_in','landmark_in','graph_draw','pillars'))
    def encode(e):
        return '{'+', '.join(json.dumps(k)+': '+(f'{v:.2f}' if k in ('t','dur') else json.dumps(v,ensure_ascii=False)) for k,v in e.items())+'}'
    output='[\n  '+',\n  '.join(map(encode,rows))+'\n]\n'
    assert json.loads(output)==rows
    (OUT/'visual_events.json').write_text(output,encoding='utf8')
    print(len(rows),Counter(r['kind'] for r in rows))

if __name__=='__main__':
    with chrome() as c:
        dump(c)
