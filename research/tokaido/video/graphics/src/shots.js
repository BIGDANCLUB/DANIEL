import {exposure} from './exposure.js';
import {at,lines} from './cues.js';

// 各場面の最初のカットは場面頭から。その他は読みの行頭、休止直後、句中の語頭から。
// 画角の数値は注視距離 m、俯角、方位、注視点の東・高さ・南。低空は線路の接線を使う。
const bird=(station,pose)=>({station,pose});
const low=(station,height,side,lead,dir=1)=>({station,low:{height,side,lead,dir}});
const duo=(a,b)=>({station:a,pair:b});
const cut=(id,shot,key=0)=>({id,start:at(id,key),...shot});
const map={};
const list={
 opening:[map,cut('0-1',low('横浜',126,103,123,-1),1),cut('0-1',map,2),cut('0-2',bird('熱海',[1470,39,-1.36,50,-14,257])),
   cut('0-3',bird('辻堂',[568,44,1.30,-41,23,-96]),1),cut('0-4',map)],
 defs:[bird('横浜',[742,41,1.01,0,30,-36]),cut('1-3',low('横浜',141,-114,-120)),cut('1-4',bird('根府川',[827,39,.47,19,5,0])),cut('1-5',map)],
 scale:[map,cut('SC-2',bird('東京',[770,48,-1.72,-55,40,14])),cut('SC-2',bird('早川',[918,47,-.24,158,-6,33]),'早川'),cut('SC-3',map)],
 p1_shinagawa:[bird('品川'),cut('S1-2',low('品川',117,-114,-120)),cut('S1-3',bird('品川',[693,42,-.99,69,48,91])),cut('S1-4',bird('品川',[752,47,-1.18,95,68,105]))],
 p1_tsujido:[bird('辻堂'),cut('TJ-1',{...low('辻堂',94,109,18),cy:394}),cut('TJ-4',bird('辻堂',[554,44,1.12,-47,21,-72])),cut('TJ-6',bird('辻堂',[597,39,2.09,-41,15,-73]))],
 p1_kawasaki:[bird('川崎'),cut('KW-1',low('川崎',121,-78,123)),cut('KW-3',bird('川崎',[712,44,-1.33,-48,27,-79]))],
 p1_tokyo:[bird('東京'),cut('T1-2',low('東京',126,-109,18)),cut('T1-3',bird('東京',[750,44,-1.79,-65,27,49]))],
 p1_shimbashi:[bird('新橋'),cut('T1-5',bird('新橋',[969,48,2.48,163,45,51]))],
 p1_yokohama:[bird('横浜'),cut('Y1-2',{...low('横浜',126,-109,18),cy:394}),cut('Y1-3',bird('横浜',[871,41,.66,0,28,-60]))],
 p1_ofuna:[bird('大船'),cut('SN-1b',low('大船',92,109,18))],
 p1_fujisawa:[bird('藤沢'),cut('SN-2',low('藤沢',102,78,123),2)],
 p1_totsuka:[bird('戸塚'),cut('SN-2c',low('戸塚',112,-78,123))],
 p1_mid:[bird('茅ケ崎'),cut('MD-2',bird('平塚')),cut('MD-3',bird('大磯'))],
 p1_odawara:[bird('小田原'),cut('OD-2',bird('小田原',[1310,46,-1.21,-110,17,289])),
   cut('OD-3',{...low('小田原',120,-109,18),cy:394}),cut('OD-4',bird('鴨宮'))],
 p1_west:[map,cut('W1-1b',bird('二宮')),cut('W1-1c',bird('国府津')),cut('W1-2',bird('真鶴'),'真鶴'),
   cut('W1-2',bird('早川'),2),cut('W1-2',bird('湯河原'),3),
   cut('W1-2b',bird('湯河原',[1031,45,2.85,-35,9,88])),cut('W1-3',{...bird('熱海',[1410,32,1.07,36,14,231]),cy:594,fov:39}),
   cut('W1-4',bird('熱海',[679,42,-1.68,45,16,43]))],
 p2_atami:[bird('熱海',[1568,45,-1.30,-22,-10,282]),cut('AT-2',{...low('熱海',106,100,-103),cy:669,fov:52}),
   cut('AT-4',bird('熱海',[602,43,-1.33,40,22,51])),cut('AT-6',{...bird('熱海',[1720,21.3,-1.57,61,-10,315]),cy:640,fov:42})],
 p2_tokyo:[bird('東京',[858,47,-1.88,-40,47,54]),cut('TO-2b',low('東京',143,92,87,-1)),
   cut('TO-3',{...bird('東京',[1075,20,-2.10,-49,44,42]),cy:601,fov:42}),cut('TO-4',bird('東京',[796,50,-1.95,-41,37,53]))],
 p2_yokohama:[bird('横浜',[863,45,-.78,7,23,25]),cut('YK-3',{...low('横浜',128,78,123,-1),cy:650,fov:53}),
   cut('YK-5',bird('横浜',[711,42,1.36,12,26,-33])),cut('YK-6',{...bird('横浜',[882,21,1.57,-3,33,-34]),cy:609,fov:43})],
 p2_kawasaki:[bird('川崎',[760,46,-.75,-46,35,-77]),cut('KT-2',{...low('川崎',137,-90,95,-1),cy:722,fov:54}),
   cut('KT-2c',bird('川崎',[663,49,-1.01,-22,24,-72]))],
 p2_tsujido:[bird('辻堂',[672,42,-1.10,-35,25,-62]),cut('KT-4b',bird('辻堂',[616,46,1.54,-57,27,-59]))],
 p2_shinagawa:[bird('品川',[865,43,-1.26,56,71,99]),cut('SG-2',low('品川',135,109,18,-1)),cut('SG-3',bird('品川',[743,51,-.89,65,73,74]))],
 p2_shimbashi:[{...low('新橋',137,78,123),cy:394},cut('SG-4b',bird('新橋',[873,51,2.03,129,51,46]))],
 p2_shonan:[map,cut('S2-2',bird('戸塚')),cut('S2-2',bird('大船'),1),cut('S2-2',bird('藤沢'),2),cut('S2-3',map)],
 p2_fujisawa:[low('藤沢',115,-78,123,-1),cut('S2-5',bird('藤沢',[736,49,-1.19,23,25,93]))],
 p2_hiratsuka:[low('平塚',98,109,18),cut('M2-2',bird('平塚',[2220,45,1.62,262,16,-514])),
   cut('M2-3',bird('平塚',[599,43,.52,44,18,-49])),cut('M2-4',bird('茅ケ崎'))],
 p2_odawara:[bird('小田原',[1008,45,-1.12,-63,25,173]),cut('O2-2',{...low('小田原',135,114,-120,-1),cy:394}),
   cut('O2-4',bird('鴨宮')),cut('O2-4',bird('早川'),1)],
 p2_recovery:[map,cut('RC-2',duo('東京','品川')),
   cut('RC-3',map),cut('RC-4',duo('東京','平塚')),cut('RC-5',map),
   cut('RC-6',bird('鴨宮')),cut('RC-6',bird('二宮'),'二宮'),cut('RC-7',bird('熱海',[1210,41,-1.03,42,19,191]))],
 p2_west:[map,cut('W2-2',bird('真鶴',[964,35,-1.29,212,10,42])),cut('W2-2',bird('国府津',[1100,43,2.98,-150,4,84]),1),
   cut('W2-2',bird('二宮'),2),cut('W2-2',bird('湯河原'),3),cut('W2-2b',bird('真鶴',[905,41,2.40,114,2,4])),
   cut('W2-3',bird('真鶴',[1480,31,-1.92,365,-7,156])),cut('W2-3b',bird('二宮',[954,36,2.68,-55,8,60])),cut('W2-4',map)],
 p2_yugawara:[bird('湯河原',[2301,42,-2.64,313,8,245]),cut('W2-5',map,'神奈川県'),
   cut('W2-5',bird('熱海',[1274,42,-1.60,40,1,199]),3),cut('W2-5',duo('湯河原','熱海'),5),
   cut('W2-6',duo('湯河原','熱海'))],
 ranking:[map,cut('R-3',bird('真鶴'),'真鶴'),cut('R-3b',bird('湯河原')),cut('R-3b',bird('国府津'),1),cut('R-3b',bird('二宮'),2),
   cut('R-3c',bird('横浜')),cut('R-3c',duo('平塚','茅ケ崎'),2),cut('R-3d',bird('小田原'),'小田原'),
   cut('R-3e',bird('戸塚'),'戸塚'),cut('R-3e',bird('新橋',[1105,50,2.31,160,41,51]),'新橋'),cut('R-3f',bird('大磯',[878,35,2.57,80,6,98])),
   cut('R-3f',duo('大磯','熱海'),2),cut('R-4',bird('藤沢')),cut('R-4',bird('品川'),'品川'),
   cut('R-4b',bird('熱海',[1490,43,-1.22,50,12,245]),'熱海'),cut('R-5',bird('東京'),'東京'),
   cut('R-5b',bird('川崎',[731,46,-1.13,-52,34,-86]),'川崎'),{start:lines.get('R-5b').end,id:'R-5b'},cut('R-6',bird('辻堂'),'辻堂')],
 summary:[map,cut('Z-1b',bird('東京'),'東京'),cut('Z-1b',bird('川崎'),2),cut('Z-1b',bird('品川'),3),
   cut('Z-1c',bird('辻堂')),cut('Z-1d',bird('横浜')),cut('Z-2',duo('辻堂','川崎')),cut('Z-3',duo('品川','東京')),
   cut('Z-4',bird('熱海',[1561,42,-1.48,37,6,278])),cut('Z-5',map)]
};
const seen=new Map();
const visit=n=>{const i=seen.get(n)??0;seen.set(n,i+1);return i;};
export const shots=new Map(TIMELINE.scenes.map(s=>{
  const rows=list[s.id]??[map];
  return [s,rows.map((q,i)=>{
    const start=q.start??s.start,end=rows[i+1]?.start??s.end;
    if(end-start<1.8)throw Error('カットが短すぎます '+s.id+'/'+q.id+' '+(end-start));
    return {...q,light:exposure[s.id+'-'+i],id:q.id??s.lines[0].id,start,end,index:i,visit:q.station&&q.id!=='0-1'?visit(q.station):0,other:q.pair?visit(q.pair):0};
  })];
}));
