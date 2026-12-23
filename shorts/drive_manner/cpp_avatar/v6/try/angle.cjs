const {run,binary,tmp}=require('./render.cjs')
const st=(a,b,x)=>{const t=Math.min(1,Math.max(0,(x-a)/(b-a)));return t*t*(3-2*t)}, W=d=>st(7,24,Math.abs(d))*(1-st(58,80,Math.abs(d)))
const V='v6/angle/out/m.vrm', E=[{},{smile:.6},{worried:.9,aa:.35},{happy:1},{aa:.8}]
run(async({studio})=>{const call=await studio(); await call('open',V)
 for(const y of [0,8,15,22,35,50,65,75,90])binary(tmp+'v_'+y+'.jpg',await call('still',V,{w:480,h:560,span:200,y:112,yaw:-y,face:{slant:W(y),smile:.4}}))
 for(const [i,e]of E.entries())for(const y of [0,32])binary(tmp+'x_'+i+'_'+y+'.jpg',await call('still',V,{w:480,h:560,span:200,y:112,yaw:-y,face:{...e,slant:W(y)}}))
}).catch(e=>{console.error(e);process.exitCode=1})
