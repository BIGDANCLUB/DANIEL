// Compare the actual glTF streams. Extra seam vertices are allowed only at
// the end of a primitive, after every original sample of that surface.
const assert=require('node:assert/strict')
const crypto=require('node:crypto')
const fs=require('node:fs'),path=require('node:path')
const {asset}=require('./check.cjs')
const out=process.env.FACE_DRAFT?'.tmp/draft':'out'
const a=asset('../../out/minase_v5_A_approved.vrm')
const b=asset(path.join(out,'minase_v6_face_a.vrm'))
const digest=x=>crypto.createHash('sha256').update(x).digest('hex')
const report={sourceSha256:digest(a.bytes),sha256:digest(b.bytes),unchanged:[],subsets:[],textures:[]}
assert.equal(report.sourceSha256,'e96f0553d8dbddfd9c3c781c1da2ee9eddb5a57d496780c37ab29a0bb3953bc3')
for(const k of ['extensions','skins','nodes','extras'])assert.deepEqual(a.doc[k],b.doc[k],k)
report.vrmExtensionsIdentical=true
const image=(src,name)=>{
  const view=src.doc.bufferViews[src.doc.images.find(i=>i.name===name).bufferView]
  const start=28+src.bytes.readUInt32LE(12)+(view.byteOffset||0)
  return src.bytes.subarray(start,start+view.byteLength)
}
for(const {name} of a.doc.images){
  if(name==='Minase | complexion')continue
  assert.ok(image(a,name).equals(image(b,name)),'Texture changed: '+name)
  report.textures.push(name)
}
const compare=(p,q,label)=>{
  const data=a.data(p),other=b.data(q)
  assert.ok(data.length<=other.length&&data.equals(other.subarray(0,data.length)),label)
}
const keyById=(doc,mid)=>doc.materials[mid].name
for(const [i,m] of a.doc.meshes.entries()){
  const id=parseInt(m.name),n=b.doc.meshes[i]
  assert.equal(m.name,n.name)
  assert.deepEqual(m.extras?.targetNames,n.extras?.targetNames)
  if(id>=8&&id<20)continue
  for(const p of m.primitives){
    const key=keyById(a.doc,p.material)
    const label=m.name+' / '+key
    const material=p.material===1?id===25?'Minase | lip tint':'Minase | complexion':key
    const q=n.primitives.find(x=>keyById(b.doc,x.material)===material)
    assert.ok(q,'Missing '+label)
    if(id===1&&p.material===1)continue
    if(id===4)continue
    if((id===6||m.name==='07 / Fringe')&&p.material===4){
      // Only the floating strokes, on the cap above the fringe, may be
      // tucked. The modelled locks and bangs are tested separately.
      const first=a.data(p.attributes.POSITION),last=b.data(q.attributes.POSITION)
      assert.equal(first.length,last.length)
      let roots=0
      for(let j=0;j<first.length;j+=12){
        if(first.subarray(j,j+12).equals(last.subarray(j,j+12)))continue
        const xyz=buf=>[buf.readFloatLE(j)*1006/1.68,1014.7375-buf.readFloatLE(j+4)*1006/1.68,buf.readFloatLE(j+8)*1006/1.68]
        const [x,y,z]=xyz(first),[x1,y1,z1]=xyz(last)
        assert.ok(x===x1&&Math.abs(x)<12.01&&y<21.01&&z>10.99&&z<39.01,label+' '+[x,y,z])
        assert.ok(y1>=y&&z1<=z&&y1-y<=.791&&z-z1<=.311,'Root movement '+label)
        roots++
      }
      assert.ok(roots<=24,label+' moved too many strokes')
      for(const key of Object.keys(p.attributes).filter(k=>k!=='POSITION'))compare(p.attributes[key],q.attributes[key],label+' '+key)
      compare(p.indices,q.indices,label+' triangles')
      for(const [j,t] of (p.targets||[]).entries())compare(t.POSITION,q.targets[j].POSITION,label+' morph '+j)
      report.subsets.push({label,unchangedSamples:first.length/12-roots,tuckedAtCrown:roots})
      continue
    }
    if((id===6&&p.material!==4)||(m.name==='07 / Fringe'&&p.material===9)||m.name==='07.5 / Hair detail'){
      // Ignore just the return colours and the cheek ends. Test the
      // vertices of the longer locks, their normals, weights and UVs
      // by original sample, independent of compacted vertex indices.
      const keyAt=(src,prim,j)=>{
        let result=''
        for(const k of ['POSITION','NORMAL','JOINTS_0','WEIGHTS_0','TEXCOORD_0']){
          const attr=prim.attributes[k]
          if(attr==null)continue
          const buf=src.data(attr),stride=buf.length/src.doc.accessors[attr].count
          result+=buf.toString('hex',j*stride,(j+1)*stride)
        }
        return result
      }
      const current=new Set()
      for(let j=0;j<b.doc.accessors[q.attributes.POSITION].count;j++)current.add(keyAt(b,q,j))
      const pos=a.data(p.attributes.POSITION)
      let checked=0,ends=0,roots=0
      for(let j=0;j<pos.length/12;j++){
        if(current.has(keyAt(a,p,j))){checked++;continue}
        const [x,y,z]=[pos.readFloatLE(12*j)*1006/1.68,1014.7375-pos.readFloatLE(12*j+4)*1006/1.68,pos.readFloatLE(12*j+8)*1006/1.68]
        if((id===6&&y<=25.1&&z>12.&&z<20.5&&Math.abs(x)<32.1&&Math.abs(x)>10.9)||
           (m.name==='07.5 / Hair detail'&&Math.abs(x)<17.1&&y<23.1&&z>24.9)){
          // At the part, only a tiny displacement of the two stray
          // ends is permitted. Long locks must still match exactly.
          roots++
          continue
        }
        assert.ok(y>=104&&y<140&&Math.abs(x)>20&&Math.abs(x)<48&&z>23,'Unexpected missing lock sample '+label+' '+[x,y,z])
        ends++
      }
      report.subsets.push({label,unchangedSamples:checked,cheekTipSamples:ends,tuckedAtCrown:roots})
      continue
    }
    if(id===1&&p.material===0)continue // bridge contour
    const count=a.doc.accessors[p.attributes.POSITION].count
    const fields=Object.keys(p.attributes)
    for(const k of fields){
      if(id===2&&p.material===1&&['COLOR_0','TEXCOORD_0'].includes(k))continue
      compare(p.attributes[k],q.attributes[k],label+' '+k)
    }
    compare(p.indices,q.indices,label+' triangles')
    if(key!=='Minase | jaw outline')for(const [j,t] of (p.targets||[]).entries()){
      compare(t.POSITION,q.targets[j].POSITION,label+' '+m.extras.targetNames[j])
    }
    if(id===25&&p.material===1){
      const {name:_,...orig}=a.doc.materials[p.material]
      const {name:__,...now}=b.doc.materials[q.material]
      assert.deepEqual(orig,now,'Lip shader')
    }
    report.unchanged.push({label,count,morphs:key==='Minase | jaw outline'?0:p.targets?.length||0})
  }
}
// Inspect the exported data, after triangle cleanup and weight packing.
// The underside rim must stay shut at every interpolation and linear mix.
const primitive=prefix=>b.doc.meshes.find(m=>m.name.startsWith(prefix)).primitives
  .find(p=>keyById(b.doc,p.material)==='Minase | complexion')
const face=primitive('01 /')
const ring=[...Array.from({length:89},(_,j)=>88*89+j),
  ...Array.from({length:15},(_,j)=>89*89+88*17+1+j)]
const base=89*(89+17)+1
assert.equal(b.doc.accessors[face.attributes.POSITION].count,base+ring.length)
function matches(buffer,i,j,bytes,label){
  const src=buffer.subarray(i*bytes,(i+1)*bytes)
  assert.ok(src.length===bytes&&src.equals(buffer.subarray(j*bytes,(j+1)*bytes)),label+' '+i+' -> '+j)
}
for(const [j,i] of ring.entries()){
  // Match even the packed weights, so the seam follows head rotation.
  for(const key of ['POSITION','JOINTS_0','WEIGHTS_0']){
    const attr=face.attributes[key],stride=b.data(attr).length/b.doc.accessors[attr].count
    matches(b.data(attr),i,base+j,stride,'Chin '+key)
  }
  for(const t of face.targets)matches(b.data(t.POSITION),i,base+j,12,'Chin morph')
}
report.chin={sharedPoints:ring.length,morphs:face.targets.length}
report.lidReturns=[]
for(const prefix of ['22 /','23 /']){
  const lid=primitive(prefix)
  const extra=22*44
  const count=b.doc.accessors[lid.attributes.POSITION].count
  const outer=extra+5*31
  assert.equal(count,outer+6)
  const buf=b.data(lid.attributes.POSITION)
  for(let j=0;j<22;j++){
    const i=43*j,end=43*22+j
    for(const off of [0,4])assert.equal(buf.readFloatLE(i*12+off),buf.readFloatLE(end*12+off))
    assert.ok(Math.abs(buf.readFloatLE(12*i+8)-buf.readFloatLE(12*end+8)-1.47*1.68/1006)<1e-8)
    for(const t of lid.targets)matches(b.data(t.POSITION),i,end,12,'Lid '+prefix)
  }
  // The additional surface is a depth-only copy of its source. No
  // single key is allowed to push the copy in front of the lid.
  const keys=b.doc.meshes.find(m=>m.name.startsWith(prefix)).extras.targetNames
  let maxLift=0
  for(let row=2;row<=6;row++)for(let column=4;column<=34;column++){
    const j=extra+(row-2)*31+(column-4),i=43*(row+11)+column
    for(const key of ['JOINTS_0','WEIGHTS_0','NORMAL','COLOR_0','TEXCOORD_0']){
      const id=lid.attributes[key]
      matches(b.data(id),i,j,b.data(id).length/count,'Backing '+key)
    }
    const delta=(stream,k)=>stream.readFloatLE(12*j+4*k)-stream.readFloatLE(12*i+4*k)
    for(const k of [0,1])assert.equal(delta(buf,k),0)
    assert.ok(Math.abs(delta(buf,2)+.56*1.68/1006)<1e-8)
    for(const [n,t] of lid.targets.entries()){
      const data=b.data(t.POSITION)
      for(const k of [0,1])assert.equal(delta(data,k),0)
      const lift=delta(data,2)
      if(!['happy','smilingEyes','blinkLeft','blinkRight'].includes(keys[n]))assert.equal(lift,0)
      assert.ok(lift>=0&&lift+delta(buf,2)<0,'Backing must stay hidden behind a single closure')
      maxLift=Math.max(maxLift,lift)
    }
  }
  for(let j=0;j<6;j++){
    const i=(Math.floor(j/3)*11+8+j%3)*43+42,end=outer+j
    const shift=(stream,k)=>stream.readFloatLE(12*end+4*k)-stream.readFloatLE(12*i+4*k)
    const fold=prefix==='22 /'?-.026:.026
    assert.ok(Math.abs(shift(buf,0)-fold*1.68/1006)<1e-8)
    assert.equal(shift(buf,1),0)
    assert.ok(Math.abs(shift(buf,2)-.021*1.68/1006)<1e-8)
    for(const [n,t] of lid.targets.entries()){
      const data=b.data(t.POSITION)
      assert.equal(shift(data,1),0)
      const close=['happy','smilingEyes','blinkLeft','blinkRight','closedSmile'].includes(keys[n])
      assert.ok(Math.abs(shift(data,0)+(close?fold:0)*1.68/1006)<1e-8)
      assert.ok(Math.abs(shift(data,2)+(close?1.101:0)*1.68/1006)<1e-8)
    }
  }
  report.lidReturns.push({mesh:prefix,points:22,outerPoints:6,morphs:lid.targets.length,
    liningSamples:outer-extra,minInsetMm:1000*(.56*1.68/1006-maxLift)})
}
fs.writeFileSync(path.join(out,'identity.json'),JSON.stringify(report,null,2)+'\n')
console.log('A reference OK',report.unchanged.length,'primitive streams,',report.textures.length,'textures, complete VRM extensions')
