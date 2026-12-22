import {V} from './city-model.js';
import {direct,ramp,records} from './direction.js';
import {face,letter,rule,circle} from './type.js';
import {reserved} from './route.js';

function project(data,p){
  const v=p.clone().project(data.camera);
  return [960*(1+v.x),540*(1-v.y),v.z];
}
let busy=[],off=[];
function clear(x0,y0,x1,y1){
  return x0>32&&x1<1888&&y0>30&&y1<1045&&
    ![...off,...busy].some(([l,t,r,b])=>l<x1&&x0<r&&t<y1&&y0<b);
}
function visible(data,point){
  const [x,y,z]=project(data,point);
  if(z<0||z>1||!clear(x-16,y-16,x+16,y+16))return null;
  const ray=data.camera.position.clone().sub(point);
  const length=ray.length();
  for(let k=5;k<Math.min(length,1450);k+=3){
    const v=point.clone().addScaledVector(ray,k/length);
    if(Math.abs(v.x)>756||Math.abs(v.z)>756)break;
    if(data.roofAt(v.x,v.z)+data.floorAt(v.x,v.z)>v.y+2.4)return null;
  }
  return [x,y];
}

// 名札の出ている区間全部で、屋根の点が動く範囲と文字を包む矩形を予約。
// 1コマずつ再配置せず、線も含めてほかの表示から離す。
function place(q,start,end,points,cards){
  busy=cards.filter(c=>c.start<end+.3&&start<c.end+.3).map(c=>c.area);
  const found=seat(q,start,end,points);
  busy=[];
  return found;
}
function seat(q,start,end,points){
  const xs=points.map(p=>p[0]),ys=points.map(p=>p[1]);
  const l=Math.min(...xs)-13,r=Math.max(...xs)+13;
  const top=Math.min(...ys)-13,bottom=Math.max(...ys)+13;
  const x=(l+r)/2,y=(top+bottom)/2,w=q.width/2+10;
  if(!clear(l,top,r,bottom)||r-l>620||bottom-top>420)return null;
  for(const cy of [top-55,bottom+55,top-36,bottom+36]){
    for(const cx of [x,x-w*.55,x+w*.55,x-w,x+w]){
      if(!clear(Math.min(l,cx-w),Math.min(top,cy-26),Math.max(r,cx+w),Math.max(bottom,cy+26)))continue;
      return {...q,cx,cy,start,end,area:[Math.min(l,cx-w)-12,Math.min(top,cy-30)-10,Math.max(r,cx+w)+12,Math.max(bottom,cy+30)+10]};
    }
  }
  // 2本の線の間など上下の余裕が少ない場合は、横へ引く。
  for(const cx of [l-42-w,r+42+w]){
    for(const cy of [y,630]){
      if(!clear(Math.min(l,cx-w),Math.min(top,cy-25),Math.max(r,cx+w),Math.max(bottom,cy+25)))continue;
      return {...q,cx,cy,start,end,area:[Math.min(l,cx-w)-12,Math.min(top,cy-30)-10,Math.max(r,cx+w)+12,Math.max(bottom,cy+30)+10]};
    }
  }
  return null;
}

export function planLabels(data,setView){
  const {station,meta,s}=data;
  // 出来事の箱は、出る少し前から空けておく
  const record=records.find(r=>r.name===station),shown=s.reveal[0]-.8;
  const keep=t=>{off=reserved(record,t>shown);};
  // 現在の正式な表記に直す（地図データの名前 → 画面の名前）
  const rename={'Kyodo Corty':'経堂コルティ','ODAKYU湘南GATE':'ODAKYU湘南GATE','厚木MYLOAD 1':'本厚木ミロード','小田急百貨店町田店':'小田急百貨店 町田店','京王百貨店新宿店':'京王百貨店 新宿店',
    '湘南台温泉;らく':'湘南台温泉 らく','一般社団法人日本音楽著作権協会':'JASRAC','大和市市民交流拠点 ポラリス-PoLaRiS-':'大和市 ポラリス','タワー棟':'ミナカ小田原','Recipe SHIMOKITA':'レシピ シモキタ','Odakyu OX 向ヶ丘遊園店':'Odakyu OX'};
  const list=meta.landmarks.map(({name,x,y,h})=>[rename[name]??name,x,h,-y]);
  const meter=document.createElement('canvas').getContext('2d');
  meter.font=face(38);
  const candidates=list.map(([text,x,h,z])=>({
    text,point:V(x,Math.max(h,data.roofAt(x,z)+data.floorAt(x,z)+.5),z),width:Math.min(430,meter.measureText(text).width)
  }));
  const times=Array.from({length:Math.floor((s.end-s.start-1.6)/.2)},(_,i)=>1.2+i*.2);
  const paths=times.map(t=>{
    setView(data,direct(s.start+t));keep(t);
    return candidates.map(q=>visible(data,q.point));
  });
  data.heights=candidates.map(q=>`${q.text} ${data.roofAt(q.point.x,q.point.z).toFixed(0)}m(${q.point.x|0},${-q.point.z|0})`);
  const cards=[];
  // 長く出せる名札から順に決める。同じ建物は2回まで、同時に出すのは3つまで。
  for(let n=45;n>=13;n-=4){
    for(const [i,q] of candidates.entries()){
      for(let j=0;j+n<times.length;j++){
        const mine=cards.filter(c=>c.text===q.text);
        if(mine.length===2)break;
        const a=times[j],b=times[j+n];
        if(mine.some(c=>c.start<b+1.5&&a<c.end+1.5))continue;
        if(cards.filter(c=>c.start<b+.3&&a<c.end+.3).length>=3)continue;
        const points=paths.slice(j,j+n+1).map(row=>row[i]);
        keep(b);
        const found=points.every(Boolean)&&place(q,a,b,points,cards);
        if(found)cards.push(found);
      }
    }
  }
  // 残りは、文字が建物の点に付いて動く名札にする。1コマずつ、ほかの表示と重ならないことを確かめる。
  const areaAt=(c,k)=>{
    if(!c.path)return c.area;
    return c.path[k]&&box(c,c.path[k]);
  };
  const box=(c,[x,y])=>{
    const w=c.width/2+12,cx=x+c.ox,cy=y+c.oy;
    return [Math.min(x-14,cx-w),Math.min(y-14,cy-30),Math.max(x+14,cx+w),Math.max(y+14,cy+30)];
  };
  for(let n=45;n>=11;n-=2){
    for(const [i,q] of candidates.entries()){
      for(let j=0;j+n<times.length;j++){
        const mine=cards.filter(c=>c.text===q.text);
        if(mine.length===2)break;
        const a=times[j],b=times[j+n];
        if(mine.some(c=>c.start<b+1.5&&a<c.end+1.5))continue;
        const near=cards.filter(c=>c.start<b+.3&&a<c.end+.3);
        if(near.length>=3)continue;
        const path=paths.map(row=>row[i]);
        if(!path.slice(j,j+n+1).every(Boolean))continue;
        const w=q.width/2;
        for(const [ox,oy] of [[0,-78],[w*.7,-78],[-w*.7,-78],[0,-130],[w*.7,-130],[-w*.7,-130],[0,78],[w*.7,78],[-w*.7,78],[w+50,0],[-w-50,0]]){
          const c={...q,start:a,end:b,ox,oy,path};
          let fine=true;
          for(let k=j;k<=j+n&&fine;k++){
            keep(times[k]);
            busy=near.filter(o=>o.start<=times[k]+.3&&times[k]<=o.end+.3).map(o=>areaAt(o,k)).filter(Boolean);
            fine=clear(...box(c,path[k]));
          }
          busy=[];
          if(fine){cards.push(c);break;}
        }
      }
    }
  }
  return cards;
}

export function annotations(data,g,d){
  for(const q of data.labels){
    if(d.dt<q.start||d.dt>=q.end)continue;
    const {width}=q;
    const [x,y]=project(data,q.point);
    const cx=q.path?x+q.ox:q.cx,cy=q.path?y+q.oy:q.cy;
    const elbow=cx+Math.sign(x-cx)*Math.min(Math.abs(x-cx),width*.39);
    g.save();
    g.globalAlpha*=(.1+.9*ramp(d.dt,q.start,q.start+.24))*ramp(d.dt,q.end,q.end-.24);
    g.lineCap='round';
    rule(g,x,y,elbow,cy,'#071521',8);
    rule(g,x,y,elbow,cy,'#fff',3.5);
    circle(g,x,y,10,'#071521');circle(g,x,y,6,'#fff');
    letter(g,q.text,cx,cy,38,{align:'center',width,fill:'#fff',border:.106});
    g.restore();
  }
}
