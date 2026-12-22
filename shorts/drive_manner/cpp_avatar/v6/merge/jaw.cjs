// The film actor overwrites the face mesh's influences after the VRM
// mixer. Its special shout drives aa + oh over one unit, with sad=0.5.
// Do not change normal viseme deltas to compensate for that overdrive.
const assert=require('node:assert/strict')
const S=1.68/1006
function smooth(a,b,x){
  const t=Math.min(1,Math.max(0,(x-a)/(b-a)))
  return t*t*(3-2*t)
}
function bounds(d,id){
  const a=d.g.accessors[id],b=d.raw(id)
  if(!a.min&&!a.max)return
  assert.equal(a.type,'VEC3');assert.equal(a.componentType,5126)
  a.min=[Infinity,Infinity,Infinity];a.max=a.min.map(x=>-x)
  for(let k=0;k<3;k++)for(let i=k*4;i<b.length;i+=12){
    const x=b.readFloatLE(i)
    a.min[k]=Math.min(a.min[k],x);a.max[k]=Math.max(a.max[k],x)
  }
}
function lat(i){
  if(i<89*89){
    const k=i%89
    return [Math.floor(i/89),Math.min(k,88-k)]
  }
  if(i<89*106){
    const k=(i-89*89)%17
    return [Math.floor((i-89*89)/17),4.9*Math.min(k,16-k)]
  }
  return [0,0]
}
function extend(d,id,idx){
  const a=d.g.accessors[id],b=d.raw(id),step=b.length/a.count
  assert(!a.byteOffset&&Number.isInteger(step))
  const joined=Buffer.alloc(b.length+idx.length*step)
  b.copy(joined)
  idx.forEach((v,k)=>b.copy(joined,b.length+step*k,v*step,(v+1)*step))
  a.count+=idx.length;d.buffers[a.bufferView]=joined
  return joined
}
function standalone(d,p,index){
  // This target is exclusive to the named scream. Round the sides of
  // the mandibular tip without affecting the mouth or the cheekbones.
  const rest=d.raw(p.attributes.POSITION),id=p.targets[index].POSITION,delta=d.raw(id)
  let count=0
  for(let k=0;k<rest.length;k+=12){
    const x=rest.readFloatLE(k)/S,y=1014.7375-rest.readFloatLE(k+4)/S
    const q=smooth(143,157,y)
    if(!q)continue
    const side=q*smooth(5.8,13.1,Math.abs(x))
    const dx=x*(.056*side+.078*q*q)
    const lift=.34*smooth(149,159,y)*Math.exp(-((x/14)**2))
    delta.writeFloatLE(delta.readFloatLE(k)+S*dx,k)
    delta.writeFloatLE(delta.readFloatLE(k+4)+S*lift,k+4)
    count++
  }
  bounds(d,id)
  return count
}
function cheek(d,p,names){
  // Nested side panels share the original samples, UVs, skinning and
  // all deltas. In the full range of normal speech these stay inside.
  // The recess at the boundary hides the edges even during overdrive.
  const a=p.attributes
  const source=d.raw(a.POSITION),n=source.length/12
  assert(n>=89*106)
  const indices=d.raw(p.indices),aIdx=d.g.accessors[p.indices]
  assert.equal(aIdx.componentType,5123)
  const copy=[],lookup=new Map(),added=[]
  function allowed(i){
    const [row,edge]=lat(i)
    return row>=61&&row<=88&&edge<=23
  }
  for(let t=0;t<indices.length;t+=6){
    const tri=[0,2,4].map(k=>indices.readUInt16LE(t+k))
    if(!tri.every(allowed))continue
    for(const i of tri){
      if(!lookup.has(i)){lookup.set(i,n+copy.length);copy.push(i)}
      added.push(lookup.get(i))
    }
  }
  assert(n+copy.length<65536)
  for(const k of Object.values(a))extend(d,k,copy)
  for(const q of p.targets)for(const k of Object.values(q))extend(d,k,copy)
  aIdx.count+=added.length
  d.buffers[aIdx.bufferView]=Buffer.concat([indices,Buffer.from(Uint16Array.from(added).buffer)])
  const pos=d.raw(a.POSITION)
  const drive={aa:1,oh:1,sad:.13}
  const streams=Object.entries(drive).map(([key,f])=>[d.raw(p.targets[names.indexOf(key)].POSITION),f])
  for(const [j,i]of copy.entries()){
    const [row,edge]=lat(i)
    const k=12*(n+j),x=source.readFloatLE(12*i)
    const envelope=smooth(62,74,row)*(.27+.73*smooth(69,82.5,row))*smooth(23,14,edge)
    const open=.627*envelope
    pos.writeFloatLE(x*(1-1.218*open-.115*(1-envelope)),k)
    const centreZ=.5*(source.readFloatLE((row*89+44)*12+8)+source.readFloatLE((89*89+row*17+8)*12+8))
    const dz=(source.readFloatLE(i*12+8)-centreZ)*.243
    pos.writeFloatLE(pos.readFloatLE(k+8)-dz,k+8)
    const sink=.60+3.24*smooth(76,88,row)
    pos.writeFloatLE(pos.readFloatLE(k+4)+S*sink,k+4)
    for(const [dst,factor]of streams){
      dst.writeFloatLE(dst.readFloatLE(k)+x*open*factor,k)
      dst.writeFloatLE(dst.readFloatLE(k+8)+dz*factor*(.67*envelope),k+8)
      const settle=.737*envelope*sink+.024*envelope
      dst.writeFloatLE(dst.readFloatLE(k+4)-S*settle*factor,k+4)
    }
  }
  bounds(d,a.POSITION)
  for(const q of p.targets)bounds(d,q.POSITION)
  return {original:n,originalIndices:indices.length/2,extra:copy.length,triangles:added.length/3}
}
module.exports=function roundJaw(d){
  const m=d.g.meshes.find(m=>m.name==='01 / Face')
  const names=m.extras.targetNames,index=names.indexOf('scream')
  assert(index>=0&&['aa','oh','sad'].every(k=>names.includes(k)))
  const changed={}
  for(const p of m.primitives){
    const mat=d.g.materials[p.material].name
    const edited=standalone(d,p,index)
    const extra=mat==='Minase | jaw outline'?{}:cheek(d,p,names)
    changed[mat]={edited,...extra}
  }
  return {threshold:1.218,changed}
}
