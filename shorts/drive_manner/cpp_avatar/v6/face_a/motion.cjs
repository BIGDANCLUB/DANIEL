// Measure the two exported sides of the neck on the assembled VRM.
// Check the original samples and the interpolated poses between them.
const assert=require('node:assert/strict')
const fs=require('node:fs')
const path=require('node:path')
const crypto=require('node:crypto')
module.exports=async function(env){
  assert.ok(process.env.FACE_FIT,'Use the assembled VRM for motion')
  const integration=JSON.parse(fs.readFileSync(path.join(env.out,'integration.json')))
  const sha256=crypto.createHash('sha256').update(fs.readFileSync(env.model)).digest('hex')
  const result=await env.page.evaluate(async()=>{
    const {Vector3,Quaternion}=await import('three')
    const unit=1.68/1006
    await studio.open('v6')
    const {root,actor,asset,vrm}=studio.models.v6
    const head=vrm.humanoid.getRawBoneNode('head')
    const shells={}
    root.traverse(o=>{
      if(!o.isSkinnedMesh||![].concat(o.material).some(m=>m.name==='Minase | complexion'))return
      const idx=asset.parser.associations.get(o)?.meshes
      const id=parseInt(asset.parser.json.meshes[idx]?.name)
      if(id===2||id===8)shells[id]=o
    })
    const top=shells[2],bottom=shells[8]
    const last=(m,n)=>{
      const p=m.geometry.attributes.position
      return Array.from({length:n},(_,k)=>{
        const i=p.count-n+k
        return {i,v:new Vector3().fromBufferAttribute(p,i)}
      })
    }
    const upper=last(top,64),lower=last(bottom,128)
    const ring=upper.map(({i,v})=>{
      const b=lower.find(s=>s.v.distanceToSquared(v)<1e-14)
      if(!b)throw Error('Unpaired vertex '+i)
      return [i,b.i]
    })
    if(new Set(ring.map(p=>p[1])).size!==64)throw Error('Repeated joint sample')
    const point=(object,index,v)=>object.getVertexPosition(index,v).applyMatrix4(object.matrixWorld)
    const a=new Vector3(),b=new Vector3(),p=new Vector3(),q=new Quaternion()
    actor.release()
    root.updateMatrixWorld(true)
    const q0=head.getWorldQuaternion(new Quaternion())
    const p0=point(top,ring[0][0],new Vector3())
    let samples=0,frames=0,maxGapMm=0,maxTravelMm=0
    const takes=[]
    for(const [take,clip] of Object.entries(actor.takes)){
      let turn=-1,peak=0,focus,mm=0
      for(let i=0;i<=2*clip.frames;i++){
        const time=i/(2*actor.fps)
        actor.seek(take,time)
        root.updateMatrixWorld(true)
        for(const [u,l] of ring){
          point(top,u,a)
          point(bottom,l,b)
          mm=Math.max(mm,1000*a.distanceTo(b))
          if(u===ring[0][0])maxTravelMm=Math.max(maxTravelMm,1000*a.distanceTo(p0))
        }
        head.getWorldQuaternion(q)
        const angle=q.angleTo(q0)
        if(angle>turn){
          peak=i/2
          turn=angle
          head.getWorldPosition(p).multiplyScalar(1/unit)
          const dy=['Drive','Itadakimasu'].includes(take)?336:0
          focus={x:p.x,y:1014.7375-p.y-dy,z:p.z}
        }
        samples++
        if(i%2===0)frames++
      }
      maxGapMm=Math.max(maxGapMm,mm)
      takes.push({take,frames:clip.frames+1,peak,turnDegrees:turn*180/Math.PI,maxGapMm:mm,focus})
    }
    actor.release()
    return {fps:actor.fps,frames,samples,pairs:samples*ring.length,maxGapMm,maxTravelMm,takes}
  })
  assert.equal(result.frames,734)
  assert.equal(result.takes.length,11)
  assert.equal(result.samples,2*result.frames-result.takes.length)
  assert.ok(result.maxTravelMm>10,'The seam must move with the neck')
  assert.ok(result.maxGapMm<.001,'The skinned seam opened')
  const record={assembledSha256:sha256,headSha256:integration.link.sha256,bodyBuild:integration.bodyBuild,
    utc:new Date().toISOString(),...result}
  env.save('neck_motion',record)
  console.log(result.samples,'poses,',result.pairs,'pairs, max gap',result.maxGapMm,'mm')
  const views={}
  for(const r of result.takes){
    const options={...r.focus,take:r.take,time:r.peak/result.fps,w:560,h:620,span:239,bg:0xe9e8e5}
    views['take_'+r.take]={...options,yaw:0}
    views['turn_'+r.take]={...options,yaw:54,pitch:-8,light:'cabin'}
  }
  await env.capture(views)
}
