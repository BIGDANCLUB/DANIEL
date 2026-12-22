"""全行の確定音源の PCM とナレーションの対応・路線と強調の投影位置を検査。"""
from review_tokaido import *
import wave

def pcm(path):
    with wave.open(str(path),'rb') as src:
        assert (src.getnchannels(),src.getframerate(),src.getsampwidth())==(1,48000,2)
        return src.readframes(src.getnframes())

def voice():
    wav=pcm(OUT/'narration.wav')
    voice=json.loads((OUT/'voice/lines.json').read_text('utf-8'))
    lines=[l for s in TL['scenes'] for l in s['lines']]
    cuts=dict((k,json.loads(v)) for k,v in re.findall(r"'(.*?)':(\[.*\])",(ROOT/'graphics/src/pauses.js').read_text('utf-8')))
    assert len(voice)==len(lines)==len(cuts)==175
    table=[];end=0
    for v,l in zip(voice,lines):
        key=v['id'];text=v['text']
        assert key==l['id'] and text==l['text']
        part=pcm(OUT/'voice'/(key+'.wav'))
        expect=round(l['start']*48000)
        at=wav.find(part,2*expect-96,2*expect+len(part)+96)
        assert at>=0 and at%2==0,(key,expect)
        i=at//2;j=i+len(part)//2
        assert not any(wav[end:at]),key
        end=j*2
        length,breaks=cuts[key]
        assert [p[0] for p in breaks]==[m.end() for m in re.finditer('[、。]',text[:-1])],key
        assert abs(length-(j-i)/48)<.51
        table.append(dict(id=key,start=round(i/48000,6),end=round(j/48000,6),onsetSamples=i-expect,endSamples=j-round(l['end']*48000),pauses=breaks))
    assert not any(wav[end:])
    delta=max(abs(r[k]) for r in table for k in ['onsetSamples','endSamples'])
    save('voice.json',dict(lines=table,delta=delta,rate=48000,length=len(wav)/96000))
    print(len(table),'行 PCM 一致。時刻の丸め最大',delta,'標本',len(wav)/96000,'秒',flush=True)

def routes():
    with browser() as c:
        result=c.eval("""(async()=>{
          const {cities,direct}=reviewFrame;
          const {setView}=await import('./src/city.js'),{annotations}=await import('./src/landmarks.js');
          const {probe}=await import('./src/visual-events.js'),{lines,at}=await import('./src/cues.js');
          const {routes}=await import('./src/titles.js');
          const g=probe(),hot={},paths={},errors=[];
          const names={
            'S1-4':'品川グランドコモンズ','T1-3':'丸の内駅舎','T1-5':'カレッタ汐留','AT-5':'ラスカ熱海',
            'M2-2':'ららぽーと湘南平塚','TJ-4':'テラスモール湘南','TJ-5':'テラスモール湘南','R-6b':'テラスモール湘南',
            'KW-4':'Plaza West','KW-5':'Plaza West','R-5b':'Plaza West'
          };
          let d,data;
          g.inspectTags=tags=>{
            for(const q of tags.filter(q=>q.hot&&q.k>.1)){
              const k=d.line+' '+q.text;
              if(!hot[k])hot[k]={first:d.t};
              hot[k].last=d.t;
            }
          };
          g.inspectTrack=({key,name,route:r})=>{
            const k=d.line+' '+name+' '+key;
            if(!paths[k]){
              const when=at(d.line,routes[d.line].find(a=>a[1]===name)[0]);
              paths[k]={when,first:d.t,maximum:0,distance:Math.round(r.near)};
              if(d.t-when>.017||d.t<when)errors.push('語頭 '+k);
            }
            if(d.t<paths[k].when+.82)return;
            let pixels=0,prev;
            for(const q of r.path){
              const w=q.clone().setY(Math.max(1,q.y)+6).project(data.camera);
              const x=960*(1+w.x),y=540*(1-w.y);
              if(prev&&x>=0&&x<1080&&y>110&&y<764)pixels+=Math.hypot(x-prev[0],y-prev[1]);
              prev=[x,y];
            }
            paths[k].maximum=Math.max(paths[k].maximum,Math.round(pixels));
          };
          for(const id of new Set([...Object.keys(routes),...Object.keys(names)])){
            const l=lines.get(id);
            for(let i=Math.ceil(l.start*60);i<l.end*60;i++){
              d=direct(i/60);if(!d.target||d.city<=0)continue;
              data=cities.district(d.target);g.found=[];setView(data,d);annotations(data,g,d);
            }
          }
          for(const [id,name] of Object.entries(names))if(!hot[id+' '+name])errors.push('強調 '+id);
          for(const [k,q] of Object.entries(paths))if(q.maximum<24)errors.push('画面の線が短い '+k);
          return {hot,paths,errors};
        })()""")
    save('sync.json',result)
    print('強調',len(result['hot']),'線形',len(result['paths']),'要確認',result['errors'])
    for k,q in result['paths'].items():print(k,q['maximum'],q['distance'])

if __name__=='__main__':
    voice()
    if 'voice' not in sys.argv:routes()
