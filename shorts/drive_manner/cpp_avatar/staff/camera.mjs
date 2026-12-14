// Orthographic lenses. Targets are in the same coordinate system as the C++ model.
const smooth=(a,b,t)=>{let f=Math.max(0,Math.min(1,(t-a)/(b-a)));return f*f*(3-2*f)}
export function film(take,t){
  if(take==='Window'){
    let g=smooth(.38,1.1,t)-smooth(1.97,2.49,t)
    return {x:-97*g,y:163+132*g,span:336+345*g,z:45,a:-8-36*g,pitch:2+4*g}
  }
  if(take==='Bow'){
    let g=smooth(.73,1.52,t)-smooth(1.93,2.4,t)
    return {x:0,y:218+84*g,span:463+133*g,z:55*g,a:17,pitch:3+6*g}
  }
  if(take==='No'||take==='Vowels')return {x:0,y:155,span:315,z:43,a:0,pitch:2}
  if(take==='Carry'){
    let g=smooth(0,2,t)
    return {x:0,y:305,span:646-35*g,z:6+99*g,a:-9,pitch:7}
  }
  if(take==='Place'){
    let g=smooth(.31,1.61,t),k=smooth(1.08,2.36,t)
    if(t<.9)return {x:0,y:303+196*g,span:611,z:105+161*g,a:-9,pitch:7}
    return {x:0,y:379+242*g+24*k,span:520-104*k,z:239+39.2*g,a:-7+11*k,pitch:16+2*k}
  }
  return {y:206,span:436}
}
