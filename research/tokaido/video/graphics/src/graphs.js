import {at,lines} from './cues.js';
import {graphStage} from './graphs-stage.js';
import {C,hue,rule,rect,circle} from './type.js';
import {openingGraph} from './titles.js';
import {start,first,middle,base,last,peak,value,rate,diff,fmt,signed,amount,stations,rank,most,count,share,ramp,clamp,mix} from './direction.js';
import {ink,right,center,kind,plot,header,datum,message,bars,band,span,eventNote,grid,gold} from './charts.js';
import {compare,split,multi,stationGrid,journey} from './comparisons.js';

const events=Object.values(EVENTS).flat();
export const occurrence=id=>events.find(e=>e.lines.includes(id));
export const eventAt=id=>at(id,({'T1-3':2,'R-5':2,'R-5b':2,'R-6b':1,'W2-3':'2017'})[id]??0);
const steps={
 'S1-2':['25万',2],'TJ-1':['4万5',1,2],'KW-1':['15万',1,2],'T1-2':['36万',1],
 'Y1-2':['38万',1,2],'SN-1b':['8万',1,2],'W1-3':[2,2,3],'AT-2':['9,200',1,2],
 'SG-2':[1,3],'SG-4':[1,2]
};
export function drawPeriod(d){
  const k=steps[d.line];
  if(!k)return null;
  return [at(d.line,d.line==='W1-3'?1:k[0]),at(d.line,k[1])];
}
const doubleYears={'S1-3':[2003,2,3],'TJ-3':[2011,'2011',2],'KW-3':[2006,1,3]};
// 発話に対応する桁の境目。値と、その境目を初めて越えた年度を DATA から求める。
const limitAt=(n,y)=>Math.floor(value(n,y)/1e4)*1e4;
const localThreshold={'T1-2':[limitAt('東京',middle),3],'Y1-3':[limitAt('横浜',2007),'40万'],
  'SN-2':[limitAt('藤沢',2007),3],'KT-2':[limitAt('川崎',2014),2]};
const mostIn=(n,a,b,sign=1)=>DATA.years.filter(y=>a<=y&&y<=b).reduce((p,q)=>diff(n,p,q)*sign>0?q:p);
const nextYear=(n,limit)=>DATA.years.find(y=>value(n,y)>limit);
const yoy=(n,y)=>y+'年度　前年比 '+signed(rate(n,y-1,y));
function summary(g,n,a,b,k='all'){
  const p=rate(n,a,b,k);
  datum(g,span(a,b),signed(p),621,hue(p),330,53);
  message(g,fmt(value(n,a,k))+' → '+fmt(value(n,b,k))+' 人',711,C.light,42);
}
function timeline(stage,d,n,a,b){
  const g=stage.c,{line,after,t,s}=d;
  let year=b,from=a,to=b,k='all',marker=occurrence(line);
  if(marker&&t<eventAt(line))marker=null;
  const opt={};
  const notes=[];
  const note=(txt,color=gold)=>notes.push([txt,color]);
  const point=(y,txt)=>{year=y;note(txt??yoy(n,y),hue(rate(n,y-1,y)));};
  const tell=(y,caption='')=>note(caption+y+'年度　'+fmt(value(n,y,k))+'人',C.light);
  const change=(a,b,k='all')=>note(pairRate(n,a,b,k),hue(rate(n,a,b,k)));
  const step=steps[line];
  if(step){
    if(line==='SG-2'||line==='SG-4')from=most(n);
    const [u,v]=drawPeriod(d);
    const f=ramp(t,u,v);
    opt.cursor=mix(from,to,f);year=after(step[1])?to:from;
    opt.highlight=after(step[1])?[from,to]:[from];
    if(after(line==='W1-3'?1:step[0])){
      note(after(step[1])?fmt(value(n,from))+' → '+fmt(value(n,to))+' 人':from+'年度　'+fmt(value(n,from))+' 人',C.light);
      if(step[2]&&after(step[2]))change(from,to);
    }else note(span(from,to),C.pale);
  }
  if(doubleYears[line]){
    const [y,key,then]=doubleYears[line];year=y;
    if(after(key)){
      const startKey=line==='TJ-3'?1:line==='KW-3'?2:key;
      if(after(startKey))point(y);else tell(y);
      if(after(then)){point(y+1);opt.highlight=[y,y+1];}
    }
  }
  if(localThreshold[line]&&after(localThreshold[line][1])){
    const [v]=localThreshold[line];year=nextYear(n,v);
    opt.threshold=v;
    note(year+'年度　'+fmt(v)+'人超');
  }
  switch(line){
    case 'S1-1':case 'KW-0':case 'SN-1':case 'OD-1':case 'TJ-0':case 'AT-0':
      note(span(a,b)+'　乗車人員',C.pale);
      if(line==='TJ-0'&&after(2))note('ほかの路線への乗り換えなし');
      if(line==='AT-0'&&after(1))note(STATIONS.find(s=>s.name===n).pref);
      break;
    case 'S1-5':year=2003;opt.shade=[year,year+1];change(year-1,year+1);break;
    case 'TJ-2':to=2010;year=to;opt.shade=[a,to];change(a,to);note(fmt(value(n,a))+' → '+fmt(value(n,to))+' 人',C.light);break;
    case 'TJ-4b':case 'TJ-4':case 'TJ-5':year=2011;opt.shade=[year,year+1];break;
    case 'TJ-6':from=2010;opt.shade=[2011,2012];change(from,to);note('増加人数　'+amount(diff(n,from,to))+' 人',C.up);break;
    case 'KW-6':opt.shade=[2006,2007];change(2005,2007);break;
    case 'T1-3':year=b;if(after(1))point(year);else tell(year);break;
    case 'T1-4':case 'SN-2b':if(!after(2))note(span(a,b),C.pale);break;
    case 'T1-1':if(!after(2))note('東海道線の起点',C.light);break;
    case 'Y1-1':year=a;
      if(after(5)){tell(a);if(after(6))note(count+'駅で '+rank(a,a,'a').find(q=>q.name===n).place+'位');}
      else note(span(a,b),C.pale);break;
    case 'Y1-3':
      year=nextYear(n,limitAt(n,2007));
      if(after(1)){
        let end=year;while(end<b&&diff(n,end,end+1)<0)end++;
        opt.decline=[year+1,end];opt.shade=[year,end];
        opt.cursor=mix(year,end,ramp(t,at(line,1),d.cue.end-.4));
        year=Math.round(opt.cursor);note(end+'年度まで'+(end-nextYear(n,limitAt(n,2007)))+'年連続で減少',C.down);
      }else if(!notes.length)tell(2007);
      break;
    case 'SN-2':if(!after(2))note(span(a,b),C.pale);else if(!after(3))change(a,b);break;
    case 'OD-2':change(a,b);if(after(1))point(2003);break;
    case 'OD-4':if(after(2))note('新幹線の試験線の基地（開業前）');change(a,b);break;
    case 'W1-1b':
      if(after(1)){year=most(n);tell(year,'最多　');}else change(a,b);
      if(after(2))note('町の人口も '+most(n)+'年が最多');break;
    case 'W1-2b':case 'W2-2b':{
      const begin=line==='W1-2b'?first:2004;
      let end=begin;
      while(end<(line==='W1-2b'?middle:base)&&diff(n,end,end+1)<0)end++;
      from=begin-1;to=end;
      opt.cursor=mix(from,end,ramp(t,at(line,1),d.cue.end-.6));
      year=Math.round(opt.cursor);opt.decline=[begin,end];opt.shade=[begin,end];
      note(span(begin,end),C.pale);note((end-begin+1)+'年連続で減少',C.down);break;
    }
    case 'W1-4':year=mostIn(n,start,middle,-1);note(start+'〜'+b+'年度の最少');if(after(1))tell(year);break;
    case 'P2-2':year=after(1)?peak:Math.round(d.year);if(after(1))tell(year);else note(count+'駅合計',C.pale);if(after(2))note(start+'年度以降で最多');break;
    case 'P2-3':year=after('2020')?base+1:Math.round(d.year);if(after(1))tell(year);else note(count+'駅合計',C.pale);if(after(2))note(base+'年度の '+(100+rate(n,base,year)).toFixed(1)+'%',C.down);break;
    case 'P2-4':year=last;tell(year);if(after(2))note(base+'年度の '+(100+rate(n,base,last)).toFixed(1)+'%',C.down);break;
    case 'AT-1':
      if(after(1)){if(!after(2)){from=first;to=middle;year=to;}change(first,middle);}
      if(!after(1)||after(2))change(middle,last);break;
    case 'AT-5':year=2016;if(after(2))point(2017);break;
    case 'AT-6':case 'AT-6b':year=mostIn(n,start,base,-1);opt.shade=[year,year];
      if(line==='AT-6'){note('熱海市の宿泊客数');if(after(1))note(year+'年度を底に増加と報道',C.light);}
      else{from=start;to=base;note('コロナ前（'+start+'〜'+base+'年度）の最少');tell(year);}break;
    case 'AT-6c':year=base+1;if(after(1))point(year);else tell(year);break;
    case 'AT-6d':year=last-1;opt.highlight=[base,year];tell(year);if(after(1))note(base+'年度比　'+amount(diff(n,base,year))+' 人',C.up);break;
    case 'AT-7':case 'AT-8':year=last;opt.highlight=[base,year];tell(year);if(line==='AT-8'||after(1))change(base,year);break;
    case 'TO-3':case 'KT-2':
      if(!notes.length){to=base;year=base;change(a,to);tell(to);}break;
    case 'KT-2b':case 'KT-4':k='teiki';to=base;year=base;break;
    case 'KT-5':k='teiki';break;
    case 'SG-1':if(!after(1)){from=first;to=middle;year=to;change(from,to);}break;
    case 'SG-3':case 'SG-4b':case 'SG-5':k='teiki';from=base;break;
    case 'S2-4':case 'S2-5':
      k='other';from=middle;opt.highlight=[middle,base,last];
      if(line==='S2-5'||after('10パーセント'))change(middle,last,k);
      else note(span(middle,last),C.pale);
      if(line==='S2-5')change(base,last,k);
      break;
    case 'O2-2':k='other';from=base;break;
    case 'M2-1':change(a,b);if(after(2))note('乗り換えのない駅で最多');break;
    case 'M2-3':point(2016);
      if(after(1)){opt.shade=[2016,2018];year=2018;change(2016,2018);}break;
    case 'YK-5':if(after(2)){k='teiki';from=base;}break;
    case 'W2-4':year=b;break;
  }
  if(line==='SG-4'&&after(3)){
    notes.length=0;k='teiki';from=base;
    delete opt.cursor;opt.highlight=[base,last];change(base,last,k);
  }
  if(marker&&!notes.length)year=Math.floor(marker.fy);
  const title=(n??count+'駅合計')+'　'+kind[k];
  const ticket=k!=='all';
  header(g,title,'人／日',489);
  const yText=year+'年度';
  const tint=k==='teiki'?C.pass:k==='other'?C.other:C.light;
  ink(g,yText,32,151,36,C.mint);
  if(line!=='AT-6')right(g,fmt(value(n,year,k))+' 人',665,151,44,tint,419);
  plot(stage,d,{n,k,from,to,year,event:marker,top:250,bottom:marker?432:475,...opt});
  if(marker){
    if(notes.length)message(g,notes.at(-1)[0],554,notes.at(-1)[1],38);
    if(line==='TJ-5'||line==='M2-2'&&after(3)){
      eventNote(g,marker,588);
      message(g,line==='TJ-5'?FACTS.terrace_mall_shops.label.split(' ').at(-1)+(after(1)?'　駅とデッキで直結':''):FACTS.lalaport_walk.label,723,C.mint,37);
    }else eventNote(g,marker);
  }else if(notes.length){
    notes.slice(-2).forEach(([txt,fill],i)=>message(g,txt,notes.length===1?660:619+i*89,fill,42));
  }else summary(g,n,from,to,k);
}
function pairRate(n,a,b,k){return a+' → '+b+'　'+signed(rate(n,a,b,k));}
function group(stage,d){
  const g=stage.c,{s,line,after}=d;
  if(s.id==='p1_shonan'){
    const e=occurrence(line);
    multi(stage,d,s.stations,s.from,s.to,{event:e,note:!e?'都心へ向かう経路が増加':null});
    if(line==='SN-4'){
      const opened=EVENTS['湘南新宿ライン'][0];
      ink(g,opened.date+'　'+opened.label,35,584,31,C.pale,630);
    }
  }else if(s.id==='p1_mid'){
    const limit=limitAt('平塚',2007);
    multi(stage,d,s.stations,s.from,s.to,{focus:d.focus,marker:line==='MD-2'&&after(1)?2007:null,
      threshold:line==='MD-2'&&after(1)?limit:null,note:line==='MD-2'&&after(1)?'平塚　'+nextYear('平塚',limit)+'年度に'+fmt(limit)+'人超':null});
  }else if(s.id==='p2_shonan'){
    const one=line==='S2-1'&&!after(3);
    multi(stage,d,s.stations,one?first:middle,one?middle:line==='S2-3'?base:last,{focus:d.focus});
  }else if(s.id==='p2_yugawara'){
    const k=line==='W2-6'?'other':'all';
    header(g,kind[k],span(s.from,s.to));
    s.stations.forEach((n,i)=>{
      const p=rate(n,s.from,s.to,k),y=152+i*314;
      ink(g,n,38,y,46,d.focus===n?gold:C.light);right(g,signed(p),659,y,51,hue(p));
      plot(stage,d,{n,k,compact:true,from:s.from,to:s.to,top:y+66,bottom:y+204,accent:k==='other'?C.other:hue(p)});
      message(g,fmt(value(n,s.from,k))+' → '+fmt(value(n,s.to,k))+' 人',y+255,C.light,32);
    });
  }
}
export function drawGraph(stage,d){
  const {s,line,after,t}=d,g=stage.c;
  let n=d.target??d.focus,a=s.from??first,b=s.to??last;
  if(s.id==='opening'){
    const n=d.focus,atami=n==='熱海';
    header(g,n+'　乗車人員','人／日',440);
    const color=C.up;
    plot(stage,d,{n,from:start,to:last,top:193,bottom:482,draw:ramp(t,atami?at('0-2','熱海'):at('0-3',2),atami?at('0-2','熱海')+.66:at('0-3',2)+.56),accent:color});
    datum(g,last+'年度',fmt(value(n,last))+' 人',616,C.light);
    message(g,atami?start+'年度以降で最多':pairRate(n,first,last),708,gold);return;
  }
  if(s.id==='p2_replay')n=null;
  if(['p1_shonan','p2_shonan','p1_mid','p2_yugawara'].includes(s.id))return group(stage,d);
  if(s.kind==='recovery'||['KT-3','KT-4b','AT-4'].includes(line)||line==='SG-3'&&after(2)||line==='AT-7'&&after(2))
    return stationGrid(g,d);
  if(line==='TJ-7')return compare(stage,d,'辻堂','茅ケ崎',middle+1,first,middle+1);
  if(line==='AT-9')return compare(stage,d,'熱海','二宮',after(1)?last:first,first,last);
  if(['YK-1','YK-2','YK-3','YK-4'].includes(line))return compare(stage,d,'東京','横浜',
    {'YK-1':first,'YK-2':middle,'YK-3':line==='YK-3'&&after('2021')?base+2:base+1,'YK-4':last}[line],first,last);
  if(line==='YK-7')return journey(g,d);
  if(['AT-3','TO-4','TO-5','TE-1','TE-2','TE-4'].includes(line))
    return split(stage,d,n,line==='AT-3'?middle:base,last,line==='AT-3'?after(3):line==='TE-2'?after(2):line==='TO-4'?after(2):true);
  if(line==='TJ-6b'||line==='TJ-6c'){
    return multi(stage,d,['辻堂','藤沢','茅ケ崎'],middle-2,middle,{focus:line==='TJ-6c'?'辻堂':after(2)?'茅ケ崎':'藤沢',
      hide:line==='TJ-6c'?[]:after(2)?[]:after(1)?['茅ケ崎']:['藤沢','茅ケ崎']});
  }
  if(line==='KW-2'||line==='Y1-4'){
    const kw=line==='KW-2',m=kw?'辻堂':null;
    header(g,kw?'増えた人数':'増減率',span(a,b));
    const fn=kw?diff:rate;
    bars(g,[n,m].map(q=>({name:q??count+'駅',v:fn(q,a,b)})),239,160,{unit:kw?'人':'%',fraction:ramp(t,d.phase,d.phase+.66)});
    band(g,610,kw?'辻堂の '+(diff(n,a,b)/diff(m,a,b)).toFixed(2)+' 倍':count+'駅合計の半分以下');return;
  }
  if(line==='OD-4'||line==='M2-4')n=s.stations[1];
  if(line==='O2-4')return multi(stage,d,s.stations.slice(1),a,b,{focus:s.stations[after(1)?2:1],hide:after(1)?[]:['早川']});
  if(line==='TO-1'){
    header(g,'増えた人数',span(a,b));
    const r=rank(a,b,'delta').filter(r=>r.delta>0);
    bars(g,r.map(q=>({name:q.place+'位 '+q.name,v:q.delta})),185,110);
    band(g,673,n+'　'+amount(diff(n,a,b))+'人／日');return;
  }
  if(line==='TO-2b'||line==='TO-2c'){
    const year=Math.ceil(occurrence(line).fy);
    header(g,'前年比',year+'年度');
    const names=[...stations.slice(0,3),null];
    bars(g,names.map((q,i)=>({name:q??count+'駅',v:rate(q,year-1,year),active:line==='TO-2c'?i===3:i<3&&after(i+1)})),
      164,119,{unit:'%'});
    eventNote(g,occurrence(line));return;
  }
  if(line==='KT-1')return multi(stage,d,['川崎','辻堂'],a,b,{focus:after('辻堂')?'辻堂':'川崎'});
  if(line==='TE-3'){
    header(g,base+'年度を上回った駅',last+'年度',447);
    for(const [i,k] of ['other','teiki'].entries()){
      const pos=stations.filter(q=>diff(q,base,last,k)>0),y=170+285*i;
      if(i&&!after(2))continue;
      const col=i?C.pass:C.other;
      ink(g,kind[k],34,y,44,col);
      if(after(i?3:1))right(g,pos.length+' 駅',660,y,51,col);
      stations.forEach((name,j)=>{
        const x=46+(j%5)*126,v=y+83+Math.floor(j/5)*44;
        ink(g,name,x,v,31,pos.includes(name)?col:'#788c9f',110);
      });
    }return;
  }
  if(line==='W2-3b'){
    const p=FACTS.ninomiya_pop;
    header(g,p.label);
    const data=[start,base+1].map(y=>({name:y+'年',v:p['y'+y],text:fmt(p['y'+y])+'人',color:C.down}));
    bars(g,data.slice(0,after(2)?2:1),248,159);
    if(after(2))band(g,618,amount(data[1].v-data[0].v)+' 人',C.down);return;
  }
  if(['W1-1','W1-2','W2-1','W2-2'].includes(line)){
    const names=line==='W1-2'?['真鶴','早川','湯河原']:s.stations;
    header(g,'減少した駅',span(a,b));
    bars(g,names.map(name=>({name,v:rate(name,a,b),active:d.names.includes(name)})),171,names.length===6?100:140,{unit:'%'});
    return;
  }
  if(s.id==='p1_west'||s.id==='p2_west')n=({'W1-1c':'国府津','W1-3':'熱海','W1-4':'熱海'})[line]??d.focus;
  timeline(stage,d,n,a,b);
}
export function hasGraph(d){
  return d.s.id==='opening'?openingGraph(d):d.s.id==='p1_replay'?false:d.s.id==='p2_replay'?d.t>=at('P2-2'):true;
}
export function createGraphs(renderer){
  const stage=graphStage(renderer);
  return {frame(d){
    if(!hasGraph(d)||d.enter<=0)return;
    stage.begin();drawGraph(stage,d);stage.show(d.t,d.enter);
  }};
}
