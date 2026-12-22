// Render the exact film entry points without writing to either production tree.
const path=require('node:path')
const shots=[
  ['DM-003',[[117,'ミラーを見る'],[130,'まばたき'],[245,'悲鳴'],[538,'通報'],[550,'手元を見る'],[566,'通報中'],[610,'目線を上げる'],[1206,'運転席']]],
  ['DM-006',[[49,'運転席'],[420,'悲鳴'],[495,'シートベルト'],[630,'顔の寄り'],[697,'通報'],[721,'通報中'],[1038,'閉眼'],[1648,'顔の寄り']]],
]
async function load(env,id,key='v6',w=1080) {
  const tab=await env.tab()
  const url='/'+id.toLowerCase().replace('-','')+'/film/film.mjs'
  let loaded=0
  await tab.route('**/cpp_avatar/out/minase_v4.vrm',r=>{
    loaded++
    return r.fulfill({path:key==='v6'?env.model:path.join(env.base,'out/minase_'+key+'.vrm'),contentType:'application/octet-stream'})
  })
  await tab.evaluate(async ([url,w])=>{window.frame=await (await import(url)).build(w,30)},[url,w])
  if(!loaded)throw Error('Actor was not loaded')
  return tab
}
module.exports=async env=>{
  const tests=[],audits={}
  const w=1080
  for(const [id,frames] of shots){
    const p=await load(env,id,'v6',w)
    audits[id]=await p.evaluate(()=>window.frame.audit())
    console.log(id,audits[id].count,'frames audited')
    for(const [n,label] of frames) {
      const data=await p.evaluate(t=>window.frame(t),n/30)
      if(data.length<4000)throw Error(id+' returned empty data')
      if(process.env.FACE_DETAIL==='1'&&![538,697].includes(n))
        env.binary(path.join(env.tmp,id+'-'+n+'.jpg'),data)
      tests.push({id,n,label,data:'data:image/jpeg;base64,'+data})
    }
    await p.close()
  }
  env.save('films',{width:w,height:w*16/9,fps:30,audits,frames:tests.map(({data,...shot})=>shot)})
  const jpg=await env.page.evaluate(async tests=>{
    const {sheet}=await import('/cpp_avatar/v5/sheets.mjs')
    const w=405,h=720,gap=16,row=2*h+121,W=80+4*(w+gap)-gap
    const g=sheet(W,163+row*4)
    const {box,text,place}=g
    box(0,0,W,128,'#20243b')
    text(40,43,'本編の運転席　／　DM-003・DM-006',39,'white',700)
    text(40,92,'同じコマの上が v5、下が v6。読み込み時に水無瀬のモデルだけを差し替え、カメラと字幕をそのまま使用。',23,'#efe1dc')
    for(const [i,{id,n,label,data}] of tests.entries()){
      const x=40+(i%4)*(w+gap),y=157+Math.floor(i/4)*row
      text(x,y+20,id+'  #'+n,22,'#97384e',700)
      text(x+w,y+20,label,22,'#20243b',700,'right')
      for(const v of [5,6]){
        const img=new Image()
        img.src=v===5?'/cpp_avatar/out/v5/films/'+id+'_'+String(n).padStart(4,'0')+'.jpg':data
        await img.decode()
        const yy=y+57+(v-5)*(h+10)
        place(img,x,yy,w,h)
        box(x,yy,58,40,v===5?'#20243b':'#1f655d')
        text(x+29,yy+19,'v'+v,22,'white',700,'center')
      }
    }
    return g.jpg()
  },tests)
  env.binary(path.join(env.out,'compare_films.jpg'),jpg)
  console.log('compare_films')
}
module.exports.load=load
