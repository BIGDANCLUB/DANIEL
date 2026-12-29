import {registerHooks} from 'node:module'
import fs from 'node:fs'
registerHooks({resolve(name,context,next){
 if(name==='three')return {shortCircuit:true,url:new URL('../../staff/.cache/node_modules/three/build/three.module.js',import.meta.url).href}
 if(name.startsWith('three/'))return {shortCircuit:true,url:new URL('../../staff/.cache/node_modules/'+name,import.meta.url).href}
 return next(name,context)
}})
const T=await import('three')
const {dress}=await import('./pose.mjs')
const {adjustStandingTake}=await import('./legacy.mjs')
const {bones,spec,take,sweep,clips}=JSON.parse(fs.readFileSync(0,'utf8'))
const root=new T.Group()
const bones3=bones.map(n=>{const o=new T.Bone();o.name=n.name;o.position.fromArray(n.translation);return o})
bones.forEach((n,i)=>{for(const j of n.children??[])bones3[i].add(bones3[j])})
root.add(bones3[0]);root.updateMatrixWorld(true)
const inv=bones3.map(o=>o.matrixWorld.clone().invert())
const poses={}
for(const k of ['drive','chair','rest','raise','bend','open','fist','spoon']){
 dress(root,spec,take,k)
 poses[k]=bones3.map((o,i)=>o.matrixWorld.clone().multiply(inv[i]).toArray())
}
if(sweep)for(const [start,end,count] of sweep){
 const pose=k=>{dress(root,spec,take,k);return bones3.map(o=>o.quaternion.clone())}
 const a=pose(start),b=pose(end)
 for(let j=1;j<count;j++){
  bones3.forEach((o,i)=>o.quaternion.slerpQuaternions(a[i],b[i],j/count))
  root.updateMatrixWorld(true)
  poses[[start,end,j,count].join('/')]=bones3.map((o,i)=>o.matrixWorld.clone().multiply(inv[i]).toArray())
 }
}
for(const [key,tracks] of Object.entries(clips??{})){
 dress(root,spec,take,'T')
 for(const [name,q] of tracks)root.getObjectByName(name).quaternion.fromArray(q)
 adjustStandingTake(root,key.split('_')[0])
 root.updateMatrixWorld(true)
 poses[key]=bones3.map((o,i)=>o.matrixWorld.clone().multiply(inv[i]).toArray())
}
process.stdout.write(JSON.stringify(poses))
