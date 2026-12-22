import {C,label,rule,circle,emphasis,rect} from './type.js';
import {at} from './cues.js';
import {clamp,ramp,mix,rate,signed} from './direction.js';
import {borders} from './map-data.js';

// 名札の左右の順番を守って、同じ側の引き出し線が交差しないように配る。
function spread(list,left,right){
  let edge=left;
  for(const p of list){
    p.x=Math.max(edge+p.w,p.base[0]);edge=p.x+p.w+9;
  }
  edge=right;
  for(const p of list.slice().reverse()){
    p.x=Math.min(edge-p.w,p.x);edge=p.x-p.w-9;
  }
}
function border(g,x,y,up,down){
  g.save();g.setLineDash([14,10]);
  rule(g,x,y-up,x,y+down,'#1c263fc2',9);
  rule(g,x,y-up,x,y+down,'#fff8cd',4);
  g.restore();
}
export function drawNames(g,d,all,v){
  const {t,line,s,names}=d,[a,b,wide]=v.region;
  const full=b-a===20,compact=full&&!wide;

  const exit=1-ramp(d.approach,.05,.26);
  const alpha=v.shift*exit;
  if(!alpha||s.id==='p2_tokyo'&&!names.length||s.id==='opening'&&line!=='0-4'&&!names.length||s.id==='defs'&&line==='1-2')return;
  g.save();g.globalAlpha*=alpha;
  const shown=all.slice(a,b+1);
  for(const q of borders){
    if(q.i<=a||q.i>b)continue;
    const [x,y]=all[q.i].base.map((v,k)=>(v+all[q.i-1].base[k])/2);

    if(s.id==='p2_yugawara'||wide){
      const size=wide?26:38;
      const top=wide?(q.i===3?77:455):253;
      label(g,q.pref,Math.max(113,x-16),top,size,C.light,'right');
      label(g,all[q.i-1].pref,Math.max(145,x+16),top,size,C.light);

    }
  }
  if(line==='W1-1'||line==='R-3f'){
    const [x,y]=all[10].base;border(g,x+30,y,175,180);
  }
  const size=wide?35:compact?37:b-a>=7?34:47;
  const tags=shown.filter(p=>{
    if(s.kind==='station')return p.chosen;
    if(s.id==='opening'&&line!=='0-4')return p.chosen;
    if(compact)return p.chosen;
    return true;
  }).reverse();
  // 年・順位の発表前に、地図上の選択駅より先の札は出さない。
  if(!tags.length){g.restore();return;}
  for(const [i,p] of tags.entries()){
    p.upper=compact||s.kind==='station'||i%2===1;
    p.w=Math.max(p.name.length*size/2+10,p.nodata?66:0);
    if(p.chosen&&!wide)p.w+=8;
    const [x,y]=p.upper?p.tip:p.base;
    const short=b-a<7;
    p.y=p.upper?Math.min(y-(short?103:67),wide?338:short?318:336):Math.max(y+(short?110:72),wide?722:short?723:704);
    p.y=Math.max(s.kind==='station'?256:wide?185:238,Math.min(p.nodata?746:783,p.y));
    if(wide&&p.i===0)p.y=519;
    if(wide&&p.i===1)p.y=174;
    if(wide&&p.i===2)p.y=620;
    if(wide&&p.i===3)p.y=177;
    if(wide&&p.i===19)p.y=520;
    if(wide&&p.i>3&&p.i<19)p.y=p.upper?383:739;
    if(p.nodata)p.y=p.upper?p.y-19:p.y;
    if(s.id==='p2_yugawara'){p.y=703;p.upper=false;}
    if(s.id==='p1_shonan')p.y=p.upper?314:708;
  }
  for(const side of [true,false])spread(tags.filter(q=>q.upper===side),35,wide?1882:1057);
  if(s.id==='p1_shonan'&&t>=at('SN-3',1)){
    const p=ramp(t,at('SN-3',1),at('SN-3',1)+2.8);
    const path=[all[7].base,all[6].base,all[5].base,[820,193]];
    const draw=(ink,w)=>{
      g.strokeStyle=ink;g.lineWidth=w;g.lineJoin='round';g.beginPath();g.moveTo(...path[0]);
      for(let j=1;j<4;j++){
        const k=clamp(p*3-j+1);
        if(k)g.lineTo(...path[j].map((x,i)=>mix(path[j-1][i],x,k)));
      }g.stroke();
    };
    draw('#092235',19);draw('#fff',14);draw('#d82654',9);
    if(p>.97){
      g.fillStyle='#c8224c';g.beginPath();g.moveTo(820,181);g.lineTo(838,215);g.lineTo(804,215);g.fill();
      label(g,'新宿方面',789,201,37,C.red,'right',260,emphasis);
    }
  }
  for(const p of tags){
    const [x,y]=p.upper?p.tip:p.base;
    const ink=p.chosen?'#ffe999':'#fafafa';
    for(const [color,w] of [['#041320',8],[ink,3.5]]){
      rule(g,x,y,p.x,p.y,color,w);
    }
    circle(g,x,y,6.6,'#0b1721');circle(g,x,y,4.6,ink);
  }
  for(const p of tags){
    const normal=wide||compact?size:size+3;
    label(g,p.name,p.x,p.y,p.chosen?normal+5:normal,p.chosen?C.red:C.light,'center',2*p.w,p.chosen?emphasis:undefined);
    if(p.nodata){
      const y=p.y+size+9;rect(g,p.x-68,y-20,136,43,9,'#101c30');
      label(g,'掲載なし',p.x,y,29,C.pale,'center');
    }
    if(s.id==='p2_yugawara'&&(line==='W2-6'||d.after(p.i===19?5:6))){
      const r=rate(p.name,s.from,s.to,line==='W2-6'?'other':'all');
      label(g,signed(r),p.x,783,55,r<0?C.blue:C.orange,'center',240,emphasis);
    }
  }
  g.inspectMap?.(tags);
  g.restore();
}
