// キララの抱っこ。毎コマ：元の演技 → 胴をおさえる → 子の位置 → 左腕 → 右手。
import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {VRMLoaderPlugin} from '@pixiv/three-vrm'
import {galmomPlayer} from '../cpp_avatar/galmom/player.mjs'
import {reach} from '../dm006/film/props.mjs'
import {loadChild} from './child.mjs'
export const HOLD={x:.158,y:-.288,z:.216,yaw:-2.70,lean:.12,roll:-.06,wrist:[.128,-.318,.244],pole:[1,-.55,-.25],hand:[-.97,.06,.20],thumb:[.12,.25,1]}
export async function kiraraWithChild(){
  const g=await new GLTFLoader().register(p=>new VRMLoaderPlugin(p)).loadAsync(new URL('../cpp_avatar/galmom/out/galmom_v1.vrm',import.meta.url).href)
  const player=galmomPlayer(g),root=g.scene,child=await loadChild(),bone=k=>root.getObjectByName(k)
  root.traverse(o=>{if(!o.isMesh)return;o.castShadow=true;o.frustumCulled=false;for(const m of [o.material].flat())m.toneMapped=false})
  const group=new T.Group();group.name='KiraraHug';group.add(root,child.root)
  const v=new T.Vector3(),q=new T.Quaternion(),e=new T.Euler()
  // o: {take,t,face,torso:[x,y,z],head:[x,y,z],neck:[..],right:'back'|'take', sob,kick,grip,startle}
  function pose(o){
    player.seek(o.take??'Rant',o.t??0,o.face??{})
    for(const k of ['hips','spine','chest','upperChest']) bone(k).rotation.set(0,0,0)
    bone('hips').position.set(0,bone('hips').position.y,.014)
    const tr=o.torso??[0,0,0];bone('spine').rotation.set(-.05+tr[0]*.6,tr[1]*.5,.035+tr[2]*.6);bone('chest').rotation.set(-.03+tr[0]*.4,tr[1]*.5,tr[2]*.4)
    if(o.head){bone('head').rotation.set(...o.head);bone('neck').rotation.set(...(o.neck??[0,0,0]))}
    group.updateMatrixWorld(true)
    // the hold follows the ribcage
    const c=bone('upperChest'),P=(x,y,z)=>group.worldToLocal(c.localToWorld(v.set(x,y,z))).clone()
    child.root.position.copy(P(HOLD.x,HOLD.y,HOLD.z))
    group.getWorldQuaternion(q).invert().multiply(c.getWorldQuaternion(new T.Quaternion()))
    child.root.quaternion.copy(q).multiply(new T.Quaternion().setFromEuler(e.set(HOLD.lean,HOLD.yaw,HOLD.roll,'YXZ')))
    child.pose(o.seconds??0,o)
    reach(root,group,'left',P(...HOLD.wrist).toArray(),HOLD.pole,HOLD.hand,HOLD.thumb,.42)
    if((o.right??'back')==='back') reach(root,group,'right',P(...(o.backAt??[.075,-.150,.345])).toArray(),[-1,-.7,.1],[.96,.10,-.05],[.05,1,.02],.30)
    if(o.right==='open'){ // 手のひらを上に、前へ広げて訴える。顔の前は通らない
      const w=.5-.5*Math.cos((o.beat??0)*Math.PI*2),up=o.high??0
      reach(root,group,'right',P(-.215-.055*w,-.185+.13*w+.10*up,.275+.045*w).toArray(),[-1,-.75,-.25],[-.42+.12*w,.42+.30*up,.85],[-1,.30,.12],.16+.12*w)
    }
    group.updateMatrixWorld(true)
  }
  return {group,root,player,child,bone,pose}
}
