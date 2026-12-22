import {shots} from './shots.js';
import {at,lines} from './cues.js';
const {scenes,duration}=window.TIMELINE;
export const {years,series,total,stations,split_from:middle}=window.DATA;
export const scene=id=>scenes.find(s=>s.id===id);
export const chapters=['p1_replay','p2_replay','ranking'].map(scene);
export const start=years[0], first=years[1], last=years.at(-1), base=scene('p2_recovery').from;
export const peak=total.reduce((a,b)=>a.all>b.all?a:b).year;
export const clamp=x=>Math.min(1,Math.max(0,x));
export const ease=x=>(x=clamp(x),x*x*(3-2*x));
export const ramp=(t,a,b)=>ease((t-a)/(b-a));
export const mix=(a,b,k)=>a+(b-a)*k;
export const row=(n,y)=>(n&&n!=='合計'?series[n]:total)[y-start];
export function value(n,y,k='all'){
  const v=row(n,y)?.[k];
  if(!Number.isFinite(v))throw Error('掲載なし '+[n,y,k]);
  return v;
}
export const diff=(n,a=first,b=last,k)=>value(n,b,k)-value(n,a,k);
export const rate=(n,a=first,b=last,k)=>100*diff(n,a,b,k)/value(n,a,k);
export const share=(n,y,k='teiki')=>100*value(n,y,k)/value(n,y);
export const fmt=n=>Math.round(n).toLocaleString('en-US');
export const signed=n=>(n<0?'−':'+')+Math.abs(n).toFixed(1)+'%';
export const amount=n=>(n<0?'−':'+')+fmt(Math.abs(n));
export const most=(n,sign=1)=>years.reduce((a,b)=>sign*diff(n,a,b)>0?b:a);
export const count=stations.length;
const cache=new Map();
export function rank(a=first,b=last,metric='p',k='all'){
  const id=[a,b,metric,k].join();
  if(!cache.has(id)){
    const sorted=stations.map(name=>({name,a:value(name,a,k),b:value(name,b,k),
      p:rate(name,a,b,k),delta:diff(name,a,b,k)})).sort((u,v)=>v[metric]-u[metric]);
    cache.set(id,sorted.map((r,i)=>({...r,place:i+1})));
  }
  return cache.get(id);
}
export const full=rank(),top=full.slice(0,5);
export const stationStart=s=>s.id==='p2_tokyo'?at('TO-1',1):s.lines[0].start;
export const down=s=>s.end-s.start<17?1.12:s.id==='p2_atami'?2.47:1.66;
export const up=s=>Math.min(1.85,down(s)*.74);
export const panelOpen=s=>s.kind==='station'?stationStart(s):s.start;
export const revealWinner=at('R-6','辻堂');
const podium=[
  ['R-6',revealWinner,at('R-6b',1)],['R-5b',at('R-5b','川崎'),at('R-5b',2)],
  ['R-5',at('R-5','東京'),at('R-5',2)],['R-4b',at('R-4b','熱海'),at('R-4b',2)],
  ['R-4',at('R-4','品川'),at('R-4',3)]
];
export const inserts=podium.map(([id,start,reason],i)=>({id,start,reason,...top[i],
  end:!i?scene('ranking').end:i===1?lines.get('R-5b').end:podium[i-1][1]}));
// 通期の非言及駅は、下から次の駅に到達する直前に開ける。
export const recaps=['辻堂','川崎','品川','東京','熱海'].map((name,i)=>{
  const times=[at('Z-2'),at('Z-2','川崎'),at('Z-3'),at('Z-3','東京'),at('Z-4'),at('Z-5')];
  return {start:times[i],end:times[i+1],name};
});
export const reveals=[
 ...inserts.map(x=>x.start),at('R-4','藤沢'),at('R-4'),at('R-3f','大磯'),at('R-3e','新橋'),
 at('R-3e','戸塚'),at('R-3d','小田原'),at('R-3c',2),at('R-3c'),at('R-3c')-.18,
 at('R-3c')-.36,at('R-3c')-.54,at('R-3b',2),at('R-3b',1),at('R-3b'),at('R-3','真鶴')
];
export function path(t,keys){
  for(let i=1;i<keys.length;i++){
    const [a,x]=keys[i-1],[b,y]=keys[i];
    if(t<=b)return mix(x,y,ramp(t,a,b));
  }
  return keys.at(-1)[1];
}
export const yearKeys={
 p1_replay:[[at('P1-1',1),first],[at('P1-2')-.44,middle]],
 p2_replay:[[at('P2-1',1),middle],[at('P2-1','4駅に'),last],[at('P2-2'),last],
 [at('P2-2',1),peak],[at('P2-3'),peak],[at('P2-3','2020'),base],[at('P2-3',1),base+1],
 [at('P2-4')-1.35,base+1],[at('P2-4'),last]],
 ranking:[[at('R-1',1),first],[at('R-1',2),last]]
};
// この順に地図で選択。空白を含む名前の組は同時に点灯する。
const highlights={
 '0-2':[['熱海','熱海']],'0-3':[[1,''],[2,'辻堂']],'0-4':[[0,'']],
 '1-1':[[0,'横浜']],'1-4':[[0,'根府川']],
 'SC-2':[['東京','東京'],['早川','早川']],
 'SC-3':stations.slice(0,5).map((n,i)=>[i,stations.slice(0,i+1).join(' ')]),'SC-4':[[0,'']],
 'P1-4':[['品川','品川'],['辻堂','辻堂'],['川崎','川崎']],
 'P1-4b':[[0,''],[1,'品川'],[2,'東京'],[3,'川崎']],
 'P2-1b':[[1,'熱海'],[2,'東京'],[3,'辻堂'],[4,'川崎']],'P2-2':[[0,'']],
 'SN-3':[[0,'戸塚 大船 藤沢']],'MD-1':[[0,'茅ケ崎']],'MD-2':[[0,'平塚']],'MD-3':[[0,'大磯']],
 'W1-1':[[0,rank(first,middle).filter(r=>r.p<0).map(r=>r.name).join(' ')]],
 'W1-1b':[[0,'二宮']],'W1-1c':[[0,'国府津']],'W1-2':[[0,''],['真鶴','真鶴'],[2,'早川'],[3,'湯河原']],
 'W1-3':[[0,''],['熱海','熱海']],
 'S2-1':[['戸塚','戸塚'],[1,'大船'],[2,'藤沢'],[3,'戸塚 大船 藤沢']],
 'S2-2':[[0,'戸塚'],[1,'大船'],[2,'藤沢']],'S2-3':[[0,'戸塚 大船 藤沢']],
 'RC-2':[[2,'東京'],['品川','東京 品川']],
 'RC-3':[[0,'藤沢'],[1,'藤沢 辻堂'],[2,'藤沢 辻堂 茅ケ崎'],[3,'藤沢 辻堂 茅ケ崎 平塚']],
 'RC-4':[[0,''],['東京','東京'],[2,'東京 平塚']],'RC-6':[[0,''],[2,'鴨宮'],['二宮','鴨宮 二宮']],'RC-7':[[0,''],['熱海','熱海']],
 'W2-1':[[0,scene('p2_west').stations.join(' ')]],'W2-2':[[0,'真鶴'],[1,'国府津'],[2,'二宮'],[3,'湯河原']],
 'W2-2b':[[0,'真鶴']],'W2-3b':[[0,'二宮']],'W2-5':[[0,'湯河原'],[3,'熱海'],[4,'湯河原 熱海'],[5,'湯河原'],[6,'熱海']],
 'W2-6':[[0,'熱海'],[1,'湯河原']],
 'R-3':[['真鶴','真鶴']],'R-3b':[[0,'湯河原'],[1,'国府津'],[2,'二宮']],
 'R-3c':[[0,'横浜'],[2,'平塚'],['茅ケ崎','茅ケ崎']],'R-3d':[['小田原','小田原']],
 'R-3e':[['戸塚','戸塚'],['新橋','新橋']],'R-3f':[[0,''],['大磯','大磯'],[3,'熱海']],
 'R-4':[[0,''],['藤沢','藤沢'],['品川','品川']],'R-4b':[['熱海','熱海']],
 'R-5':[['東京','東京']],'R-5b':[['川崎','川崎']],'R-6':[[0,''],[1,'辻堂']],
 'Z-1b':[['東京','東京'],[2,'川崎'],[3,'品川']],'Z-1c':[[0,''],['辻堂','辻堂']],'Z-1d':[[0,''],['横浜','横浜']],
 'Z-2':[[0,''],[2,'辻堂'],['川崎','辻堂 川崎']],'Z-3':[[0,''],[1,'品川'],['東京','品川 東京']],
 'Z-4':[[0,''],[1,'熱海']],'Z-5':[[0,''],...[1,2,3,4,5].map(k=>[k,stations.filter(n=>most(n)===start).slice(0,k).join(' ')])],'Z-6':[[0,'']]
};
export const selections=new Map(scenes.map(s=>[s,s.lines.flatMap(l=>
 (highlights[l.id]??[]).map(([key,txt])=>({at:at(l.id,key),names:txt?txt.split(' '):[]})))]));
export function direct(time){
  const t=Math.max(0,Math.min(duration,Number(time)||0));
  const s=scenes.find(s=>s.end>t)??scenes.at(-1);
  const cue=s.lines.findLast(l=>l.start<=t)??s.lines[0],line=cue.id;
  const section=chapters.findLast(c=>c.start<=t);
  const dt=t-s.start,left=s.end-t;
  const station=s.kind==='station';
  const insert=inserts.find(x=>t>=x.start&&t<x.end);
  const recap=recaps.find(x=>t>=x.start&&t<x.end);
  const shot=shots.get(s).findLast(q=>t>=q.start);
  const target=shot.station,pair=shot.pair;
  const selected=selections.get(s).findLast(q=>q.at<=t);
  const names=station?(s.id==='p2_tokyo'&&t<stationStart(s)?[]:[target]):
    line==='R-5b'&&t>=cue.end?[]:selected?.names??[];
  const focus=names.at(-1);
  const approach=insert?.place===1?ramp(t,revealWinner,revealWinner+1.12):target?1:0;
  const city=ramp(approach,.23,.72);
  const enter=ramp(t,panelOpen(s),panelOpen(s)+.48)*ramp(t,s.end,s.lines.at(-1).end);
  const year=yearKeys[s.id]?path(t,yearKeys[s.id]):
    line==='S2-1'&&t<at('S2-1',3)?middle:line==='S2-3'?base:
    s.kind==='recovery'&&t<at('RC-4')?base+1:s.kind==='recovery'&&t<at('RC-6')?base:s.to??last;
  const phase=cue.start;
  return {t,s,cue,line,dt,left,section,station,target,shot,pair,names,focus,selected,insert,recap,approach,city,enter,year,
    phase,after:(key=0)=>t>=at(line,key),frac:clamp((t-phase)/(cue.end-phase))};
}
