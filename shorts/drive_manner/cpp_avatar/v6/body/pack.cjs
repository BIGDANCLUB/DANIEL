// Repack existing buffers by reference. The head, its expressions and the
// humanoid hierarchy can be kept exactly, including the inverse bind matrices.
const fs = require('node:fs')
const cp = require('node:child_process')
const assert = require('node:assert/strict')
const path = require('node:path')
const ROOT = path.resolve(__dirname, '../..')
const V5 = path.join(ROOT, 'out/minase_v5_r3.vrm')
const load = (path) => {
  const bytes = fs.readFileSync(path)
  assert.equal(bytes.readUInt32LE(), 0x46546c67)
  assert.equal(bytes.readUInt32LE(8), bytes.length)
  const end = 20 + bytes.readUInt32LE(12)
  return parse(JSON.parse(bytes.subarray(20, end)), bytes.subarray(end + 8))
}
function parse(g, data) {
  const buffers = g.bufferViews.map(v => {
    const i = v.byteOffset || 0
    return data.subarray(i, i + v.byteLength)
  })
  const raw = a => buffers[g.accessors[a].bufferView]
  const image = name => {
    const i = g.images.find(v => v.name === name)
    return buffers[i.bufferView]
  }
  const replace = (name, png) => {
    const i = g.images.find(v => v.name === name)
    buffers[i.bufferView] = png
  }
  return { g, buffers, raw, image, replace }
}
function save(d, file) {
  const { g, buffers } = d
  const bin = []
  let size = 0
  for (const [i,b] of buffers.entries()) {
    const v = g.bufferViews[i]
    v.byteLength = b.length
    v.byteOffset = size
    bin.push(b)
    size += b.length
    const padding = (-size)&3
    if(padding) bin.push(Buffer.alloc(padding))
    size += padding
  }
  g.buffers = [{ byteLength:size }]
  const meta = Buffer.from(JSON.stringify(g))
  const fill = Buffer.alloc((-meta.length)&3,32)
  const head = Buffer.alloc(20)
  head.writeUInt32LE(0x46546c67)
  head.writeUInt32LE(2,4)
  head.writeUInt32LE(meta.length+fill.length+28+size,8)
  head.writeUInt32LE(meta.length+fill.length,12)
  head.writeUInt32LE(0x4e4f534a,16)
  const tail = Buffer.alloc(8)
  tail.writeUInt32LE(size)
  tail.writeUInt32LE(0x004e4942,4)
  fs.writeFileSync(file+'.partial',Buffer.concat([head,meta,fill,tail,...bin]))
  fs.renameSync(file+'.partial',file)
  console.log(file,fs.statSync(file).size,'bytes')
}
function mapMesh(m, access, material) {
  for(const p of m.primitives) {
    p.material=material(p.material)
    p.indices=access(p.indices)
    for(const group of [p.attributes,...(p.targets||[])])
      for(const k in group)group[k]=access(group[k])
  }
  return m
}
function importMeshes(d, src, include, material) {
  const offset=d.g.accessors.length, v0=d.buffers.length
  d.buffers.push(...src.buffers)
  d.g.bufferViews.push(...src.g.bufferViews)
  d.g.accessors.push(...src.g.accessors.map(a=>({...a,bufferView:a.bufferView+v0})))
  for(const m of src.g.meshes) if(include(m)){
    const i=d.g.meshes.findIndex(x=>x.name===m.name)
    assert(i>=0, 'No node for '+m.name)
    d.g.meshes[i]=mapMesh(structuredClone(m),id=>id+offset,material)
  }
}
function compact(d) {
  const g=d.g
  const use=(source,target=[])=>{
    const index=new Map()
    const copy=id=>{
      if(!index.has(id)){
        assert(source[id]!=null,'Invalid reference '+id)
        index.set(id,target.length)
        target.push(source[id])
      }
      return index.get(id)
    }
    return [target,copy,index]
  }
  const [views,v,vm]=use(g.bufferViews), [access,a]=use(g.accessors)
  const [mats,m]=use(g.materials), [textures,t]=use(g.textures), [images,i]=use(g.images)
  for(const skin of g.skins)skin.inverseBindMatrices=a(skin.inverseBindMatrices)
  for(const mesh of g.meshes)mapMesh(mesh,a,m)
  for(const animation of g.animations||[])for(const s of animation.samplers){
    s.input=a(s.input);s.output=a(s.output)
  }
  for(const mat of mats)for(const set of [mat,mat.pbrMetallicRoughness,mat.extensions?.VRMC_materials_mtoon])
    for(const [key,item] of Object.entries(set||{}))if(key.endsWith('Texture')&&item?.index!==undefined)item.index=t(item.index)
  const retained = new Set([...textures.map(tex=>tex.source), g.extensions?.VRMC_vrm?.meta?.thumbnailImage])
  g.images.forEach((_,index)=>{if(retained.has(index))i(index)})
  for(const tex of textures)tex.source=i(tex.source)
  const meta=g.extensions?.VRMC_vrm?.meta
  if(meta)meta.thumbnailImage=i(meta.thumbnailImage)
  for(const attr of access)attr.bufferView=v(attr.bufferView)
  for(const img of images)img.bufferView=v(img.bufferView)
  Object.assign(g,{accessors:access,bufferViews:views,materials:mats,textures,images})
  d.buffers=[...vm.keys()].map(id=>d.buffers[id])
}
function mapUV(d,mesh,fn){
  const acc=mesh.attributes.TEXCOORD_0
  const buf=d.raw(acc)
  assert.equal(d.g.accessors[acc].componentType,5126)
  for(let i=0;i<buf.length;i+=8){
    const [u,v]=fn(buf.readFloatLE(i),buf.readFloatLE(i+4))
    buf.writeFloatLE(u,i);buf.writeFloatLE(v,i+4)
  }
}
function bindBody(g) {
  // Shading follows the normal targets on the seat and the unsupported folds.
  const skirt=g.materials.find(m=>m.name==='Minase | midnight twill')
  skirt.extensions.VRMC_materials_mtoon={
    specVersion:'1.0',shadeColorFactor:[.337,.341,.388],
    shadeMultiplyTexture:{...skirt.pbrMetallicRoughness.baseColorTexture},
    shadingShiftFactor:.335,shadingToonyFactor:.26,giEqualizationFactor:.84,outlineWidthMode:'none'
  }
  // Assign expressions by name including the new seated grip on mesh 08.
  const custom=g.extensions.VRMC_vrm.expressions.custom
  const ids=g.nodes.flatMap((node,i)=>node.mesh!=null&&[8,11,12,13,14,15,16,17,18,19].includes(parseInt(node.name))?[i]:[])
  for(const expr of Object.values(custom))if(expr.morphTargetBinds)expr.morphTargetBinds=expr.morphTargetBinds.filter(b=>!ids.includes(b.node))
  for(const node of ids){
    const targetNames=g.meshes[g.nodes[node].mesh].extras?.targetNames||[]
    targetNames.forEach((name,index)=>{
      if(!custom[name])throw Error('Unknown body expression '+name)
      ;(custom[name].morphTargetBinds??=[]).push({node,index,weight:1})
    })
  }
}
function stand(g) {
  // Animation only. Neither the exported T nor the original armature moves.
  const T=require(path.join(ROOT,'v3/.cache/node_modules/three'))
  const deg=Math.PI/180
  const q=(x,y,z)=>new T.Quaternion().setFromEuler(new T.Euler(x*deg,y*deg,z*deg,'YXZ'))
  for(const [label,take] of Object.entries(g.extras.minasePerformance.takes)) {
    if(label==='Drive'||label==='Itadakimasu'){
      // Transfer part of the axial twist out of the shoulder. The lower
      // arm compensates in place, retaining wrist and fingertip paths.
      for(const side of ['left','right']){
        const a=take.tracks.find(([k])=>k===side+'UpperArm')
        const b=take.tracks.find(([k])=>k===side+'LowerArm')
        const upper=[],lower=[],frames=Math.max(a[1].length,b[1].length)
        for(let i=0;i<frames;i+=4){
          const read=([,data])=>new T.Quaternion().fromArray(data,data.length===4?0:i)
          const u=read(a),l=read(b)
          const f=label==='Drive'?.71:.745
          const t=new T.Quaternion().setFromAxisAngle(new T.Vector3(1,0,0),2*f*Math.atan2(u.x,u.w))
          lower.push(...l.premultiply(t).toArray())
          upper.push(...u.multiply(t.invert()).toArray())
        }
        a[1]=upper;b[1]=lower
      }
    }
    if(!['Vowels','Waiting','CallStaff','Turn','RaiseHand','Notice','Itadakimasu'].includes(label))continue
    for(const [s,side] of [[1,'left'],[-1,'right']]) {
      const set=(key,rot)=>{
        const track=take.tracks.find(([k])=>k===side+key)
        if(track)track[1]=rot.toArray()
        else take.tracks.push([side+key,rot.toArray()])
      }
      if(label==='Itadakimasu'){
        const thigh=q(-88,0,-5.15*s),shin=q(1.7,0,-2.464*s)
        set('UpperLeg',thigh)
        set('LowerLeg',thigh.clone().invert().multiply(shin))
        set('Foot',shin.clone().invert().multiply(q(0,3.85*s,0)))
        continue
      }
      const leg=q(0,0,-s*3.15)
      set('UpperLeg',leg)
      set('Foot',leg.clone().invert().multiply(q(0,s*3.9,0)))
      if(label==='RaiseHand'&&s===-1){
        // Share pronation between radius and wrist; retain wrist position
        // and the original timings and arc of the wave.
        const track=k=>take.tracks.find(([n])=>n===side+k)[1]
        const out={UpperArm:[],LowerArm:[],Hand:[],ThumbMetacarpal:[],ThumbProximal:[]}
        for(let i=0;i<=take.frames;i++){
          const read=k=>new T.Quaternion().fromArray(track(k),track(k).length===4?0:4*i)
          const h=read('Hand')
          const f=Math.min(1,Math.abs(h.x)*1.45)
          const twist=new T.Quaternion(h.x,0,0,h.w).normalize()
          const turn=new T.Quaternion().slerp(twist,.55)
          const l=read('LowerArm').multiply(turn),u=read('UpperArm')
          const x=new T.Vector3(1,0,0),v=x.clone().applyQuaternion(l)
          const angle=Math.acos(Math.min(1,Math.max(-1,v.x)))/deg
          const axis=x.cross(v).normalize()
          const amount=Math.max(0,angle-94)
          const open=amount-21*Math.tanh(amount/21)
          const old=u.clone().multiply(l)
          u.multiply(new T.Quaternion().setFromAxisAngle(axis,open*deg*.32))
          l.premultiply(new T.Quaternion().setFromAxisAngle(axis,-open*deg))
          const keep=u.clone().multiply(l).invert().multiply(old)
          out.UpperArm.push(...u.toArray())
          out.LowerArm.push(...l.toArray())
          out.Hand.push(...keep.multiply(turn.clone().invert()).multiply(h).multiply(q(14*f,0,-2*f)).toArray())
          out.ThumbMetacarpal.push(...q(-5*f,3.1*f,5*f).toArray())
          out.ThumbProximal.push(...q(0,2*f,1.6*f).toArray())
        }
        for(const [k,a]of Object.entries(out))take.tracks.find(([n])=>n===side+k)[1]=a
        continue
      }
      // Compensate the upper chest turn on the arm that would otherwise
      // sweep most deeply into the near side of the skirt.
      // Elbow just behind the shoulder and hand beside the skirt. Most
      // of the resting axial roll occurs in the forearm, above the wrist.
      const lift=86.51
      set('UpperArm',q(1.47,1.84*s,-lift*s))
      if(['RaiseHand','Turn','Notice'].includes(label)){
        const torso=take.tracks.find(([n])=>n==='upperChest')[1]
        const upper=take.tracks.find(([n])=>n===side+'UpperArm')
        const rotations=[]
        const sway=label==='Turn'?take.tracks.find(([n])=>n==='Skirt0')[1]:null
        for(let j=0;j<=take.frames;j++){
          const turn=label==='Turn'?Math.abs(torso[j*4+1])/.0958421:0
          const wave=label==='RaiseHand'?Math.abs(torso[j*4+2])/.01221244:0
          // The skirt keeps swinging briefly after the chest has stopped.
          // Follow only the outward swing on this side of the body.
          const swayZ=sway?sway[j*4+2]*s:0
          const follow=34*(swayZ+Math.hypot(swayZ,.0001))
          const clearance=wave*3.58+turn*(s<0?4.65:.84)+(label==='Notice'?.57:0)+follow
          rotations.push(...q(1.47-1.1*wave,1.84*s-3.1*turn,(-lift+clearance)*s).toArray())
        }
        upper[1]=rotations
      }
      set('LowerArm',q(11.67,-7.87*s,4.65*s))
      set('Hand',q(6.11,2.03*s,5.94*s))
      // Follow the asymmetrical pleat falling under each thumb.
      set('ThumbMetacarpal',s>0?q(-13.35,9.08,10.64):q(-13.35,8.13*s,11.99*s))
      set('ThumbProximal',q(0,18.18*s,0))
      set('ThumbDistal',q(0,17.53*s,-s))
      for(const [i,n] of ['Index','Middle','Ring','Little'].entries()){
        set(n+'Proximal',q(0,[2.6,-2.87,-8.1,-16.2][i]*s,-s*(10.15+i*2.15)))
        set(n+'Intermediate',q(0,0,-s*(17.43+i*1.95)))
        set(n+'Distal',q(0,0,-s*(10.1+i*.8)))
      }
    }
  }
}
function build() {
  process.chdir(__dirname)
  const d=load(V5),g=d.g
  const face='Minase | complexion',ear='Minase | porcelain'
  const image=d.image(face),w=image.readUInt32BE(16),h=image.readUInt32BE(20)
  fs.writeFileSync('.tmp/face.png',image)
  fs.writeFileSync('.tmp/porcelain.png',d.image(ear))
  cp.execFileSync('.tmp/build',process.argv.slice(2),{stdio:'inherit'})
  const body=parse(JSON.parse(fs.readFileSync('.tmp/body.json')),fs.readFileSync('.tmp/body.bin'))
  const atlasHeight=fs.readFileSync(".tmp/atlas.png").readUInt32BE(20)
  const mat=name=>{
    const i=g.materials.findIndex(m=>m.name===name)
    assert(i>=0,'Unknown material '+name)
    return i
  }
  const skin=mat(face),porcelain=mat('Porcelain')
  for(const m of g.meshes)for(const p of m.primitives) {
    if(p.material===skin)mapUV(d,p,(u,v)=>[u,v*h/atlasHeight])
    else if(p.material===porcelain){
      mapUV(d,p,(u,v)=>[(16+128*u)/w,(h+39+128*v)/atlasHeight])
      p.material=skin
    }
  }
  importMeshes(d,body,()=>true,mat)
  bindBody(g)
  for (const [name,file] of [[face,'atlas'],['Minase | ribbed merino','knit'],['Minase | midnight twill','skirt']])
    d.replace(name,fs.readFileSync('.tmp/'+file+'.png'))
  stand(g)
  g.asset.generator='Minase Atelier / C++17 v6 body'
  compact(d)
  save(d,process.argv.includes('--lower-neck')?'.tmp/lower.vrm':'out/minase_v6_body.vrm')
}
if(require.main===module)build()
module.exports={ROOT,V5,load,save,compact,mapUV,mapMesh,importMeshes,parse,stand,bindBody}
