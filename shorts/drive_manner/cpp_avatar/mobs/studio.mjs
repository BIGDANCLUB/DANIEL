import * as T from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { VRMLoaderPlugin } from '@pixiv/three-vrm'
import { illuminate } from '../v4/light.mjs'

const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,alpha:true})
const scene=new T.Scene(),sun=new T.DirectionalLight(),hemi=new T.HemisphereLight()
scene.add(sun,sun.target,hemi)
const cast={}
const unit=1.72/1218,rad=Math.PI/180
const loader=new GLTFLoader().register(p=>new VRMLoaderPlugin(p))
export async function load(i){
 const asset=await loader.loadAsync(new URL('./out/mob'+i+'_v1.vrm',import.meta.url).href)
 const vrm=asset.userData.vrm
 const actor=asset.scene
 vrm.update(0)
 actor.traverse(o=>{if(!o.isMesh)return;o.frustumCulled=false;for(const m of [o.material].flat())m.toneMapped=false})
 scene.add(actor)
 cast[i]={actor,asset,vrm}
}
function draw(i,{w=470,h=510,yaw=0,pitch=0,x=0,y=118,z=0,span=237,face={},bg=0xeeeae3,light='day'}={}){
 for(const m of Object.values(cast))m.actor.visible=false
 const {actor,vrm}=cast[i]
 actor.visible=true
 illuminate(sun,hemi,light)
 vrm.expressionManager.resetValues()
 for(const [k,v] of Object.entries(face))vrm.expressionManager.setValue(k,v)
 vrm.expressionManager.update()
 const center=new T.Vector3(x,1234-y,z).multiplyScalar(unit)
 const size=span*unit*.5,ar=w/h
 const camera=new T.OrthographicCamera(-size*ar,size*ar,size,-size,.008,30)
 camera.position.setFromSphericalCoords(1.8,(90-pitch)*rad,-yaw*rad).add(center)
 camera.lookAt(center)
 if(renderer.domElement.width!==w||renderer.domElement.height!==h)renderer.setSize(w,h,false)
 renderer.setClearColor(bg??0,bg===null?0:1)
 renderer.render(scene,camera)
 if(renderer.getContext().isContextLost()) throw Error('WebGL context lost')
 return renderer.domElement
}
export function photo(i,o){return draw(i,o).toDataURL('image/png')}
