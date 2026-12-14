// Drop-in module for the two existing draft2 staff shots. Keep the synchronous
// barista() interface by awaiting the model once, during module evaluation.
import {Group} from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {VRMLoaderPlugin} from '@pixiv/three-vrm'
import {staffPlayer} from '/cpp_avatar/staff/player.mjs'

const asset=await new GLTFLoader().register(p=>new VRMLoaderPlugin(p))
  .loadAsync('/cpp_avatar/staff/out/staff_v1.vrm')

export function barista(){
  const player=staffPlayer(asset)
  const body=new Group()
  const model=asset.scene
  body.add(model)
  const em=asset.userData.vrm.expressionManager
  body.traverse(o=>{
    if(o.isMesh){o.frustumCulled=false;o.material.toneMapped=false}
  })
  body.act=(_absoluteTime,seconds,cut,mouth,blink)=>{
    // The cut changes to the car while the first line is still being spoken.
    player.seek(cut===15?'Window':cut===21?'No':'Stand',seconds)
    // Keep the palm and the face in shot on the original vertical camera.
    model.position.set(0,0,0)
    model.rotation.y=0
    if(cut===15){
      model.position.set(.121,0,-.113)
      model.rotation.y=.66
      const {humanoid}=asset.userData.vrm
      humanoid.getNormalizedBoneNode('neck').rotateY(-.24)
      humanoid.getNormalizedBoneNode('head').rotateY(-.39)
      humanoid.update()
    }
    body.updateMatrixWorld(true)
    if(mouth){
      for(const k of ['aa','ih','ou','ee','oh'])em.setValue(k,mouth[k]??0)
      em.setValue('press',0)
    }
    if(Number.isFinite(blink)){
      em.setValue('blinkLeft',0)
      em.setValue('blinkRight',0)
      em.setValue('blink',blink)
    }
    em.update()
  }
  player.seek('Stand',0)
  return body
}
