import {cues,records,clamp,ramp,fmt,signed,caption,opening} from './direction.js';
import {emphasis,letter,circle,face,rect} from './type.js';
import {route,wholeLine,boxTop} from './route.js';
import {annotations} from './landmarks.js';
import {summary} from './summary.js';

const rough=new Set(['中央林間','開成','小田原']);   // 建物の高さに推定を含む駅
const about=(r,s)=>(r.estimated?'約':'')+s;
const red={...emphasis,fill:'#e61520',outline:'#fff',border:.096,rim:.028,drop:.046};
const white={fill:'#fff',border:.099};
const bigX=1718,bigY=968;

function title(g,record){
  letter(g,'1日平均乗降人員｜小田急線',1840,62,54,{...red,align:'right'});
  letter(g,(record.pair?'小田急永山と小田急多摩センターの合計':'乗った人と降りた人の合計（小田急線のみ）'),1840,128,32,
    {...white,border:.115,align:'right'});
const notes=['※増減の理由は推定'+(rough.has(record.name)?'／建物の高さは一部推定':''),...(record.estimated?['※2001年は乗車人員の2倍で推定']:[])];
  notes.forEach((q,i)=>letter(g,q,1840,174+36*i,28,{...white,border:.12,align:'right'}));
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
  typeOn(g,'駅名'+r.title+(r.pair?'':'駅'),90,157,r.pair?74:84,t,white,43);
  const p=clamp(t/.7);
  const scale=1+.28*Math.exp(-5*p)*Math.sin(3*Math.PI*p)-.60*(1-ramp(p,0,.25));
  g.save();
  g.translate(bigX,bigY);
  g.globalAlpha*=.1+.9*ramp(p,0,.27);
  g.scale(scale,scale);
  const grad=g.createLinearGradient(0,-61,0,58);
  grad.addColorStop(0,'#ff5937');grad.addColorStop(.47,'#ed1923');grad.addColorStop(1,'#ac001d');
  const word=r.title+(r.pair?'':'駅');g.font=face(120);
  letter(g,word,0,0,Math.min(120,120*520/g.measureText(word).width),{...red,fill:grad,align:'right',border:.085,rim:.04,drop:.04});
  g.restore();
}

// ?nologo=1：アイコンを描かない（tools/finish.py が最後に重ねる）。
const nologo=new URLSearchParams(location.search).has('nologo');
function logo(g,icon){
  if(nologo)return;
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
  letter(g,'2024年乗降',90,y,72,white);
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
  let wide=505+g.measureText(fmt(r.value)).width+112;
  g.font=face(r.pair?74:84);
  wide=Math.max(wide,90+(r.pair?74:84)*([...r.title].length+(r.pair?2:3))+43+30);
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
// 車両の写真（graphics/photos。公開リポジトリには入れていない）
const photos={},models={gse:'ロマンスカー GSE','5000':'5000形','3000a':'3000形','3000b':'3000形'};
export async function loadPhotos(){
  await Promise.all(['full_3000',...Object.keys(models)].map(async n=>{
    const im=new Image();im.src=new URL('../photos/'+n+'.jpg',import.meta.url).href;await im.decode();photos[n]=im;
  }));
}
// 白いふちの写真カード。右から入り、少しずつ寄る。
function snapshot(g,name,x,y,w,t,len){
  const k=ramp(t,0,.32);if(k<=0)return;
  const h=w/1.5,z=1+.07*t/len;
  g.save();g.globalAlpha*=k;g.translate((1-k)*90,0);
  g.shadowColor='rgba(0,0,0,.5)';g.shadowBlur=26;g.shadowOffsetY=8;
  rect(g,x-9,y-9,w+18,h+18,20,'#fff');g.shadowColor='transparent';
  g.save();g.beginPath();g.roundRect(x,y,w,h,13);g.clip();
  g.imageSmoothingQuality='high';g.drawImage(photos[name],x-w*(z-1)/2,y-h*(z-1)/2,w*z,h*z);g.restore();
  letter(g,models[name],x+22,y+h-36,40,{...white,border:.12});g.restore();
}
const COVER=2.2;   // 最初の数秒は写真を全面に
// 冒頭：上に調べたこと、左下に路線図、右に映している駅の名前。あいだは街を見せる。
function intro(g,d,icon){
  const t=d.clock,k=ramp(t,.15,.55),{station:name,dt,photo,start,end}=d.stop,first=!d.stop.index;
  if(t<COVER){
    const z=1.02+.03*t;g.save();g.globalAlpha*=1-ramp(t,COVER-.35,COVER);g.imageSmoothingQuality='high';
    g.drawImage(photos.full_3000,960-960*z,540-540*z,1920*z,1080*z);g.restore();
  }
  g.save();g.globalAlpha*=k;
  pane(g,60,24,1800,246);
  letter(g,'小田急線　乗り降りが大きく変わった14か所',960,88,80,{...red,align:'center'});
  letter(g,'乗降人員の23年間の増減と、その理由',960,170,58,{...white,fill:'#ffec22',align:'center'});
  letter(g,'2001年度と2024年度の1日平均乗降人員を、全70駅で比較',960,232,42,{...white,align:'center'});
  g.save();g.globalAlpha*=ramp(t,COVER-.3,COVER+.1);pane(g,60,592,1090,350);g.translate(48,398);g.scale(.62,.62);g.translate(-24,-38);wholeLine(g,t-COVER,name,t);g.restore();
  logo(g,icon);
  g.restore();
  const late=first?COVER-.25:.12;
  if(photo)snapshot(g,photo,1190,306,655,dt-late,end-start);
  const p=clamp((dt-late)/.6);
  if(p<=0)return;
  g.save();g.translate(1720,856);g.globalAlpha*=ramp(p,0,.3);
  const z=1-.4*(1-ramp(p,0,.4));g.scale(z,z);
  g.font=face(112);
  letter(g,name+'駅',0,0,Math.min(112,112*540/g.measureText(name+'駅').width),{...red,align:'right',border:.085,rim:.04,drop:.04});g.restore();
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
  const past='2001年 '+about(r,fmt(r.first))+'人';
  reveal(g,past,90,364,50,dt-cues.pct,{...white,border:.108});
  g.font=face(50);
  reveal(g,about(r,signed(r.pct)),90+g.measureText(past).width+34,358,88,dt-cues.pct,
    {fill:r.pct>=0?'#ff9b2e':'#68d8ff',border:.1});
}

export function overlay(g,d,cities,icon){
  if(d.opening){
    const len=opening.end-opening.start;
    g.save();g.globalAlpha=1-ramp(d.clock,len-.75,len-.2);
    intro(g,d,icon);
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
