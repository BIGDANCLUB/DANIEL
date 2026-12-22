import * as T from '../staff/.cache/node_modules/three/build/three.module.js'
import { seated, referenceSeat } from './rig.mjs'
import fs from 'node:fs'

const {id,nodes}=JSON.parse(fs.readFileSync(0,'utf8'))
const joints=nodes.map(n=>{
  const obj=new T.Bone()
  obj.name=n.name
  obj.position.fromArray(n.translation)
  return obj
})
for(const [i,n] of nodes.entries()) for(const j of n.children||[])joints[i].add(joints[j])
const byName=Object.fromEntries(joints.map(b=>[b.name,b]))
const pose=seated(T,k=>byName[k],id,referenceSeat)
process.stdout.write(JSON.stringify({id,referenceSeat,...pose},(k,v)=>typeof v==='number'?+v.toFixed(9):v))
