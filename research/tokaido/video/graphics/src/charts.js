import {C,label,rule,rect,circle,hue} from './type.js';
import {years,start,first,middle,last,base,value,fmt,signed,amount,rate,most,stations,count,ramp,clamp,mix} from './direction.js';
export const kind={all:'乗車人員',teiki:'定期',other:'定期外'};
export const gold='#ffda78';
export const ink=(g,text,x,y,size=35,fill=C.light,w=640,align='left')=>label(g,text,x,y,size,fill,align,w);
export const right=(g,text,x,y,size,color,w)=>ink(g,text,x,y,size,color,w,'right');
export const center=(g,text,x,y,size,color,w)=>ink(g,text,x,y,size,color,w,'center');
export function header(g,title,extra='',w=392){
  ink(g,title,29,52,43,C.light,extra?w:643);
  if(extra)right(g,extra,670,54,32,C.mint,622-w);
  rule(g,28,97,671,97,'#548289',2);
}
export function message(g,text,y=710,color=gold,size=42){
  center(g,text,350,y,size,color,642);
}
export const pair=(a,b)=>a+' → '+b;
export const span=(a,b)=>pair(a,b)+' 年度';
export function band(g,y,text,fill=C.mint){
  rect(g,24,y-33,652,66,11,'#143244');
  message(g,text,y,fill,37);
}
export function datum(g,title,text,y,color=C.light,tw=292,font=48){
  ink(g,title,35,y,35,C.pale,tw);
  right(g,text,664,y,font,color,613-tw);
}
export function eventNote(g,event,y=650){
  if(!event)return;
  const {date,label}=event;
  rect(g,23,y-23,654,119,13,'#392f26');
  ink(g,'◆ '+date,44,y+9,33,gold);
  ink(g,label,42,y+60,40,C.light,617);
}
// 横軸は年度の中央。年度の点と出来事の日付 (fy) は同一の目盛り。
// y は乗車人員の実数。比較する線は同じ範囲、内訳は掲載初年度で始める。
export function plot(stage,d,{
  n=d.target,k='all',traces,from=d.s.from??first,to=d.s.to??last,year=to,
  highlight,threshold,event,decline,top=182,bottom=482,left=46,right=654,
  cursor,compact=false,shade=null,accent,minimum=start,maximum=last,draw=1,compareYear,showTicks=true
}={}){
  const g=stage.c;
  const series=traces??[{n,k,color:accent??(k==='all'?hue(rate(n,from,to,k)):C[k==='teiki'?'pass':'other'])}];
  const samples=series.map(({n,k='all'})=>years.filter(y=>y>=minimum&&y<=maximum&&(k==='all'||y>=middle))
    .map(y=>[y,value(n,y,k)]));
  const vals=samples.flat().map(p=>p[1]);
  if(threshold!=null)vals.push(threshold);
  const lo=Math.min(...vals),hi=Math.max(...vals),delta=hi-lo||1;
  const X=y=>left+(y-minimum)/(maximum-minimum)*(right-left);
  const Y=v=>bottom-(v-lo)/delta*(bottom-top);
  const region=(a,b,color)=>{
    const x0=Math.max(left-9,X(a-.38)),x1=Math.min(right+9,X(b+.38));
    rect(g,x0,top-10,x1-x0,bottom-top+20,4,color);
  };
  if(!compact)region(from,to,'#2847565c');
  if(shade)region(...shade,'#ffd34e29');
  for(let i=0;i<= (compact?1:3);i++){
    const y=mix(top,bottom,i/(compact?1:3));
    rule(g,left-6,y,right+6,y,'#59708065',1.8);
  }
  if(!compact&&showTicks){
    const ticks=[minimum,middle,maximum];
    if(maximum-minimum>=20)ticks.splice(2,0,base);
    for(const y of ticks.filter((q,i)=>q>=minimum&&q<=maximum&&ticks.indexOf(q)===i)){
      const x=X(y);
      rule(g,x,top-9,x,bottom+14,'#7f9daa52',2);
      center(g,y,Math.max(67,Math.min(x,632)),bottom+43,31,C.dim,89);
    }
  }
  if(threshold!=null){
    const y=Y(threshold);
    g.save();g.setLineDash([12,8]);rule(g,left-5,y,right+9,y,gold,3);g.restore();
  }
  if(event){
    const x=X(event.fy-.5);
    stage.beam(x,top-24,bottom+7,2.6,gold);
    stage.dot(x,top-25,8,gold);
  }
  const chosen=highlight??[year];
  for(const y of chosen)if(!compact&&y>=minimum&&y<=maximum)rule(g,X(y),top-7,X(y),bottom+9,'#fef9d486',3);
  series.forEach(({color},i)=>{
    const seq=samples[i];
    const a=seq[0][0],b=Math.min(to,cursor??mix(from,to,draw));
    for(let j=1;j<seq.length;j++){
      const [y,v]=seq[j],x=X(y),u=Y(v),x0=X(y-1),u0=Y(seq[j-1][1]);
      // 全体の薄線を先に置き、強調する部分だけ立体の帯を重ねる。
      rule(g,x0,u0,x,u,color+'67',compact?3.5:5);
      if(y<=from||y-1>=b)continue;
      const f=clamp(b-y+1);
      stage.rod(x0,u0,mix(x0,x,f),mix(u0,u,f),compact?3.4:5.2,color,11+i);
    }
    for(const [y,v] of seq){
      const x=X(y),z=Y(v),hot=chosen.includes(y),on=y>=from&&y<=b;
      if(hot){
        const radius=(compact?8:13)+1.45*Math.sin(5*d.t);
        circle(g,x,z,radius+5,'#fffbdc');
        stage.dot(x,z,radius,color,23+i);
      }else if(on)stage.dot(x,z,compact?3.8:6,color,14+i);
      if(decline&&y>=decline[0]&&y<=decline[1]&&y<=b){
        const h=z-27;
        rule(g,x,h-12,x,h+4,C.down,4);
        rule(g,x-6,h-3,x,h+5,C.down,4);
        rule(g,x+6,h-3,x,h+5,C.down,4);
      }
    }
    if(b>a&&b%1>.01){
      const j=Math.floor(b)-a;
      if(seq[j+1])stage.dot(X(b),Y(mix(seq[j][1],seq[j+1][1],b%1)),9,color);
    }
  });
}
export function bars(g,items,top,step,{limit=0,unit='人',fraction=1,x0=206,x1=425,size=37}={}){
  const max=limit||Math.max(...items.map(p=>Math.abs(p.v)),1);
  items.forEach(({name,v,color=hue(v),text,active=true},i)=>{
    const y=top+i*step;
    g.save();g.globalAlpha*=active?1:.55;
    ink(g,name,37,y,size,C.light,x0-55);
    rect(g,x0,y-13,x1-x0,26,4,'#19344a');
    rect(g,x0,y-13,(x1-x0)*Math.min(1,Math.abs(v)/max)*fraction,26,4,color);
    right(g,text??(unit==='%'?signed(v):amount(v)+unit),664,y,size+4,color,652-x1);
    g.restore();
  });
}
// 20 駅を縦に詰めず、上から下へ読む 2 列。百分率と駅名を両方残す。
export function grid(g,items,{top=145,step=54,hot=[],limit=100,baseline=null,guide=false}={}){
  for(const [i,p] of items.entries()){
    const x=i<10?24:355,y=top+i%10*step;
    const active=hot.includes(p.name);
    const col=p.color??C.mint;
    rect(g,x,y-step*.46,321,step*.92,6,active?'#31526a':i%2?'#12283a':'#0c2133');
    if(p.v!=null){
      const len=304*Math.abs(p.v)/limit;
      rect(g,x+8,y+step*.315,len,4,2,col);
      if(baseline)rule(g,x+8+304*baseline/limit,y+10,x+8+304*baseline/limit,y+step*.4,gold,2);
    }
    if(active)rect(g,x,y-step*.38,6,step*.76,2,gold);
    ink(g,p.name,x+13,y-3,32,active?gold:C.light,134);
    right(g,p.text,x+310,y-3,33,col,159);
  }
}
