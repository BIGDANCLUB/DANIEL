// The carried child. Root origin = under the bottom, +Z towards the mother.
import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
export async function loadChild(){
  const root=(await new GLTFLoader().loadAsync(new URL('./out/child.glb',import.meta.url).href)).scene.getObjectByName('Child')
  const ink=new T.MeshBasicMaterial({color:0x5a3a34,side:T.BackSide,toneMapped:false})
  ink.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <begin_vertex>','vec3 transformed=position+normal*.0011;')}
  const list=[];root.traverse(o=>{if(o.isMesh)list.push(o)})
  for(const o of list){
    o.material=new T.MeshBasicMaterial({vertexColors:true,toneMapped:false});o.castShadow=true;o.frustumCulled=false
    const l=new T.Mesh(o.geometry,ink);l.name=o.name+'Ink';l.frustumCulled=false;o.parent.add(l);l.position.copy(o.position)
  }
  const j=k=>root.getObjectByName(k),q=Object.fromEntries(['Torso','HeadJoint','HandLJoint','HandRJoint','KneeL','KneeR'].map(k=>[k,j(k)]))
  // sob 0..1 = strength of the shoulder heave, kick 0..1 = heels, grip 0..1
  function pose(t,{sob=0,kick=0,grip=0,startle=0}={}){
    const b=Math.sin(t*11.3)*.6+Math.sin(t*6.1+1)*.4, h=Math.max(0,Math.sin(t*5.2))**3
    q.Torso.scale.set(1+.010*sob*b,1+.014*sob*(b+h),1+.017*sob*b)
    q.HeadJoint.rotation.set(.05*sob*b+.05*sob*h-.10*startle,.035*sob*Math.sin(t*3.1),.03*sob*Math.sin(t*4.3))
    q.HeadJoint.position.y=.262+.0045*sob*(b+h)+.006*startle
    for(const [k,s] of [['KneeL',0],['KneeR',Math.PI]]) q[k].rotation.set(-.02*sob*b+kick*(-.20+.36*Math.sin(t*15+s)),0,0)
    for(const k of ['HandLJoint','HandRJoint']) q[k].scale.setScalar(1-.05*grip*(.5+.5*Math.sin(t*7)))
  }
  pose(0);return {root,pose,joints:q}
}
