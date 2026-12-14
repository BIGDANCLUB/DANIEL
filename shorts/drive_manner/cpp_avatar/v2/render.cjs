// Run from cpp_avatar. Both versions use the same orthographic camera.
const { chromium } = require('playwright')
const fs = require('node:fs'), path = require('node:path')
const validator=require('../.cache/v2/node_modules/gltf-validator')
const mode=process.argv[2]||'final'
const vrm=['vrm','motion','move'].includes(mode), final=mode==='final'
const full=[['front',0],['three_quarter',-38],['side',-90],['back',180]]
const face=[['front',0],['oblique',-32],['side',-90],['back',180]]
const dataDir='out/v2'
const writeJSON=(f,r)=>fs.writeFileSync(dataDir+'/'+f+'.json',JSON.stringify(r,null,2))
async function run(){
  const file='out/minase_v2.'+(vrm?'vrm':'glb')
  const report = await validator.validateBytes(new Uint8Array(fs.readFileSync(file)))
  writeJSON(vrm?'validator_vrm':'validator_glb',report)
  const {numErrors,numWarnings,numInfos,messages}=report.issues
  console.log({numErrors,numWarnings,numInfos},messages.slice(0,3))
  if(numErrors||numWarnings)throw Error('Validation failed')
  if(mode==='validate')return
  const browser=await chromium.launch({args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader','--disable-dev-shm-usage']})
  try {
    const page=await browser.newPage()
    page.on('pageerror',e=>console.error(e.message))
    page.on('console',m=>{if(m.type()==='error'||(m.type()==='warning'&&!m.text().includes('GPU stall')))console.log(m.text().slice(0,200))})
    const root=path.resolve('.cache/v2/node_modules')
    await page.route('**/*',async route=>{
      const url=new URL(route.request().url())
      if(url.hostname!=='minase.local')return route.abort()
      const p=url.pathname
      if(p==='/')return route.fulfill({contentType:'text/html',body:'<!doctype html><script type="importmap">{"imports":{"three":"/build/three.module.js"}}</script>'})
      if(p==='/v1.glb'||p==='/v2.glb')return route.fulfill({contentType:'model/gltf-binary',path:p==='/v1.glb'?'out/minase_v1.glb':file})
      if(p==='/vrm.js')return route.fulfill({contentType:'text/javascript',path:path.join(root,'@pixiv/three-vrm/lib/three-vrm.module.js')})
      if(!/^(\/build\/|\/examples\/jsm\/).*\.js$/.test(p))return route.abort()
      return route.fulfill({contentType:'text/javascript',path:path.join(root,'three',p)})
    })
    await page.goto('http://minase.local/')
    await page.evaluate(async withVRM=>{
      const T=await import('three')
      const {GLTFLoader}=await import('/examples/jsm/loaders/GLTFLoader.js')
      const loader=new GLTFLoader()
      if(withVRM){
        const {VRMLoaderPlugin}=await import('/vrm.js')
        loader.register(parser=>new VRMLoaderPlugin(parser))
      }
      const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
      renderer.setClearColor(0xffffff)
      let scene,model,meshes=[]
      window.loadAvatar=async ver=>{
        const gltf=await loader.loadAsync('/'+ver+'.glb')
        scene=gltf.scene
        model=gltf.userData.vrm
        scene.updateMatrixWorld(true)
        if(withVRM&&!model)throw Error('VRM loader failed')
        meshes=[]
        scene.traverse(o=>{if(o.isSkinnedMesh)meshes.push(o)})
        const point=new T.Vector3(),actual=new T.Vector3()
        let maxDeviation=0
        const bounds=new T.Box3()
        for (const o of meshes){
          const pos=o.geometry.getAttribute('position')
          for(let i=0;i<pos.count;i++){
            point.fromBufferAttribute(pos,i)
            o.getVertexPosition(i,actual)
            bounds.expandByPoint(actual)
            maxDeviation=Math.max(maxDeviation,actual.distanceTo(point))
          }
        }
        if(!meshes.length||!Number.isFinite(maxDeviation)||maxDeviation>1e-6)throw Error('Skin bind check failed')
        const triangles=meshes.reduce((n,m)=>n+m.geometry.index.count/3,0)
        const contours=meshes.filter(m=>m.material.name==='Contour').reduce((n,m)=>n+m.geometry.index.count/3,0)
        const info={maxDeviation,dimensions:bounds.getSize(new T.Vector3()).toArray(),draws:meshes.length,
          triangles,contours,joints:meshes[0].skeleton.bones.length}
        if(model){
          const h=model.humanoid
          info.version=model.meta.metaVersion
          info.humanoidBones=Object.keys(h.humanBones)
          info.expressions=Object.keys(model.expressionManager.expressionMap)
          info.springs=model.springBoneManager?.joints.size||0
          if(info.version!=='1'||info.expressions.length!==17||info.humanoidBones.length!==52||info.springs!==21)
            throw Error('VRM metadata or bindings missing')
          model.update(0)
          for(const side of ['left','right']){
            const points=['UpperArm','LowerArm','Hand'].map(n=>h.getRawBoneNode(side+n).getWorldPosition(new T.Vector3()))
            if(points.some(p=>Math.abs(p.y-points[0].y)>.002))throw Error('Arm alignment')
          }
        }
        return info
      }
      window.setPose=(rotations)=>{
        for(const [name,xyz] of Object.entries(rotations)){
          const bone=model?model.humanoid.getNormalizedBoneNode(name):scene.getObjectByName(name)
          if(!bone?.isBone&&!model)throw Error(name+' missing')
          bone.rotation.set(...xyz.map(d=>Math.PI*d/180))
        }
        scene.updateMatrixWorld(true)
        if(model)for(let i=0;i<90;i++){
          model.update(1/60)
          scene.updateMatrixWorld(true)
        }
      }
      window.setExpression=values=>{
        if(model){
          const manager=model.expressionManager
          manager.resetValues()
          for(const [name,value] of Object.entries(values))manager.setValue(name,value)
          model.update(1/60)
        }else {
          for(const mesh of meshes)if(mesh.morphTargetInfluences){
            for(const [key,index] of Object.entries(mesh.morphTargetDictionary)){
              mesh.morphTargetInfluences[index]=values[key]??(key.startsWith('blink')&&values.blink||0)
            }
          }
        }
      }
      // Exercise the loaded VRM in memory. No animation clips are baked in.
      window.verifyMotion=()=>{
        const manager=model.expressionManager
        const presets={}
        for(const name of Object.keys(manager.expressionMap)){
          window.setExpression({[name]:1})
          const active=meshes.filter(m=>m.morphTargetInfluences?.some(w=>w>.9))
          if(active.length===0)throw Error('Unbound expression '+name)
          presets[name]=active.length
        }
        window.setExpression({})
        const frames=240, peak={},zero=new T.Quaternion()
        const bone=key=>model.humanoid.getNormalizedBoneNode(key)
        const p=new T.Vector3()
        let samples=0
        for(let i=0;i<frames;i++){
          const u=2*Math.PI*i/frames, turn=Math.sin(2*u), gait=Math.sin(4*u)
          bone('head').rotation.set(.132*Math.sin(3*u),.4*turn,.086*turn)
          bone('neck').rotation.y=.085*turn
          bone('upperChest').rotation.set(.06*gait,-.094*gait,.023*turn)
          bone('leftUpperLeg').rotation.x=-.361*gait
          bone('rightUpperLeg').rotation.x=.361*gait
          bone('rightLowerLeg').rotation.x=.19*Math.max(gait,0)
          bone('leftLowerLeg').rotation.x=-.19*Math.min(gait,0)
          manager.setValue('blink',Math.pow(Math.max(0,Math.cos(3*u)),42))
          manager.setValue('aa',.6*Math.abs(Math.sin(8*u)))
          model.update(1/60)
          scene.updateMatrixWorld(true)
          for(const j of model.springBoneManager.joints){
            const a=j.bone.quaternion.angleTo(zero)*180/Math.PI
            if(!Number.isFinite(a))throw Error('Spring rotation is not finite')
            peak[j.bone.name]=Math.max(peak[j.bone.name]||0,a)
          }
          // Evaluate deformed vertices from every primitive at regular intervals.
          if(i%15===0)for(const m of meshes){
            const count=m.geometry.attributes.position.count
            for(let k=0;k<count;k+=Math.max(1,Math.floor(count/125))){
              m.getVertexPosition(k,p)
              if(!Number.isFinite(p.lengthSq())||p.lengthSq()>6.25)throw Error('Invalid deformation: '+m.name)
              samples++
            }
          }
        }
        for(const name of ['HairNape','rightPendant','leftPendant','Skirt0','Skirt4']){
          if(!(peak[name]>.04))throw Error('Unresponsive spring '+name)
        }
        for(const k in peak)peak[k]=+peak[k].toFixed(3)
        return {frames,fps:60,samples,activePrimitivesPerPreset:presets,peakSpringDegrees:peak}
      }
      window.draw=(angle,w,h,px,rise,centerZ=0,tilt=0)=>{
        const unit=1.68/1006, height=px*unit, width=height*w/h
        const camera = new T.OrthographicCamera(-width/2,width/2,height/2,-height/2,.03,12)
        const t=angle*Math.PI/180
        const focus=new T.Vector3(0,(1014.7375-rise)*unit,centerZ*unit)
        camera.position.set(-4*Math.sin(t),4*Math.sin(tilt),4*Math.cos(t)).add(focus)
        camera.lookAt(focus)
        renderer.setSize(w,h)
        renderer.render(scene,camera)
        return renderer.domElement.toDataURL('image/png').split(',')[1]
      }
    },vrm)
    const shot=async (name,...args)=>{
      const data=await page.evaluate(args=>window.draw(...args),args)
      fs.writeFileSync(name+'.png',Buffer.from(data,'base64'))
    }
    const setExpr=values=>page.evaluate(v=>window.setExpression(v),values)
    const pose=values=>page.evaluate(v=>window.setPose(v),values)
    const load=async ver=>{const info=await page.evaluate(v=>window.loadAvatar(v),ver);console.log(ver,info.draws,'draws,',info.dimensions,'metres,',info.springs||0,'spring joints');return info}
    const folder='.tmp/v2/'
    if(final){
      await load('v1')
      for(const [key,a] of full)await shot('.tmp/v1/full_'+key,a,1080,2700,1032,512,0,.038)
      for(const [key,a] of face)await shot('.tmp/v1/face_'+key,a,1080,1200,200,100,0)
    }
    const info=await load('v2')
    if(final)writeJSON('test_glb',info)
    if(mode==='face'||final){
      for(const [key,a] of face)await shot((final?dataDir+'/face_':folder)+key,a,1080,1200,200,100,0)
    }
    if(mode==='around'){
      for(const [i,a] of [-14,-29,-42,-52,-64,-76,78,60,42,21].entries())await shot(folder+'head'+i,a,680,700,160,96,0,.02)
      for(const [i,a] of [-36,-61,-90,56,22].entries()){
         await setExpr({happy:.72,blink:1,aa:.84})
         await shot(folder+'talk'+i,a,680,700,160,96,0,0)
      }
    }
    if(mode==='move'){
      await pose({leftUpperArm:[0,0,-79],rightUpperArm:[0,0,79],leftLowerArm:[0,0,7],rightLowerArm:[0,0,-7]})
      for(const [i,a] of [0,11,18,26].entries()){
        await pose({leftUpperLeg:[-a,0,0],rightUpperLeg:[a*.73,0,0],rightLowerLeg:[13,0,0],head:[-.15*a,-a,0]})
        for(const [j,t] of [[0,-81],[1,0],[2,-29]])await shot(folder+'walk'+i+j,t,560,1250,1032,512,0)
      }
      return
    }
    if(mode==='motion'){
      await pose({leftUpperArm:[0,0,-79],rightUpperArm:[0,0,79],leftLowerArm:[0,0,7],rightLowerArm:[0,0,-7]})
      for(const [i,ang] of [[16,-20,6],[-15,28,10],[0,36,-8],[-5,-34,12]].entries()){
        await pose({head:ang})
        for(const [j,a] of [-38,-91,-156,12].entries())await shot(folder+'m'+i+j,a,680,810,491,234,0)
      }
      return
    }
    if(mode==='body'){
      for(const [key,a] of full)await shot(folder+'body_'+key,a,960,1160,464,288,-10)
    }
    if(mode==='angles'){
      for(const [key,a,t] of [['high',22,.61],['low',-28,-.25],['reverse',120,0],['other',64,0],['crown',4,1.34]])await shot(folder+key,a,840,840,230,105,0,t)
    }
    if(mode==='quick'||final){
      const d=final?[1080,2700]:[540,1350]
      for(const [key,a] of full)await shot((final?dataDir+'/':folder+'full_')+key,a,...d,1032,512,0,.038)
      if(final)await shot(dataDir+'/portrait',-24,1750,1960,252,119,3,.014)
    }
    if(vrm){
      await shot(dataDir+'/vrm_tpose',0,1860,2100,1032,512,0,.025)
      await pose({leftUpperArm:[0,0,-79],rightUpperArm:[0,0,79],leftLowerArm:[0,0,7],rightLowerArm:[0,0,-7]})
      await shot(dataDir+'/vrm_relaxed',0,960,2100,1032,512,0,.025)
      await pose({head:[-3,-23,1],leftUpperLeg:[-21,0,0],rightUpperLeg:[14,0,0],rightLowerLeg:[13,0,0]})
      await shot(dataDir+'/vrm_step',-57,1180,2100,1032,512,0,.025)
      const greeting={
        neck:[0,-2,2],head:[-4,-6,4],leftUpperLeg:[0,0,0],rightUpperLeg:[0,0,0],rightLowerLeg:[0,0,0],
        rightUpperArm:[0,25,49],rightLowerArm:[-24,0,-142],rightHand:[-90,0,7],
        rightThumbMetacarpal:[0,24,-3],rightThumbProximal:[0,7,0]
      }
      for(const [k,f] of ['Index','Middle','Ring','Little'].entries()){
        greeting['right'+f+'Proximal']=[0,[10,3,-5,-16][k],1]
        greeting['right'+f+'Distal']=[0,0,1]
      }
      await pose(greeting)
      await setExpr({happy:.89,aa:.57,lookLeft:.39})
      await shot(dataDir+'/vrm_pose',-6,1780,1780,455,211,0,.034)
      await pose({neck:[0,0,0],head:[0,0,0],rightHand:[0,0,0],rightUpperArm:[0,0,79],rightLowerArm:[0,0,-7]})
    }
    if(mode==='expression'||vrm||final){
      const values=[{}, {blink:.49},{blink:1},{happy:1},{angry:1},{sad:1},{surprised:1},{relaxed:1},{aa:1},{ih:1},{ou:1},{ee:1},{oh:1},{lookLeft:1},{lookDown:1},{lookUp:1},{blinkLeft:1,happy:.42},{lookRight:1,aa:.6}]
      for (const [i,value] of values.entries()){
        await setExpr(value)
        await shot(folder+(vrm?'vrm':'glb')+i,0,480,516,130,105,0)
      }
    }
    if(vrm){
      info.motion=await page.evaluate(()=>window.verifyMotion())
      console.log(info.motion.frames,'frames checked,',info.motion.samples,'vertex samples')
      writeJSON('test_vrm',info)
    }
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
