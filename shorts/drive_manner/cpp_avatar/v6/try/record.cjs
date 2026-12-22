const {run}=require('./render.cjs')
const fs=require('node:fs')
const views={Phone:{take:'Drive',face:{wheelGrip:0},phone:true}}
run(async({studio,tmp})=>{
  const call=await studio()
  await call('open','body')
  const shots={}
  for(const [k,view]of Object.entries(views))shots[k]=await call('record','body',view)
  fs.writeFileSync(tmp+'props.json',JSON.stringify(shots))
}).catch(e=>{console.error(e);process.exitCode=1})
