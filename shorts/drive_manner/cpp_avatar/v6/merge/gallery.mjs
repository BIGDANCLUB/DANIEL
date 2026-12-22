import {board,comparison,picture} from '../body/sheets.mjs'
const spin='/art/minase3d/spin_v6/',refs='/art/minase_ref/frames/'
const stages=['見本','v5  r3','v6']
const iris={span:199,y:99,w:810,h:900,bg:0xffffff}
export async function face(draw,key){
  const angles=[0,15,30,45,60,75,90,180],w=450,h=500
  const b=comparison(8,3,w,h,angles.map(n=>n+'°'),stages,'水無瀬　 顔と髪','07    /    FACE     •     8 VIEWS')
  for(const [i,yaw]of angles.entries()){
    const img=await picture(spin+'face/'+String(yaw).padStart(3,'0')+'.png')
    b.tile(i,0,img)
    for(const [j,k]of ['v5',key].entries())b.tile(i,j+1,draw(k,{...iris,yaw}))
  }
  return b.jpg()
}
export async function overview(draw,key){
  const w=960,gap=24,margin=32
  const b=board(2*margin+3*w+2*gap,1470)
  b.title('水無瀬　 顔と全身のバランス','MINASE    /    06      •      1.680 m')
  for(const [i,k]of ['ref','v5',key].entries()){
    const x=margin+i*(w+gap)
    b.box(x,115,w,62,i===2?'#972947':'#2a2b43')
    b.label(['見本','v5  r3','v6　合体'][i],x+22,146,29,'#ffffff')
    const tile=(img,j,crop)=>b.place(img,x+472,191+j*613,488,604,crop)
    if(k==='ref'){
      const photo=await picture(refs+'m2_01.jpg')
      b.place(photo,x,191,462,1217,[146,33,350,922])
      tile(await picture(refs+'m6_17.jpg'),0,[144,43,377,466])
      tile(await picture(refs+'m3_20.jpg'),1,[47,0,512,634])
    }else{
      b.place(draw(k,{w:620,h:1634,y:511,span:1067,bg:0xf7f6f4}),x,191,462,1217)
      tile(draw(k,{...iris,w:732,h:906,span:204,y:100,yaw:2,pitch:3,roll:4,light:'m6',bg:0xf7f3f0}),0)
      tile(draw(k,{w:732,h:906,span:195,y:93,yaw:31,pitch:9,roll:15,light:'m3',bg:0xf8f1ed,face:{smile:.96,lookRight:.37}}),1)
    }
    b.label(i===0?'m2_01　｜　m6_17　・　m3_20':'立ち姿　｜　正面　・　斜め',x+4,1436,22,'#545165')
  }
  return b.jpg()
}
export async function expressions(draw,key){
  const names=['neutral','smile','closedSmile','happy','grin','openSmile','relaxed','delight','smilingEyes','notice',
    'sad','worried','angry','surprised','scream','blinkLeft','blinkRight','blink','lookUp','lookDown',
    'lookLeft','lookRight','aa','ih','ou','ee','oh','press','seatDrape','wheelGrip','spoonHold']
  const w=386,h=402,g=12,n=6
  const b=board(n*(w+g)+52,164+6*(h+72))
  b.title('水無瀬　 表情とポーズの補正','08    /    EXPRESSIONS     •     VRM 1.0')
  for(const [i,name]of names.entries()){
    const x=32+(i%n)*(w+g),y=114+Math.floor(i/n)*(h+72)
    b.label(name,x+6,y+23,23)
    const opts={span:191,y:98,face:name==='neutral'?{}:{[name]:1},take:null,yaw:0}
    if(name==='seatDrape')Object.assign(opts,{span:816,y:381,z:142,yaw:49,take:'Drive',wheel:true})
    if(name==='wheelGrip')Object.assign(opts,{follow:'leftHand',offset:[-15,21,38],span:111,take:'Drive',wheel:true,yaw:86,pitch:3,cut:93,roll:-10})
    if(name==='spoonHold')Object.assign(opts,{follow:'rightHand',offset:[25,13,10],span:155,take:'Itadakimasu',time:.69,yaw:37})
    b.place(draw(key,{...opts,w:579,h:603,bg:0xf7f6f4}),x,y+48,w,h)
  }
  const combinations=[
    [{smile:.9,blink:1},-12],[{delight:.84,blink:.62},27],[{sad:.72,aa:.63},-44],
    [{worried:.85,lookDown:.57},32],[{surprised:.85,lookRight:.8},-33]
  ]
  const row=114+5*(h+72)
  for(const [j,[face,yaw]] of combinations.entries()){
    const x=32+(1+j)*(w+g)
    b.label(Object.keys(face).join(' + '),x+5,row+23,22,'#952340')
    b.place(draw(key,{span:191,y:98,w:579,h:603,bg:0xf7f4f3,face,yaw,take:null}),x,row+48,w,h)
  }
  b.label('単独の30項目と基本顔を表示。補正の3項目は動作と組み合わせています。下段の赤字は複数の表情を重ねた例です。',32,row+h+84,23,'#595469')
  return b.jpg()
}
export async function light(draw,key){
  const w=646,h=712
  const b=comparison(3,2,w,h,['車内','昼','夜'],['v5  r3','v6'],'水無瀬　 光の違い','09    /    CABIN    •    DAY    •    NIGHT')
  for(const [i,[light,bg]]of [['cabin',0x655e64],['day',0xe4edfa],['night',0x20223c]].entries())
    for(const [j,k]of ['v5',key].entries())
      b.tile(i,j,draw(k,{w:968,h:1067,span:310,y:152,yaw:24,light,bg}))
  return b.jpg()
}

// Preserve the shot's joint and expression overrides and inspect them
// with an orthographic camera, without the vehicle blocking the nape.
export async function turns(draw,key,frames){
  const angles=[-57,0,50,133,-144]
  const b=comparison(angles.length,3,510,556,angles.map(y=>y+'°'),['Drive','630 f','1648 f'],
    '水無瀬　 振り向いたときの耳・髪・肩','11    /    DM-006     •     車内の姿勢を別角度で表示')
  for(const [j,frame]of [null,630,1648].entries()){
    const replay=frame?frames['DM-006_'+frame]:null
    if(frame&&!replay)throw Error('Missing DM-006 frame '+frame)
    for(const [i,yaw]of angles.entries()){
      b.tile(i,j,draw(key,{take:'Drive',face:null,replay,yaw,span:285,y:142,z:-23,w:765,h:834,bg:0xf8f7f4}))
    }
  }
  return b.jpg()
}

// Inspect deformed details and thin contours at the same scale as the proofs.
export async function detail(draw,key,frames){
  const w=692,h=530,row=650
  const b=board(3*w+96,116+4*row)
  b.title('水無瀬　 動かしたときの形','12    /    CLOSE-UP     •     v6')
  function band(j,name,caption,labels,base,views){
    const top=112+row*j
    b.label(name,32,top+26,31,'#952340')
    b.label(caption,354,top+26,25,'#444052')
    for(const [i,view]of views.entries()){
      const x=32+i*(w+16)
      b.place(draw(key,{w:1038,h:795,bg:0xf9f8f6,...base,...view}),x,top+62,w,h)
      b.label(labels[i],x+w/2,top+h+88,23,'#373249','center')
    }
  }
  const arm={leftUpperArm:[0,1,31],leftLowerArm:[0,0,5]}
  band(0,'肩先とわき','腕の上げ方による肩先の丸みと袖ぐりの違い。髪は非表示。',['腕を下ろす','肩と上腕を上げる','上腕だけを上げる'],
    {hide:[4,5,6,7],span:131,y:211,x:65,yaw:-28},
    [{},{override:{...arm,leftUpperArm:[0,1,7],leftShoulder:[0,0,24]}},{override:arm}])
  band(1,'腰から膝のひだ','座面に接する部分から膝裏への落ち方と、腰の前の生地の張りを比較。',
    ['着座　斜め','食事　横','運転　横'],
    {take:'Itadakimasu',time:.12,span:393,y:482,z:126,yaw:90,face:null},
    [{yaw:50,lap:{}},{time:1.12},{take:'Drive',time:0,z:151,span:424}])
  band(2,'襟足と耳飾り','運転席を斜め後ろから見たときの、耳の後ろから背中にかけての髪の曲がり方。',
    ['正面を向く','DM-006　630 f','DM-006　1648 f'],
    {take:'Drive',face:null,yaw:133,span:207,y:155,z:-26},
    [{},{replay:frames['DM-006_630']},{replay:frames['DM-006_1648']}])
  band(3,'白い背景での輪郭','横髪の反射、腕から指に続く線、ふくらはぎと靴底の丸みを拡大。',
    ['横顔　90°','腕を下ろした手','脚とブーツ'],
    {take:'Vowels',time:0,bg:0xffffff},
    [{span:183,y:94,yaw:90,z:-5},{span:252,y:463,x:111,yaw:-4},{span:283,y:890,yaw:13,z:11}])
  return b.jpg()
}

// Every pair uses identical lens, lighting, world scale and clip time.
// For the two acting close-ups, replay the post-IK joint and facial tracks.
export async function r1_r2(draw,key,frames){
  const inset=32,g=28,gutter=6,sw=397,sh=1016,small=2*sw+gutter
  const large=small*2+g,w=(large-gutter)/2,h=632
  const offset=114,sub=offset+sh+98,band=h+94
  const b=board(2*inset+4*small+3*g,sub+2*band+14)
  b.title('水無瀬　 立ち姿と動作の比較','v6      /      左　R1  　　右　R2')
  function pair(x,y,width,height,title,opts){
    const total=2*width+gutter
    b.box(x,y,total,2,'#e1dade')
    b.label(title,x+total/2,y+32,26,'#323048','center')
    for(const [i,source]of ['r1',key].entries()){
      const col=x+i*(width+gutter)
      const img=draw(source,{w:Math.round(1.45*width),h:Math.round(1.45*height),
        bg:0xf9f8f6,take:'Vowels',time:0,...opts})
      b.place(img,col,y+62,width,height)
      b.box(i?x+total-72:x,y+12,72,40,i?'#9c2945':'#4d4a63')
      b.label('R'+(i+1),i?x+total-36:x+36,y+32,23,'#fff','center')
    }
  }
  for(const [i,yaw]of [0,45,90,180].entries()){
    pair(inset+i*(small+g),offset,sw,sh,['正面','斜め 45°','横 90°','後ろ 180°'][i],
      {span:1072,y:511,yaw})
  }
  const same={take:'Drive',face:null}
  pair(inset,sub,w,h,'着座　腰から膝のひだ',
    {take:'Itadakimasu',time:.12,lap:{},span:438,y:472,z:120,yaw:68,face:null})
  pair(inset+large+g,sub,w,h,'上腕を上げた肩先　髪は非表示',
    {hide:[4,5,6,7],span:133,y:211,x:65,yaw:-28,override:{leftUpperArm:[0,1,31],leftLowerArm:[0,0,5]}})
  pair(inset,sub+band,w,h,'振り向いた襟足　DM-006　630 f',
    {...same,replay:frames['DM-006_630'],yaw:133,y:154,z:-26,span:218})
  pair(inset+large+g,sub+band,w,h,'悲鳴　DM-006　420 f',
    {...same,replay:frames['DM-006_420'],yaw:0,pitch:6,y:133,z:35,span:128})
  return b.jpg()
}
