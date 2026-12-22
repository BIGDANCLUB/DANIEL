import {at} from './cues.js';
import {C,label,rect,rule,circle,emphasis,hue} from './type.js';
import {graphStage} from './graphs-stage.js';
import {ink,right,center,gold,header,bars,band,message,span} from './charts.js';
import {start,first,middle,last,count,full,top,rank,stations,fmt,signed,value,diff,amount,most,rate,reveals,ramp,scene} from './direction.js';

export const definitions=[
  ['1-1',0,'JRに乗った人の1日平均'],
  ['1-1',2,'降りた人は含まない'],
  ['1-2',0,'私鉄・地下鉄 → JR','数える',C.up,1],
  ['1-2',2,'JR同士の乗り換え','数えない',C.down,3],
  ['1-3',1,'JR東日本の全路線の合計'],
  ['1-3',2,'（東海道線だけではない）'],
  ['1-4',0,DATA.nodata[0]+'は掲載なし',count+'駅で比較',C.mint,1],
  ['1-5',0,'※増減の理由は推定です']
].map(([id,key,text,tag,color,beat])=>({id,time:at(id,key),text,tag,color,show:tag?at(id,beat):null}));
export function diagram(g,d){
  if(d.line!=='1-2')return;
  const {t}=d;
  rect(g,45,222,997,552,28,'#071322e9');
  label(g,'横浜',91,287,54);
  for(let i=0;i<2;i++){
    const {time,show,tag,color}=definitions[2+i];
    if(t<time)continue;
    const k=ramp(t,time,show),y=430+219*i;
    label(g,i?'JR':'私鉄・地下鉄',270,y,51,C.light,'center');
    rule(g,468,y,694,y,'#455061',15);
    rule(g,468,y,468+226*k,y,color,12);
    circle(g,468+226*k,y,14,color);
    if(k>.95){
      rule(g,671,y-16,694,y,color,10);rule(g,671,y+16,694,y,color,10);
    }
    label(g,'JR',770,y,53,C.mint,'center');
    if(t>=show)label(g,tag,984,y,44,color,'right',158);
  }
}
function defs(g,d){
  header(g,'乗車人員','1日平均');
  const y=[162,236,326,405,500,567,657,728];
  definitions.forEach(({time,text,tag,color,show},i)=>{
    if(d.t<time)return;
    const k=ramp(d.t,time,time+.24);
    g.save();g.globalAlpha*=k;
    if([2,4,6].includes(i))rule(g,30,y[i]-47,668,y[i]-47,'#345469',2);
    const tint=i===7?gold:i===0||i===4?C.mint:C.light;
    ink(g,text,35+(1-k)*25,y[i],[1,5,7].includes(i)?36:44,tint,tag?396:632);
    if(tag&&d.t>=show)right(g,(i===6?'→ ':'')+tag,664,y[i],43,color,218);
    g.restore();
  });
}
const shareNames=stations.slice(0,5);
const shareTotal=shareNames.reduce((z,n)=>z+value(n,last),0);
const portion=shareTotal/value(null,last);
export function scale(stage,d){
  const g=stage.c,{line,t,after}=d;
  if(line==='SC-2'){
    const big=rank(last,last,'b')[0],small=rank(last,last,'b').at(-1);
    ink(g,last+'年度　1日平均の乗車人員',29,56,38,C.light,648);
    ink(g,'東京を基準に実数の比率で表示',29,127,32,C.dim,647);
    for(const [i,q] of [big,small].entries()){
      const y=245+i*254,col=i?C.down:C.up;
      if(after(q.name))ink(g,q.name,35,y,52,col);
      if(after(i?3:1))right(g,fmt(q.b)+' 人',664,y,59,col,452);
      const w=566*value(q.name,last)/big.b;
      stage.bar(52+w/2,y+130,w,72,col,13);
    }
    return;
  }
  ink(g,last+'年度　1日平均の乗車人員',40,52,42,C.light,730);
  const big=rank(last,last,'b')[0],small=rank(last,last,'b').at(-1);
  const y=487,h=335;
  rule(g,62,y,1698,y,'#97b4c3',3);
  for(const [i,name] of stations.entries()){
    const active=d.names.includes(name),x=94+i*82.5;
    const color=active?gold:line==='SC-3'?'#78aec6':C.mint;
    const k=ramp(t,d.s.start+.025*i,d.s.start+.81+.025*i);
    stage.bar(x,y,55,h*value(name,last)/big.b*k,color,13);
    [...name].forEach((letter,j)=>center(g,letter,x,533+j*42,39,active?gold:C.light,66));
  }
  if(line==='SC-1'||line==='SC-2'){
    right(g,'東京を基準に実数の比率で表示',1710,52,34,C.dim,758);
    if(line==='SC-2'){
      if(after('東京'))ink(g,big.name,568,191,54,C.up);
      if(after(1))right(g,fmt(big.b)+' 人',1500,190,65,C.up,605);
      if(after('早川'))ink(g,small.name,568,345,54,C.down);
      if(after(3))right(g,fmt(small.b)+' 人',1500,344,65,C.down,605);
    }
  }else if(line==='SC-3'){
    right(g,shareNames.join('・'),1711,52,37,C.up,790);
    const k=ramp(t,at(line,5),at(line,'74')+.3);
    rect(g,554,275,1112,90,11,'#264d67');
    rect(g,554,275,1112*portion*k,90,11,C.up);
    if(after(5))ink(g,shareNames.length+'駅で '+fmt(shareTotal)+' 人',555,200,50,C.light,780);
    if(after('74'))right(g,Math.round(portion*100)+'%',1676,187,81,gold,336);
  }else{
    if(after(1))center(g,'増減率（％）',842,249,62,C.mint,446);
    if(after(2)){rule(g,1110,158,1110,341,'#759aaa',3);center(g,'増えた人数（人）',1400,249,62,gold,481);}
  }
}
export const tableTime=(s,i,numbers=false)=>s.kind==='ranking'?reveals[i]:
  (numbers?at('P1-4b'):s.start)+i*.037;
export function boardRows(d){
  const numbers=d.line==='P1-4b';
  return rank(d.s.from,d.s.to,numbers?'delta':'p').map((p,i)=>({...p,open:tableTime(d.s,i,numbers)}));
}
function table(g,d){
  const {s,line,t,focus}=d;
  const numbers=line==='P1-4b',ranking=s.kind==='ranking';
  const rows=boardRows(d);
  header(g,numbers?'増えた人数':'増減率',span(s.from,s.to),314);
  const max=Math.max(...rows.map(q=>Math.abs(numbers?q.delta:q.p)));
  for(const [i,{name,place,p,delta,open}] of rows.entries()){
    const y=139+i%10*60,x=i<10?21:354;
    const selected=focus===name&&t>=open;
    const tint=selected?gold:place<=3&&!ranking?C.mint:C.light;
    const visible=t>=open;
    rect(g,x,y-27,322,56,6,selected?'#394250':i%2?'#162a3e':'#0e2033');
    if(selected)rect(g,x,y-25,6,50,2,gold);
    right(g,place,x+50,y-2,31,selected?gold:C.dim,43);
    if(visible){
      const k=ramp(t,open,open+.35);
      ink(g,name,x+64,y-3,34,tint,108);
      right(g,numbers?amount(delta):signed(p),x+311,y-3,34,hue(p),135);
      rect(g,x+64,y+20,Math.abs(numbers?delta:p)/max*241*k,5,2,hue(p));
    }else center(g,'―',x+187,y,32,'#688092');
  }
  if(ranking){
    const plus=rows.filter(q=>q.p>0).length;
    const active=t>=at('R-3d')&&t<at('R-3e',2);
    if(active){
      ink(g,plus+'位まで増加',24,735,31,C.up,311);
      right(g,(plus+1)+'位から減少',665,735,31,C.down,312);
    }
  }else if(numbers)right(g,'人／日',662,735,31,C.dim);
}
export function summary(g,d){
  const {line,t}=d;
  const sorted=rank(first,last,'delta');
  if(t<at('Z-2')){
    header(g,'増えた人数',span(first,last));
    const keys=[at('Z-1b','東京'),at('Z-1b',2),at('Z-1b',3),at('Z-1c','辻堂'),at('Z-1d','横浜')];
    const items=[...sorted.slice(0,4),sorted.at(-1)];
    if(t<keys[0])message(g,'増減率から人数へ',365,C.mint,49);
    bars(g,items.filter((r,i)=>t>=keys[i]).map(r=>({name:r.place+'位 '+r.name,v:r.delta,
      active:d.names.includes(r.name)})),172,106,{limit:sorted[0].delta,x0:241,x1:412});
    if(line==='Z-1c'&&d.after(1))band(g,705,d.focus+'　増加率 '+top[0].place+'位 → 人数 '+sorted.find(q=>q.name===d.focus).place+'位');
    if(line==='Z-1d'&&d.after('横浜'))band(g,705,'減った人数が最多　'+sorted.at(-1).name,C.down);
  }else if(t<at('Z-5')){
    header(g,'増加率の上位'+top.length+'駅',span(first,last));
    const groups=[['駅前に大きな商業施設','Z-2',1,'辻堂','川崎'],['新幹線の駅・直通運転','Z-3',0,'品川','東京'],['観光','Z-4',0,'熱海']];
    for(const [i,[title,id,key,...names]] of groups.entries()){
      const active=t>=at(id,key);
      const y=160+i*209;
      ink(g,title,31,y,41,active?C.mint:C.dim);
      names.forEach((name,j)=>{
        const lit=d.names.includes(name);
        const x=38+322*j;
        ink(g,name,x,y+83,47,lit?C.mint:C.light,141);right(g,signed(rate(name)),x+295,y+83,42,C.up,157);
      });
      if(i!==2)rule(g,28,y+147,671,y+147,'#427080',2);
    }
  }else{
    const list=stations.filter(n=>most(n)===start);
    header(g,t>=at('Z-5',6)?start+'年度が最多':list.length+'駅の推移',span(start,last));
    bars(g,list.map(n=>({name:n,v:rate(n,start,last),active:d.names.includes(n)})),176,108,
      {unit:'%',limit:Math.max(...list.map(n=>Math.abs(rate(n,start,last))))});
    if(t>=at('Z-5',7))band(g,703,list.length+'駅とも減少',C.down);
  }
}
export function handles(d){
  return ['panels','scale','ranking','table'].includes(d.s.kind)||d.s.id==='summary';
}
export function drawBoard(stage,d){
  if(d.s.kind==='scale')scale(stage,d);
  else if(d.s.kind==='panels')defs(stage.c,d);
  else if(d.s.id==='summary')summary(stage.c,d);
  else table(stage.c,d);
}
export function createBoards(renderer){
  let normal,wide,cache;
  return {handles,frame(d){
    if(d.enter<=0||d.line==='Z-6')return;
    const stage=d.s.kind==='scale'&&d.line!=='SC-2'?(wide??=graphStage(renderer,1760,671,28,0)):(normal??=graphStage(renderer));
    const freeze=['table','ranking'].includes(d.s.kind)&&boardRows(d).every(q=>d.t<q.open||d.t-q.open>=.35);
    const key=freeze?[d.line,d.focus,boardRows(d).filter(q=>q.open<=d.t).length,d.t>=at('R-3e',2)].join('/'):null;
    const reuse=key&&key===cache;
    if(!reuse){stage.begin();drawBoard(stage,d);}
    stage.show(d.t,d.enter,reuse);
    cache=key;
  }};
}
