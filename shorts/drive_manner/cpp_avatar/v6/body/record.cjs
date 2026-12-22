const {run}=require('./render.cjs')
const fs=require('node:fs')
const key=process.argv[2]||'body'
const views={Lap:{take:'Itadakimasu',time:.12,lap:{}},Phone:{take:'Drive',face:{wheelGrip:0},phone:true}}
run(async({studio,tmp})=>{
  const call=await studio()
  await call('open',key)
  if(key==='v6')fs.writeFileSync(tmp+'webbing.json',JSON.stringify(await call('webbingMesh')))
  const shots={}
  for(const [k,view]of Object.entries(views))shots[k]=await call('record',key,view)
  fs.writeFileSync(tmp+'props'+(key==='body'?'':'-'+key)+'.json',JSON.stringify(shots))
  const distances=await call('restingGaps',key,views.Lap)
  const out=__dirname+(key==='body'?'/out/':'/../merge/out/')
  fs.writeFileSync(out+'lap.json',JSON.stringify({units:['gap mm','x','y','z'],distances},null,2)+'\n')
}).catch(e=>{console.error(e);process.exitCode=1})
