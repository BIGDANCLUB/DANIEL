// The jaw guide supplies a thin silhouette. It must stay behind the skin
// and the lining of the mouth. Toggle only its solid pass, preserving the
// outline, and compare the two lossless views before JPEG encoding.
const assert=require('node:assert/strict')
module.exports=async env=>{
  const report=await env.page.evaluate(async()=>{
    const tests=[
      ['DM-003 mirror',{aa:.4,ee:.1}],['DM-003 brake',{aa:.98}],
      ['DM-006 call',{aa:.38,oh:.21,press:.41}],
      ['DM-006 scream',{aa:1.049,oh:.41,sad:.5}],
      ['aa + oh',{aa:.73,oh:.27}],['sad + oh',{sad:.79,oh:1}],
      ['smile + aa',{smile:.9,aa:1}],['scream',{scream:1}],
      ['openSmile',{openSmile:1}],['happy',{happy:1}],
    ]
    const views=[[0,0],[-35,-18],[45,0],[55,20],[60,-20],[75,0],[90,0]]
    const gl=studio.renderer.getContext()
    const results=[]
    for(const key of ['v6','raw6']){
      await studio.open(key)
      const guides=[]
      studio.models[key].root.traverse(o=>{
        if(o.isSkinnedMesh)for(const m of [].concat(o.material))
          if(m.name==='Minase | jaw outline')guides.push(m)
      })
      if(!guides.length)throw Error('No jaw guide for '+key)
      const render=(opts,visible)=>{
        guides.forEach(m=>{m.visible=visible})
        const {width,height}=studio.draw(key,opts)
        const p=new Uint8Array(width*height*4)
        gl.readPixels(0,0,width,height,gl.RGBA,gl.UNSIGNED_BYTE,p)
        return p
      }
      try{
        for(const [pose,face] of tests)for(const [yaw,pitch] of views){
          const opts={w:498,h:412,span:55,y:146,z:49,yaw,pitch,light:'cabin',bg:0x39334c,face}
          const a=render(opts,true),b=render(opts,false)
          let changed=0,peak=0,point
          for(let i=0;i<a.length;i+=4){
            const v=Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]))
            if(v)changed++
            if(v>peak){peak=v;point=[(i/4)%opts.w,opts.h-1-Math.floor(i/4/opts.w)]}
          }
          results.push({key,pose,yaw,pitch,changed,peak,point})
        }
      }finally{guides.forEach(m=>{m.visible=true})}
    }
    return {tests,views,results}
  })
  const visible=report.results.filter(x=>x.changed)
  env.save('mouth',{count:report.results.length,exposed:visible.length,...report})
  console.log('Guide exposed in',visible.length,'of',report.results.length,'views',visible.slice(0,3))
  assert.equal(visible.length,0,'Check the guide against the original')
}
