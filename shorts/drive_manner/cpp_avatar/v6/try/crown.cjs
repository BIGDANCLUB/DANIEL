const {run,binary,tmp}=require('./render.cjs')
const shots={
  full:{w:560,h:900,span:1080,y:511},
  bust:{w:560,h:640,span:330,y:180,face:{smile:.5}},
  slant:{w:560,h:640,span:330,y:180,yaw:-32,face:{smile:.5}},
  drive:{w:560,h:640,span:420,y:210,take:'Drive',time:.6,yaw:-28,light:'cabin',wheel:true,face:{}},
  face:{w:560,h:686,span:172,y:84,face:{}},
  side:{w:560,h:640,span:330,y:180,yaw:-88,face:{}},
}
run(async({studio})=>{const call=await studio()
  for(const k of ['0','1','2']){await call('open','v6/crown/out/'+k+'.vrm')
    for(const [n,o]of Object.entries(shots))binary(tmp+k+'_'+n+'.jpg',await call('still','v6/crown/out/'+k+'.vrm',o))}
}).catch(e=>{console.error(e);process.exitCode=1})
