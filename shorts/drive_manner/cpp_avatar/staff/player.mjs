// Standalone VRM 1.0 take player for @pixiv/three-vrm.
// Pass the result of GLTFLoader.loadAsync with VRMLoaderPlugin installed.
// Use player.seek('Bow', seconds) instead of calling vrm.update() a second time.
import * as T from 'three'
export function staffPlayer(gltf) {
  const vrm=gltf.userData.vrm
  const data=gltf.parser.json.extras?.staffPerformance
  if(!data||!vrm)throw Error('Load staff_v1.vrm using VRMLoaderPlugin')
  const {humanoid,expressionManager:em}=vrm
  const spring=[...vrm.springBoneManager.joints].map(j=>j.bone)
  const q=new T.Quaternion(),r=new T.Quaternion()
  const tracks={}
  for(const [key,take] of Object.entries(data.takes)){
    tracks[key]=take.tracks.map(([name,a])=>{
      const expression=name[0]==='$',root=name[0]==='@'
      const node=name==='@plate'?vrm.scene.getObjectByName('ServingPlate'):root?humanoid.getNormalizedBoneNode('hips'):expression?null:
          (humanoid.getNormalizedBoneNode(name)||vrm.scene.getObjectByName(name))
      if(!expression&&!node)throw Error(name+' missing')
      return {name:expression?name.slice(1):name,node,expression,root,a}
    })
  }
  return {takes:data.takes, fps:data.fps,
    seek(key,seconds){
      const t=data.takes[key]
      if(!t)throw Error('Unknown take '+key)
      const k=Math.max(0,Math.min(t.frames,data.fps*seconds)),i=Math.floor(k),j=Math.ceil(k),f=k-i
      em.resetValues()
      humanoid.resetNormalizedPose()
      const passive=[]
      for(const {name,node,expression,root,a} of tracks[key]){
        if(expression){
          em.setValue(name,a.length===1?a[0]:a[i]*(1-f)+a[j]*f)
        }else if(root){
          const l=a.length===3?0:3*i,m=a.length===3?0:3*j
          node.position.set(...[0,1,2].map(n=>a[l+n]*(1-f)+a[m+n]*f))
        }else{
          q.fromArray(a,a.length===4?0:4*i).slerp(r.fromArray(a,a.length===4?0:4*j),f)
          if(spring.includes(node))passive.push([node,q.clone()])
          else node.quaternion.copy(q)
        }
      }
      // The clips already contain the secondary motion. Do not simulate the
      // ribbons over the recorded rotations. The ordinary VRM springs are still
      // available for external live animation.
      vrm.update(0)
      for(const b of spring){b.quaternion.identity();b.updateMatrix()}
      for(const [b,quat] of passive){b.quaternion.copy(quat);b.updateMatrix()}
      vrm.scene.updateMatrixWorld(true)
    },
    release(){
      humanoid.resetNormalizedPose()
      em.resetValues()
      vrm.update(0)
      vrm.springBoneManager.reset()
      vrm.scene.updateMatrixWorld(true)
    }
  }
}
