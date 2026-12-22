// Garment fitting for the assembled avatar. Work in the same millimetre
// scale as v3::world, leaving all original rig pivots and channels intact.
const assert=require('node:assert/strict')
const S=1.68/1006
function ease(lo,hi,x){
  const q=Math.min(1,Math.max(0,(x-lo)/(hi-lo)))
  return q*q*(3-2*q)
}
// Preserve the skin's four normalized unsigned-short weights exactly.
function followHead(head,j,w,i,f){
  const weights=new Map()
  for(let k=0;k<4;k++)if(w[4*i+k]){
    const key=j[4*i+k]
    weights.set(key,(weights.get(key)||0)+w[4*i+k]*(1-f))
  }
  weights.set(head,(weights.get(head)||0)+65535*f)
  const pairs=[...weights].sort((a,b)=>b[1]-a[1]).slice(0,4)
  const scale=65535/pairs.reduce((s,p)=>s+p[1],0)
  let sum=0
  for(let k=3;k>=0;k--){
    const [bone,value]=pairs[k]||[0,0]
    const a=k?Math.round(scale*value):65535-sum
    j[4*i+k]=a?bone:0
    w[4*i+k]=a
    sum+=a
  }
}
module.exports=function fit(d){
  const {g}=d
  const head=g.skins[0].joints.indexOf(g.extensions.VRMC_vrm.humanoid.humanBones.head.node)
  const array=(a,C)=>{
    const b=d.raw(a)
    return new C(b.buffer,b.byteOffset+(g.accessors[a].byteOffset||0),b.length/C.BYTES_PER_ELEMENT)
  }
  const seen=new Set(),stats={ear:0,looseStrand:0,back:0,tip:0}
  for(const m of g.meshes){
    const id=parseInt(m.name)
    if(id<4||id>6)continue
    for(const p of m.primitives){
      const a=p.attributes
      if(seen.has(a.POSITION))continue
      seen.add(a.POSITION)
      assert.equal(g.accessors[a.WEIGHTS_0].componentType,5123)
      const pos=array(a.POSITION,Float32Array),w=array(a.WEIGHTS_0,Uint16Array),j=array(a.JOINTS_0,Uint8Array)
      const bounds=g.accessors[a.POSITION]
      const lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity]
      for(let k=0;k<pos.length;k+=3){
        const x=Math.abs(pos[k]/S),y=1014.7375-pos[k+1]/S,z=pos[k+2]/S
        // Let the locks behind the drop swing with the ear, then release
        // them gradually to the nape spring below the jaw.
        const f=.92*ease(24,45,x)*ease(195,150,y)*ease(114,138,y)*ease(-57,-26,z)
        if(f>0){followHead(head,j,w,k/3,f);stats.ear++}
        let dz=0
        if(id===6){
          const easeOff=6.42*ease(174,244,y)*ease(13,49,z)
          if(easeOff){dz+=easeOff;pos[k+1]+=S*easeOff*.60;stats.tip++}
        }else if(id===5){
          const sweep=12.44*ease(55,82,x)*ease(201,293,y)*ease(395,340,y)
          const length=2.1*ease(331,397,y)*ease(49,20,x)
          if(sweep){dz-=sweep;pos[k]-=Math.sign(pos[k])*S*sweep*.62;stats.looseStrand++}
          if(length){dz-=length;stats.back++}
        }
        pos[k+2]+=S*dz
        for(let n=0;n<3;n++){lo[n]=Math.min(lo[n],pos[k+n]);hi[n]=Math.max(hi[n],pos[k+n])}
      }
      bounds.min=lo;bounds.max=hi
    }
  }
  return stats
}
