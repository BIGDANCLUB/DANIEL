// 紙を奥から一枚ずつ立てる。駅と本屋は同じ通り。画面は1080×1920、座標は左上が原点。
import * as P from 'papercraft/lib/paperkit-2d.js';
import * as town from '../a/town.js';
import * as props from '../a/props.js';

const sheet = P.paperSheet({color:'#fff9ea', seed:5, fibres:1.7, grain:.05});
const ink='#232538', cream='#fff0ce', jade='#126360', gold='#ffca46', rose='#cb402f';
const rnd = P.rng(15);
function surface(w,h) {
  const c=document.createElement('canvas');
  c.width=w; c.height=h;
  return c;
}
export const canvas=surface(1080,1920);
document.body.append(canvas);
let g=canvas.getContext('2d',{alpha:false,willReadFrequently:true});
const paper=g.createPattern(sheet,'repeat');

export function group(fn,x=0,y=0,a=0,s=1) {
  g.save(); g.translate(x,y); g.rotate(a); g.scale(s,s); fn(); g.restore();
}
function make(w,h,fn) {
  const c=surface(w,h), old=g;
  g=c.getContext('2d',{willReadFrequently:true});
  fn();
  g=old;
  return c;
}
function shade(d) {
  g.shadowColor='#25131d66'; g.shadowOffsetX=d*.44; g.shadowOffsetY=d; g.shadowBlur=d*.96;
}
export function box(x,y,w,h,color,d=0,r=0) {
  g.save(); if(d) shade(d);
  g.fillStyle=color;
  if(r) {g.beginPath();g.roundRect(x,y,w,h,r);g.fill();}
  else g.fillRect(x,y,w,h);
  g.restore();
}
function grad(y,h,a,b) {
  const l=g.createLinearGradient(0,y,0,y+h);l.addColorStop(0,a);l.addColorStop(1,b);return l;
}
function poly(p,c,d=0) {
  g.save(); if(d) shade(d); g.fillStyle=c;P.tracePath(g,p);g.fill();g.restore();
}
function dot(x,y,w,h,c,d=0) {
  g.save(); if(d) shade(d); g.fillStyle=c;g.beginPath();g.ellipse(x,y,w,h,0,0,7);g.fill();g.restore();
}
export function label(t,x,y,n,c=ink,face='maru') {
  g.font=n+'px '+face; g.fillStyle=c;g.textAlign='center';g.textBaseline='middle';g.fillText(t,x,y);
}
export async function load() {
  await Promise.all([['maru','MPLUSRounded1c-ExtraBold'],['serif','ZenOldMincho-Black']].map(async ([face,file])=>{
    const font=new FontFace(face,'url(../../../fonts/'+file+'.ttf)');
    document.fonts.add(await font.load());
  }));
  await Promise.all(['J1','J3','J5','H6','H8','I1','I2','I3','I6','I7','I9','G4','man_sidewalk','man_walk'].map(async id=>{
    const im=new Image(); im.src='../cut/'+id+'.png'; await im.decode();
    // follow は PNG の左半分。透明な余白を軸にしない。
    const w=id==='man_sidewalk'?400:im.width, h=im.height;
    const pad=Math.ceil(h*.011);
    const rim=make(w+2*pad,h+2*pad,()=>{
      for(let i=0;i<16;i++) {
        const a=i*Math.PI/8;
        g.drawImage(im,pad+.68*pad*Math.sin(a),pad+.68*pad*Math.cos(a));
      }
      g.globalCompositeOperation='source-in';
      box(0,0,g.canvas.width,g.canvas.height,'#f1d5a5');
      g.globalCompositeOperation='source-over';
      g.drawImage(im,pad,pad);
    });
    cards[id]={rim,w:w/h,p:pad/h};
  }));
}
// 共通の町のカードを、平面の舞台にも置けるようにする。
const kit={popup:(pts,paint)=>P.printCard(pts,{paint,pxPerUnit:124,sheet,seed:8}).canvas};
const parts={}, cards={};
function prop(name,x,y,h,color) {
  const id=name+color;
  if(!parts[id]) parts[id]=name==='human'?town.human(kit,0,0,{coat:color}):props[name](kit,0,0,color);
  const im=parts[id],w=h*im.width/im.height;
  group(()=>{shade(9);g.drawImage(im,x-w/2,y-h,w,h);});
}
export function texture() {
  group(()=>{
    g.globalCompositeOperation='multiply'; g.globalAlpha=.74;
    box(0,0,1080,1920,paper);
  });
  const l=g.createRadialGradient(540,950,400,540,950,1100);
  l.addColorStop(0,'#170d2100'); l.addColorStop(1,'#170d2160');
  box(0,0,1080,1920,l);
}
const ground=(x,y,h)=> {
  dot(x+h*.08,y-2,h*.24,h*.036,'#301a2e29');
  dot(x,y-2,h*.13,h*.018,'#27112144');
};
export function bag(x,y,h,a=0) {
  group(()=>{
    box(-96,-68,192,136,'#9c4914',10,14);
    box(-94,-68,188,125,gold,0,12);
    box(-96,-69,192,65,'#ffe44a',8,10);
    box(-19,-21,38,36,'#693b25',2,5);box(-11,-14,22,16,'#fff3c7');
    box(-81,30,162,4,'#fff29f');
  },x,y,a,h/136);
}
// 高さと足元を指定。胸から上の絵では画面下より下に切り口を固定。
export function actor(id,x,y,h,{walk=0,time=0,tilt=0,flip=false}={}) {
  const bust=/^[IG]/.test(id), runner=id==='man_walk';
  const {rim,w,p}=cards[id];
  const phase=time*Math.PI/.43;
  const sway=walk*Math.sin(phase);
  if(!bust) ground(x,y,h);
  group(()=>{
    if(flip)g.scale(-1,1);
    g.save();shade(h*.018);
    g.drawImage(rim,-w*h/2-p*h,-h-p*h,h*(w+2*p),h*(1+2*p));
    g.restore();
    if(runner) {
      box(-.053*h,-.997*h,.122*h,.042*h,'#51889b',2,h*.018);
      box(-.054*h,-.972*h,.157*h,.017*h,'#85b8be',2,h*.006);
      poly([[-.127*h,-.81*h],[-.10*h,-.83*h],[.137*h,-.53*h],[.11*h,-.51*h]],'#da8a1e');
      bag(.065*h,-.497*h,.166*h,-.075-.095*sway);
    }
  },x,y-Math.abs(sway)*h*.015,tilt+.026*sway);
}
export function portrait(id,u,x=540,zoom=1) {
  const h=(1490+u*72)*zoom;
  actor(id,x,1974,h,{tilt:.009*Math.sin(u*4)});
}
export function circle(x,y,r,u,c=rose) {
  if(u<=0)return;
  group(()=>{
    g.lineCap='round';
    for(const [w,col] of [[17,'#fff3ce'],[10,c]]) {
      g.lineWidth=w; g.strokeStyle=col; g.beginPath();
      g.ellipse(0,0,r*1.12,r*.93,-.28,-1.7,-1.7+Math.min(u,1)*6.58); g.stroke();
    }
  },x,y);
}
function light(x,y,r) {
  const l=g.createRadialGradient(x,y,0,x,y,r);
  l.addColorStop(0,'#fff6c289');l.addColorStop(1,'#ffbf4900');
  box(x-r,y-r,r*2,r*2,l);
}
function stripe(x,y,w,n,c) {
  for(let i=0;i<n;i++) {
    const dx=w/n,xx=x+i*dx;
    poly([[xx+4,y],[xx+dx+2,y],[xx+dx+12,y+87],[xx-6,y+87]],i%2?cream:c,5);
    box(xx-6,y+82,dx+18,27,i%2?'#edd8ad':P.shade(c,-.17),4,8);
  }
}
function books(x,y,w,h,seed) {
  const colors=['#356980','#e5ac39','#bb4633','#8ba789','#f4d39e','#714251','#306963','#eadbbf'];
  const r=P.rng(seed);
  box(x,y,w,h,'#533338',6);
  for(let j=0;j<5;j++) {
    const yy=y+(j+1)*h/5;
    for(let i=x+8;i<x+w-36;){
      const d=12+r()*25, l=h/5*(.48+.33*r());
      box(i,yy-l,d,l,colors[Math.floor(r()*colors.length)],3);
      box(i+2,yy-l+11,d-4,4,'#fff4d599'); box(i+2,yy-24,d-4,8,'#fff4d577');
      i+=d+3;
    }
    box(x-4,yy-10,w+8,19,'#ad6439',9);box(x-4,yy-11,w+8,5,'#f0b67c');
  }
}
function sign(word,x,y,w,c,face='serif') {
  box(x-w/2,y-69,w,138,c,15,8);
  for(const yy of [y-59,y+55]) box(x-w/2+12,yy,w-24,4,'#f4bd73');
  label(word,x,y-1,Math.min(87,(w-50)/word.length),cream,face);
}
function stairs(x,y) {
  for(let i=0;i<3;i++) {
    box(x-i*20,y+i*26,920+i*40,25,'#867468',5);
    box(x-i*20,y+i*26,920+i*40,13,'#d3bda0');
  }
}
function station() {
  box(-180,20,1390,1110,'#507381',15);
  for(let i=-1;i<=7;i++) {
    box(i*172,0,149,422,'#2b425c',8);
    box(i*172+8,20,130,350,grad(0,360,'#263455','#ed9666'));
  }
  box(-90,550,1280,600,grad(550,600,'#363952','#ffa654'),13);
  for(let i=-1;i<=6;i++){
    const x=180*i;
    box(x+42,651,92,18,cream,6,7);light(x+100,675,122);
    box(x,876,94,226,'#466171',9,7);
    box(x-5,870,104,74,'#203848',4,9);
    box(x+17,886,60,36,'#46b09b',4,4);
    label('↑',x+47,902,32,cream);
    box(x+94,951,80,60,'#b36d47');
  }
  for(const x of [-52,1030])box(x,515,98,600,'#ae7050',10);
  stairs(81,1097);
  sign('青葉駅　東口',540,504,782,'#234955','maru');
  for(const x of [40,1040]){dot(x,500,15,15,cream);light(x,500,145);}
}
function shop(kind) {
  box(-170,0,1410,1160,kind==='inside'?'#c47d4c':'#743740',10);
  for(let i=-1;i<=5;i++){
    const x=i*247+8;
    box(x,15,225,285,'#362438',7);
    box(x+9,28,207,251,grad(20,260,'#995951','#ffce81'));
    for(let j=1;j<4;j++) box(x+j*54,18,7,267,'#723d39');
  }
  box(-160,526,1400,620,'#472a33',12);
  for(let k=-1;k<=3;k++)books(k*355,560,347,560,k+4);
  if(kind==='outside'){
    box(-70,573,1210,571,'#19425199');
    box(402,570,365,577,'#fdb66070');
    for(const x of [-32,383,758,1086])box(x,567,25,580,'#462333',5);
    box(-100,1134,1300,30,'#833d32',8);
    stripe(-144,296,1368,15,jade);
    sign('星 野 書 店',540,486,630,'#602632');
    prop('plant',64,1190,290); prop('aboard',937,1215,361,'#c54525');
    prop('human',492,1150,395,'#51887e');prop('human',705,1155,338,'#be6650');
  }else{
    for(let i=-1;i<=3;i++) {
      const x=190+i*353;
      box(x-3,0,7,450,ink);poly([[x-46,419],[x+46,419],[x+102,512],[x-102,512]],jade,13);
      dot(x,511,99,17,cream);light(x,544,225);
    }
    for(let x=-1;x<=3;x++) box(x*355-15,555,25,616,'#994d2d',6);
    box(-84,1126,1300,44,'#7e412d',15);
  }
}
function wayOut() {
  box(-125,0,1325,1165,'#bb7048');
  books(-300,398,616,751,77);
  box(342,460,828,720,'#643744',16);
  box(371,538,747,618,grad(538,618,'#263153','#eda678'));
  for(let i=0;i<8;i++) {
    const x=380+i*100,y=680+(i*37)%183;
    box(x,y,99,1180-y,'#2d4056');
    for(let j=0;j<3;j++) box(x+24,y+30+56*j,50,28,'#f8b668');
  }
  sign('西 出 口　→',714,494,480,jade,'maru');
  prop('plant',75,1214,434);
}
function tiles(interior) {
  box(-650,1110,2400,1100,grad(1110,1040,'#bc8665','#f6ddaf'));
  const rows=[1130,1180,1250,1345,1475,1650,1890,2180];
  for(let i=0;i<rows.length-1;i++) {
    const y=rows[i],z=rows[i+1],w=124*(1+.25*i);
    for(let j=-12;j<12;j++) {
      const dx=j*w,xx=j*(w+31);
      poly([[540+dx,y],[540+dx+w-3,y],[540+xx+w+28,z-3],[540+xx,z-3]],P.mix('#dba77b','#ffe7bb',.22+rnd()*.52));
    }
  }
  if(interior)return;
  box(-540,1172,2160,50,'#de922f',6);
  for(let i=-22;i<=48;i++)box(i*35,1181,21,31,'#ffd15d',4,6);
  box(-600,1719,2400,220,'#393846'); box(-600,1720,2400,45,'#96604b',12); box(-600,1710,2400,26,'#ffe9ba');
  for(let i=-1;i<=4;i++)box(i*385,1850,232,26,'#edd7ac');
}
// 奥の家並み、手前の歩道、店の正面を別々に動かす。
const cache={};
function layer(key,draw) {
  if(!cache[key])cache[key]=make(1920,2120,()=>group(draw,420,90));
  return cache[key];
}
export function street(kind,pan=0,zoom=1,blur=0) {
  const interior=kind==='inside'||kind==='exit';
  const pavement=layer(interior?'floor':'paving',()=>tiles(interior));
  const wall=layer(kind,()=>{
    box(-420,-90,1920,1245,grad(0,1080,'#202642','#f79770'));
    for(let j=-2;j<=2;j++) {
      const x=j*590;
      box(x-50,130,580,1010,['#38485b','#9a5250','#446a6e'][Math.abs(j)],15);
      for(let i=0;i<4;i++)for(let k=0;k<3;k++){
        box(x+135*i,197+k*144,105,105,'#282538',6);
        box(x+135*i+7,205+k*144,91,91,rnd()>.34?'#ecad74':'#455868');
      }
      box(x-35,698,527,439,grad(700,440,'#964343','#fac779'));
      for(let i=0;i<5;i++)box(x-34+108*i,698,15,436,'#412b38');
      stripe(x-60,601,578,7,j%2?jade:'#b2432b');
      light(x+190,813,280);
    }
    if(kind==='station')station();
    if(kind==='inside'||kind==='outside')shop(kind);
    if(kind==='exit')wayOut();
    if(kind==='street') {
      prop('clock',650,1173,726);
      prop('plant',110,1170,280);prop('plant',995,1155,335);
      for(const [x,c] of [[-130,'#6086a2'],[274,'#4e8f89'],[451,'#a95542'],[1064,'#735987']])prop('human',x,1150,430,c);
    }
  });
  // 背景のぼけは一度だけ焼く。人物・字幕にはかけない。
  const key=kind+blur;
  if(!cache[key])cache[key]=make(1920,2120,()=>{
    if(blur)g.filter='blur('+blur+'px)';
    g.drawImage(pavement,0,0);g.drawImage(wall,0,0);
  });
  group(()=>{
    g.scale(zoom,zoom); g.translate(-540,-960);
    g.drawImage(cache[key],pan-420,-90);
    if(!blur) {
      g.save();g.beginPath();g.rect(-500,1230,2100,870);g.clip();
      g.drawImage(pavement,pan*1.35-420,-90);g.restore();
    }
  },540,960);
}
export function night() {
  box(0,0,1080,760,grad(0,760,'#0d0d25f7','#17143000'));
}

// 調査ファイル。二枚のスナップは「駅」「書店」のセットをそのまま撮る。
export function desk(u) {
  box(0,0,1080,1920,grad(0,1920,'#31404b','#132334'));
  group(()=>{
    for(let i=-6;i<24;i++) {
      box(i*80,-300,2,2500,'#d8f6f51b');box(-300,i*80,1800,2,'#d8f6f51b');
    }
    box(32,518,380,176,'#d89e57',20,17);
    box(32,592,1016,930,'#dfad61',18,19);
    box(72,622,939,859,'#ac7940',12);
    box(65,612,939,859,'#f6e3bc',8);
    for(let j=0;j<18;j++)box(79,663+44*j,896,2,'#9e764655');
    box(110,617,4,852,'#c4403466');
  },-50+u*23,45,-.046);
}
function pin(x,y) {
  dot(x,y,20,20,'#772734',9);dot(x-4,y-7,16,16,'#d74032');dot(x-8,y-12,6,6,'#ff9783');
}
export function photo(x,y,kind,rot,cap,mark=0) {
  group(()=>{
    box(-223,-350,446,700,'#fff6e1',18,3);
    group(()=>{
      g.beginPath();g.rect(-202,-326,404,554);g.clip();
      if(kind==='glass') {
        box(-202,-326,404,554,grad(-326,554,'#233951','#a2ded4'));
        books(-200,-283,400,489,14);box(-202,-326,404,554,'#366f86af');
      } else if(kind==='station') {
        group(station,-281,-402,0,.525);
      } else {
        box(-202,-326,404,554,grad(-326,554,'#7d969b','#d6cbb4'));
        for(let k=0;k<7;k++)box(-205,-295+80*k,411,3,'#f9e6c0a0');
      }
      const second=kind!=='hat';
      actor(second?'man_walk':'man_sidewalk',0,199,493,{flip:kind==='glass'});
      if(kind==='glass')glint(-203,-325,554);
      if(mark)circle(kind==='glass'?-32:32,-46,91,mark);
    });
    label(cap,0,280,57);
    pin(6,-328);
  },x,y,rot);
}
export function stamp(text,x,y,p) {
  if(p<=0)return;
  group(()=>{
    const w=76*text.length+53;
    box(-w/2,-59,w,118,rose,7,9);
    box(5-w/2,-54,w-10,108,'#ffefcb',0,5);
    label(text,0,-1,75,rose,'serif');
  },x,y,-.13,1+Math.max(0,1-p)*.34);
}
function glint(x,y,h) {
  for(const [dx,w] of [[28,37],[90,13],[340,62],[470,19]]){
    const a=x+dx;
    poly([[a,y],[a+w,y],[a+w-167,y+h],[a-167,y+h]],'#e1ffff38');
  }
}
export function windowScene(u,t,mark) {
  // ショーウインドーの中の反射。ストラップも左右逆。
  street('outside',0,1.04,2);
  box(22,563,1035,689,'#412836',15,9);
  box(43,584,993,647,grad(584,647,'#173451','#86c3c6'));
  group(()=>{
    g.beginPath();g.rect(43,584,993,647);g.clip();
    group(()=>{g.globalAlpha=.25;books(47,590,1020,594,17);});
    for(let j=0;j<6;j++)box(43+184*j,1148,175,64,'#dde6cc52');
    actor('man_walk',335-u*81,1195,549,{flip:true,walk:1-u,time:t});
    glint(92+u*114,584,650);
    glint(550+u*130,584,650);
  });
  for(let i=0;i<3;i++)box(45+i*330,1231,326,9,'#9f674c');
  circle(300-u*81,919,102,mark);
  actor('J3',836-88*u,1391,813+52*u,{tilt:-.015*u});
}
export function entrance(u) {
  street('outside',90-u*162,1+.04*u);
  // ガラス戸を手の先で押す。蝶番は右端。
  const x=524+200*u;
  box(x,568,861-x,620,'#26323962',9);
  box(x+12,583,837-x,588,'#8ac5cf6b');
  box(x+5,743,17,137,cream,7,7);
  actor('J5',306+200*u,1384,798,{walk:1,time:u*1.37});
}
export function staff(x,y,h,police=false,t=0) {
  ground(x,y,h);
  group(()=>{
    const uniform=police?'#24466a':'#176256';
    for(const v of [-1,1]){
      group(()=>{
        box(-42,-319,84,300,'#2e324a',5,22);
        box(-45,-48,105,46,'#38242b',6,15);
      },v*65,0,v*.05*Math.sin(t*7.4));
    }
    box(-119,-533,238,345,uniform,12,37);
    for(const v of [-1,1])group(()=>{
      box(-32,-20,64,233,police?uniform:cream,10,28);
      dot(0,219,31,42,'#efb984',3);
    },v*112,-488,-v*.12);
    poly([[-86,-536],[86,-536],[0,-411]],cream,5);
    poly([[0,-505],[24,-475],[0,-425],[-24,-475]],police?'#16233a':'#bc4730');
    if(police){
      box(-126,-282,252,44,ink,7);box(-29,-280,58,40,gold);
      dot(67,-422,29,30,gold,7);
    }else {
      box(-89,-373,178,114,'#277766',7,8);
      label('書店',0,-317,46,cream);
    }
    box(-95,-432,83,39,cream,6,3);
    box(-85,-413,54,5,ink);
    dot(0,-620,113,122,'#422938',11);
    dot(0,-605,100,101,'#f6c38f',5);
    poly([[-101,-583],[-106,-670],[-67,-712],[52,-710],[102,-645],[97,-590],[47,-648],[-23,-633],[-13,-661]],'#39263a',4);
    for(const v of [-1,1])dot(v*41,-601,9,13,ink);
    box(-14,-556,28,6,'#984534',0,3);
    if(police){
      poly([[-98,-674],[-147,-757],[0,-799],[147,-757],[98,-674]],uniform,8);
      box(-131,-695,262,31,ink,6,9);dot(0,-741,23,23,gold,4);
    }else{
      box(-116,-718,232,45,uniform,7,14);box(-121,-686,238,12,cream);
    }
  },x,y,.016*Math.sin(t*6),h/800);
}
export function register(word='レ ジ') {
  box(523,1010,633,328,'#7b3e2a',19);
  box(533,1040,621,260,'#b96537',7);
  box(508,984,661,53,'#ebac6f',12);
  box(580,1069,386,169,jade,12,8);
  label(word,773,1150,85,cream);
  box(553,952,175,43,ink,8);
  box(585,884,96,82,'#836a60');
  box(547,822,165,114,'#f2e0bb',10,9);box(561,838,137,78,'#324951');
}
export function helpScene(u,t,atDesk=false) {
  street('inside',-56*u,1+.05*u,2);
  staff(817,1301,822,false,t);
  actor('H8',282+97*u,1392,844+87*u,{tilt:.025*Math.sin(t*4)});
  register(atDesk?'案 内':'レ ジ');
}
// 書店を上から見た紙の間取り。売り場の棚をはさんで店員のそばへ。
export function plan(u,t) {
  desk(.4);
  box(52,454,976,936,'#c17b4d',16,12);
  box(74,476,932,892,'#f2d59d');
  for(let j=0;j<9;j++)box(75,500+100*j,930,2,'#c5a57b');
  box(68,1095,940,270,'#79a5a6');
  for(const x of [69,388])box(x,1060,x===69?132:639,45,'#6b3931',8);
  label('入口',294,1090,47);
  label('店の外',857,1209,52,cream);
  actor('man_walk',533,1350,222);
  box(288,831,713,123,'#693d2f',13);
  for(let i=0;i<20;i++)box(310+34*i,851,30,77,['#ea8952','#619199','#edd9b0','#c74c35'][i%4],3);
  box(491,844,270,91,'#623229',7);
  label('本 棚',626,891,55,cream);
  box(835,525,140,259,jade,9,5);
  label('レジ',905,652,52,cream);
  staff(742,783,273,false,t);
  const v=Math.min(1,u*1.55),x=173+396*v;
  for(let i=0;i<Math.floor(10*v);i++)dot(173+39*i,775,10,10,rose,2);
  actor(v===1?'H8':'H6',x,792,284,walkOptions(v,t));
}
function walkOptions(v,time) {return {time,walk:v<1?1:0};}
export function location(index) {
  box(85,1592,910,160,'#ffefca',15,12);
  box(85,1592,120,160,jade,7,10);
  dot(145,1655,35,35,cream);
  poly([[113,1670],[177,1670],[145,1724]],cream);
  dot(145,1655,13,13,jade);
  const entries=['青葉駅','東口','星野書店'];
  label(entries.slice(0,index).join(' '),601,1670,66);
}
export function endCard(u) {
  group(()=>{
    box(-130,-129,260,258,'#fff0c7',16,14);
    pin(0,-111);
    bag(0,6,152,-.14);
  },203,1178+9*Math.sin(u*6),-.09);
}
