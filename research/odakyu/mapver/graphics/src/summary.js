import {closing,factTime,ramp,fmt,signed,records} from './direction.js';
import {face,rect,circle,rule} from './type.js';

const ink='#10243a', muted='#36516a',paper='rgba(255,255,255,.94)';
function type(g,text,x,y,size,color=ink,align='left',width=1800){
  g.font=face(size);
  g.fillStyle=color;
  g.textBaseline='middle';
  g.textAlign=align;
  g.fillText(text,x,y,width);
}

function enter(g,dt,draw,interval=.34){
  if(dt<0)return;
  const k=ramp(dt,0,interval);
  g.save();
  g.globalAlpha*=ramp(dt+1/60,0,interval);
  g.translate(0,18*(1-k));
  draw();
  g.restore();
}

function plate(g,x,y,w,h){
  g.save();
  g.shadowColor='#071b3666';
  g.shadowBlur=13;g.shadowOffsetY=5;
  rect(g,x,y,w,h,22,paper);
  g.restore();
}

function highlights(g,t){
  const x=330,w=1260;
  enter(g,t-closing.summary_title,()=>{
    plate(g,x,56,w,115);
    rect(g,x+18,73,223,81,14,ink);
    type(g,'まとめ',x+129,113,52,'white','center');
    type(g,'増えた人数 TOP3（14か所の中で）',x+283,113,54);
  });
  for(const [i,row] of MAPV.summary.top.entries()){
    const y=518-i*132;
    enter(g,t-closing['top'+(i+1)],()=>{
      plate(g,x,y-59,w,118);
      const color=['#ffce45','#ccdae6','#e6a879'][i];
      rect(g,x+18,y-42,170,84,15,color);
      type(g,(i+1)+'位',x+103,y,60,ink,'center');
      type(g,row.name+(row.name.includes('・')?'':'駅'),x+236,y,row.name.includes('・')?52:68,ink,'left',500);
      type(g,(row.estimated?'約':'')+'+'+fmt(row.value),x+w-123,y,82,i?ink:'#b72319','right');
      type(g,'人',x+w-108,y+6,59);
    });
  }
  MAPV.summary.facts.forEach((text,i)=>{
    enter(g,t-factTime(i),()=>{
      const y=640+88*i;
      rect(g,x,y-40,w,80,14,paper);
      circle(g,x+40,y,11,ink);
      circle(g,x+40,y,7,'#ff8616');
      type(g,text,x+76,y,54,ink,'left',w-98);
    });
  });
}

const sources=[
  '出典：東京都統計年鑑、小田急電鉄の公表値ほか。「約」は2001年度の乗車人員を2倍した推定値。永山・多摩センターは2駅の合計',
  '国土地理院 標高タイル・ベクトルタイル／国土交通省 3D都市モデル Project PLATEAU を加工して作成／Overture Maps Foundation',
  '© OpenStreetMap contributors ／ 音声：VOICEVOX:青山龍星'
];
function list(g,dt){
  enter(g,dt,()=>{
    plate(g,117,48,1686,984);
    type(g,'1日平均乗降人員',960,111,58,ink,'center');
    rule(g,960,185,960,843,'#a4b5c3',2);
    for(const x of [162,988]){
      rect(g,x,173,770,62,12,ink);
      type(g,'駅名',x+26,204,33,'white');
      type(g,'2024年度',x+480,204,33,'white','right');
      type(g,'2001年度から',x+744,204,33,'white','right');
    }
    rule(g,162,862,1758,862,muted,3);
    sources.forEach((txt,i)=>type(g,txt,172,900+43*i,i===1?24:27,ink,'left',1576));
  });
  records.forEach((r,i)=>{
    const row=i%7,x=i<7?162:988,y=284+84*row;
    enter(g,dt-.02-.025*row,()=>{
      if(row%2)rect(g,x,y-41,770,82,6,'#e6f0f6bf');
      type(g,r.title,x+26,y,r.pair?30:42,ink,'left',228);
      type(g,fmt(r.value)+'人',x+480,y,42,ink,'right');
      type(g,(r.estimated?'約':'')+signed(r.pct),x+744,y,42,r.pct>0?'#da5900':'#0087c8','right');
    },.34);
  });
}

export function summary(g,t){
  // 板が無い瞬間を作らず、一覧が重なってから前の板を消す。
  if(t<closing.list+.3){
    g.save();
    g.globalAlpha*=1-ramp(t,closing.list+.05,closing.list+.3);
    highlights(g,t);
    g.restore();
  }
  if(t>=closing.list)list(g,t-closing.list);
}
