import {at} from './cues.js';
import {C,hue,rule,rect,circle} from './type.js';
import {start,first,middle,base,last,peak,value,rate,diff,fmt,signed,amount,stations,rank,most,count,share,ramp,clamp} from './direction.js';
import {ink,right,center,kind,plot,header,datum,message,bars,band,span,eventNote,grid,gold} from './charts.js';

export function compare(stage,d,n,m,y,from,to){
  const g=stage.c;
  const a=value(n,y),b=value(m,y),delta=Math.abs(a-b);
  const leader=a>b?n:m;
  header(g,n+' と '+m,'乗車人員',461);
  ink(g,'● '+n,33,146,39,C.up);
  right(g,'● '+m,665,146,39,C.down);
  plot(stage,d,{traces:[{n,color:C.up},{n:m,color:C.down}],from,to,year:y,
    top:210,bottom:478,highlight:d.line==='YK-3'&&d.after('2021')?[base+1,base+2]:[y]});
  center(g,y+'年度',350,581,38,C.mint);
  ink(g,fmt(a)+'人',30,585,36,C.up,211);
  right(g,fmt(b)+'人',666,585,36,C.down,211);
  band(g,688,leader+'が '+fmt(delta)+'人 多い',a>b?C.up:C.down);
}
export function split(stage,d,n,from,to,second){
  const g=stage.c;
  header(g,(n??count+'駅合計')+'　内訳',span(from,to));
  const order=d.line==='TE-1'?['teiki','other']:['other','teiki'];
  const series=order.map(k=>({n,k,color:k==='other'?C.other:C.pass}));
  plot(stage,d,{traces:series,from,to,year:to,highlight:[from,to],top:176,bottom:453});
  ink(g,'● 定期外',36,137,32,C.other);
  right(g,'● 定期',663,137,32,C.pass);
  series.forEach(({color,k},i)=>{
    const y=587+i*102;
    g.save();
    if(i&&!second)g.globalAlpha*=.43;
    const p=rate(n,from,to,k);
    ink(g,kind[k],32,y,37,color,134);
    center(g,fmt(value(n,from,k))+' → '+fmt(value(n,to,k)),327,y,34,C.light,309);
    if((!i||second)&&d.line!=='TE-1')right(g,signed(p),665,y,43,hue(p),168);
    g.restore();
  });
}
export function multi(stage,d,names,a,b,options={}){
  const {event,note,threshold,focus,hide=[],marker}=options;
  const g=stage.c;
  header(g,options.title??'駅別の推移',span(a,b));
  const step=names.length===2?220:event||note?158:202;
  for(const [i,n] of names.entries()){
    const y=141+i*step;
    if(hide.includes(n))continue;
    const active=!focus||focus===n||d.names.length>1;
    const p=rate(n,a,b),color=hue(p);
    g.save();g.globalAlpha*=active?1:.53;
    ink(g,n,32,y,37,active?gold:C.pale);
    if(options.showRate!==false)right(g,signed(p),670,y,41,color);
    plot(stage,d,{n,from:a,to:b,compact:true,top:y+43,bottom:y+step-45,left:49,right:651,
      event,threshold:n===focus?threshold:null,highlight:[marker&&n===focus?marker:b]});
    g.restore();
  }
  if(event)eventNote(g,event,650);
  else if(note)band(g,694,note);
}
export function stationGrid(g,d){
  const {line,after}=d;
  let title,rows=[],note,hot=[],sub='',limit=100,baseline;
  const list=f=>stations.map(name=>({name,v:f(name)})).sort((a,b)=>b.v-a.v);
  if(line==='KT-3'){
    const y=after(2)?peak:base;
    title='最多の年度';sub=start+'年度以降';
    rows=list(n=>most(n)).map(({name,v})=>({name,text:v+'年度',color:v===y?gold:C.dim}));
    hot=stations.filter(n=>most(n)===y);note=y+'年度が最多　'+hot.length+'駅';
  }else if(line==='AT-4'){
    title='定期外の割合';sub=last+'年度';
    rows=list(n=>share(n,last,'other'));hot=['熱海'];
    note='熱海　'+rows[0].v.toFixed(1)+'%'+(after(2)?'　'+count+'駅で最高':'');
  }else if(line==='AT-7'){
    title='乗車人員';sub=last+'年度 ÷ '+base+'年度';
    rows=list(n=>100+rate(n,base,last));limit=110;baseline=100;
    hot=stations.filter(n=>diff(n,base,last)>0);
    note=base+'年度を超えたのは'+hot.join('・')+'だけ';
  }else if(line==='KT-4b'||line==='SG-3'){
    const from=line==='KT-4b'?middle:base;
    title='定期の増減率';sub=span(from,last);
    rows=list(n=>rate(n,from,last,'teiki'));
    limit=Math.max(...rows.map(q=>Math.abs(q.v)));
    if(line==='KT-4b'){
      hot=rows.filter(q=>q.v>=0).map(q=>q.name);
      note=after(2)?'減っていないのは '+hot.join('・'):'定期の利用';
    }else{
      hot=[rows.at(-1).name];note='減少率が最大　'+hot[0]+' '+signed(rows.at(-1).v);
    }
  }else if(line.startsWith('RC-')){
    hot=d.names;
    const shareYear=['RC-4','RC-5'].includes(line)?base:['RC-6','RC-7'].includes(line)?last:null;
    if(shareYear){
      title='定期の割合';sub=shareYear+'年度';rows=list(n=>share(n,shareYear));
      note=line==='RC-5'?'定期で乗る人の割合':hot.map(n=>n+' '+share(n,shareYear).toFixed(1)+'%').join('　');
    }else{
      title='乗車人員';sub=(base+1)+'年度 ÷ '+base+'年度';
      rows=list(n=>100+rate(n,base,base+1));baseline=60;
      note=line==='RC-1'?base+'年度との比較':line==='RC-2'?'前年の6割未満'+(hot.length?'　'+hot.join('・'):''):
        hot.length===4?'約'+Math.round(hot.reduce((t,n)=>t+100+rate(n,base,base+1),0)/hot.length)+'%':hot.join('・');
    }
  }
  header(g,title,sub,295);
  const signedRows=['KT-4b','SG-3'].includes(line);
  grid(g,rows.map(p=>p.text?p:{...p,text:signedRows?signed(p.v):p.v.toFixed(1)+'%',
    color:signedRows?hue(p.v):line==='AT-4'?C.other:title==='定期の割合'?C.pass:hue(p.v-100)}),{hot,limit,baseline});
  message(g,note||sub,707,gold,37);
}
export function journey(g,d){
  const past=at('YK-7'),k=ramp(d.t,past,past+2.75);
  header(g,'横浜で乗り換えない経路');
  const nodes=[[82,572],[380,565],[599,194]];
  g.save();g.setLineDash([10,12]);
  rule(g,82,572,380,565,'#738598',8);rule(g,380,565,599,194,'#738598',8);g.restore();
  const p=new Path2D();p.moveTo(82,572);p.bezierCurveTo(106,319,255,219,599,194);
  g.save();g.setLineDash([800*k,810]);g.lineCap='round';
  for(const [size,col] of [[24,C.light],[15,'#ed7823']]){g.strokeStyle=col;g.lineWidth=size;g.stroke(p);}g.restore();
  if(k>.92){
    rule(g,550,173,591,195,C.up,11);rule(g,550,222,591,195,C.up,11);
  }
  nodes.forEach(([x,y],i)=>{circle(g,x,y,18,i===1?C.dim:C.up);circle(g,x,y,9,C.ink);});
  ink(g,'相鉄線',38,645,46);center(g,'横浜',380,645,46,C.dim);right(g,'都心',662,277,46);
}
