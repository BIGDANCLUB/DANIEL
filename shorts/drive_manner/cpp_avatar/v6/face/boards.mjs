// The studio canvas is copied at native resolution or uniformly reduced.
// The compared models share lenses and lights, with no painting on renders.
import {draw, open, models} from '../../v5/studio.mjs'
import {sheet} from '../../v5/sheets.mjs'
const navy='#20243b', rose='#97384e', green='#1f655d', gold='#edc5ac', pale='#ebe9e7'
const art='/art/minase3d/spin_v6/', frames='/art/minase_ref/frames/'
const directions=[0,15,30,45,60,75,90,180]
const portrait={span:174,y:89,z:-2,light:'paper'}
const cache=new Map()
async function load(file) {
  if(!cache.has(file)) {
    const img=new Image()
    img.src=file
    await img.decode()
    cache.set(file,img)
  }
  return cache.get(file)
}
async function pic(key,opts) {
  await open(key)
  return draw(key,opts)
}
function board(title,sub,width,height) {
  const g=sheet(width,height)
  const {box,text}=g
  box(0,0,width,128,navy)
  box(33,27,5,74,gold)
  text(58,43,title,39,'white',700)
  text(59,92,sub,23,'#ece6e0')
  text(width-40,47,'水無瀬　/　v6',31,gold,700,'right')
  return g
}
function headings(g,items,x,y,w,gap=10) {
  items.forEach((v,i)=>{
    const px=x+i*(w+gap)
    g.text(px+w*.5,y,v,27,v.startsWith('v6')?green:navy,700,'center')
    g.box(px,y+24,w,3,v.startsWith('v6')?green:pale)
  })
}
function strip(g,label,x,y,w) {
  g.box(x,y,w,54,'#ede8e5')
  g.text(x+19,y+25,label,26,navy,700)
}
function source(g,image,sx,sy,sw,sh,x,y,w,h) {
  g.ctx.drawImage(image,sx,sy,sw,sh,x,y,w,h)
}
async function turntable(angles,only) {
  const w=only?870:810,h=only?958:886,gap=12,x0=24,y0=205
  const columns=only?['見本','v6']:['見本','v5','v6']
  const g=board('顔の向き','左から順に角度をそろえた比較。頭頂からあごまでを同じ画角で確認。',x0*2+columns.length*(w+gap)-gap,y0+angles.length*(h+gap)+16)
  headings(g,columns,x0,163,w,gap)
  for(const [i,yaw] of angles.entries()){
    const y=y0+i*(h+gap)
    const a=String(yaw).padStart(3,'0')
    const img=await load(art+'face/'+a+'.png')
    // The drawings use approximately 910 vertical pixels for a head.
    // Centre the source window around the drawing, preserving aspect.
    const sh=910*portrait.span/149,sw=sh*w/h
    g.box(x0,y,w,h,'white')
    source(g,img,(1080-sw)/2,499-sh*.463,sw,sh,x0,y,w,h)
    for(const [c,key] of columns.slice(1).entries()) {
      const x=x0+(c+1)*(w+gap)
      g.place(await pic(key,{w,h,...portrait,yaw}),x,y)
    }
    g.box(x0+9,y+9,100,48,navy)
    g.text(x0+59,y+31,yaw+'°',24,'white',700,'center')
  }
  return {jpg:g.jpg()}
}
export function tasks(mode,argv) {
  if(mode==='matrix')return ['blends','mixes','lights','hair','depth'].filter(k=>!argv.length||argv.includes(k)).map(type=>({name:'compare_'+type,type,detail:true}))
  if(mode==='review')return [{name:'review',type:'turn',temp:true,only:true,angles:argv.length?argv.map(Number).filter(Number.isFinite):[0,45,90]}]
  const jobs=[{name:'compare_ratio',type:'ratio'},{name:'compare_eye_shape',type:'eyes'},{name:'compare_face',type:'turn',angles:directions},{name:'compare_video',type:'video'},{name:'compare_parts',type:'parts'},{name:'compare_expressions',type:'expressions'}]
  return argv.length?jobs.filter(j=>argv.includes(j.type)):jobs
}
export async function build(job) {
  if(job.detail)return (await import('./tests.mjs')).matrix(job.type,{board,headings,strip,pic,open,load,source})
  if(job.type==='turn')return turntable(job.angles,job.only)
  if(job.type==='ratio')return ratios()
  if(job.type==='eyes')return eyes()
  if(job.type==='video')return videos()
  if(job.type==='parts')return parts()
  if(job.type==='expressions')return expressions()
  throw Error('Unknown comparison')
}
import * as THREE from 'three'
// Render object classifications through the same depth test and camera.
// Red = head, green = face in front of the hair, blue = exposed iris.
// Skip the translucent shadow for this pass. It does not close the aperture.
async function measure(key) {
  await open(key)
  const {asset,root}=models[key]
  const n=12,w=150*n,h=174*n
  const original=[],inks=new Map()
  let eyeY=0,eyeX=0,diameter=0,vertical=0,aperture=0
  root.traverse(o=>{
    if(!o.isSkinnedMesh)return
    original.push([o,o.material,o.visible])
    const m=o.material
    const id=parseInt(asset.parser.json.meshes[asset.parser.associations.get(o).meshes].name)
    if(m.name==='Minase | lid shadow'||m.name==='Minase | jaw outline'){o.visible=false;return}
    let col=(id===1||id>=20)?0xffff00:id<=7?0xff0000:0
    if(id===20){
      const xyz=o.geometry.attributes.position
      let inside=1,outside=0
      for(let i=0;i<xyz.count;i++){
        const x=Math.abs(xyz.getX(i))
        inside=Math.min(inside,x)
        outside=Math.max(outside,x)
      }
      aperture=Math.max(aperture,(outside-inside)*1006/1.68)
    }
    if(id===21) {
      col=0xffffff
      const b=o.geometry.attributes.position
      let x0=1,x1=-1,y0=2,y1=-1
      const scale=1006/1.68
      for(let i=0;i<b.count;i++){
        const x=Math.abs(b.getX(i)),y=b.getY(i)
        x0=Math.min(x0,x);x1=Math.max(x1,x)
        y0=Math.min(y0,y);y1=Math.max(y1,y)
      }
      eyeY=(1014.7375-(y0+y1)*.5*scale)*n
      eyeX=.5*(x0+x1)*scale*n
      diameter=(x1-x0)*scale*n
      vertical=(y1-y0)*scale*n
    }
    const name=col+'_'+m.side
    if(!inks.has(name))inks.set(name,new THREE.MeshBasicMaterial({color:col,toneMapped:false,side:m.side}))
    o.material=inks.get(name)
  })
  const c=document.createElement('canvas')
  c.width=w;c.height=h
  const context=c.getContext('2d',{willReadFrequently:true})
  try {
    context.drawImage(draw(key,{w,h,y:87,span:174,bg:0}),0,0)
  } finally {
    for(const [o,m,v] of original){o.material=m;o.visible=v}
    for(const m of inks.values())m.dispose()
  }
  const data=context.getImageData(0,0,w,h).data
  const at=(x,y,ch)=>data[(Math.floor(y)*w+Math.floor(x))*4+ch]>128
  let top=0,chin=h-1
  for(;top<h;top++){
    let count=0
    for(let x=w*.2;x<w*.8;x++)if(at(x,top,0))count++
    if(count>2*n)break
  }
  for(;chin>0;chin--)if(at(w/2,chin,1))break
  const median=a=>a.sort((a,b)=>a-b)[Math.floor(a.length/2)]
  const runs=(ch,height=eyeY)=>{
    const r=[]
    for(let y=-3;y<=3;y++){
      let left=w/2,right=w/2
      while(left>0&&at(left-1,height+y,ch))left--
      while(right<w&&at(right,height+y,ch))right++
      r.push(right-left)
    }
    return median(r)
  }
  const W=runs(0),F=runs(1),M=runs(1,n*(key==="v5"?142.98:137.4)),H=chin+1-top,D=chin+.5-eyeY
  const gaps=[],starts=[]
  for(const sign of [1,-1])for(let x=-4;x<=4;x++){
    let length=0,first=h
    for(let y=0;y<h;y++)if(at(w/2+sign*eyeX+x,y,2)){
      length++;first=Math.min(first,y)
    }
    gaps.push(length);starts.push(first)
  }
  const gap=median(gaps)
  const fix=(v,d=3)=>Number(v.toFixed(d))
  return {key,scale:n,top:fix(top/n),chin:fix((chin+1)/n),eyeY:fix(eyeY/n),
      H:fix(H/n),W:fix(W/n),F:fix(F/n),mouthLevelWidth:fix(M/n),D:fix(D/n),gap:fix(gap/n),iris:fix(diameter/n),irisHeight:fix(vertical/n),
      headRatio:fix(H/W,4),lowerRatio:fix(D/F,4),eyeRatio:fix(gap/W,5),
      scleraSpan:fix(aperture),irisToSpan:fix(diameter/n/aperture,4),upperCover:fix(.5+(median(starts)-eyeY)/vertical,3)}
}
async function ratios() {
  const w=703,h=861,gap=16,x0=30,H=773
  const ref={key:'m6_17',top:71,chin:425,eyeY:302,H:354,W:300,F:205,D:123,headRatio:354/300,lowerRatio:123/205}
  const v5=await measure('v5'),v6=await measure('v6')
  const all=[v5,v6,ref]
  const g=board('顔の比率','頭頂からあごまでを同じ高さに統一。細い浮き毛と耳を除き、目の中心の高さで幅を測定。',2*x0+3*w+2*gap,1610)
  headings(g,['v5','v6','m6_17　動画'],x0,165,w,gap)
  for(const [i,m] of all.entries()){
    const x=x0+i*(w+gap),y=205
    const span=m.H*h/H
    if(m===ref){
      const sw=m.H*w/H
      source(g,await load(frames+'m6_17.jpg'),334-sw*.5,(m.chin+m.top)/2-span/2,sw,span,x,y,w,h)
    }else g.place(await pic(m.key,{w,h,y:(m.chin+m.top)*.5,span,light:'paper'}),x,y)
    const top=y+(h-H)/2,eyeline=top+H*(1-m.D/m.H)
    for(const yy of [top,eyeline,top+H]){
      for(const a of [x,x+w-24])g.box(a,yy-1,24,2.5,yy===eyeline?green:rose)
    }
    const fw=H*m.F/m.H
    for(const a of [x+(w-fw)/2,x+(w+fw)/2])g.box(a-1,eyeline-7,2.4,14,'#4fada1')
  }
  const cols=[54,438,769,1112,1501,1823]
  const fields=['比較対象','頭幅 W','顔幅 F','目からあご D','頭高 ÷ W','D ÷ F']
  g.box(x0,1085,g.c.width-60,65,navy)
  fields.forEach((t,i)=>g.text(cols[i],1116,t,26,'white',700))
  all.forEach((m,i)=>{
    const y=1150+67*i
    g.box(x0,y,g.c.width-60,66,i===1?'#dceee9':'white')
    const items=[m.key, ...[m.W,m.F,m.D].map(n=>Math.round(n*1000/m.H)),m.headRatio.toFixed(3),m.lowerRatio.toFixed(3)]
    items.forEach((t,j)=>g.text(cols[j],y+32,String(t),28,i===1?green:navy,(i===1||j>3)?700:500))
  })
  const relative=100*(1-v6.eyeRatio/v5.eyeRatio)
  const baseline=await (await fetch(new URL('./baseline.json',import.meta.url))).json()
  const mouth=100*(v6.mouthLevelWidth/baseline.mouthLevelWidth-1)
  const opening=100*(v6.gap/baseline.gap-1)
  const signed=p=>(p>=0?'＋':'−')+Math.abs(p).toFixed(1)+' %' 
  g.text(42,1399,'頭高を 1,000 とした換算値。緑の目印は瞳の高さと顔幅。動画は髪に隠れる部分を補った NOTES.md の概算値。',24,navy)
  g.text(42,1451,'まつげを除く目の開き　頭幅に対して v5 '+(v5.eyeRatio*100).toFixed(2)+' %　→　v6 '+(v6.eyeRatio*100).toFixed(2)+' %　（'+relative.toFixed(1)+' % 減）',27,green,700)
  g.text(42,1506,'第1版からの変化　　口の高さの頬幅 '+signed(mouth)+'　　 目の開き '+signed(opening)+'　　 上まぶたが虹彩を隠す割合 '+(100*v6.upperCover).toFixed(1)+' %',27,green,700)
  g.text(42,1562,'目の開きは左右の虹彩中央で測定。頭高は赤の目印の間。m6_17 は首の傾きがあるため、測定には数ピクセルの幅があります。',21,navy)
  return {jpg:g.jpg(),metrics:{v5,v6,reference:ref,baseline,
    trial9ScleraSpan:26.04,eyeWidthChangeVsTrial9Pct:+(100*(v6.scleraSpan/26.04-1)).toFixed(2),
    eyeOpeningChangeVsEdition1Pct:+opening.toFixed(2),mouthLevelWidthChangePct:+mouth.toFixed(2),
    relativeReductionPct:+relative.toFixed(2),absoluteReductionPct:+(100*(1-v6.gap/v5.gap)).toFixed(2)}}
}
async function eyes() {
  const w=1200,h=451,gap=10
  const angles=[0,30,45,55,60,75,90]
  const g=board('目の開きとまつげ','同じ倍率で比較。正面から横顔まで視線は正面に固定し、奥の目の隠れ方も確認。',2*w+70,218+angles.length*(h+gap))
  headings(g,['v5','v6'],30,166,w,gap)
  for(const [i,yaw] of angles.entries()){
    for(const [j,k] of ['v5','v6'].entries()){
      const x=30+j*(w+gap),y=205+i*(h+gap)
      const lens={w,h,span:35.9,y:k==='v5'?106.4:103.7,z:44,yaw,light:'paper'}
      g.place(await pic(k,lens),x,y)
      g.box(x+10,y+11,92,43,navy)
      g.text(x+56,y+31,yaw+'°',23,'white',700,'center')
    }
  }
  return {jpg:g.jpg()}
}
const videoRefs=[
  ['m6_17','屋台の灯り',[152,44,364],{yaw:4,roll:5,pitch:3,span:170,y:85,z:12,face:{smile:.84,lookRight:.18}}],
  ['m3_20','読書中の微笑み',[4,36,490],{yaw:23,roll:18,pitch:9,span:150,y:100,z:20,shiftX:-4,face:{smile:.97,relaxed:.69,lookRight:.69}}],
  ['m4_01','横を向いた顔',[268,55,252],{yaw:-50,roll:2,pitch:3,span:184,y:88,z:0,shiftX:-4,face:{smile:.51,relaxed:.84,lookLeft:.66}}],
  ['m1_13','花火を見上げる',[0,14,483],{yaw:76,roll:-31,pitch:-5,span:169,y:85,z:3,shiftX:14,shiftY:-5,face:{openSmile:.83,lookUp:.84,lookLeft:.78}}],
]
async function videos() {
  const w=784,h=865,step=12,y0=205
  const g=board('動画と見比べる','元フレームの顔を拡大。カメラの角度、表情と光の向きは目視で近づけ、v5・v6 に同じ値を使用。',3*w+2*step+52,y0+(h+72)*4+12)
  headings(g,['動画','v5','v6'],26,166,w,step)
  for(const [i,[id,label,[sx,sy,sw],cam]] of videoRefs.entries()){
    const y=y0+i*(h+72)
    strip(g,id+'　　　'+label,26,y,3*w+2*step)
    source(g,await load(frames+id+'.jpg'),sx,sy,sw,sw*h/w,26,y+54,w,h)
    for(const [j,k] of ['v5','v6'].entries()){
      const o={w,h,...cam,light:id.slice(0,2),bg:[0x58352e,0x705046,0x9e7868,0x1a2b42][i]}
      g.place(await pic(k,o),26+(w+step)*(j+1),y+54)
    }
  }
  return {jpg:g.jpg()}
}
async function parts() {
  const cuts=[
    ['上まぶたと虹彩　／　正面',[60,258,548,382],{x:-24,y:102.9,z:44,span:29.8}],
    ['奥行き　／　45°',[626,258,548,382],{x:-24,y:102.9,z:45,yaw:45,span:30.7}],
    ['半閉じ　／　50 %',[60,743,548,386],{x:-24,y:102.9,z:44,span:29.8,face:{blink:.5}}],
    ['鼻先　／　正面',[60,1230,405,353],{x:0,y:120,z:56,span:26.7}],
    ['鼻筋と口元　／　90°',[910,1230,405,353],{x:0,y:122,z:53,span:46.6,yaw:90}],
    ['やわらかい笑み',[196,1746,279,184],{x:0,y:137,z:52,span:24,face:{smile:.7}}],
    ['開いた口',[1312,1753,307,203],{x:0,y:139,z:52,span:33,face:{openSmile:1}}],
    ['耳とイヤリング',[1334,1230,405,353],{x:-48,y:121.8,z:-6.8,yaw:78,span:57.1}],
  ]
  const w=674,h=444,x0=25,y0=210,step=12
  const g=board('顔のパーツ','まぶた、鼻、唇、耳を拡大。見本は parts_face.png の各部分。モデルは同じ倍率で表示。',2*x0+3*w+2*step,y0+(h+70)*cuts.length+10)
  headings(g,['見本','v5','v6'],x0,165,w,step)
  const ref=await load(art+'parts_face.png')
  for(const [i,[label,[sx,sy,sw,sh],spec]] of cuts.entries()){
    const y=y0+i*(h+70)
    strip(g,label,x0,y,3*w+step*2)
    const z=Math.min(w/sw,h/sh)
    g.box(x0,y+54,w,h,'white')
    source(g,ref,sx,sy,sw,sh,x0+(w-sw*z)*.5,y+54+(h-sh*z)*.5,sw*z,sh*z)
    for(const [j,k] of ['v5','v6'].entries()){
      const lens={w,h,...spec,y:spec.y+(k==='v5'?[3.92,3.92,3.92,3.23,3.78,5.58,5.58,5.5][i]:0),light:'paper'}
      g.place(await pic(k,lens),x0+(w+step)*(j+1),y+54)
    }
  }
  return {jpg:g.jpg()}
}
const expressionsList=[
  'blink','blinkLeft','blinkRight','smilingEyes','relaxed',
  'lookLeft','lookRight','lookUp','lookDown','press',
  'aa','ih','ou','ee','oh',
  'happy','angry','sad','surprised','notice',
  'smile','grin','closedSmile','openSmile','delight',
  'worried','scream','seatDrape','spoonHold','wheelGrip'
]
async function expressions() {
  const info=await open('v6')
  if([...info.expressions].sort().join()!==[...expressionsList].sort().join())throw Error('Expression list changed')
  const w=551,h=525,gap=10,y0=156
  const g=board('表情と発音　／　全30種','単独で各キーを 100 % にした状態。末尾の3つは着座時の髪・服や手に使うキーのため、顔が変わらないことも確認。',50+5*w+4*gap,y0+6*(h+67)+12)
  for(const [i,k] of expressionsList.entries()){
    const x=25+(i%5)*(w+gap),y=y0+Math.floor(i/5)*(h+67)
    strip(g,String(i+1).padStart(2,'0')+'　'+k,x,y,w)
    g.place(await pic('v6',{w,h,span:104,y:112,z:38,light:'paper',face:{[k]:1}}),x,y+54)
  }
  return {jpg:g.jpg()}
}
