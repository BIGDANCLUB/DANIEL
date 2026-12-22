// Test for intersections between keyframes as well as on authored frames.
// Rotations use the same shortest-arc interpolation as minasePlayer.
const fs=require('node:fs'),path=require('node:path')
const {ROOT,load}=require('../body/pack.cjs')
const {motion}=require('../body/motion.cjs')
const T=require(path.join(ROOT,'v3/.cache/node_modules/three'))
process.chdir(__dirname)
const output=process.argv.includes('--preview')?'.tmp/':'out/'
const file=output+'minase_v6.vrm',takes=load(file).g.extras.minasePerformance.takes
const samples={}
const start=new T.Quaternion(),end=new T.Quaternion()
for(const [name,take]of Object.entries(takes)){
  for(let i=0;i<take.frames;i++){
    const tracks=take.tracks.map(([node,a])=>{
      const n=node==='@hips'?3:node.startsWith('$')?1:4
      if(a.length===n)return [node,a]
      if(a.length!==n*(take.frames+1))throw Error(name+' '+node)
      if(n===4)return [node,start.fromArray(a,i*4).slerp(end.fromArray(a,i*4+4),.5).toArray()]
      return [node,Array.from({length:n},(_,k)=>(a[i*n+k]+a[(i+1)*n+k])*.5)]
    })
    samples[name+'_'+i+'.5']={tracks}
  }
}
process.env.PROPS='.tmp/midpoints.json'
fs.writeFileSync(process.env.PROPS,JSON.stringify(samples))
try{
  const r=motion(file,{only:Object.keys(samples),hair:true,out:'.tmp'})
  r.counts=Object.fromEntries(Object.entries(takes).map(([name,t])=>[name,t.frames]))
  r.offsetFrames=.5
  fs.writeFileSync(output+'midpoints.json',JSON.stringify(r,null,2)+'\n')
  if(r.samples!==723||Object.keys(r.hits).length)process.exitCode=1
}finally{
  fs.unlinkSync(process.env.PROPS)
}
