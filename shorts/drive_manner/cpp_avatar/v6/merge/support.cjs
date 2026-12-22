// Check that the standing pose loads both heels and both forefeet.
// Use the final matrices of the pose used in the body spin.
const {ROOT,load}=require('../body/pack.cjs')
const assert=require('node:assert/strict')
const T=require(ROOT+'/v3/.cache/node_modules/three')
function support(file){
  const d=load(file),{g}=d,{joints,inverseBindMatrices}=g.skins[0]
  const pose=Object.fromEntries(g.extras.minasePerformance.takes.Vowels.tracks)
  const world=[],skin=[],ib=d.raw(inverseBindMatrices)
  for(const [i,id]of joints.entries()){
    const n=g.nodes[id]
    const p=new T.Vector3().fromArray(pose['@'+n.name]||n.translation)
    const q=new T.Quaternion().fromArray(pose[n.name]||[0,0,0,1])
    const m=new T.Matrix4().compose(p,q,new T.Vector3(1,1,1))
    const parent=joints.findIndex(j=>g.nodes[j].children?.includes(id))
    if(parent>=0)m.premultiply(world[parent])
    world.push(m)
    skin.push(m.clone().multiply(new T.Matrix4().fromArray(new Float32Array(ib.buffer,ib.byteOffset+64*i,16))))
  }
  const result={}
  for(const m of g.meshes.filter(m=>[18,19].includes(parseInt(m.name)))){
    const pads={ball:[],heel:[]}
    for(const pr of m.primitives){
      if(/Contour/.test(g.materials[pr.material].name))continue
      const a=pr.attributes,P=d.raw(a.POSITION),J=d.raw(a.JOINTS_0),W=d.raw(a.WEIGHTS_0)
      assert.equal(g.accessors[a.WEIGHTS_0].componentType,5123)
      assert.equal(g.accessors[a.JOINTS_0].componentType,5121)
      for(let i=0;i<g.accessors[a.POSITION].count;i++){
        const v=new T.Vector3(P.readFloatLE(i*12),P.readFloatLE(i*12+4),P.readFloatLE(i*12+8))
        if(v.y>.044)continue
        const p=new T.Vector3()
        for(let c=0;c<4;c++)p.addScaledVector(v.clone().applyMatrix4(skin[J[4*i+c]]),W.readUInt16LE(8*i+2*c)/65535)
        pads[v.z>.03?'ball':'heel'].push(p.multiplyScalar(1000))
      }
    }
    for(const [pad,points]of Object.entries(pads)){
      const floor=Math.min(...points.map(p=>p.y))
      const contact=points.filter(p=>p.y-floor<.05)
      const span=k=>+(Math.max(...contact.map(p=>p[k]))-Math.min(...contact.map(p=>p[k]))).toFixed(2)
      result[(parseInt(m.name)===18?'right':'left')+'_'+pad]={
        minimumMm:+floor.toFixed(4),nearFloorVertices:contact.length,widthMm:span('x'),depthMm:span('z')}
    }
  }
  return result
}
module.exports=support
if(require.main===module)console.log(support(process.argv[2]))
