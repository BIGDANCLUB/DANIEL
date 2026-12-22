// Additional test on the merged model, after the runtime has applied
// all eyelid, smile and look weights. Each count comes from comparing
// the same camera with and without the two ocular meshes.
const assert=require('node:assert/strict')
const fs=require('node:fs')
const path=require('node:path')
const crypto=require('node:crypto')
module.exports=async env=>{
  const which=process.argv[3]||'v6'
  const mode=process.argv[4]||'horizon'
  assert.ok(process.env.FACE_FIT)
  assert.ok(['v6','raw6'].includes(which)&&['horizon','tilt'].includes(mode))
  const assembledSha256=crypto.createHash('sha256').update(fs.readFileSync(env.model)).digest('hex')
  const version=JSON.parse(fs.readFileSync(path.join(env.out,'integration.json')))
  const record=await env.page.evaluate(async ([which,mode])=>{
    await studio.open(which)
    const {root,asset}=studio.models[which]
    const eyes=[]
    root.traverse(o=>{
      if(!o.isSkinnedMesh)return
      const id=parseInt(asset.parser.json.meshes[asset.parser.associations.get(o)?.meshes]?.name)
      if(id===20||id===21)eyes.push(o)
    })
    if(eyes.length!==2)throw Error('Eye pair missing')
    const gl=studio.renderer.getContext()
    function seen(opt){
      function ab(on){
        for(const eye of eyes)eye.visible=on
        const {width:w,height:h}=studio.draw(which,opt)
        const buf=new Uint8Array(4*w*h)
        gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,buf)
        return buf
      }
      const a=ab(true),b=ab(false)
      let count=0,peak=0,x=0,y=0
      for(let i=0;i<a.length;i+=4){
        let diff=Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]))
        if(diff)count++
        if(diff>peak){peak=diff;x=(i/4)%opt.w;y=opt.h-1-Math.floor(i/4/opt.w)}
      }
      return count?{count,peak,x,y}:{count}
    }
    const rows=[]
    const views=mode==='horizon'?[[0,0],[15,0],[-30,0],[45,0],[-55,0],[60,0],[75,0],[-85,0]]:[[-25,20],[0,-20],[35,-20],[-45,20],[60,-20],[-65,20],[80,-20],[85,20]]
    let checks=0
    try{
      for(const [yaw,pitch] of views){
        for(const face of [{},{happy:.74,lookLeft:.85},{smilingEyes:.8,lookUp:.9},{relaxed:.72,sad:.52,lookLeft:.68,lookUp:.47,notice:.06}]){
          const samples=[]
          for(const blink of [0,.25,.5,.625,.75,.875,1]){
            const opt={w:504,h:186,span:33,y:107,z:43,yaw,pitch,light:'cabin',face:{...face,blink}}
            samples.push({blink,...seen(opt)})
            checks++
          }
          rows.push({yaw,pitch,face,samples})
        }
      }
    } finally{for(const eye of eyes)eye.visible=true}
    return {which,mode,checks,rows}
  },[which,mode])
  const issues=record.rows.filter(row=>row.samples.at(-1).count||row.samples.some((s,i)=>i>0&&s.count>row.samples[i-1].count))
  const report={assembledSha256,headSha256:version.link.sha256,which,mode,
    checks:record.checks,nonMonotoneOrOpen:issues.length,weights:record.rows[0].samples.map(s=>s.blink),
    rows:record.rows.map(({yaw,pitch,face,samples})=>({yaw,pitch,face,pixels:samples.map(s=>s.count)}))}
  env.save('closure_'+which+'_'+mode,report)
  console.log(which,mode,record.checks,'issues',issues.length)
  for(const r of issues)console.log(r.yaw,r.pitch,r.face,r.samples.map(s=>s.count),r.samples.at(-1))
  assert.equal(record.checks,224)
  assert.ok(record.rows.every(r=>r.samples[0].count>0),'Expected open eyes at rest')
  assert.equal(issues.length,0,'Inspect the iris during closure')
}
