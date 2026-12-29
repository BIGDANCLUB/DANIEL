/* Probe the finished GLB at half-pixel camera offsets, in the same studio.
   Keep the three samples in memory. No frames are written. */
import * as T from 'three'
import {stage, load} from '../look/studio.mjs'

export async function sample({file='/cpp_avatar/v8/body/body.glb',scales=[375,750]}) {
  const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
  r.shadowMap.enabled=true
  r.shadowMap.type=T.VSMShadowMap
  const scene=new T.Scene()
  stage(scene)
  const {S}=await load(r,file)
  scene.add(S)
  const tests=[]
  try {
    for(const scale of scales) {
      const w=2*Math.round(scale*.30),h=2*Math.round(scale*.58)
      r.setSize(w,h)
      const cam=new T.OrthographicCamera(-w/(2*scale),w/(2*scale),h/(2*scale),-h/(2*scale),.05,20)
      function frame(x,y) {
        cam.position.set(x/scale,.90+y/scale,3)
        r.render(scene,cam)
        const p=new Uint8Array(w*h*4),gl=r.getContext()
        gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,p)
        return p
      }
      const begin=frame(0,0)
      // Neither model nor lighting moves during a sample.
      r.shadowMap.autoUpdate=false
      for(const [axis,dx,dy] of [['x',1,0],['y',0,1]]) {
        const half=frame(dx*.5,dy*.5),end=frame(dx,dy)
        for(const [name,side,low,high] of [['Knit',.061,1.114,1.262],['Skirt',.111,.501,.93]]) {
          const residual=[]
          let sum=0
          for(let y=0;y<h;y++) {
            const height=.90+(y+.5-h/2)/scale
            if(height<low||height>high) continue
            for(let x=0;x<w;x++){
              if(Math.abs((x+.5-w/2)/scale)>side) continue
              let diff=0
              for(let c=0;c<3;c++){
                const i=(x+w*y)*4+c
                diff+=Math.abs(half[i]-(begin[i]+end[i])*.5)/3
              }
              residual.push(diff)
              sum+=diff
            }
          }
          residual.sort((a,b)=>a-b)
          const p=k=>+residual[Math.floor(residual.length*k)].toFixed(3)
          tests.push({scale,axis,name,pixels:residual.length,mean:+(sum/residual.length).toFixed(3),p95:p(.95),p99:p(.99)})
        }
      }
    }
    return {motion:{method:'T pose, front orthographic, px/m. Absolute RGB difference (8 bit) between the half-pixel render and the mean of its two endpoint renders, averaged over channels.',tests}}
  } finally {r.dispose()}
}
