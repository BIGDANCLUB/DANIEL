// Disable only the added lining in an extra exposure of the exported VRM.
// A standalone expression may not reveal it. A closed eye must mask both
// the iris and sclera even with a second close and an independent gaze.
const assert=require('node:assert/strict')
module.exports=async env=>{
  const report=await env.page.evaluate(async mode=>{
    const key=mode==='raw'?'raw6':'v6'
    const info=await studio.open('v6')
    await studio.open(key)
    const {root,asset}=studio.models[key]
    const lids=[],eye=[]
    root.traverse(o=>{
      if(!o.isSkinnedMesh)return
      const id=parseInt(asset.parser.json.meshes[asset.parser.associations.get(o)?.meshes]?.name)
      if((id===22||id===23)&&o.material.name==='Minase | complexion')lids.push(o.geometry)
      if(id===20||id===21)eye.push(o)
    })
    if(lids.length!==2||eye.length!==2)throw Error('Eye meshes missing')
    if(lids.some(g=>g.index.count!==5904))throw Error('Lid grid has changed')
    const gl=studio.renderer.getContext()
    function render(opts,lining=true,eyeball=true){
      for(const geo of lids)geo.setDrawRange(0,lining===true?Infinity:lining===false?5160:5880)
      for(const obj of eye)obj.visible=eyeball
      const {width,height}=studio.draw(key,opts)
      const data=new Uint8Array(4*width*height)
      gl.readPixels(0,0,width,height,gl.RGBA,gl.UNSIGNED_BYTE,data)
      return data
    }
    function count(a,b){
      let n=0
      for(let j=0;j<a.length;j+=4)if(a[j]!==b[j]||a[j+1]!==b[j+1]||a[j+2]!==b[j+2])n++
      return n
    }
    const individual=[],closed=[]
    try{
      const frame={w:512,h:214,span:35,y:107,z:43,light:'day'}
      const angles=mode==='quick'?[0]:[0,-35,55,80]
      if(mode!=='closed')for(const yaw of angles){
        const samples={},outerEdge={}
        for(const name of ['neutral',...info.expressions]){
          const opts={...frame,yaw,face:name==='neutral'?{}:{[name]:1}}
          const reference=render(opts,false)
          const full=render(opts)
          // Distinguish an intended correction to a shut outer corner from
          // the lining that must remain hidden until closures are combined.
          const closing=['blink','blinkRight','blinkLeft','happy','closedSmile','smilingEyes'].includes(name)
          const innerOnly=closing?render(opts,'inner'):full
          samples[name]=count(reference,innerOnly)
          if(closing)outerEdge[name]=count(innerOnly,full)
        }
        individual.push({yaw,samples,outerEdge})
      }
      const poses=[{},{happy:.74},{happy:1},{smilingEyes:1},
        ...['lookLeft','lookRight','lookUp','lookDown'].flatMap(k=>[.74,1].map(happy=>({happy,[k]:1})))]
      for(const yaw of (mode==='quick'?[0]:[0,-35,55]))for(const pose of poses){
        const opts={...frame,w:694,h:248,span:29,y:110,yaw,face:{blink:1,...pose}}
        const visible=lining=>count(render(opts,lining),render(opts,lining,false))
        const before=visible(false),a=render(opts),b=render(opts,true,false),after=count(a,b)
        const differences=[]
        if(after>0){
          for(let i=0;i<a.length;i+=4){
            const peak=Math.max(...[0,1,2].map(k=>Math.abs(a[i+k]-b[i+k])))
            if(peak>0)differences.push({x:(i/4)%opts.w,y:opts.h-1-Math.floor(i/4/opts.w),peak,rgb:[a[i],a[i+1],a[i+2]]})
          }
          differences.sort((p,q)=>q.peak-p.peak)
        }
        closed.push({yaw,...opts.face,before,after,peak:differences[0]})
      }
    } finally {
      for(const geo of lids)geo.setDrawRange(0,Infinity)
      for(const obj of eye)obj.visible=true
    }
    return {key,individual,closed}
  },process.argv[3]||'all')
  const totals=report.individual.map(({yaw,samples})=>({yaw,samples:Object.keys(samples).length,changed:Object.values(samples).reduce((a,b)=>a+b,0)}))
  const leaks=report.closed.reduce((m,t)=>({before:m.before+t.before,after:m.after+t.after}),{before:0,after:0})
  console.log('Standalone states',totals,'visible iris/sclera pixels',leaks)
  env.save('eyelids'+(process.argv[3]?'_'+process.argv[3]:''),{totals,leaks,...report})
  assert.ok(totals.every(t=>t.changed===0),'Lining visible with a single expression')
  for(const item of report.individual){
    if(item.yaw===0)assert.ok(Object.values(item.outerEdge).every(x=>x===0),'Front changed')
  }
  assert.ok(leaks.before>0&&leaks.after===0,'Inspect eyelid coverage')
}
