// Workload matches the v5 benchmark. The clock covers the entire film draw,
// including loading the JPEG into the final caption canvas, without IPC.
const {load}=require('./films.cjs')
const assert=require('node:assert/strict')
const median=v=>{const a=[...v].sort((a,b)=>a-b);return .5*(a[(a.length-1)>>1]+a[a.length>>1])}
const mean=v=>v.reduce((x,y)=>x+y,0)/v.length
module.exports=async env=>{
  const shot='DM-003',width=1080,fps=30,start=551
  const pages={},ms={v4:[],v6:[]}
  const samples=Number(process.argv[3]||9)
  for(const k of Object.keys(ms))pages[k]=await load(env,shot,k,width)
  try {
    for(let i=-3;i<samples;i++){
      for(const k of i%2?['v4','v6']:['v6','v4']){
        const t=await pages[k].evaluate(seconds=>{
          const start=performance.now()
          const data=window.frame(seconds)
          if(data.length<4000)throw Error('Missing frame')
          return Math.round((performance.now()-start)*100)/100
        },(start+i)/fps)
        if(i>=0)ms[k].push(t)
      }
      if(i>=0)console.log(start+i,ms.v4[i],ms.v6[i])
    }
  } finally {for(const page of Object.values(pages))await page.close()}
  const medianMs={v4:median(ms.v4),v6:median(ms.v6)}
  const meanMs={v4:mean(ms.v4),v6:mean(ms.v6)}
  const ratio=medianMs.v6/medianMs.v4
  const summary={shot,width,height:1920,fps,start,samples,warmup:3,ms,medianMs,meanMs,ratio,meanRatio:meanMs.v6/meanMs.v4}
  env.save(process.env.FACE_FIT?'benchmark_fitted':'benchmark',summary)
  console.log('median',medianMs,'v6 / v4',ratio)
  assert.ok(ratio<=1.6,'Median frame time exceeds 1.6 x v4')
}
