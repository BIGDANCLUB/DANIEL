const fs=require('node:fs')
const {run}=require('../body/render.cjs')
process.chdir(__dirname)
run(async({studio})=>{
 const call=await studio()
 await call('open','v6')
 const frames=JSON.parse(fs.readFileSync('../body/.tmp/film-v6.json'))
 const results={}
 for(const [name,t]of Object.entries(frames)){
   if(process.argv.length>2&&!process.argv.slice(2).some(k=>name.endsWith('_'+k)))continue
   const r=await call('webbingReplay','v6',t,true)
   results[name]=r
   if(r.crossings+r.edges)console.log(name,r.crossings,r.edges,Object.fromEntries(Object.entries(r.regions).map(([k,v])=>[k,v.bind.slice(0,5)])))
 }
 fs.writeFileSync('.tmp/belt.json',JSON.stringify(results,null,2))
 console.log('Replayed',Object.keys(results).length,'poses')
}).catch(e=>{console.error(e);process.exitCode=1})
