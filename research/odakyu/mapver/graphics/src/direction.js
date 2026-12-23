import {exposure} from './exposure.js';

const {scenes,duration}=window.TIMELINE;
export const visits=scenes.filter(s=>s.kind==='station');
export const ending=scenes.at(-1);
export const opening=scenes[0];
export const tour=(opening.tour??[]).map((q,i,a)=>({...q,end:a[i+1]?.start??opening.end}));
export const clamp=x=>Math.min(1,Math.max(0,x));
export const mix=(a,b,k)=>a+(b-a)*k;
export const ease=x=>(x=clamp(x),x*x*(3-2*x));
export const ramp=(t,a,b)=>ease((t-a)/(b-a));
export const fmt=n=>n.toLocaleString('en-US');
export const signed=n=>(n<0?'−':'+')+Math.abs(n)+'%';
export const cues={travel:0,typing:.3,roulette_start:.5,value_fix:1.8,pct:2.6};
export const closing={summary_title:.6,top3:1.2,top2:2.4,top1:3.6,list:ending.list};
export const factTime=i=>5+1.2*i;
export const records=visits.map(({station})=>MAPV.stations.find(q=>q.name===station));

// 画面の情報は s と dt、背景だけは離陸中に一つ前の駅を使う。
// 秒を差し引くときの丸めで、表示開始が1フレーム遅れるのを防ぐ。
export function direct(time){
  const t=Math.min(duration,Math.max(0,Number(time)||0));
  const found=scenes.findIndex(s=>s.end>t||s===ending);
  // 冒頭は最初の駅の手前。終わりの地図を、最初の駅の1コマ目の構図へつなぐ。
  // 街は主要駅を順に空から映し、最後に地図へ戻る。
  if(!found){
    const leg=Math.max(0,tour.findIndex(q=>q.end>t)),stop=tour[leg],city=1-ramp(t,opening.end-1.05,opening.end-.6);
    return {t,s:visits[0],dt:0,index:0,opening:true,clock:t,summary:false,leaving:false,
      stop:{...stop,index:leg,dt:t-stop.start,u:clamp((t-stop.start)/(stop.end-stop.start))},
      shot:visits[0],target:city>0?stop.station:null,city,curve:exposure[ending.id],record:records[0]};
  }
  const index=found-1,s=scenes[found],dt=Math.round((t-s.start)*1e8)/1e8;
  const summary=s===ending,leaving=index>0&&(summary||dt<.5);
  const shot=leaving?visits[index-1]:s;
  const city=summary?1-ramp(dt,.04,.54):leaving?1-ramp(dt,.13,.39):ramp(dt,.59,.90);
  const target=city>0?shot.station:null;
  const light=exposure[ending.id];
  const local=exposure[shot.id];
  const curve=local&&light?light.map((v,i)=>mix(v,local[i],city)):null;
  return {t,s,dt,index,summary,leaving,shot,target,city,curve,record:records[index]};
}

export function visualEvents(cities){
  const events=[];
  function add(t,type,station=''){
    events.push({t:+t.toFixed(4),type,station});
  }
  for(const s of visits){
    for(const [name,dt] of Object.entries(cues))add(s.start+dt,name,s.station);
    s.reveal.forEach(dt=>add(s.start+dt,'event',s.station));
    for(const {start} of cities.district(s.station).labels)add(s.start+start,'label',s.station);
  }
  add(ending.start,'travel');
  for(const [name,dt] of Object.entries(closing)){
    const row=name.startsWith('top')?MAPV.summary.top[+name.at(-1)-1]:null;
    add(ending.start+dt,name,row?.name);
  }
  MAPV.summary.facts.forEach((_,i)=>add(ending.start+factTime(i),'fact'));
  return events.sort((a,b)=>a.t-b.t);
}

// 読み上げ中の字幕。行のあいだは直前の字幕を残さない。
const subtitles=scenes.flatMap(s=>s.lines.flatMap(l=>l.subs));
export const caption=t=>subtitles.find(q=>q.start<=t&&t<q.end);
