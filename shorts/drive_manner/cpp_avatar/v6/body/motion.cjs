// Pass the actual packed VRM attributes to the C++ intersection checker.
// The input contains only one pose palette per animation sample, not a
// dump of hundreds of deformed triangle meshes.
const fs=require('node:fs')
const cp=require('node:child_process')
const path=require('node:path')
const assert=require('node:assert/strict')
const {ROOT,load}=require('./pack.cjs')
const T=require(path.join(ROOT,'v3/.cache/node_modules/three'))
const S=1.68/1006
function motion(file,options={}){
  const d=load(file),g=d.g,skin=g.skins[0],joints=skin.joints
  const tmp=options.tmp||path.resolve(__dirname,'.tmp')
  const bin=path.join(tmp,'scan-'+process.pid+'.bin'),fd=fs.openSync(bin,'w')
  const send=b=>fs.writeSync(fd,b)
  const int=(...n)=>send(Buffer.from(Uint32Array.from(n).buffer))
  const floats=a=>send(Buffer.from(Float32Array.from(a).buffer))
  const attr=id=>{
    const a=g.accessors[id],type={5121:Uint8Array,5123:Uint16Array,5125:Uint32Array,5126:Float32Array}[a.componentType]
    const buf=d.raw(id),n={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16}[a.type]*a.count
    assert(!g.bufferViews[a.bufferView].byteStride)
    return new type(buf.buffer,buf.byteOffset+(a.byteOffset||0),n)
  }
  const actors=joints.map(i=>g.nodes[i])
  const parent=actors.map((_,i)=>actors.findIndex(n=>n.children?.includes(joints[i])))
  const inverse=attr(skin.inverseBindMatrices)
  const bind=actors.map((_,i)=>new T.Matrix4().fromArray(inverse,i*16))
  const poses=[],motions=g.extras.minasePerformance.takes
  const labelIndex=actors.map(o=>o.name)
  const columns=['seatDrape','wheelGrip','spoonHold']
  const primitiveList=[]
  g.meshes.forEach((m,mi)=>{
    const part=parseInt(m.name)
    if(!(part===8||part>=11&&part<=19||options.hair&&part>=2&&part<=7))return
    const node=g.nodes.findIndex(o=>o.mesh===mi)
    for(const [i,p]of m.primitives.entries()){
      const material=g.materials[p.material].name
      if(/Contour|outline|linework/i.test(material))continue
      const indices=attr(p.indices)
      const targets=[]
      for(const [k,t]of (p.targets||[]).entries()){
        const c=columns.indexOf(m.extras?.targetNames[k])
        if(c<0||!t.POSITION)continue
        const bind=g.extensions.VRMC_vrm.expressions.custom[columns[c]].morphTargetBinds.find(b=>b.node===node&&b.index===k)
        if(!bind)continue
        assert(bind.weight===1)
        targets.push([c,t.POSITION])
      }
      primitiveList.push({part,index:i,p,indices,targets,material})
    }
  })
  if(process.env.PROPS){
    const propPoses=JSON.parse(fs.readFileSync(process.env.PROPS))
    for(const [name,t]of Object.entries(propPoses))if(!options.only||options.only.includes(name))poses.push({name,t,i:0})
  }
  for(const [name,t]of Object.entries(motions)){
    if(options.only&&!options.only.includes(name))continue
    const frames=options.fast?[0,Math.floor(.25*t.frames),Math.floor(.54*t.frames),Math.floor(.77*t.frames),t.frames]:Array.from({length:t.frames+1},(_,i)=>i)
    for(const i of frames)poses.push({name,t,i})
  }
  if(!options.only)for(const [name,angles]of Object.entries({
    Bind:{},Raised:{leftUpperArm:[0,1,31],leftLowerArm:[0,0,5]},
    Lifted:{leftShoulder:[0,0,24],leftUpperArm:[0,1,7],leftLowerArm:[0,0,5]},
    Forward:{leftUpperArm:[0,-82,-8],leftLowerArm:[0,-7,0]}
  }))poses.push({name,angles,t:name==='Bind'?{tracks:[]}:motions.Vowels,i:0})
  const strips=options.webbing||[]
  int(primitiveList.length+strips.length,joints.length,poses.length)
  for(const {part,index,p,indices,targets}of primitiveList){
    const a=p.attributes,n=g.accessors[a.POSITION].count
    int(part,index,n,indices.length/3,targets.length)
    floats(attr(a.POSITION))
    send(Buffer.from(Uint16Array.from(attr(a.JOINTS_0)).buffer))
    const scale={5126:1,5121:1/255,5123:1/65535}[g.accessors[a.WEIGHTS_0].componentType]
    floats(Float32Array.from(attr(a.WEIGHTS_0),x=>x*scale))
    send(Buffer.from(Uint32Array.from(indices).buffer))
    for(const [c,position]of targets){int(c);floats(attr(position))}
  }
  // The seat belt is fixed relative to the driver hip. Encode its
  // geometry once in drawing space, then reuse it for every head turn.
  for(const [index,{p,idx}]of strips.entries()){
    const n=p.length/3
    int(99,index,n,idx.length/3,0)
    floats(p);send(Buffer.alloc(n*8));send(Buffer.alloc(n*16))
    send(Buffer.from(Uint32Array.from(idx).buffer))
    primitiveList.push({part:99,index,material:(index<3?'Shoulder':'Lap')+(index%3?' seam':'')})
  }
  for(const {i,t,angles}of poses){
    const q=actors.map(n=>new T.Quaternion(...(n.rotation||[0,0,0,1])))
    const v=actors.map(n=>new T.Vector3(...n.translation))
    const w=[0,0,0]
    for(const [k,a]of t.tracks){
      if(k[0]==='$'){
        const j=columns.indexOf(k.slice(1))
        if(j>=0)w[j]=a.length===1?a[0]:a[i]
      }else if(k==='@hips')v[0].fromArray(a,a.length===3?0:i*3)
      else{
        const j=labelIndex.indexOf(k)
        if(j<0)continue
        q[j].fromArray(a,a.length===4?0:i*4)
      }
    }
    for(const [k,a]of Object.entries(angles||{}))q[labelIndex.indexOf(k)].setFromEuler(new T.Euler(...a.map(x=>x*Math.PI/180),'YXZ'))
    const palette=[],matrices=[]
    for(let j=0;j<joints.length;j++){
      const m=new T.Matrix4().compose(v[j],q[j],new T.Vector3(1,1,1))
      if(parent[j]>=0)m.premultiply(matrices[parent[j]])
      matrices.push(m)
      const e=m.clone().multiply(bind[j]).elements
      palette.push(e[0]/S,e[4]/S,e[8]/S,(e[12]-v[0].x)/S,
        -e[1]/S,-e[5]/S,-e[9]/S,438-(e[13]-v[0].y)/S,
        e[2]/S,e[6]/S,e[10]/S,4+(e[14]-v[0].z)/S)
    }
    floats([...w,...(t.relaxedHands?[0,0,0]:w),...palette])
  }
  fs.closeSync(fd)
  const data=cp.execFileSync(path.join(__dirname,'.tmp/scan'),[bin],{maxBuffer:64*1024*1024,encoding:'utf8'})
  fs.unlinkSync(bin)
  const hits={},counts={}
  for(const item of poses)counts[item.name]=(counts[item.name]||0)+1
  for(const line of data.trim().split('\n')){
    if(!line)continue
    const [number,k,l,count,...v]=line.split(' ').map(Number)
    const {name,i}=poses[number]
    const label=p=>primitiveList[p].part+'.'+primitiveList[p].index
    const pair=label(k)+' x '+label(l)
    const table=hits[pair]??={}
    const record=table[name]??={frames:0,total:0,peak:0}
    record.frames++;record.total+=count
    if(count>record.peak){
      record.peak=count;record.at=i
      record.area=v.slice(0,6);record.bindA=v.slice(6,12);record.bindB=v.slice(12)
    }
  }
  const info={samples:poses.length,counts,coordinates:'v3 drawing units, hip at (0,438,4)',parts:primitiveList.map(({part,index,material})=>[part+'.'+index,material]),hits}
  const out=process.env.SELF?tmp:options.out||path.join(__dirname,'out')
  fs.writeFileSync(path.join(out,process.env.SELF?'self'+process.env.SELF+'.json':options.fast||options.only?'scan_preview.json':'motion.json'),JSON.stringify(info,null,2)+'\n')
  console.log(poses.length,'poses tested')
  for(const [pair,table]of Object.entries(hits))console.log(pair,Object.entries(table).map(([k,r])=>k+' '+r.frames+'x'+r.peak+'@'+r.at).join(', '))
  return info
}
if(require.main===module)motion(process.env.MODEL||'out/minase_v6_body.vrm',{fast:!!process.env.FAST,hair:!!process.env.HAIR,only:process.argv.length>2?process.argv.slice(2):null,out:process.env.REPORTS})
module.exports={motion}
