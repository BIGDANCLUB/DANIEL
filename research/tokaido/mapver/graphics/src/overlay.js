import {cues,records,clamp,ramp,fmt,signed,caption,opening} from './direction.js';
import {emphasis,letter,circle,face,rect} from './type.js';
import {route,wholeLine,boxTop} from './route.js';
import {annotations} from './landmarks.js';
import {summary} from './summary.js';

const estimated=new Set(['平塚','小田原','茅ケ崎','大磯','二宮','国府津','鴨宮','早川','真鶴','湯河原']);
const red={...emphasis,fill:'#e61520',outline:'#fff',border:.096,rim:.028,drop:.046};
const white={fill:'#fff',border:.099};
const bigX=1718,bigY=968;

function title(g,record){
  letter(g,'1日平均乗車人員｜JR東海道線',1840,62,54,{...red,align:'right'});
  letter(g,'JR東日本の全路線の合計（降りた人は含まない）',1840,128,32,
    {...white,border:.115,align:'right'});
  letter(g,'※増減の理由は推定'+(estimated.has(record.name)?'／建物の高さは一部推定':''),1840,174,28,
    {...white,border:.12,align:'right'});
}

// 文字単位で軸を回し、先に見えた字から順に定位置に収める。
function typeOn(g,word,x,y,size,elapsed,style,gap=0){
  const chars=[...word];
  for(const [i,c] of chars.entries()){
    const start=.43*i/(chars.length-1);
    if(elapsed<start)continue;
    const u=ramp(elapsed-start,0,.27);
    const cx=x+size*(i+.5)+(i>=2?gap:0);
    g.save();
    g.translate(cx,y);
    g.globalAlpha*=.2+.8*Math.min(1,u*2.5);
    g.rotate(-1.25*(1-u));
    g.scale(.16+.84*u,.63+.37*u+.16*Math.sin(u*Math.PI));
    letter(g,c,0,0,size,{...style,align:'center'});
    g.restore();
  }
}

function stationName(g,r,dt){
  const t=dt-cues.typing;
  if(t<0)return;
  typeOn(g,r.city,90,66,74,t,red);
  typeOn(g,'駅名'+r.name+'駅',90,157,84,t,white,43);
  const p=clamp(t/.7);
  const scale=1+.28*Math.exp(-5*p)*Math.sin(3*Math.PI*p)-.60*(1-ramp(p,0,.25));
  g.save();
  g.translate(bigX,bigY);
  g.globalAlpha*=.1+.9*ramp(p,0,.27);
  g.scale(scale,scale);
  const grad=g.createLinearGradient(0,-61,0,58);
  grad.addColorStop(0,'#ff5937');grad.addColorStop(.47,'#ed1923');grad.addColorStop(1,'#ac001d');
  letter(g,r.name+'駅',0,0,120,{...red,fill:grad,align:'right',border:.085,rim:.04,drop:.04});
  g.restore();
}

function logo(g,icon){
  const x=1811,y=bigY+1;
  circle(g,x,y,62,'#07121b');
  circle(g,x,y,59,'#fff');
  g.save();g.beginPath();g.arc(x,y,55,0,2*Math.PI);g.clip();
  g.drawImage(icon,x-55,y-55,110,110);
  g.restore();
}

// 同じ時刻の縦スクロール量は常に同じ。カンマと人の位置を固定し、
// 左端から順に制動する。最終桁の残り距離は1.80秒で初めてゼロになる。
function travel(u){
  const braking=.22,slow=.08;
  return u>=braking?u-slow:u*(1-slow*(2-u/braking)/braking);
}
function roulette(g,record,t){
  if(t<cues.roulette_start)return;
  const formatted=fmt(record.value),digits=String(record.value).length;
  const y=259,size=100;
  letter(g,'2024年乗車',90,y,72,white);
  g.save();
  const bump=Math.sin(Math.PI*clamp((t-cues.value_fix)/.32));
  g.translate(505,y);
  g.scale(1+.051*bump,1+.067*bump);
  g.font=face(size);
  const step=g.measureText('0').width;
  let x=0,k=0;

  for(const c of formatted){
    if(c===','){
      letter(g,c,x,-4,91,{...white,drop:.03});
      x+=g.measureText(c).width;
      continue;
    }
    const stop=1.04+(cues.value_fix-1.04)*k/(digits-1);
    const dt=Math.max(0,stop-t);
    // 最後の0.22秒は等減速。開始時には全桁が正面を向く。
    const total=travel(stop-cues.roulette_start);
    const spin=travel(dt)/total*(5+2*k);
    const head=+c-Math.ceil(spin);
    const offset=Math.ceil(spin)-spin;
    for(let i=0;i<=(offset?1:0);i++){
      const digit=String(((head+i)%10+10)%10);
      // ドラムの奥側ほど字面を短くする。切れた数字が上下段に触れない。
      const z=i-offset,side=Math.abs(z);
      g.save();
      g.translate(x+step/2,z*52);
      g.scale(1,1-side);
      g.globalAlpha*=1-side*side;
      letter(g,digit,0,0,size,{...white,align:'center',border:.079});
      g.restore();
    }
    x+=step;k++;
  }
  letter(g,'人',x+9,0,84,white);
  g.restore();
}

function reveal(g,text,x,y,size,t,style){
  if(t<0)return;
  const k=ramp(t,0,.23);
  g.save();g.globalAlpha*=.26+.74*k;
  letter(g,text,x,y+(1-k)*10,size,style);g.restore();
}
// 半透過の箱。文字の縁取りはそのまま、街は透けて見える。
const glass='rgba(5,14,28,.60)';
function pane(g,x,y,w,h){
  rect(g,x,y,w,h,24,glass);
  g.strokeStyle='rgba(255,255,255,.34)';g.lineWidth=2.5;
  g.beginPath();g.roundRect(x,y,w,h,24);g.stroke();
}
function facts(g,r,dt){
  const k=ramp(dt,cues.typing-.12,cues.typing+.25);
  if(k<=0)return;
  g.font=face(100);
  const wide=505+g.measureText(fmt(r.value)).width+112;
  g.save();g.globalAlpha*=k;pane(g,62,16,wide-62,396);g.restore();
}
// 右側：駅まわりの出来事。読み上げで触れる順に出す。
function happenings(g,r,{dt,shot}){
  const x=1250,w=630,y=boxTop(r),h=856-y,times=shot.station===r.name?shot.reveal:r.events.map(()=>99);
  const k=ramp(dt,times[0]-.45,times[0]-.1);
  if(k<=0)return;
  g.save();g.globalAlpha*=k;
  pane(g,x,y,w,h);
  letter(g,'駅まわりの出来事',x+28,y+42,36,{...white,fill:'#ffec22',border:.1});
  r.events.forEach(({date,text},i)=>{
    const t=dt-times[i];
    if(t<=0)return;
    const u=ramp(t,0,.28),row=y+94+100*i;
    g.save();g.globalAlpha*=u;g.translate(26*(1-u),0);
    circle(g,x+40,row,9,'#ff8616');
    letter(g,date,x+62,row,34,{...white,fill:'#ffc36b',border:.1});
    letter(g,text,x+62,row+45,40,{...white,border:.1,width:w-88});
    g.restore();
  });
  g.restore();
}
// 字幕：読み上げと同じ文
function speech(g,t,center){
  const q=caption(t);
  if(!q)return;
  const n=q.rows.length;
  q.rows.forEach((text,i)=>letter(g,text,center?960:72,n===1?1004:975+60*i,center?50:46,
    {...white,border:.115,align:center?'center':'left',width:center?1500:1130}));
}
function intro(g,t,icon){
  const k=ramp(t,.15,.55);
  g.save();g.globalAlpha*=k;
  pane(g,60,28,1800,902);
  letter(g,'JR東海道線　東京〜熱海の20駅',960,102,82,{...red,align:'center'});
  letter(g,'乗車人員の23年間の増減と、その理由',960,204,70,{...white,fill:'#ffec22',align:'center'});
  letter(g,'2001年度と2024年度の1日平均乗車人員を比較',960,284,46,{...white,align:'center'});
  g.restore();
  wholeLine(g,t-.9);
  g.save();g.globalAlpha*=k;logo(g,icon);g.restore();
}
function station(g,d,cities,icon){
  const {record:r,dt}=d;
  if(dt>=1&&d.target)annotations(cities.district(d.target),g,d);
  title(g,r);
  facts(g,r,dt);
  route(g,d);
  happenings(g,r,d);
  logo(g,icon);
  stationName(g,r,dt);
  roulette(g,r,dt);
  // 2001年の人数は小さく、増減率は2024年の行と同じ大きさで
  const past='2001年 '+fmt(r.first)+'人';
  reveal(g,past,90,364,50,dt-cues.pct,{...white,border:.108});
  g.font=face(50);
  reveal(g,signed(r.pct),90+g.measureText(past).width+34,358,88,dt-cues.pct,
    {fill:r.pct>=0?'#ff9b2e':'#68d8ff',border:.1});
}

export function overlay(g,d,cities,icon){
  if(d.opening){
    const len=opening.end-opening.start;
    g.save();g.globalAlpha=1-ramp(d.clock,len-.75,len-.2);
    intro(g,d.clock,icon);
    g.restore();
    return speech(g,d.t,true);
  }
  if(!d.summary){station(g,d,cities,icon);return speech(g,d.t);}
  if(d.dt<.6){
    g.save();
    g.globalAlpha=1-ramp(d.dt,0,.6);
    station(g,{index:records.length-1,record:records.at(-1),dt:60+d.dt,shot:d.shot},cities,icon);
    g.restore();
  }else{
    // 下に字幕の場所を空ける
    g.save();g.translate(960*.12,-4);g.scale(.88,.88);summary(g,d.dt);g.restore();
  }
  speech(g,d.t,true);
}
