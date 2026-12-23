import {records,clamp,mix,ramp} from './direction.js';
import {letter,circle,face} from './type.js';
import {points} from './map-data.js';

// 左のワイプ。実際の海岸線・川・線路の形（東・南 km、北が上）に、その駅と前後1駅を映す。
const ink='#060b12',yellow='#ffec22';
const box={x:72,y:436,w:490,h:490,r:26};
const all=STATIONS.map(({name,line,near},i)=>({name,show:name.replace(/^小田急/,''),line,near,i}));
const order=records.map(r=>all.findIndex(s=>s.name===r.name));
let land,rivers,rail,nodes,views;

export async function loadInset(){
  const get=name=>fetch(new URL('../geo/'+name,import.meta.url)).then(r=>r.json());
  const [base,lines]=await Promise.all([get('inset.json'),get('odakyu-route.json')]);
  const trace=(path,pts,close)=>{pts.forEach(([x,y],i)=>i?path.lineTo(x,y):path.moveTo(x,y));if(close)path.closePath();};
  land=new Path2D();base.land.forEach(p=>trace(land,p,true));
  rivers=new Path2D();Object.values(base.rivers).flat().forEach(p=>trace(rivers,p));
  // 駅は線路のいちばん近い点に置く。
  nodes=points.map((p,n)=>{
    let best=1e9,at;
    for(const line of all[n].line?[lines[all[n].line]]:Object.values(lines))for(let i=1;i<line.length;i++){
      const [a,b]=line[i-1],[c,d]=line[i],u=c-a,v=d-b;
      const k=clamp(((p.x-a)*u+(p.z-b)*v)/(u*u+v*v||1)),x=a+k*u,y=b+k*v,q=Math.hypot(p.x-x,p.z-y);
      if(q<best){best=q;at=[x,y];}
    }
    return at;
  });
  rail=new Path2D();Object.values(lines).forEach(l=>trace(rail,l));
  views=order.map(i=>plan(i,lines));
}

const sizeOf=(n,on)=>n.length>6?(on?38:32):on?50:40;
function plan(i,lines){
  const near=[i,...all[i].near.map(n=>all.findIndex(s=>s.name===n))];
  const xs=near.map(k=>nodes[k][0]),ys=near.map(k=>nodes[k][1]);
  const [x0,x1,y0,y1]=[Math.min(...xs),Math.max(...xs),Math.min(...ys),Math.max(...ys)];
  const scale=Math.min(190,(box.w-210)/Math.max(.1,x1-x0),(box.h-190)/Math.max(.1,y1-y0));
  const view={cx:(x0+x1)/2,cy:(y0+y1)/2,scale,near};
  const put=([x,y])=>[box.x+box.w/2+(x-view.cx)*scale,box.y+box.h/2+(y-view.cy)*scale];
  const dense=[];
  for(const line of Object.values(lines))for(let k=1;k<line.length;k++)for(let j=0;j<8;j++){
    const p=put([0,1].map(a=>mix(line[k-1][a],line[k][a],j/8)));
    if(p[0]>box.x&&p[0]<box.x+box.w&&p[1]>box.y&&p[1]<box.y+box.h)dense.push(p);
  }
  const g=document.createElement('canvas').getContext('2d');
  const used=[[box.x+8,box.y+8,box.x+62,box.y+82]];
  view.offsets=new Map();
  for(const k of [i,...near.filter(k=>k!==i)]){
    const size=sizeOf(all[k].show,k===i);g.font=face(size);
    const w=g.measureText(all[k].show).width/2+7,h=size*.5+5,[x,y]=put(nodes[k]),r=k===i?34:20;
    let best=1e9,at;
    for(let a=0;a<24;a++)for(const extra of [2,14,28]){
      const c=Math.cos(a*Math.PI/12),s=Math.sin(a*Math.PI/12);
      // 箱の縁が丸の外に来る距離まで離す
      const reach=Math.min(w/Math.max(.001,Math.abs(c)),h/Math.max(.001,Math.abs(s)))+r+extra;
      const X=x+c*reach,Y=y+s*reach,b=[X-w,Y-h,X+w,Y+h];
      let cost=extra+6*Math.abs(s);
      cost+=2000*(b[0]<box.x+12||b[2]>box.x+box.w-12||b[1]<box.y+12||b[3]>box.y+box.h-12);
      for(const u of used)cost+=900*(b[0]<u[2]&&u[0]<b[2]&&b[1]<u[3]&&u[1]<b[3]);
      for(const q of near)if(q!==k){const [u,v]=put(nodes[q]);cost+=700*(u>b[0]-24&&u<b[2]+24&&v>b[1]-24&&v<b[3]+24);}
      for(const [u,v] of dense)cost+=14*(u>b[0]-12&&u<b[2]+12&&v>b[1]-12&&v<b[3]+12);
      if(cost<best){best=cost;at={dx:X-x,dy:Y-y,b};}
    }
    used.push(at.b);view.offsets.set(k,at);
  }
  return view;
}

// 建物の名札の立入禁止範囲
export const boxTop=r=>856-(74+100*r.events.length);
export const reserved=(r,events)=>[
  [0,0,1050,424],[1040,0,1920,236],...(events?[[1236,boxTop(r)-14,1920,1080]]:[]),[box.x-34,box.y-22,box.x+box.w+34,box.y+box.h+30],
  [0,936,1220,1080],[1180,874,1920,1080]
];

export function route(g,{index,dt}){
  const now=views[index],old=views[index-1]??now,active=order[index];
  const k=index?ramp(dt,0,.95):1;
  const scale=Math.exp(mix(Math.log(old.scale),Math.log(now.scale),k));
  const cx=mix(old.cx,now.cx,k),cy=mix(old.cy,now.cy,k);
  const {x,y,w,h,r}=box;
  g.save();
  g.shadowColor='#0009';g.shadowBlur=18;g.shadowOffsetY=7;
  g.fillStyle=ink;g.beginPath();g.roundRect(x-10,y-10,w+20,h+20,r+10);g.fill();
  g.restore();
  g.fillStyle='#fff';g.beginPath();g.roundRect(x-6,y-6,w+12,h+12,r+6);g.fill();
  g.save();
  g.beginPath();g.roundRect(x,y,w,h,r);g.clip();
  g.fillStyle='#3c9ad6';g.fillRect(x,y,w,h);
  g.save();
  g.translate(x+w/2,y+h/2);g.scale(scale,scale);g.translate(-cx,-cy);
  g.lineCap=g.lineJoin='round';
  g.strokeStyle='#d9f3ff';g.lineWidth=9/scale;g.stroke(land);
  g.fillStyle='#dce8c6';g.fill(land,'evenodd');
  g.strokeStyle='#64b5e6';g.lineWidth=7/scale;g.stroke(rivers);
  g.strokeStyle=ink;g.lineWidth=25/scale;g.stroke(rail);
  g.strokeStyle='#1c6fe8';g.lineWidth=16/scale;g.stroke(rail);
  g.restore();
  const put=([u,v])=>[x+w/2+(u-cx)*scale,y+h/2+(v-cy)*scale];
  const shown=[...new Set([...old.near,...now.near])].filter(i=>i!==active).concat(active);
  const pulse=Math.sin(2*Math.PI*(dt-.1)/1.25);
  const names=[];
  for(const i of shown){
    const a=old.offsets.get(i),b=now.offsets.get(i),s=all[i],on=i===active;
    const alpha=a&&b?1:b?ramp(dt,.35,.85):1-ramp(dt,0,.45);
    if(alpha<=0)continue;
    const p=a??b,q=b??a,[u,v]=put(nodes[i]);
    g.save();g.globalAlpha*=alpha;
    if(on){
      const radius=21+2.5*pulse;
      circle(g,u,v,radius+9,ink);circle(g,u,v,radius+6,yellow);circle(g,u,v,radius,ink);circle(g,u,v,radius-5,'#f22245');
    }else{circle(g,u,v,17,ink);circle(g,u,v,12.5,'#fff');}
    g.restore();
    if(Math.hypot(p.dx-q.dx,p.dy-q.dy)<30)names.push([s,on,alpha,u+mix(p.dx,q.dx,k),v+mix(p.dy,q.dy,k)]);
    else{
      const cut=ramp(dt,.3,.55);
      if(cut<1)names.push([s,on,alpha*(1-cut),u+p.dx,v+p.dy]);
      if(cut>0)names.push([s,on,alpha*cut,u+q.dx,v+q.dy]);
    }
  }
  for(const [s,on,alpha,u,v] of names){
    g.save();g.globalAlpha*=alpha;
    letter(g,s.show,u,v,sizeOf(s.show,on),{align:'center',border:.12,fill:on?yellow:'#fff'});
    g.restore();
  }
  // 方位：北が上
  const nx=x+34,ny=y+56;
  g.beginPath();g.moveTo(nx,ny-40);g.lineTo(nx+12,ny-16);g.lineTo(nx,ny-22);g.lineTo(nx-12,ny-16);g.closePath();
  g.fillStyle=ink;g.fill();
  g.font=face(24);g.textAlign='center';g.textBaseline='middle';g.fillText('北',nx,ny+4);
  g.restore();
}

// 冒頭だけの路線図。取り上げる駅を新宿から順に出す。分岐駅は小さい点だけ。
const Y=640,B=800,X=i=>150+1600*i/11;
const trunk=['新宿','代々木上原','下北沢','経堂','登戸','向ヶ丘遊園',['新百合ヶ丘'],'町田',['相模大野'],'本厚木','開成','小田原'];
const beads=trunk.map((n,i)=>({name:Array.isArray(n)?n[0]:n,small:Array.isArray(n),x:X(i),y:Y,at:i}));
beads.push({name:'永山・多摩センター',x:X(4.3),y:B,at:6.9,side:true},
  ...['中央林間','湘南台','藤沢'].map((name,i)=>({name,x:X(8.6+1.2*i),y:B,at:9.2+i,below:true})));
const strokes=[[[X(0),Y],[X(11),Y]],[[X(6),Y],[X(5.3),B],[X(4.3),B]],[[X(8),Y],[X(8.3),B],[X(11.4),B]]];
export function wholeLine(g,t,now,beat=0){
  if(t<=0)return;
  const run=13*clamp(t/3.6);
  g.save();g.lineJoin='round';g.lineCap='round';
  for(const [w,c] of [[36,ink],[24,'#1c6fe8']])for(const [i,p] of strokes.entries()){
    const from=[0,6,8][i],k=clamp((run-from)/[11,1.6,3.6][i]);
    if(k<=0)continue;
    const path=new Path2D();p.forEach(([x,y],j)=>j?path.lineTo(x,y):path.moveTo(x,y));
    const len=p.slice(1).reduce((s,q,j)=>s+Math.hypot(q[0]-p[j][0],q[1]-p[j][1]),0);
    g.setLineDash([len*k,len*3]);g.strokeStyle=c;g.lineWidth=w;g.stroke(path);
  }
  g.restore();
  for(const s of beads){
    const k=ramp(run-s.at,-.2,.7);
    if(k<=0)continue;
    g.save();g.globalAlpha*=k;
    const end=s.name==='新宿'||s.name==='小田原',r=s.small?12:end?25:19.5;
    circle(g,s.x,s.y,(r+6)*(.6+.4*k),ink);circle(g,s.x,s.y,r*(.6+.4*k),s.small?'#b9c6d4':end?'#ffec22':'#fff');
    if(s.name===now){const p=2.5*Math.sin(5*beat);circle(g,s.x,s.y,42+p,ink);circle(g,s.x,s.y,37+p,yellow);circle(g,s.x,s.y,29,ink);circle(g,s.x,s.y,24,'#f22245');}
    const style={align:'center',border:.12,fill:s.small?'#c5d2df':end?'#ffec22':'#fff'};
    if(s.side)letter(g,s.name,s.x-40,s.y,44,{...style,align:'right'});
    else if(s.below)letter(g,s.name,s.x,s.y+62,44,style);
    else{const n=[...s.name],z=s.small?34:47,h=z+1;n.forEach((c,j)=>letter(g,c,s.x,s.y-58-(n.length-1-j)*h,z,style));}
    g.restore();
  }
  const a=ramp(run,8,10);g.save();g.globalAlpha*=a;
  for(const [n,x,y,al] of [['小田原線',X(9.5),Y+52,'center'],['多摩線',X(5.35)-20,B-58,'right'],['江ノ島線',X(10),B-52,'center']])
    letter(g,n,x,y,34,{align:al,border:.11,fill:'#8fd0ff'});
  g.restore();
}
