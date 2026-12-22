// Evaluation of the actual VRM at the requested partial expression weights.
// The temporary callback is only used by film-related rows. It reproduces
// direct per-mesh weight assignment after three-vrm has processed the rest.
const percent=[0,.25,.5,.75,1]
const vowels=['aa','ih','ou','ee','oh']
const labels=percent.map(x=>100*x+' %')
const navy='#20243b'
async function grid({board,strip,headings,pic},options){
  const {title,note,columns,rows,w,h,margin=242,cell}=options
  const gap=9,y0=205
  const g=board(title,note,margin+columns.length*(w+gap)+19,y0+rows.length*(h+gap)+13)
  headings(g,columns,margin,162,w,gap)
  for(const [i,label] of rows.entries()){
    const y=y0+(h+gap)*i
    g.box(24,y,margin-34,h,'#edebe7')
    const lines=label.split('\n')
    lines.forEach((l,j)=>g.text(40,y+.5*h+(j-.5*(lines.length-1))*38,l,j?21:24,navy,j?500:700))
    for(let j=0;j<columns.length;j++){
      const opts=cell(i,j)
      // At negative pitch the rest-pose arm occludes the profile.
      // Hide mesh 08 for just these diagnostic cells, never a release view.
      const hidden=[]
      if(opts.clearArm)opts.afterPose=({asset,root})=>root.traverse(o=>{
        if(!o.isSkinnedMesh||!o.visible)return
        const mesh=asset.parser.associations.get(o)?.meshes
        if(asset.parser.json.meshes[mesh]?.name.startsWith('08 /')){
          hidden.push(o)
          o.visible=false
        }
      })
      try{
        const data=await pic(opts.key||'v6',{w,h,span:111,y:112,z:33,light:'paper',...opts})
        g.place(data,margin+j*(w+gap),y)
      }finally{
        for(const o of hidden)o.visible=true
      }
    }
  }
  return {jpg:g.jpg()}
}
const steps=['blink','smilingEyes','happy','closedSmile','openSmile','scream',...vowels]
function blend(g){
  return grid(g,{title:'表情と発音の途中',note:'正面の素顔を基準に、表情を単独で少しずつ強めた状態。上まぶたの厚み、唇とあごの位置を確認。',w:469,h:444,
    columns:labels,rows:steps,cell:(i,j)=>({face:{[steps[i]]:percent[j]}})})
}
function setWeights(model,decide){
  model.root.traverse(o=>{
    const keys=o.morphTargetDictionary
    if(!o.isSkinnedMesh||!keys||!o.morphTargetInfluences)return
    const target=decide(keys)
    if(!target)return
    for(const [k,i] of Object.entries(keys)){
      if(['seatDrape','wheelGrip','spoonHold'].includes(k))continue
      const a=target[k]??(k.startsWith('blink')?target.blink:0)
      o.morphTargetInfluences[i]=a||0
    }
  })
}
function film003(blink,panicking){
  const worry=panicking?.7:.9,mirror=panicking?0:1
  const shock=panicking?.98:0
  const brow={notice:.66*worry,sad:.57*worry,relaxed:.44*worry,surprised:.52*shock}
  const gaze={surprised:.32*worry+.24*mirror+.8*shock,sad:.13*worry*(1-shock),lookUp:.91*mirror,lookLeft:.94*mirror}
  return {light:'cabin',yaw:panicking?6:-23,afterPose:model=>setWeights(model,d=>{
    if('aa' in d)return panicking?{aa:shock}:{aa:.4,ee:.1}
    const browPart='notice' in d&&'blinkLeft' in d&&'blinkRight' in d
    const f='blinkLeft' in d||'blinkRight' in d?1-blink:1
    return {blink,...Object.fromEntries(Object.entries(browPart?brow:gaze).map(([k,v])=>[k,v*f]))}
  })}
}
function film006(blink,panic,shock){
  return {light:'cabin',yaw:panic?8:27,pitch:panic?6:0,
    face:{blink,sad:panic?.56:.52,notice:panic?.37:.06,relaxed:panic?0:.72,
      surprised:panic?1:0,lookLeft:panic?0:.68,lookUp:panic?.23:.47},
    afterPose:model=>setWeights(model,d=>{
      if('aa' in d)return panic?{aa:.911+.138*shock,oh:.41,sad:.5}:{aa:.38,oh:.21,press:.41}
      if(!panic||!('surprised' in d))return
      if('lookDown' in d)return {lookUp:.23,surprised:2.2+.62*shock}
      if('blinkLeft' in d&&'blinkRight' in d)return {sad:.92,notice:.04,surprised:1}
      return {surprised:1.18,sad:.06}
    })}
}
const mixed=[
  ['DM-003\nミラー ＋ 瞬き',t=>film003(t,false)],
  ['DM-003\n急停車 ＋ 瞬き',t=>film003(t,true)],
  ['DM-006\n横目 ＋ 瞬き',t=>film006(t,false,0)],
  ['DM-006\n悲鳴の強さ',t=>film006(0,true,t)],
  ['smile ＋ aa\n笑みと発音',t=>({face:{smile:.9,aa:t}})],
  ['openSmile ＋ aa\n笑いと発音',t=>({face:{openSmile:.72,aa:t},yaw:24})],
  ['sad ＋ oh\n涙と発音',t=>({face:{sad:.79,oh:t},yaw:-15})],
  ['angry ＋ blink\n怒りと瞬き',t=>({face:{angry:.82,blink:t}})],
  ['happy ＋ blink\n笑いと瞬き',t=>({face:{happy:.74,blink:t}})],
  ['scream ＋ aa\n悲鳴と発音',t=>({face:{scream:1,aa:t}})],
  ['surprised ＋ ih\n驚きと発音',t=>({face:{surprised:.76,ih:t},yaw:36})],
]
function mixes(g){
  return grid(g,{title:'本編の重ね方と複合表情',note:'上4段は本編の重みのつけ方を再現した検査。下7段は VRM の表情に2つ目のキーを加える。いずれもカメラは検査用。',w:468,h:444,margin:287,
    columns:labels,rows:mixed.map(m=>m[0]),cell:(i,j)=>mixed[i][1](percent[j])})
}
function lights(g){
  const dirs=[0,15,30,45,55,60,75,90]
  const rows=['昼','車内','夜'].flatMap(name=>['上 20°','水平','下 20°'].map(ang=>name+'\n'+ang))
  return grid(g,{title:'光とカメラの高さ',note:'全72カット。下20°の75°と90°のみ、手前を遮る腕の部品を隠して観察。',w:432,h:479,margin:143,
    columns:dirs.map(d=>d+'°'),rows,cell:(i,j)=>({span:178,y:87,z:-3,
      yaw:dirs[j],pitch:[20,0,-20][i%3],clearArm:i%3===2&&dirs[j]>=75,light:['day','cabin','night'][Math.floor(i/3)],
      bg:[0xf8f5ef,0x6b6568,0x27334b][Math.floor(i/3)]})})
}
function hair(g){
  const dirs=[0,45,90,135,180,-135,-90]
  return grid(g,{title:'髪と耳の流れ',note:'前髪の分け目、耳と横髪、後頭部から毛先まで。下段では着座時の髪のキーを適用。',w:690,h:814,margin:157,
    columns:dirs.map(d=>(d+360)%360+'°'),rows:['頭頂\n上 20°','毛先\n立位','毛先\n着座'],cell:(i,j)=>({span:i===0?213:451,y:i===0?76:225,z:-8,yaw:dirs[j],pitch:i===0?20:0,face:{seatDrape:i===2?1:0}})})
}
function depth(g){
  const dirs=[0,30,45,60,75,90]
  const parts=[['目を閉じる',{blink:1}],['笑う',{closedSmile:1}],['話す',{aa:.73,oh:.27}],['発音　お',{oh:1}],['笑い声',{openSmile:1}],['悲鳴',{scream:1}],['DM-006',{}]]
  return grid(g,{title:'斜めから見たまぶたと唇',note:'まばたきと笑いの閉じ方、発音時の歯・舌、あごの長さを同じ倍率で比較。',w:550,h:385,margin:214,
    columns:dirs.map(d=>d+'°'),rows:parts.map(t=>t[0]),cell:(i,j)=>({...(i===6?film006(0,true,1):{face:parts[i][1]}),span:i<2?59:61,y:i<2?106:141,z:i<2?41:49,yaw:dirs[j],pitch:0})})
}
export const matrix=(name,g)=>({blends:blend,mixes,lights,hair,depth})[name](g)
