import {at} from './cues.js';
import {C,label,rect,rule,circle,emphasis,noteStyle,hue} from './type.js';
import {points,stops} from './map-data.js';
import {start,first,middle,base,last,peak,stations,rank,full,top,rate,value,fmt,signed,diff,amount,chapters,count,
  most,mix,ramp,scene,stationStart,revealWinner} from './direction.js';

export const routes={
 'S1-1':[[1,'東海道新幹線'],['京急線','京急線']],
 'KW-0':[[2,'南武線']],'T1-4':[[1,'地下鉄'],['ゆりかもめ','ゆりかもめ']],
 'Y1-1':[[1,'東急'],[2,'京急'],[3,'相鉄'],[4,'地下鉄']],
 'SN-1':[[1,'横須賀線'],['根岸線','根岸線'],[2,'湘南モノレール']],
 'SN-2':[[1,'小田急線'],['江ノ電','江ノ電']],'SN-2b':[[1,'横浜市営地下鉄']],
 'MD-1':[[1,'相模線']],'OD-1':[[1,'小田急線'],['箱根登山電車','箱根登山電車'],[2,'東海道新幹線']],
 'W1-1c':[[0,'御殿場線']],'AT-0':[[2,'伊東線'],[3,'東海道新幹線'],[4,'JR東日本 ここまで']],
 'TO-2':[[1,'上野東京ライン'],[3,'宇都宮線'],['高崎線','高崎線']],
 'S2-5':[[0,'江ノ電'],[0,'小田急線'],[0,'江の島方面 →']]
};
function transfers(g,d){
  const {t,line}=d;
  let x=47;
  for(const [i,[key,txt]] of (routes[line]??[]).entries()){
    const u=at(line,key);
    if(t<u)continue;
    const w=txt.length*38+54;
    g.save();g.globalAlpha*=ramp(t,u,u+.22);
    const y=d.station?801:800;
    rect(g,x,y-33,w,66,10,'#061527f7');
    rect(g,x+8,y-21,8,42,4,[C.up,C.other,C.pass,C.down][i]);
    label(g,txt,x+30,y,37,C.light,'left',w-40);
    g.restore();x+=w+14;
  }
}
const strong=(g,txt,x,y,size,fill=C.red,width=1000,align='left')=>label(g,txt,x,y,size,fill,align,width,emphasis);
function chapter(g,d){
  const idx=chapters.indexOf(d.section);
  const title=idx<0?'東海道線　駅別乗車人員':['前半','後半','総括'][idx]+'　'+d.section.from+' → '+d.section.to+' 年度';
  label(g,title,46,36,32);
  chapters.forEach((s,i)=>{
    const x=47+i*133,next=chapters[i+1]??scene('credits');
    const k=ramp(d.t,s.start,next.start);
    rule(g,x,65,x+123,65,'#152332ce',7);
    if(k>0)rule(g,x,65,x+123*k,65,'#a0da24',4);
    if(idx===i)circle(g,x+123*k,65,5,'#fff');
  });
}
export function openingGraph(d){
  return d.t>=at('0-2','熱海')&&d.t<at('0-3',1)||d.line==='0-3'&&d.after(2);
}
function opening(g,d){
  const {line,t,after}=d;
  g.save();g.globalAlpha=ramp(d.left,0,.46);
  const parts=d.s.title.split(' ');
  if(line==='0-4'){
    strong(g,parts[0],37,83,90);
    label(g,parts[1],448,83,56);
    label(g,parts[3],834,85,52);
    strong(g,parts[2],43,198,62,C.red);
  }else if(openingGraph(d)){
    strong(g,d.focus,50,126,113);
    label(g,parts[0]+'　'+parts[1],51,37,35);
    const r=full.find(q=>q.name===d.focus);
    strong(g,d.focus==='熱海'?last+'年度が最多':first+' → '+last+'　'+signed(r.p),45,253,67,C.orange);
    if(d.focus==='辻堂')label(g,'増加率　'+count+'駅で'+r.place+'位',48,354,56);
  }else{
    const x=1120;
    label(g,'駅別乗車人員',x+3,67,42);
    label(g,first+' → '+last+' 年度',1853,68,36,C.light,'right');
    strong(g,parts[0],x,186,124);
    label(g,parts[1],x+7,306,71);
    if(line==='0-3'){
      label(g,(last-first)+'年間で最も伸びた駅',x,477,62,C.light,'left',735);
    }else if(t>=at('0-1',1)){
      label(g,last+'年度が、',x,444,57);
      if(t>=at('0-1',2))label(g,start+'年度以降で最多の駅',x,531,57,C.light,'left',744);
      if(t>=at('0-1',3))label(g,count+'駅のうち',x,678,62);
      if(t>=at('0-1',4))strong(g,stations.filter(n=>most(n)===last).length+'駅',1858,660,114,C.orange,275,'right');
    }
  }
  g.restore();
}
function inset(g,d,real){
  if(!d.station||d.city<.5)return;
  const {line,t,target}=d;
  const nearby=line==='TJ-0'||line==='KW-0'&&!d.after(2);
  g.save();g.globalAlpha*=ramp(d.approach,.79,1);
  const x=nearby?(line==='TJ-0'?500:465):target==='藤沢'?710:42,y=nearby?663:190;
  const w=nearby?1060-x:338;
  rect(g,x,y,w,nearby?171:72,14,'#061527ec');
  if(nearby){
    const names=line==='TJ-0'?['茅ケ崎','辻堂','藤沢']:['横浜','川崎','東京'];
    rule(g,x+55,y+47,x+w-55,y+47,'#f18830',12);
    names.forEach((n,i)=>{
      const cx=x+w*(i+.5)/3;
      circle(g,cx,y+47,i===1?23:14,i===1?C.up:C.light);
      circle(g,cx,y+47,i===1?12:7,C.ink);
      label(g,n,cx,y+107,i===1?53:39,i===1?C.up:C.light,'center');
    });
  }else{
    const pts=points.map(p=>[x+w*.5+(p.x*.85-p.z*.52)*3.34,y+36+(p.x*.52+p.z*.85)*1.34]);
    g.beginPath();for(const p of pts)g.lineTo(...p);
    g.strokeStyle='#ff922d';g.lineWidth=5;g.stroke();
    for(const p of pts)circle(g,...p,3.3,C.light);
    const p=pts[stops.findIndex(q=>q.name===target)];
    circle(g,...p,12+2*Math.sin(t*4),C.mint);circle(g,...p,8,C.ink);circle(g,...p,5,C.up);
  }

  g.restore();
}
function replay(g,d){
  const {t,line,s}=d;
  const one=s.id==='p1_replay';
  const n=rank(first,middle).filter(r=>r.p>0).length;
  const next=rank(middle,last).filter(r=>r.p>0).length;
  label(g,Math.round(d.year)+'年度',1022,49,49,C.light,'right');
  if(!one&&t>=at('P2-2'))return;
  const y=238;
  if(line==='P1-2'){
    label(g,count+'駅合計',51,197,42);
    if(d.after('192'))strong(g,first+'年度 '+fmt(value(null,first))+(t>=at(line,'214')?' → '+middle+'年度 '+fmt(value(null,middle)):'')+' 人',46,277,55,C.green,991);
    if(d.after(2))strong(g,signed(rate(null,first,middle)),403,200,55,C.orange);
  }else if(line==='P1-3'){
    if(d.after('14駅'))strong(g,'増加 '+n+'駅',46,y,65,C.orange);
    if(d.after('6駅'))strong(g,'減少 '+(count-n)+'駅',429,y,65,C.blue);
  }else if(!one&&t>=at('P2-1',2)){
    label(g,'増えた駅',45,208,44);
    strong(g,n+'駅'+(t>=at('P2-1','4駅に')?' → '+next+'駅':''),42,286,69,C.orange);
  }
}
export function titles(g,d,real){
  const {s,t,line,insert}=d;
  if(s.id==='opening'){opening(g,d);return;}
  g.save();
  g.globalAlpha=ramp(d.dt,0,.32)*ramp(d.left,0,.35);
  chapter(g,d);
  if(d.station){
    if(t>=stationStart(s)){
      const name=d.target,change=name===s.stations[0]?s.title.split(' ')[1]:signed(rate(name,s.from,s.to));
      strong(g,name,42,127,86);
      strong(g,change,78+86*name.length,132,75,rate(name,s.from,s.to)>0?C.orange:C.blue);
      inset(g,d,real);
    }else if(s.id==='p2_tokyo')strong(g,'増えた人数の首位',45,118,60);
  }else if(insert){
    const {name,p,place,a,b,reason}=insert;
    strong(g,'第'+place+'位',43,131,75);
    strong(g,name,295,124,95);
    strong(g,signed(p),1041,126,87,C.orange,412,'right');
    label(g,fmt(a)+'  →  '+fmt(b)+' 人／日',49,222,50);

    if(t>=reason){
      const event=Object.values(EVENTS).flat().find(e=>e.lines.includes(place===1?'R-6b':insert.id));
      const text=event?event.label:place===4?'前半の減少分を後半に取り戻す':'東海道新幹線の開業と再開発';
      const extra=place===1?'　'+(middle-(middle-2))+'年間で '+amount(diff(name,middle-2,middle))+'人':'';
      label(g,text+extra,47,803,place===1?41:51,C.light,'left',997);
    }
  }else{
    const title=d.recap?'増加率の上位'+top.length+'駅':line==='R-6'?'第'+top[0].place+'位':line==='R-5b'&&d.t>=d.cue.end?'':s.title;
    strong(g,title,42,119,53,C.red,997);
    if(s.kind==='replay')replay(g,d);
    if(s.id==='summary'&&line==='Z-6')label(g,'乗車人員だけでは分からない街のにぎわい',47,225,49,C.light);
    if(s.kind==='ranking'&&line==='R-2'){
      const n=full.filter(r=>r.p>0).length;
      strong(g,'増加 '+n+'駅',48,239,55,C.orange);
      if(d.after(1))strong(g,'減少 '+(count-n)+'駅',437,239,55,C.blue);
    }
    if(['R-3d','R-3e','R-3f'].includes(line)){
      const desc=line==='R-3d'&&d.after(2)?'小田原　'+fmt(Math.abs(full.find(q=>q.name==='小田原').delta))+'人減':
        line==='R-3e'&&d.after(3)?'新橋　'+(base-1)+'年度から'+fmt(value('新橋',base-1)-value('新橋',last))+'人減':
        line==='R-3f'&&d.after(3)?'増加は大磯と熱海':'';
      if(desc)label(g,desc,44,208,42,C.light,'left',994);
    }
  }
  if([d.target,d.pair].some(n=>['平塚','小田原','茅ケ崎','大磯','二宮','国府津','鴨宮','早川','根府川','真鶴','湯河原'].includes(n))){
    label(g,'建物の高さは一部推定',1041,d.station?223:185,29,C.ink,'right',341,noteStyle);
  }
  transfers(g,d);
  g.restore();
}
export function credits(g,d){
  g.save();g.globalAlpha=ramp(d.t,d.s.start,at('Z-8'));
  rect(g,38,32,1080,824,24,'#061425');g.strokeStyle='#6aaba7';g.lineWidth=2;g.stroke();
  rule(g,72,90,118,90,'#fc9637',8);
  for(const x of [74,98,119])circle(g,x,90,7,C.mint);
  label(g,'あなたが使う駅は、増えた？　減った？',139,92,47,C.light,'left',947);
  rule(g,76,151,1080,151,'#69c7b39c',2);
  label(g,first+' → '+last+' 年度の増減率',81,195,34,C.mint);
  label(g,stations[0]+'から'+stations.at(-1)+'の順',1055,196,32,C.pale,'right');
  stations.forEach((name,i)=>{
    const col=Math.floor(i/10),x=77+519*col,y=260+(i%10)*55;
    const r=full.find(q=>q.name===name);
    label(g,name,x+6,y,38,C.light);
    label(g,signed(r.p),x+458,y+1,39,hue(r.p),'right',221);
    if(i%10<9)rule(g,x+6,y+28,x+458,y+28,'#234052');
  });
  rule(g,565,232,565,787,'#799ab268',2);
  label(g,'＋ 増加',82,818,30,C.up);label(g,'− 減少',250,818,30,C.down);
  label(g,DATA.nodata[0]+'は掲載なし',1056,818,30,C.pale,'right');
  const lines=['出典：JR東日本「各駅の乗車人員」','国土地理院 標高タイル'+(window.vectorBuildings?'・ベクトルタイル':''),
    '国土交通省 3D都市モデル Project PLATEAU','（東京都23区・横浜市・川崎市・鎌倉市・藤沢市・熱海市）','を加工して作成',
    '© OpenStreetMap contributors','音声：VOICEVOX:青山龍星'];
  rect(g,1135,405,752,451,17,'#061425');
  label(g,'出典・制作',1163,451,34,C.mint);
  lines.forEach((txt,i)=>label(g,txt,1163,510+i*50,30,i===0||i===6?C.light:C.pale,'left',693));
  g.restore();
}
