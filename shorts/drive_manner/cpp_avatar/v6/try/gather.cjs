const {run,binary,tmp}=require('./render.cjs')
const f=(face,yaw=0,pitch)=>({w:560,h:640,span:200,y:112,yaw,face})
const shots={face:f({}),smile:f({happy:1}),worried:f({worried:1,aa:.3},-25),three:f({smile:.5},-38),side:f({},-88),scream:f({surprised:.8,aa:.9}),blink:f({blink:1},20)}
run(async({studio})=>{const call=await studio()
  for(const k of ['0','1','2']){await call('open','v6/gather/out/'+k+'.vrm')
    for(const [n,o]of Object.entries(shots))binary(tmp+'g'+k+'_'+n+'.jpg',await call('still','v6/gather/out/'+k+'.vrm',o))}
}).catch(e=>{console.error(e);process.exitCode=1})
