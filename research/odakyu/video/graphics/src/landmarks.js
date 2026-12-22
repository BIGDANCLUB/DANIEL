import {at} from './cues.js';
import {V} from './city-model.js';
import {C,label,rule,circle,emphasis} from './type.js';
import {ramp,down,stationStart} from './direction.js';
import {drawRoutes} from './city-rail.js';

// 東京・品川の既存アンカーと、今回 OSM 名称点を屋根面に照合したアンカー。
const real={
  東京:[['丸の内駅舎',-70.307,27.06,25.499,426,710],['JPタワー（KITTE）',-157.976,203.952,135.355,849,307]],
  品川:[['アトレ品川',199.421,100.384,-42.151,293,300],['品川グランドコモンズ',174.7,151.63,225.2,829,468]]
};
import {setView} from './city.js';
import {direct} from './direction.js';
const cues={
 '品川グランドコモンズ':['S1-4',2], '丸の内駅舎':['T1-3',3], 'カレッタ汐留':['T1-5',2],
 'テラスモール湘南':['TJ-4','テラスモール','TJ-5'],'Plaza West':['KW-4','ラゾーナ','KW-5'],
 'Plaza East':['KW-4','ラゾーナ','KW-5'],'ラスカ熱海':['AT-5','ラスカ'],'ららぽーと湘南平塚':['M2-2',2]
};
const denseTop=shot=>shot.id.startsWith('R-')||shot.low||['OD-4','M2-4','O2-4','OD-2'].includes(shot.id);
const project=(data,p)=>{
  const v=p.clone().project(data.camera);
  return [960*(1+v.x),540*(1-v.y),v.z];
};
// ショット中の移動範囲を最初に調べる。1コマずつ名札を置き直すと位置が飛ぶ。
export function landmarks(data,s,shot){
  const {station,meta}=data;
  const memo=data.labels??=new Map();
  if(memo.has(shot))return memo.get(shot);
  const start=shot.id==='0-2'?at('0-2','熱海'):shot.start+(shot.id==='R-6'?1.1:0),end=shot.end;
  const second=station===shot.pair;
  const pair=!!shot.pair,opening=s.id==='opening',inset=['TJ-0','KW-0'].includes(shot.id);
  const y0=second?549:pair?247:opening&&shot.id!=='0-1'?412:denseTop(shot)?306:274;
  const y1=pair&&!second?468:pair?808:inset?612:717;
  // YK-6 の低い視線では相鉄ジョイナスの屋根が手前の棟に隠れる。
  const list=real[station]??meta.landmarks.filter(({name},i)=>!(
    station==='辻堂'&&i===1||station==='熱海'&&i===2||shot.id==='YK-6'&&name==='相鉄ジョイナス'
  )).map(({name,x,y,h})=>[name,x,h,-y]);
  const p=data.mainPoint.clone();p.y+=6;
  const candidates=[{text:'JR '+station+'駅',point:p,station:true},
    ...list.map(([text,x,h,z])=>({text,point:V(x,h,z)}))];
  for(const q of candidates)q.path=[];
  for(let j=0;j<=10;j++){
    const d=direct(start+(end-start-.0001)*j/10);
    setView(data,d);
    for(const q of candidates){
      const [x,y,z]=project(data,q.point);
      q.path.push([x,y]);
      if(x<33||x>1039||y<y0-7||y>y1+(q.station&&station==='真鶴'?100:23)||z>1||z<0)q.clipped=true;
      if(q.station||q.clipped||q.occluded)continue;
      const ray=data.camera.position.clone().sub(q.point);
      for(let k=5;k<Math.min(ray.length(),1450);k+=3){
        const v=q.point.clone().addScaledVector(ray,k/ray.length());
        if(Math.abs(v.x)>756||Math.abs(v.z)>756)break;
        if(data.roofAt(v.x,v.z)+data.floorAt(v.x,v.z)>v.y+2.4){q.occluded=true;break;}
      }
    }
  }
  const chosen=candidates.filter(q=>q.station||!q.clipped&&!q.occluded).slice(0,pair?3:4);
  const boxes=[],cards=[];
  for(const q of chosen){
    const w=q.station?305:Math.min(375,q.text.length*39),h=q.station?62:54;
    let best=1e9,pos;
    const [mx,my]=q.path[5];
    for(let cy=y0;cy<=y1;cy+=21)for(let cx=36+w*.5;cx<1035-w*.5;cx+=28){
      if(boxes.some(b=>Math.abs(b.cx-cx)<(b.w+w)*.5+23&&Math.abs(b.cy-cy)<(b.h+h)*.5+11))continue;
      if(chosen.some(b=>b.path.some(([u,v])=>Math.abs(u-cx)<w*.5+37&&Math.abs(v-cy)<h*.5+35)))continue;
      const cost=Math.hypot(cx-mx,(cy-my)*1.16)+.25*Math.abs(cx-mx)+(cy>my&&q.station?40:0);
      if(cost<best){best=cost;pos={cx,cy,w,h};}
    }
    if(!pos&&!q.station)continue;
    if(!pos)pos={cx:225,cy:y0,w,h};
    boxes.push(pos);
    cards.push({...q,...pos,start:start+.07*cards.length,end,duration:.18});
  }
  memo.set(shot,cards);
  return cards;
}
export function highlight(text,d){
  const k=cues[text];
  if(!k)return false;
  if(d.recap)return d.focus===d.recap.name;
  if(d.insert)return d.t>=d.insert.reason;
  const [id,key,end=id]=k;
  return d.t>=at(id,key)&&d.t<=d.s.lines.find(q=>q.id===end)?.end;
}
export function annotations(data,g,d){
  const {t,s,insert}=d,alpha=ramp(d.approach,.75,.985);
  if(!alpha||d.station&&t<stationStart(s)||d.line==='1-2')return;
  g.save();g.globalAlpha*=alpha;
  if(d.pair){
    g.beginPath();g.rect(0,d.pair===data.station?510:0,1920,d.pair===data.station?570:510);g.clip();
  }
  drawRoutes(data,g,d);
  const project=p=>{const v=p.clone().project(data.camera);return [(1+v.x)*960,(1-v.y)*540];};
  const marks=landmarks(data,s,d.shot).filter(q=>t>=q.start&&t<q.end);
  if(d.line==='TJ-5'&&d.after(1)){
    const k=ramp(t,at('TJ-5',1),at('TJ-5',1)+1.25);
    // osm_area の高架歩道の節点を結ぶ。
    const deck=[[14,2],[12,54],[-9,53],[-18,52],[-51,73]].map(([x,y])=>V(x,6,-y));
    for(let i=1;i<deck.length;i++){
      const u=Math.min(1,Math.max(0,k*4-i+1));
      if(!u)continue;
      const a=project(deck[i-1]),b=project(deck[i-1].clone().lerp(deck[i],u));
      rule(g,...a,...b,'#152534',15);rule(g,...a,...b,'#ffcb5c',9);
      if(u<1||i===4){circle(g,...b,11,C.ink);circle(g,...b,7,'#ffcb5c');}
    }
  }
  const cards=[];
  for(const q of marks){
    const {point,cx,cy,text,station}=q;
    const [x,y]=project(point);
    if(q.clipped){
      cards.push({...q,x,y,k:1,hot:false});
      continue;
    }
    const hot=!station&&highlight(text,d);
    const k=station?1:ramp(t,q.start,q.start+q.duration)*ramp(t,q.end,q.end-.24);
    g.save();g.globalAlpha*=k;
    const accent=station?(d.pair&&d.focus===data.station?'#ffb234':'#9ddf3a'):hot?'#ffb234':'#fafafa';
    const elbow=cx+Math.sign(x-cx)*Math.min(Math.abs(x-cx),text.length*14);
    for(const [w,c] of [[8,'#071521'],[4,accent]]){
      rule(g,x,y,elbow,cy,c,w);rule(g,elbow,cy,cx,cy,c,w);
    }
    if(hot){
      const r=19+7*Math.sin(4.6*t);
      g.beginPath();g.arc(x,y,r,0,2*Math.PI);
      g.lineWidth=6;g.strokeStyle=accent;g.stroke();
    }
    circle(g,x,y,station?24:10,C.ink);circle(g,x,y,station?20:6,accent);
    if(station){circle(g,x,y,13,'#183823');circle(g,x,y,9,C.light);}
    g.restore();
    cards.push({...q,x,y,k,hot});
  }
  for(const {text,cx,cy,k,station,hot} of cards){
    g.save();g.globalAlpha*=k;
    label(g,text,cx,cy,station?45:hot?39:35,station?(d.pair&&d.focus===data.station?C.orange:C.green):hot?C.orange:C.light,'center',station?305:Math.min(375,text.length*39),station||hot?emphasis:undefined);
    g.restore();
  }
  g.inspectTags?.(cards);g.restore();
}
