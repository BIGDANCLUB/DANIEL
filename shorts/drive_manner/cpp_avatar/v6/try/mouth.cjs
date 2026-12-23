const {run,binary,tmp}=require('./render.cjs')
const L=['neutral','smile','happy','openSmile','grin','aa','ih','ou','ee','oh','sad','worried','surprised','angry','notice','press','relaxed','delight']
run(async({studio})=>{const call=await studio(); const v='v6/cute/out/'+(process.argv[2]||'1')+'.vrm'; await call('open',v)
 for(const e of L)for(const [k,yaw]of [['a',0],['b',35]])binary(tmp+'m'+k+'_'+e+'.jpg',await call('still',v,{w:480,h:360,span:52,y:139,yaw,face:e==='neutral'?{}:{[e]:1}}))
}).catch(e=>{console.error(e);process.exitCode=1})
