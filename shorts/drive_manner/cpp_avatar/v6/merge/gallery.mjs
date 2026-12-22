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
      b.place(photo,x,191,462,1217,[161,46,332,874])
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
  const b=board(n*(w+g)+52,120+6*(h+72))
  b.title('水無瀬　 表情とポーズの補正','08    /    EXPRESSIONS     •     VRM 1.0')
  for(const [i,name]of names.entries()){
    const x=32+(i%n)*(w+g),y=114+Math.floor(i/n)*(h+72)
    b.label(name,x+6,y+23,23)
    const opts={span:191,y:98,face:name==='neutral'?{}:{[name]:1},take:null,yaw:0}
    if(name==='seatDrape')Object.assign(opts,{span:685,y:391,z:157,yaw:49,take:'Drive'})
    if(name==='wheelGrip')Object.assign(opts,{follow:'leftHand',offset:[-15,21,38],span:111,take:'Drive',wheel:true,yaw:86,pitch:3,cut:93,roll:-10})
    if(name==='spoonHold')Object.assign(opts,{follow:'rightHand',offset:[25,13,10],span:155,take:'Itadakimasu',time:.69,yaw:37})
    b.place(draw(key,{...opts,w:579,h:603,bg:0xf7f6f4}),x,y+48,w,h)
  }
  b.label('補正の3項目は動作と組み合わせて表示',32+w+g,114+5*(h+72)+211,25,'#7c3145')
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
