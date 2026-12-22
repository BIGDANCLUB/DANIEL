// Exercise the real entry points, including their own lights, lens, expression
// mixers, car rig and caption compositing. Redirect just the one asset request.
const path = require('node:path')
// Frame numbers on the original 30 fps timelines. The two dial shots
// establish what the character is doing just before the belt/phone close-up.
const episodes = [
  [
    'DM-003',
    '/dm003/film/film.mjs',
    [
      [117, 'ミラーを見る'],
      [130, 'まばたき'],
      [245, '悲鳴'],
      [538, '110 番'],
      [550, '手元を見る'],
      [566, '通報とベルト'],
      [610, '目線を上げる'],
      [1206, '運転席'],
    ],
  ],
  [
    'DM-006',
    '/dm006/film/film.mjs',
    [
      [49, '運転席'],
      [420, '悲鳴'],
      [495, 'シートベルト'],
      [630, '顔の寄り'],
      [697, '110 番'],
      [721, '通報とベルト'],
      [1038, '目を閉じる'],
      [1648, '顔の寄り'],
    ],
  ],
]
async function stage(tab, module, version, w, inspect = false) {
  const page = await tab()
  let served = 0
  await page.route('**/cpp_avatar/out/minase_v4.vrm', (route) => {
    served++
    return route.fulfill({
      path: files[version],
      contentType: 'application/octet-stream',
    })
  })
  if (inspect)
    await page.evaluate(async () => {
      // Use the scene observation hook supplied by Three.js. This exposes
      // the original skinned actor without changing either film's code.
      const scenes = []
      window.__THREE_DEVTOOLS__ = new EventTarget()
      window.__THREE_DEVTOOLS__.addEventListener('observe', (e) => {
        if (e.detail?.isScene) scenes.push(e.detail)
      })
      const { contact } = await import('/cpp_avatar/v5/contact.mjs')
      const { belts, phoneCheck } = await import('/cpp_avatar/v6/body/contacts.mjs')
      window.beltCheck = () => {
        for (const scene of scenes) {
          const g = scene.getObjectByName('Minase')
          const strap = g?.children[1]?.children[0]
          if (strap?.isMesh && strap.geometry.index?.count === 384) {
            scene.updateMatrixWorld(true)
            // Replay the actual movie-space IK, including the phone and
            // dashboard overrides, in the same BVH used for the eleven takes.
            const actor=g.children[0]
            let bones,phone
            const shape={},facial={}
            actor.traverse(mesh=>{
              if(!mesh.isSkinnedMesh)return
              bones??=mesh.skeleton.bones
              const id=parseInt(mesh.name)||parseInt(mesh.parent.name)
              if(mesh.morphTargetDictionary&&id!==8&&id!==16&&id!==17){
                // The film drives the mouth directly after the VRM mixer.
                // Keep the exact expression weights for close-up replays.
                facial[id]=Object.fromEntries(Object.entries(mesh.morphTargetDictionary)
                  .map(([name,i])=>[name,mesh.morphTargetInfluences[i]]))
              }
              if(id!==8)return
              for(const [name,i]of Object.entries(mesh.morphTargetDictionary||{}))
                shape[name]=mesh.morphTargetInfluences[i]
            })
            const tracks=[['@hips',bones[0].position.toArray()]]
            for(const b of bones)tracks.push([b.name,b.quaternion.toArray()])
            for(const k of ['seatDrape','wheelGrip','spoonHold'])tracks.push(['$'+k,[shape[k]||0]])
            scene.traverse(obj=>{
              if(obj.isMesh&&obj.material?.color?.getHex()===0x4d8b87&&obj.parent.visible)phone=obj.parent
            })
            return {upper:contact(actor,strap),whole:belts(actor,g.children[1],true),
                    pose:{tracks,facial},phone:phone?phoneCheck(actor,phone):undefined}
          }
        }
        throw Error('Could not find the Minase belt')
      }
    })
  await page.evaluate(
    async ([name, width]) => {
      window.frame = await (await import(name)).build(width, 30)
    },
    [module, w],
  )
  if (!served) throw Error('No Minase request in ' + module)
  return page
}
const fs=require('node:fs')
const {ROOT,V5}=require('./pack.cjs')
const files={v4:ROOT+'/out/minase_v4.vrm',v5:V5,body:__dirname+'/out/minase_v6_body.vrm',v6:ROOT+'/v6/merge/out/minase_v6.vrm'}
const median=values=>values.slice().sort((a,b)=>a-b)[Math.floor(values.length/2)]
async function benchmark(tab,key,width=1080,count=9,warm=2){
  const views={},runs={v4:[],[key]:[]}
  for(const k of Object.keys(runs))views[k]=await stage(tab,episodes[0][1],k,width)
  try {
    for(let n=-warm;n<count;n++){
      const keys=Object.keys(runs)
      for(const k of n%2?keys.reverse():keys){
        const ms=await views[k].evaluate(t=>{
          const start=performance.now(),data=window.frame(t)
          if(data.length<4000)throw Error('Empty frame')
          return performance.now()-start
        },(551+n)/30)
        if(n>=0)runs[k].push(+ms.toFixed(2))
      }
    }
  } finally {
    for(const page of Object.values(views))await page.close()
  }
  return {episode:'DM-003',first:551,width,count,warm,runs,v4Ms:median(runs.v4),v6Ms:median(runs[key]),ratio:median(runs[key])/median(runs.v4)}
}
async function shots(tab,key,w,episodeList=episodes,withAudit=false){
  const results=[],images=[],poses={}
  for(const [id,module,times]of episodeList){
    const page=await stage(tab,module,key,w,true)
    if(withAudit)console.log(id,await page.evaluate(()=>window.frame.audit().count),'timeline samples')
    try{
      for(const [frame,caption] of times){
        const {data,belt}=await page.evaluate(t=>{
          const data=window.frame(t)
          if(data.length<4000)throw Error('Empty frame')
          return {data,belt:window.beltCheck()}
        },frame/30)
        const crossings=belt.whole.crossings+belt.whole.edges
        poses[id+'_'+frame]=belt.pose
        results.push({id,frame,caption,crossings,phone:belt.phone,belt:belt.whole,shoulder: Object.values(belt.upper).reduce((n,c)=>n+c.intersections,0)})
        images.push('data:image/jpeg;base64,'+data)
        console.log(id,frame,crossings)
      }
    }finally{await page.close()}
  }
  return {images,results,poses}
}
async function compare({tab,binary,mode,out},key=process.argv[3]||'body'){
  if(mode==='time'){
    const report=await benchmark(tab,key,1080,Number(process.argv[4]||9))
    console.log(JSON.stringify(report))
    fs.writeFileSync(out+'timing.json',JSON.stringify(report,null,2)+'\n')
    return
  }
  const w=Number(process.env.FILM_WIDTH||540)
  const {images,results,poses}=await shots(tab,key,w,episodes,!!process.env.FILM_AUDIT)
  const poseFile=__dirname+'/.tmp/film-'+key+'.json'
  fs.writeFileSync(poseFile,JSON.stringify(poses))
  const report={w,h:w*16/9,actor:key,results,intersections:results.reduce((n,r)=>n+r.crossings,0)}
  fs.writeFileSync(out+'films.json',JSON.stringify(report,null,2)+'\n')
  const page=await tab()
  const sheet=await page.evaluate(async({results,images,key})=>{
    const {filmSheet}=await import('/cpp_avatar/v6/body/sheets.mjs')
    return filmSheet(results,images,key)
  },{results,images,key})
  binary(out+'compare_films.jpg',sheet)
  await page.close()
  console.log('Belt crossings',report.intersections)
}
module.exports=compare
Object.assign(module.exports,{stage,benchmark,shots,episodes,files})
