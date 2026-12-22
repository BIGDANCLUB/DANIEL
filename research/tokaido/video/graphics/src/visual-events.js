import {shots} from './shots.js';
import {at,cueTimes,lines} from './cues.js';
import {direct,first,last,middle,stations,rank,full,down,up,rate,fmt,signed,amount,inserts,panelOpen,
  yearKeys,selections,stationStart,revealWinner} from './direction.js';
import {drawBoard,handles,definitions,tableTime} from './boards.js';
import {drawGraph,hasGraph,eventAt,occurrence,drawPeriod} from './graphs.js';
import {titles,credits,routes} from './titles.js';
import {landmarks} from './landmarks.js';

const noop=()=>{};
// 右パネルの値には、その行に対応する駅を付ける。差し込みで主駅の値と混同しない。
function valueLabel(d,parts,q){
  const {line,s}=d;
  const title=parts[0]?.text??'';
  const isPanel=parts.includes(q);
  if(stations.some(n=>q.text.includes(n)))return q.text;
  const row=parts.find(p=>p.x<q.x&&Math.abs(p.y-q.y)<3&&
    (stations.includes(p.text)||['定期','定期外',stations.length+'駅'].includes(p.text)));
  const pair=title.split(' と ');
  let source='';
  if(isPanel&&row)source=row.text;
  else if(isPanel&&pair.length===2&&pair.every(n=>stations.includes(n))&&q.y===585)
    source=pair[q.x<320?0:1];
  else if(isPanel&&stations.includes(title.split('　')[0]))source=title.split('　')[0];
  else if(s.kind==='scale'&&line==='SC-2')source=d.focus;
  else if(s.kind==='station'&&(!isPanel||!/[駅位]/.test(q.text)))source=d.target;
  if(source==='定期'||source==='定期外')source=(s.stations?.[0]&&s.kind==='station'?s.stations[0]:stations.length+'駅合計')+' '+source;
  return source&&!q.text.includes(source)?source+' '+q.text:q.text;
}
export function probe(panel=false){
  const g=document.createElement('canvas').getContext('2d');
  g.panel=panel;
  for(const name of ['strokeText','fill','fillRect','stroke','clearRect'])g[name]=noop;
  g.found=[];
  g.fillText=(text,x,y,width)=>{
    if(g.globalAlpha<=.001)return;
    text=String(text);
    const w=Math.min(width??Infinity,g.measureText(text).width);
    const l=x-(g.textAlign==='center'?w*.5:g.textAlign==='right'?w:0);
    g.found.push({text,x:l,y,w,size:parseFloat(g.font.match(/[.\d]+px/)[0]),opacity:g.globalAlpha});
  };
  return g;
}
export const mockStage=g=>({c:g,dot:noop,rod:noop,bar:noop,beam:noop});
export function readPanel(stage,d){
  stage.c.found.length=0;
  if(d.s.kind==='credits'||d.enter<=0||d.line==='Z-6')return;
  if(handles(d))drawBoard(stage,d);
  else if(hasGraph(d))drawGraph(stage,d);
}
export function visualEvents(cities){
  const out=new Map(),stage=mockStage(probe(true)),g=probe();
  const cs=x=>Math.round((x+1e-9)*100)/100;
  const mode=v=>v<0?'down':v>0?'up':undefined;
  for(const s of TIMELINE.scenes){
    const tone=s.mood==='growth'?'up':s.mood==='decline'?'down':undefined;
    function add(t,kind,label,dur,sign=tone){
      if(t<s.start-.00001||t>=s.end||!label)return;
      const e={t:cs(t),kind,scene:s.id};
      if(dur!=null){
        e.dur=cs(Math.min(dur,s.end-t));
        if(!e.dur)return;
      }
      e.label=label.trim();
      if(sign)e.tone=sign;
      out.set([e.t,kind,e.label].join('/'),e);
    }
    add(s.start,'scene_in',s.title);
    if(s.kind==='credits'){
      add(s.start,'end_card','駅順の増減率と出典');
      add(s.start,'question_in','あなたが使う駅は、増えた？　減った？');
      continue;
    }
    const station=s.kind==='station';
    const name=station?s.stations[0]:'';
    const heading=station?stationStart(s):s.start;
    add(heading,'title_in',s.id==='opening'?'東海道線 東京〜熱海':s.title);
    for(const shot of shots.get(s)){
      const targets=[shot.station,shot.pair].filter(Boolean);
      if(shot.index)add(shot.start,'scene_in',targets.length?targets.join('・')+(shot.low?' 駅前':''):'路線図');
      if(station&&shot.station!==name)add(shot.start,'title_in',shot.station+' '+signed(rate(shot.station,s.from,s.to)));
      for(const target of targets){
        const data=cities.district(target);
        for(const q of landmarks(data,s,shot))if(!q.station)add(q.start,'landmark_in',q.text,q.duration);
        for(const q of data.rises)if(q.at>=shot.start&&q.at<shot.end)add(q.at,'landmark_in',q.name,q.duration);
      }
    }
    if(s.kind==='ranking')for(const insert of inserts){
      if(insert?.place){
        const title='第'+insert.place+'位 '+insert.name;
        add(insert.start,'rank_in',title,null,'up');
        add(insert.start,'value_in',insert.name+' '+signed(insert.p),null,'up');
        if(insert.place===1)add(insert.start,'descend',title,1.12,'up');
      }
    }
    if(s.kind==='table'||s.kind==='ranking'){
      for(const numbers of s.kind==='table'?[false,true]:[false]){
        rank(s.from,s.to,numbers?'delta':'p').forEach((r,i)=>{
          add(tableTime(s,i,numbers),'row_in',r.place+'位 '+r.name+' '+(numbers?amount(r.delta)+'人':signed(r.p)),null,mode(r.p));
        });
      }
    }
    if(s.id==='defs')for(const q of definitions){
      add(q.time,'row_in',q.text);
      if(q.show)add(q.show,'value_in',q.tag);
    }
    for(const e of selections.get(s)){
      if(!e.names.length||direct(e.at).city===1)continue;
      add(e.at,'map_highlight',e.names.join('・'));
    }
    for(const [i,[b,y]] of (yearKeys[s.id]??[]).entries()){
      if(!i)continue;
      const [a,x]=yearKeys[s.id][i-1];
      if(y===x)continue;
      add(a,'pillars',x+' → '+y+'年度',b-a);
      if(s.kind==='replay')for(let j=x+Math.sign(y-x);j!==y+Math.sign(y-x);j+=Math.sign(y-x)){
        let lo=a,hi=b;
        for(let k=0;k<18;k++){
          const mid=(lo+hi)/2;
          if((Math.round(direct(mid).year)-j)*Math.sign(y-x)>=0)hi=mid;else lo=mid;
        }
        add(hi,'value_in',j+'年度');
      }
    }
    if(s.id==='opening'){
      add(0,'line_in','東京から熱海へ',at('0-2','熱海')-1.2);
      add(at('0-4'),'pillars','増加と減少',.68);
      add(at('0-4'),'title_in',s.title);
    }
    if(s.kind==='scale')add(s.start,'pillars','駅別の実数比',1.285);
    let lastTitle='',previous=[];
    const times=new Set([s.start,panelOpen(s),...s.lines.flatMap(cueTimes),...shots.get(s).map(q=>q.start)]);
    for(const l of s.lines){
      const id=l.id;
      for(const [beat,text] of routes[id]??[])add(at(id,beat),'tag_in',text);
      const marker=occurrence(id);
      if(marker){
        const prev=occurrence(s.lines[s.lines.indexOf(l)-1]?.id);
        if(prev?.fy!==marker.fy||prev?.label!==marker.label)
          add(eventAt(id),'marker_in',marker.date+' '+marker.label);
        if(['S1-3','TO-2','SN-3','R-5'].includes(id))add(at(id,id==='R-5'?2:1),'line_in',marker.label,id==='SN-3'?2.8:2.1);
      }
      const period=drawPeriod(direct(l.start));
      if(period)add(period[0],'graph_draw',(name||'熱海')+'の推移',period[1]-period[0]);
      if(id==='TJ-5')add(at(id,1),'line_in','駅とデッキで直結',1.25);
      if(id==='YK-7')add(l.start,'line_in','横浜で乗り換えない経路',2.75);
      if(id==='1-2')for(const q of definitions.slice(2,4))add(q.time,'line_in',q.text,q.show-q.time);
      if(['W1-2b','W2-2b','Y1-3'].includes(id))add(at(id,1),'graph_draw','連続して減少',l.end-at(id,1)-(id==='Y1-3'?.4:.6),'down');
      if(id==='0-2'||id==='0-3')add(at(id,id==='0-2'?'熱海':2),'graph_draw',id==='0-2'?'熱海':'辻堂',id==='0-2'?.66:.56,'up');
    }
    // 音のための表示判定を別に持たず、文字面を描く処理から増えた値を採取する。
    for(const time of [...times].sort((a,b)=>a-b)){
      const d=direct(Math.min(time+.012,s.end-.001));
      readPanel(stage,d);g.found.length=0;
      titles(g,d,cities.real(d.target));
      const parts=stage.c.found;
      const title=parts[0]?.text??'';
      if(title&&title!==lastTitle)add(time,'panel_in',title);
      lastTitle=title;
      if(['panels','ranking','table'].includes(s.kind))continue;
      const candidates=[...parts,...g.found].filter(q=>q.size>=36&&q.opacity>.6&&q.text!==stations.length+'駅'&&
        /(?:[+−]?\d+(?:\.\d+)?[%倍店]|\d,\d|\d+\s*人(?!員)|\d+\s*駅(?:のうち|$)|\d+\s*位)/.test(q.text));
      const current=[...new Set(candidates.map(q=>valueLabel(d,parts,q)))];
      const fresh=current.filter(q=>!previous.includes(q));
      if(fresh.length&&fresh.length<=5){
        const text=fresh.slice(0,3).join('　');
        add(time,'value_in',text,null,/−/.test(text)?'down':/\+/.test(text)?'up':tone);
      }
      previous=current;
    }
  }
  const answers=[['0-1',4,'最多は1駅'],['0-2','熱海','熱海'],['0-3',2,'辻堂'],['P1-4','品川','前半の首位'],
    ['TO-1',1,'東京'],['R-2',1,'増えた駅と減った駅'],['R-6',1,'増加率の第1位'],['Z-1b','東京','増えた人数の首位']];
  for(const [id,key,label] of answers){
    const t=at(id,key),s=direct(t).s;
    out.set(id,{t:cs(t),kind:'answer_in',scene:s.id,label,tone:'up'});
  }
  return [...out.values()].sort((a,b)=>a.t-b.t);
}
