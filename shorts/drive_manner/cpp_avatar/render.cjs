// Offline three.js preview. Load precisely the GLB that will be handed over.
const { chromium } = require('playwright')
const fs = require('node:fs')
const path = require('node:path')
const validator = require('./.cache/view/node_modules/gltf-validator')
const file='out/minase_v1.glb'
const mode = process.argv[2] || 'final'
async function run(){
  const report = await validator.validateBytes(new Uint8Array(fs.readFileSync(file)))
  fs.writeFileSync('out/validation.json',JSON.stringify(report,null,2))
  const { numErrors, numWarnings, numInfos, messages }=report.issues
  console.log({numErrors,numWarnings,numInfos}, messages.slice(0,4))
  if(numErrors) process.exitCode=1
  if(mode==='validate') return
  const browser = await chromium.launch({args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']})
  try {
    const page = await browser.newPage()
    page.on('pageerror', e=>console.error(e.message))
    const root=path.resolve('.cache/view/node_modules/three')
    await page.route('**/*', async route=>{
      const url = new URL(route.request().url())
      if(url.hostname!=='minase.local') return route.abort()
      const p=url.pathname
      if(p==='/') return route.fulfill({contentType:'text/html',body:'<!doctype html><script type="importmap">{"imports":{"three":"/build/three.module.js"}}</script>'})
      if(p==='/avatar.glb')return route.fulfill({contentType:'model/gltf-binary',path:file})
      if(!/^(\/build\/|\/examples\/jsm\/).*\.js$/.test(p))return route.abort()
      await route.fulfill({contentType:'text/javascript',path:path.join(root,p)})
    })
    await page.goto('http://minase.local/')
    await page.evaluate(async()=>{
      const T=await import('three')
      const {GLTFLoader}=await import('/examples/jsm/loaders/GLTFLoader.js')
      const {scene} = await new GLTFLoader().loadAsync('/avatar.glb')
      const bounds = new T.Box3().setFromObject(scene)
      const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
      renderer.setClearColor(0xffffff)
      window.rotateBones=(pose)=>{
        for(const [name,xyz] of Object.entries(pose)){
          const bone=scene.getObjectByName(name)
          if(!bone?.isBone) throw new Error(name+' is missing')
          bone.rotation.set(...xyz.map(d=>Math.PI*d/180))
        }
        scene.updateMatrixWorld(true)
      }
      const meshes=[]
      scene.traverse(o=>{if(o.isSkinnedMesh)meshes.push(o)})
      const point=new T.Vector3()
      let maxDeviation=0
      for(const o of meshes) {
        const pos=o.geometry.getAttribute('position')
        for(let i=0;i<pos.count;i++){
          point.fromBufferAttribute(pos,i)
          maxDeviation=Math.max(maxDeviation,o.getVertexPosition(i,new T.Vector3()).distanceTo(point))
        }
      }
      if(!meshes.length || !Number.isFinite(maxDeviation) || maxDeviation>1e-6) throw new Error('Skin bind check failed')
      window.restError=maxDeviation
      window.bounds=[bounds.min.toArray(),bounds.max.toArray()]
      window.draw=(angle,w,h,px,rise,centerZ=0,tilt=0)=>{
        const unit=1.68/1006
        const height=px*unit, width=height*w/h
        const camera = new T.OrthographicCamera(-width/2,width/2,height/2,-height/2,.03,12)
        const t=angle*Math.PI/180
        const focus=new T.Vector3(0,(1014.7375-rise)*unit,centerZ*unit)
        camera.position.set(-4*Math.sin(t),4*Math.sin(tilt),4*Math.cos(t)).add(focus)
        camera.lookAt(focus)
        renderer.setSize(w,h)
        renderer.render(scene,camera)
        return renderer.domElement.toDataURL('image/png').split(',')[1]
      }
    })
    console.log('metres',await page.evaluate(()=>window.bounds))
    console.log('max rest pose error',await page.evaluate(()=>window.restError))
    if(mode==='test'){
      await page.evaluate(()=>window.rotateBones({
        head:[2,18,3],neck:[0,4,0],HairNape:[0,-12,-3],HairMid:[0,-6,0],
        rightUpperArm:[-16,0,-29],rightLowerArm:[-60,0,4],rightHand:[0,0,-8],rightIndexProximal:[12,0,5],
        leftUpperArm:[-5,0,19],leftLowerArm:[-20,0,4],leftHand:[5,0,2],
        rightUpperLeg:[-4,0,0],rightLowerLeg:[7,0,0]
      }))
      for(const [n,a] of [['front',0],['angle',45],['rear',-145]]){
        const data=await page.evaluate(theta=>window.draw(theta,1010,1040,724,353,0,.035),a)
        fs.writeFileSync('.tmp/posed_'+n+'.png',Buffer.from(data,'base64'))
      }
      return
    }
    if(mode==='extra'){
      for(const [n,a,y,t] of [['crown',15,77,.71],['reverse',137,188,.02],['low',-38,126,-.27]]){
        const data=await page.evaluate(([theta,y,t])=>window.draw(theta,750,720,266,y,0,t),[a,y,t])
        fs.writeFileSync('.tmp/'+n+'.png',Buffer.from(data,'base64'))
      }
      return
    }
    const angles=[['front',0],['three_quarter',-38],['side',-90],['back',180]]
    for(const [name,theta] of angles){
      let dims
      switch(mode){
        case 'face':dims=[880,900,207,100,-1];break
        case 'body':dims=[900,1100,460,348,-3];break
        case 'boot':dims=[750,680,218,919,12];break
        case 'quick':dims=[540,1350,1032,512,0,.055];break
        default:dims=[1080,2700,1032,512,0,.055]
      }
      const buf = await page.evaluate(args=>window.draw(...args),[theta,...dims])
      fs.writeFileSync((mode==='final'?'out/':'.tmp/')+name+'.png',Buffer.from(buf,'base64'))
    }
    if(mode==='final'){
      const buf=await page.evaluate(()=>window.draw(-23,1680,1820,259,122,4,.018))
      fs.writeFileSync('out/portrait.png',Buffer.from(buf,'base64'))
    }
  } finally {await browser.close()}
}
run().catch(e=>{console.error(e); process.exitCode=1})
