// Shared framing for the contact sheets, motion reel and frame timing.
export const performances = {
  Drive:{clip:'Drive',t:.36,car:true,eye:[.35,1.30,.571],look:[-.36,1.155,.215],fov:49},
  Front:{clip:'Drive',t:0,car:true,eye:[-.371,1.41,1.31],look:[-.361,1.146,.14],fov:37},
  Window:{clip:'Window',t:2.4,car:true,eye:[-1.89,1.274,.789],look:[-.729,1.28,.193],fov:38},
  Door:{clip:'ExitCar',t:1.44,car:true,eye:[-2.87,1.5,-.84],look:[-.8,.968,.218],fov:41},
  Step:{clip:'ExitCar',t:2.76,car:true,eye:[-3,1.24,-1.01],look:[-1.022,.842,.14],fov:48},
  ExitCar:{clip:'ExitCar',t:4.42,car:true,eye:[-3.26,1.35,-.729],look:[-1.26,.86,.116],fov:51},
  Point:{clip:'Point',t:.86667,yaw:-32,span:1056,y:581,x:-161},
  FoldArms:{clip:'FoldArms',t:2.48,yaw:-13,span:1134,y:591},
  Rant:{clip:'Rant',t:1.76,yaw:17,span:1190,y:625},
  Phone:{clip:'Phone',t:1.3,yaw:17,span:998,y:573},
}
const van={asset:'van',car:true,garden:false,span:6780,y:1830,pitch:89.99}
const car={...van,asset:'car'}
export const vehicles={
  front:{...car,span:2403,pitch:1,y:814},
  side:{...car,span:3400,pitch:2,yaw:90,y:792},
  rear:{...car,span:2403,pitch:1,yaw:180,y:814},
  sticker:{...car,eye:[.251,1.441,-2.819],look:[.251,1.334,-1.766],fov:23},
  wagon:car,
  van,
}
const exp=[
 ['通常',''],['にらむ','angry'],['まくしたてる','rant'],['見下し笑い','happy'],['ふくれっつら','sad'],
 ['あきれ顔','relaxed'],['ぎょっとする','surprised'],['まばたき','blink'],['左目を閉じる','blinkLeft'],['右目を閉じる','blinkRight'],
 ['あ','aa'],['い','ih'],['う','ou'],['え','ee'],['お','oh'],
 ['左を見る','lookLeft'],['右を見る','lookRight'],['上を見る','lookUp'],['下を見る','lookDown'],['見下ろす','happy + lookDown']
]
const angles=['正面','斜め','横','後ろ'].map((label,i)=>[label,[0,45,90,180][i]])
const pose=(clip,label)=>[label,performances[clip],performances[clip].clip]
export const sheets = {
 body:{
   title:'姫野キララ　全身',caption:'正投影　／　身長 約160 cm',cols:4,w:619,h:1536,
   cells:angles.map(([label,yaw])=>[label,{yaw,y:960,span:1920},yaw+'°'])
 },
 face:{
   title:'姫野キララ　顔と髪',caption:'正面と斜め　／　耳元とお団子',
   cols:3,w:862,h:1024,
   cells:[['正面',{span:482,y:305}],['斜め',{span:482,y:305,yaw:38,z:12}],['横顔',{span:482,y:305,yaw:90,z:-18}]]
 },
 expressions:{
   title:'姫野キララ　表情・口形・目線',caption:'左右は本人から見た方向',cols:5,w:454,h:435,
   cells:exp.map(([label,key])=>[label,{y:338,span:278,face:key?Object.fromEntries(key.split(' + ').map(k=>[k,1])):{}},key||'neutral'])
 },
 actions:{
   title:'姫野キララ　動き',caption:'7つの動作　／　降車は途中と最後の2コマ',cols:4,w:671,h:591,
   cells:[pose('Drive','運転する'),pose('Window','窓から乗り出す'),pose('Step','車を降りる'),pose('ExitCar','立ち上がる'),
      pose('Point','指をさす'),pose('FoldArms','腕を組む'),pose('Rant','まくしたてる'),pose('Phone','スマホを見る')]
 },
 compare_cast:{
   title:'登場人物　身長と画風',caption:'足元をそろえた正投影　／　全員同じ縮尺',cols:3,w:735,h:1750,joined:true,
   cells:[['水無瀬',{asset:'minase'},'v4'],['姫野キララ',{clip:'FoldArms',t:2.42},'v1'],['金森',{asset:'kanamori'},'v2']]
     .map(([label,opt,version])=>[label,{...opt,y:863,span:2120,bg:0xfdfbfa},version])
 },
 driving:{
   title:'姫野キララ　運転席',caption:'既存のワゴンで着座と乗り降りを確認',cols:3,w:819,h:615,
   cells:[pose('Drive','助手席から'),pose('Front','正面から'),pose('Window','窓を開ける'),pose('Door','ドアを開ける'),pose('Step','足を下ろす'),pose('ExitCar','降車後')]
 },
 details:{
   title:'姫野キララ　服と小物',caption:'アクセサリー　／　ネイル　／　衣装と靴',cols:3,w:731,h:602,
   cells:[
     ['サングラスとフープピアス',{yaw:-36,span:389,y:313,z:16}],
     ['フードの裏地とハート',{span:274,y:534,yaw:12,z:71}],
     ['ストーン付きネイルとスマホ',{clip:'Phone',t:1.32,yaw:-18,x:-165,y:605,z:316,span:326}],
     ['袖口と裾のリブ',{clip:'FoldArms',t:2.38,span:566,y:765,z:85,yaw:-15}],
     ['デニムの折り返し',{span:389,y:955,z:0,yaw:17}],
     ['厚底スニーカー',{yaw:46,pitch:13,y:1716,z:46,span:397}]
   ]
 }
}
export const hero={
   portrait:{yaw:-17,y:390,span:642,w:1440,h:1680,face:{happy:.76,lookDown:.27}},
   driver:{...performances.Drive,w:1600,h:1200},
   window:{...performances.Window,w:1600,h:1200},
   stance:{...performances.FoldArms,span:1920,y:965,w:1080,h:1920},
}
