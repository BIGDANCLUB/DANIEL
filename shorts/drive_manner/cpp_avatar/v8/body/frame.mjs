import {registerHooks} from 'node:module'
import fs from 'node:fs'
registerHooks({resolve(name,context,next){
 if(name==='three')return {shortCircuit:true,url:new URL('../../staff/.cache/node_modules/three/build/three.module.js',import.meta.url).href}
 if(name.startsWith('three/'))return {shortCircuit:true,url:new URL('../../staff/.cache/node_modules/'+name,import.meta.url).href}
 return next(name,context)
}})
const T=await import('three')
const {dress}=await import('./pose.mjs')
const {bones,spec,take}=JSON.parse(fs.readFileSync(0,'utf8'))
const root=new T.Group()
const bones3=bones.map(n=>{const o=new T.Bone();o.name=n.name;o.position.fromArray(n.translation);return o})
bones.forEach((n,i)=>{for(const j of n.children??[])bones3[i].add(bones3[j])})
root.add(bones3[0]);root.updateMatrixWorld(true)
const inv=bones3.map(o=>o.matrixWorld.clone().invert())
const poses={}
for(const k of ['drive','chair','rest','raise','bend','open','fist']){
 dress(root,spec,take,k)
 poses[k]=bones3.map((o,i)=>o.matrixWorld.clone().multiply(inv[i]).toArray())
}
process.stdout.write(JSON.stringify(poses))
