const reference='/art/minase3d/spin_v6/'
const pictures={}
export async function picture(path){
  if(!(path in pictures)) {
    const img=new Image();img.src=path
    await img.decode()
    pictures[path]=img
  }
  return pictures[path]
}
export function board(width,height){
  const canvas=document.createElement('canvas')
  canvas.width=width;canvas.height=height
  const ctx=canvas.getContext('2d',{alpha:false})
  ctx.imageSmoothingQuality='high'
  function box(x,y,w,h,color='#ffffff'){
    ctx.fillStyle=color
    ctx.fillRect(x,y,w,h)
  }
  box(0,0,width,height)
  function label(content,x,y,px=25,fg='#322d43',align='left',weight=600){
    ctx.font=weight+' '+px+'px "Noto Sans CJK JP",sans-serif'
    ctx.fillStyle=fg;ctx.textAlign=align;ctx.textBaseline='middle'
    ctx.fillText(content,x,y)
  }
  function place(image,x,y,w,h,source){
    const [sx,sy,sw,sh]=source||[0,0,image.width,image.height]
    ctx.drawImage(image,sx,sy,sw,sh,x,y,w,h)
  }
  function title(left,right){
    box(34,25,8,48,'#9c2945')
    label(left,59,48,35,'#252840')
    label(right,width-35,50,23,'#9c2945','right')
    box(34,93,width-68,2,'#343247')
  }
  return {canvas,box,label,place,title,jpg:()=>canvas.toDataURL('image/jpeg',.953)}
}
export async function filmSheet(results,images,key){
  const w=352,h=626,g=14,x0=32,top=key==="v6"?435:114,row=h+90
  const {box,label,place,title,jpg}=board(2*x0+4*(w*2+g)-g,top+row*4+10)
  title('水無瀬　 車内のカット', 'DM-003   /   DM-006       •       左   v5 r3       右   '+(key==='body'?'v6  体':'v6'))
  if(key==='v6'){
    const refs=[['m6_17',[130,22,424,444]],['m3_20',[35,0,560,586]],['m2_01',[110,48,422,442]]]
    const sum=results.reduce((s,r)=>s+r.crossings,0)
    for(const [i,[name,crop]]of refs.entries()){
      const ref=await picture('/art/minase_ref/frames/'+name+'.jpg')
      const x=32+i*302
      place(ref,x,112,280,293,crop)
      box(x+8,366,124,31,'#262439')
      label('見本  '+name,x+16,382,20,'white')
    }
    box(944,112,1890,293,'#f7f5f5')
    label('車内の照明と表情',980,178,36)
    label('各場面の左は v5 r3、右は同じコマの v6。画角と照明、字幕は本編と共通です。',980,249,28)
    label('16 コマの肩・腰ベルトと縁の交差　'+sum+' 件',980,338,30,'#952340')
  }
  for(const [i,r]of results.entries()){
    const x=x0+(i%4)*(w*2+g),y=top+row*Math.floor(i/4)
    label(r.id+'    '+String(r.frame).padStart(4,'0')+'  f',x,y+22,22,'#922640')
    label(r.caption,x+212,y+22,22)
    const old=await picture('/cpp_avatar/out/v5/films/'+r.id+'_'+String(r.frame).padStart(4,'0')+'.jpg')
    const next=await picture(images[i])
    place(old,x,y+50,w,h)
    place(next,x+w,y+50,w,h)
    box(x+w-1,y+50,2,h)
    for(const [k,name]of ['v5','v6'].entries()){
      box(x+k*w+8,y+58,55,32,'#252338')
      label(name,x+k*w+35,y+73,19,'white','center')
    }
  }
  return jpg()
}
function legend(k){
  return k==='body'?'v6  体':k==='v5'?'v5  r3':k==='ref'?'見本':'v6'
}
export function comparison(cols,rows,w,h,names,keys,heading,sub){
  const pad=32,margin=122,top=158,gap=8,gutter=12
  const b=board(2*pad+margin+cols*w+gap*(cols-1),top+rows*h+(rows-1)*gutter+pad)
  b.title(heading,sub)
  for(let i=0;i<cols;i++)b.label(names[i],pad+margin+i*(w+gap)+w/2,126,24,'#39354a','center')
  const origin=(i,j)=>[pad+margin+i*(w+gap),top+j*(h+gutter)]
  for(let j=0;j<rows;j++){
    const y=origin(0,j)[1]
    b.box(pad,y,margin-12,h,j===rows-1?'#f7eef0':'#f6f5f7')
    b.label(keys[j],pad+(margin-12)/2,y+h/2,23,j===rows-1?'#952340':'#403d50','center')
  }
  const tile=(i,j,img,crop)=>b.place(img,...origin(i,j),w,h,crop)
  return {...b,tile}
}
export async function body(draw,key) {
  const w=406,h=956,angles=[0,45,90,135,180,225,270,315]
  const {tile,jpg}=comparison(8,3,w,h,angles.map(a=>a+'°'),['見本','v5  r3',legend(key)],'水無瀬　 立ち姿と衣装','01    /    BODY     •     8 VIEWS')
  for(const [i,yaw] of angles.entries()) {
    const img=await picture(reference+'body/'+String(yaw).padStart(3,'0')+'.png')
    const w0=img.height*w/h
    tile(i,0,img,[(img.width-w0)/2,0,w0,img.height])
    for(const [j,k] of ['v5',key].entries())tile(i,j+1,draw(k,{yaw,w:w*1.35|0,h:h*1.35|0,span:1076,y:512,bg:0xffffff}))
  }
  return jpg()
}
async function details(draw,key,title,sub,names,parts,views){
  const w=568,h=560
  const b=comparison(names.length,3,w,h,names,['見本','v5  r3',legend(key)],title,sub)
  const ref=await picture(reference+'parts_body.png')
  const top=[214,844,1468,2088]
  for(const [i,n]of parts.entries()){
    b.tile(i,0,ref,[60+566*((n-1)%3),top[Math.floor((n-1)/3)],548,532])
    for(const [j,k]of ['v5',key].entries())b.tile(i,j+1,draw(k,{w:812,h:800,bg:0xffffff,...views[i]}))
  }
  return b.jpg()
}
const clean={hide:[4,5,6,7]}
export async function shoulder(draw,key){
  return details(draw,key,'水無瀬　 肩とわきの縁','02    /    SHOULDER     •     髪を非表示',
    ['首・鎖骨','腕を下ろす','腕を前へ','腕を上げる','ひじ'],[1,2,2,2,3],[
      {...clean,span:134,y:204,z:0},
      {...clean,span:135,y:225,x:55,yaw:-48},
      {...clean,span:146,y:226,x:52,yaw:-67,take:'Drive'},
      {...clean,span:155,y:203,x:65,yaw:-25,override:{leftShoulder:[0,0,24],leftUpperArm:[0,1,7],leftLowerArm:[0,0,5]}},
      {...clean,span:138,follow:'rightLowerArm',offset:[0,25,10],yaw:80,take:'Itadakimasu',time:.68}
    ])
}
export async function hands(draw,key){
  return details(draw,key,'水無瀬　 手と指','03    /    HANDS     •     5 POSES',
    ['手の甲','手を振る','運転','スマートフォン','立ち姿'],[4,5,7,8,9],[
      {follow:'leftHand',offset:[43,0,0],span:125,take:null,pitch:88,yaw:0,roll:-90,override:{
        leftIndexProximal:[0,-8,1],leftMiddleProximal:[0,-2,0],leftRingProximal:[0,4,0],leftLittleProximal:[0,10,0],
        leftThumbMetacarpal:[-14,-8,0]}},
      {follow:'rightHand',offset:[-7,39,0],span:137,take:'RaiseHand',time:1.18,yaw:-19},
      {follow:'leftHand',offset:[-15,21,38],span:111,take:'Drive',wheel:true,yaw:86,pitch:3,cut:93,roll:-10},
      {follow:'leftHand',offset:[-28,22,-10],span:139,take:"Drive",face:{wheelGrip:0},phone:true,yaw:-27,pitch:7},
      {follow:'leftHand',offset:[0,-41,12],span:136,yaw:-40},
    ])
}
export async function lower(draw,key){
  return details(draw,key,'水無瀬　 腰から足元','04    /    WAIST & BOOTS',
    ['腰とベルト','ふくらはぎ・足首','ブーツ　横'],[10,11,12],[
      {span:146,y:374,z:23},
      {span:298,y:877,z:30},
      {span:284,y:884,z:20,yaw:90}
    ])
}
export async function seated(draw,key){
  const w=614,h=822
  const b=comparison(3,6,w,h,['正面','斜め','横'],['見本','v6  着座','v5  運転','v6  運転','v5  食事','v6  食事'],'水無瀬　 着座時の布の落ち方','05    /    DRIVE     •     ITADAKIMASU')
  const ref=await picture(reference+'seated.png')
  for(const [i,yaw] of [0,43,90].entries()){
    const cut=[[85,444],[588,471],[1095,545]][i]
    const drawnW=cut[1]*h/951
    b.place(ref,154+i*(w+8)+(w-drawnW)/2,158,drawnW,h,[cut[0],0,cut[1],951])
    b.tile(i,1,draw(key,{w:750,h:1004,span:812,y:371,z:114,bg:0xffffff,yaw,
      take:'Itadakimasu',time:.12,lap:{}}))
    for(const [j,k]of ['v5',key,'v5',key].entries()){
      const drive=j<2
      b.tile(i,j+2,draw(k,{w:744,h:996,span:805,y:369,z:155,bg:0xffffff,yaw,pitch:i===1?8:0,
        take:drive?'Drive':'Itadakimasu',time:drive?0:1.12,wheel:drive,face:null}))
    }
  }
  return b.jpg()
}
export const examples=[['Drive',1.31],['Notice',.74],['Waiting',1.28],['StepBack',.55],['CallStaff',1.1],
  ['Itadakimasu',1.11],['Turn',1.14],['RaiseHand',1.27],['Walk',.36],['WalkToCafe',2.37],['Vowels',.91]]
export async function moves(draw,key){
  const w=410,h=747
  const b=board(6*w+7*20,2*h+274)
  b.title('水無瀬　 11の動きと初期姿勢','06    /    PERFORMANCE     •     '+legend(key))
  for(const [i,[take,time]] of [...examples,[null,0]].entries()){
    const x=20+(i%6)*(w+20),y=114+Math.floor(i/6)*(h+70)
    const seated=take==='Drive'||take==='Itadakimasu'
    const view={w:560,h:1020,take,time,bg:0xf8f7f6,face:null,
      yaw:[-25,7,17,26,-12,28,-10,0,40,36,0,0][i],
      span:seated?865:1076,y:seated?382:511,z:seated?178:0,wheel:take==='Drive'}
    if(!take)Object.assign(view,{span:1690})
    if(take==='WalkToCafe')view.z=600
    b.label(take?take+'    '+time.toFixed(2)+' s':'T-pose',x+4,y+21,23)
    b.place(draw(key,view),x,y+48,w,h)
  }
  return b.jpg()
}

// Show both sides of each grasp. The same reach, camera and contact
// geometry are used for the baseline actor and the rebuilt hands.
export async function grip(draw,key){
  const names=['ハンドル　親指側','ハンドル　指の腹','ハンドル　手の甲','スマホ　背面','スマホ　側面','スマホ　画面']
  const b=comparison(6,2,487,552,names,['v5  r3',legend(key)],'水無瀬　 握った手を反対側から見る','10    /    GRIP     •     DRIVE & DM-006')
  for(const [i,yaw]of [82,22,-114,-27,-67,155].entries()){
    const wheel={wheel:true,offset:[-15,23,38],span:111,pitch:3,cut:93,roll:-10}
    const phone={phone:true,face:{wheelGrip:0},offset:[-30,22,-10],span:134,pitch:7,cut:84}
    for(const [j,k]of ['v5',key].entries()){
      b.tile(i,j,draw(k,{w:730,h:828,follow:'leftHand',take:'Drive',yaw,bg:0xfaf9f7,...(i<3?wheel:phone)}))
    }
  }
  return b.jpg()
}
