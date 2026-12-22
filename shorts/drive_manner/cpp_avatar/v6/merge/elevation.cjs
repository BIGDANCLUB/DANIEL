// Sweep each arm through both versions of the shoulder pose in compare_detail.
// Sample rotations between endpoints using the exported standing pose.
const fs=require('node:fs'),path=require('node:path')
const {ROOT,load}=require('../body/pack.cjs')
const {motion}=require('../body/motion.cjs')
const T=require(path.join(ROOT,'v3/.cache/node_modules/three'))
process.chdir(path.join(__dirname,'../body'))
const file='../merge/out/minase_v6.vrm'
const rest=load(file).g.extras.minasePerformance.takes.Vowels.tracks
const first=Object.fromEntries(rest.map(([k,v])=>[k,v.slice(0,k.startsWith('$')?1:k==='@hips'?3:4)]))
const poses={}
for(const side of ['left','right'])for(const clavicle of [0,24]){
  const sign=side==='left'?1:-1
  const target={Shoulder:[0,0,clavicle],UpperArm:[0,1,31-clavicle],LowerArm:[0,0,5]}
  for(let i=1;i<=32;i++){
    const p={...first}
    for(const [bone,[x,y,z]]of Object.entries(target)){
      const k=side+bone
      const end=new T.Quaternion().setFromEuler(new T.Euler(...[x,sign*y,sign*z].map(a=>a*Math.PI/180),'YXZ'))
      p[k]=new T.Quaternion().fromArray(first[k]||[0,0,0,1]).slerp(end,i/32).toArray()
    }
    poses[side+'_'+clavicle+'_'+i]={tracks:Object.entries(p)}
  }
}
const out='../merge/.tmp'
process.env.PROPS=out+'/arms-'+process.pid+'.json'
fs.writeFileSync(process.env.PROPS,JSON.stringify(poses))
try {
  motion(file,{only:Object.keys(poses),hair:true,out})
  fs.renameSync(out+'/scan_preview.json','../merge/out/elevation.json')
}finally{fs.unlinkSync(process.env.PROPS)}
