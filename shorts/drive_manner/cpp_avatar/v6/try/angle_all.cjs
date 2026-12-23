const {run,binary,tmp}=require('./render.cjs')
const f=(face,yaw=0,pitch)=>({w:560,h:640,span:200,y:112,yaw,face})
const L=['happy','closedSmile','blink','blinkLeft','smilingEyes','sad','scream','angry','surprised','lookDown','relaxed','delight','aa','oh','ih','angry','grin','openSmile']; const shots={}; for(const e of L){shots['e_'+e]=f({[e]:1});shots['s_'+e]=f({[e]:1,slant:1},32)}; shots.c1=f({happy:1,blink:1});shots.c2=f({slant:1,smile:1,blink:1},-30);shots.c3=f({delight:1,blink:.6})
run(async({studio})=>{const call=await studio()
  for(const k of ['7']){await call('open','v6/angle/out/m.vrm')
    for(const [n,o]of Object.entries(shots))binary(tmp+'g'+k+'_'+n+'.jpg',await call('still','v6/angle/out/m.vrm',o))}
}).catch(e=>{console.error(e);process.exitCode=1})
