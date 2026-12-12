// 水無瀬 05「黄色いバッグ」。紙人形の足元を基準に、奥の町と歩道を別々に送る。
import * as S from './stage.js';
import {ease} from '../a/world.js';
const {actor,portrait,street,box,label,circle}=S;
const query=new URLSearchParams(location.search);
const name=query.get('scene') || 'hook';
const {nf,caps}=(await (await fetch('timing.json')).json())[name];
const cue=i=>caps[i][0];
const walk=time=>({time,walk:1});
const hat=(x,y,h,t)=>actor('man_sidewalk',x,y,h,walk(t));
const bagMan=(x,y,h,t)=>actor('man_walk',x,y,h,walk(t));
function opening(u) {
  street('street',100-u*125,1.17+.09*u,5);
  S.night();
  hat(179+30*u,1398,638+42*u,u*2);
  actor('I1',664+12*u,1960,1276+51*u,{tilt:.022-.03*u});
}
function platform(u,t) {
  street('station',64-140*u,1+.05*u);
  bagMan(134+76*u,1197,512+30*u,t+.16);
  hat(388+52*u,1290,634+30*u,t+.3);
  actor('J1',730+36*u,1380,772+36*u,walk(t));
}
const scenes={
  hook:opening,
  station(u,t) {
    if(t<cue(2)) return platform(t/cue(2),t);
    const p=(t-cue(2))/(nf/30-cue(2));
    street('street',315-622*p,1.04+.1*p);
    hat(134+165*p,1342,727+86*p,t+.3);
    actor('J1',672+91*p,1392,847+51*p,walk(t));
    circle(134+165*p,655-84*p,92,(t-cue(3))*4);
  },
  passby(u,t) {
    // 二人が重なる瞬間だけカットし、足音で前後をつなぐ。
    if(t<cue(1)){
      const p=t/cue(1);
      street('street',-110-p*144,1.1);
      hat(287+p*90,1340,826,t); actor('J1',772,1394,906,walk(t+.2));
    }else {
      const p=(t-cue(1))/(nf/30-cue(1));
      street('street',215-p*380,1.14-.12*p);
      actor('J3',339-115*p,1390,895-110*p);
      hat(628+280*p,1340,865-144*p,t);
    }
  },
  relief(u) {street('street',-70-75*u,1.42,9);portrait('I9',1-u);},
  relay(u,t,p) {
    S.desk(p);
    box(103,456,457,118,'#783737',14,6);
    label('尾 行 記 録',332,516,59,'#fff1d0','serif');
    S.photo(299,994+42*(1-p),'hat',-.069,'黒い帽子');
    S.photo(777,1016-36*p,'bag',.053,'？？？');
    S.stamp('別班',810,506,(t-.23)*7);
  },
  second(u,t,p) {
    if(t<cue(2)){
      S.desk(1);
      S.photo(296,975,'hat',-.079,'先に行く');
      S.photo(784,975,'bag',.055,'後を追う');
      S.stamp('交 代',539,533,(t-cue(1)+.15)*6);
      return;
    }
    const v=(t-cue(2))/(nf/30-cue(2));
    street('street',250-384*v,1+.13*v);
    bagMan(194+62*v,1340,693+74*v,t);
    actor('H6',696+63*v,1391,821+103*v,walk(t+.2));
  },
  home(u,t,p) {
    street('outside',-90+93*p,1.25+.14*p,9);
    box(0,0,1080,1920,'#94182b36');
    portrait('G4',p,540,.98);
  },
  glass(u,t,p) {S.windowScene(p,t,(t-cue(3)+.08)*4);},
  match(u,t,p) {
    S.desk(p);
    S.photo(295,986+24*(1-p),'station',-.076,'改 札',(t-.38)*4);
    S.photo(785,1022-40*p,'glass',.057,'本 屋',(t-cue(1)-.15)*4);
    S.stamp('同じバッグ',566,535,(t-cue(2))*5);
  },
  point(u,t,p) {street('outside',-123+83*u,1.3+.09*u,10);portrait('I7',p);},
  door(u,t,p) {
    if(t<cue(2)) {
      street('outside',0,1.21,7);
      portrait('I2',1-u);
    }else S.entrance(ease((t-cue(2))/(nf/30-cue(2))));
  },
  counter(u,t,p) {S.helpScene(p,t,true);},
  shelter(u,t,p) {
    if(t<cue(3)) S.plan(ease((t-.53)/2.72),t);
    else {
      street('inside',77-102*p,1.14,3);
      actor('J3',319,1389,873,{tilt:-.022});
      S.staff(813,1290,832,false,t);S.register();
    }
  },
  call(u,t,p) {
    street('inside',74-94*p,1.23+.12*p,11);
    portrait('I3',p);
  },
  detail(u,t,p) {
    if(t<cue(2)){
      street('inside',-36-84*u,1.5,13);
      portrait('I3',1-u,540);
    }else {
      const v=(t-cue(2))/(nf/30-cue(2));
      street(t<cue(4)?'station':'outside',56-86*v,1+.018*v);
      S.location(t<cue(3)?1:t<cue(4)?2:3);
    }
  },
  wait(u,t,p) {
    if(t<cue(2)) {
      street('outside',64-118*u,1+.054*u);
      bagMan(240+90*u,1386,767+66*u,t*.32);
    }else S.helpScene(1-u,t);
  },
  exit(u,t,p) {
    street('exit',33-52*p,1.008);
    S.staff(219+128*p,1347,837-72*p,true,t);
    actor('H6',655+118*p,1387,801-42*p,walk(t));
  },
  safe(u,t,p) {
    street('exit',92-72*p,1.3,8);
    portrait('I9',p,540,1.04);
  },
  advice(u,t,p) {
    street('inside',103-136*p,1.3+.14*u,10);
    portrait(t<cue(2)?'I7':'I9',p,540,1.03);
  },
  close(u,t,p) {
    if(t<cue(2)){
      street('street',92-92*u,1.48,10);
      portrait('I6',u,558);
      if(t>=cue(1)-.1) S.endCard(u);
    }else if(t<cue(3)+.55){
      const v=(t-cue(2))/1.1;
      platform(v,t);
      circle(167+78*v,943+7*v,93,v*4);
    }else opening((t-(nf-1)/30)/2.3);
  },
};
await S.load();
let frame=0;
function draw(i) {
  const t=i/30,u=i/(nf-1);
  scenes[name](u,t,ease(u));
  S.texture();
}
window.__sceneNF=nf;
window.__markers=()=>({});
window.__papercraft={ready:true,restart(){frame=0;},step(){draw(frame++);}};
if(!query.has('capture')){
  const start=performance.now();
  requestAnimationFrame(function loop(now) {draw(Math.floor((now-start)*.03)%nf);requestAnimationFrame(loop);});
}
