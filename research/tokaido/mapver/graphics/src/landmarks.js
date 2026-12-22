import {V} from './city-model.js';
import {direct,ramp,records} from './direction.js';
import {face,letter,rule,circle} from './type.js';
import {reserved} from './route.js';

// 第3版で屋根面を照合した2駅の座標。ほかの施設は各地区の名札データから。
const real={
  東京:[['丸の内駅舎',-70.307,27.06,25.499],['JPタワー（KITTE）',-157.976,203.952,135.355]],
  品川:[['アトレ品川',199.421,100.384,-42.151],['品川グランドコモンズ',174.7,151.63,225.2]]
};
// 名札データに無い建物。OpenStreetMap の名前と位置（駅から東・北 m）。
const extra={
  // 4 つ目は実際の高さ（m）。近くで高さの合う屋根に点を置き、合わなければ出さない。
  東京:[['丸の内ビルディング',-253,-51,179],['新丸の内ビルディング',-209,120,198],['丸の内オアゾ',-5,213,160],
    ['グラントウキョウノースタワー',217,3,205],['サピアタワー',179,245,166],['鉄鋼ビルディング',288,84,136]],
  品川:[['太陽生命品川ビル',182,-160,144],['京急第1ビル',-177,21,54]],
  真鶴:[['まなづる図書館',328,-60]],
  鴨宮:[['ヨークマート',119,-320]],
  川崎:[['川崎ルフロン',-27,-194],['ミューザ川崎セントラルタワー',-190,-18],['ソリッドスクエア',240,386]],
  戸塚:[['ラピス戸塚2',106,70],['ラピス戸塚3',47,-31]],
  茅ケ崎:[['ヤマダデンキ',-218,216],['中南信用金庫',-96,288]],
  小田原:[['小田原商工会館',-15,-383],['国際医療福祉大学 小田原キャンパス',-195,-200]],
  熱海:[['月の栖 熱海聚楽ホテル',2,-296],['東横イン 熱海駅前',245,89]]
};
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
  const list=(real[station]??meta.landmarks.filter((q,i)=>!(
    station==='辻堂'&&i===1||station==='熱海'&&i===2
  )&&!['Plaza West','タワー棟'].includes(q.name))
    .map(({name,x,y,h})=>[({'Plaza East':'ラゾーナ川崎プラザ','加茂神社 社殿':'加茂神社'})[name]??name,x,h,-y])).concat((extra[station]??[]).flatMap(([name,x,y,tall])=>{
      if(!tall)return [[name,x,0,-y]];
      const spots=[];
      for(let dx=-66;dx<=66;dx+=6)for(let dy=-66;dy<=66;dy+=6)
        if(Math.abs(data.roofAt(x+dx,-y+dy)-tall)<14)spots.push([dx*dx+dy*dy,x+dx,-y+dy]);
      spots.sort((a,b)=>a[0]-b[0]);
      return spots.length>12?[[name,spots[0][1],0,spots[0][2]]]:[];
    }));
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
