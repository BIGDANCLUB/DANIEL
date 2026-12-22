// Sample the arcs between studio driving and the two largest yaw angles
// in the DM-006 cut list. These are diagnostic poses, not additional clips.
const fs=require('node:fs'),path=require('node:path')
const {ROOT}=require('../body/pack.cjs')
const {motion}=require('../body/motion.cjs')
const T=require(path.join(ROOT,'v3/.cache/node_modules/three'))
process.chdir(path.join(__dirname,'../body'))
const files=JSON.parse(fs.readFileSync('.tmp/film-v6.json'))
const poses={}
const lateral=k=>k==='head'||k==='neck'
for(const frame of [630,1648]){
  const src=files['DM-006_'+frame]
  for(const sign of [-1,1])for(let i=1;i<=24;i++){
    const tracks=src.tracks.map(([key,data])=>{
      if(!lateral(key))return [key,data]
      const b=new T.Quaternion(...data)
      b.y*=sign;b.z*=sign
      return [key,new T.Quaternion().slerp(b,i/24).toArray()]
    })
    poses[frame+'_'+(sign<0?'opposite':'same')+'_'+i]={tracks}
  }
}
process.env.PROPS='.tmp/head-turns.json'
fs.writeFileSync(process.env.PROPS,JSON.stringify(poses))
const out='../merge/.tmp'
const report=motion('../merge/out/minase_v6.vrm',{only:Object.keys(poses),hair:true,out})
fs.renameSync(out+'/scan_preview.json','../merge/out/turns.json')
console.log('Tested four head-turn arcs',report.samples)
