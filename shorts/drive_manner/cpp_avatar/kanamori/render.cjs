// Run this from kanamori/. Render the exported assets in an isolated local page.
const { chromium } = require('playwright')
const fs = require('node:fs'), path = require('node:path')
const validator=require('./.cache/v2/node_modules/gltf-validator')
const mode=process.argv[2]||'final'
const vrm=['vrm','motion','vrmfit','pair','proof'].includes(mode), final=mode==='final'
const full=[['front',0],['three_quarter',-38],['side',-90],['back',180]]
const face=[['front',0],['oblique',-32],['side',-90],['back',180]]
const dataDir='out'
const writeJSON=(f,r)=>fs.writeFileSync(dataDir+'/'+f+'.json',JSON.stringify(r,null,2))
async function run(){
  const file='out/kanamori_v1.'+(vrm?'vrm':'glb')
  const report = await validator.validateBytes(new Uint8Array(fs.readFileSync(file)))
  writeJSON(vrm?'validator_vrm':'validator_glb',report)
  const {numErrors,numWarnings,numInfos,messages}=report.issues
  console.log({numErrors,numWarnings,numInfos},messages.filter(m=>m.severity<2).slice(0,3))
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
      if(url.hostname!=='studio.local')return route.abort()
      const p=url.pathname
      if(p==='/')return route.fulfill({contentType:'text/html',body:'<!doctype html><script type="importmap">{"imports":{"three":"/build/three.module.js"}}</script>'})
      if(p==='/minase.glb'||p==='/kanamori.glb')return route.fulfill({contentType:'model/gltf-binary',path:p==='/minase.glb'?'../out/minase_v2.vrm':file})
      if(p==='/vrm.js')return route.fulfill({contentType:'text/javascript',path:path.join(root,'@pixiv/three-vrm/lib/three-vrm.module.js')})
      if(!/^(\/build\/|\/examples\/jsm\/).*\.js$/.test(p))return route.abort()
      return route.fulfill({contentType:'text/javascript',path:path.join(root,'three',p)})
    })
    await page.goto('http://studio.local/')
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
      window.T=T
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
        const info={maxDeviation,vertices:meshes.reduce((n,m)=>n+m.geometry.attributes.position.count,0),dimensions:bounds.getSize(new T.Vector3()).toArray(),draws:meshes.length,
          triangles,contours,joints:meshes[0].skeleton.bones.length}
        if(model){
          const h=model.humanoid
          info.version=model.meta.metaVersion
          info.humanoidBones=Object.keys(h.humanBones)
          info.expressions=Object.keys(model.expressionManager.expressionMap)
          info.springs=model.springBoneManager?.joints.size||0
          if(info.version!=='1'||info.expressions.length!==17||info.humanoidBones.length!==52||(ver==="kanamori" && info.springs!==3))
            throw Error('VRM metadata or bindings missing')
          model.update(0)
          for(const side of ['left','right']){
            const points=['UpperArm','LowerArm','Hand'].map(n=>h.getRawBoneNode(side+n).getWorldPosition(new T.Vector3()))
            if(points.some(p=>Math.abs(p.y-points[0].y)>.002))throw Error('Arm alignment')
          }
        }
        for(const m of meshes)m.frustumCulled=false
        window.ctx={T,scene,model,meshes}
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
          bone('hips').rotation.set(0,.055*turn,.036*gait)
          bone('spine').rotation.set(.068*gait,.127*turn,.051*turn)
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
        for(const name of ['CurbChain','LeftVent','RightVent']){
          if(!(peak[name]>.04))throw Error('Unresponsive spring '+name+JSON.stringify(peak))
        }
        for(const k in peak)peak[k]=+peak[k].toFixed(3)
        return {frames,fps:60,samples,activePrimitivesPerPreset:presets,peakSpringDegrees:peak}
      }
      window.draw=(angle,w,h,px,rise,centerZ=0,tilt=0,cx=0)=>{
        const unit=1.8/1224, height=px*unit, width=height*w/h
        const camera = new T.OrthographicCamera(-width/2,width/2,height/2,-height/2,.03,12)
        const t=angle*Math.PI/180
        const focus=new T.Vector3(cx*unit,(1234-rise)*unit,centerZ*unit)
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
    const folder='.tmp/'
    const info=await load('kanamori')
    await page.addScriptTag({path:'poses.js'})
    await page.addScriptTag({path:'fit.js'})
    const arrange=key=>page.evaluate(k=>window.arrange(k),key)
    const fit=key=>page.evaluate(k=>window.checkFit(k),key)
    const keys=['stand','drive','window','one','point','recline','down']
    const values=[{}, {happy:1},{surprised:1},{sad:1},{angry:1},{relaxed:1},{blink:1},{blinkLeft:1},{blinkRight:1},
          {aa:1},{ih:1},{ou:1},{ee:1},{oh:1},{lookLeft:1},{lookRight:1},{lookUp:1},{lookDown:1}]
    if(mode==='fit'||mode==='vrmfit'){
      for(const k of (process.argv[3]||keys.join(',')).split(',')){
        const a=await arrange(k)
        console.log(k,JSON.stringify(Object.fromEntries(Object.entries(await fit(k)).filter(([pair,value])=>value&&!['11-14','17-18'].includes(pair)))),a.inspect||'')
      }
      return
    }
    if(mode==='poses'){
      for (const key of (process.argv[3]||keys.join(',')).split(',')){
        const shotInfo=await arrange(key)
        console.log(key,shotInfo.positions)
        for(const [i,a] of [0,-41,-90,146].entries()){
          const seated=['drive','recline','window'].includes(key)
          const slim=i===2&&!seated
          await shot(folder+key+i,a,slim?570:922,1160,seated?1210:1350,seated?540:613,seated?129:0,.087)
        }
        if(key==='window'){
          for(const [i,a] of [29,48,60,76].entries())await shot(folder+'outward'+i,a,900,995,733,348,38,.08,-142)
        }
        if(['drive','one','point'].includes(key)){
          for(const [i,a,h] of [[0,17,.27],[1,84,.1],[2,-65,-.87],[3,163,.34]]){
            await shot(folder+key+'hand'+i,a,646,630,216,shotInfo.hand[1],shotInfo.hand[2],h,shotInfo.hand[0])
          }
        }
      }
      return
    }
    if(final)writeJSON('test_glb',info)
    if(mode==='face'||final){
      if(final)await shot('.tmp/thumb',-19,512,512,232,117,15)
      for(const [key,a] of face)await shot((final?'out/face_':folder)+key,a,1100,1210,230,111,8)
    }
    if(mode==='angles'){
      for(const [key,a,t] of [['high',22,.61],['low',-28,-.25],['reverse',120,0],['other',64,0],['crown',4,1.34]])await shot(folder+key,a,840,840,266,105,4,t)
    }
    if(mode==='quick'||final){
      for(const [key,a] of full){
        const width=key==='side'?896:2520
        await shot((final?'out/':folder+'full_')+key,a,final?width:Math.round(width*.4),final?2560:1024,1280,622,key==='side'?33:0)
      }
      if(final){
        await shot('out/portrait',-24,1740,1940,355,172,21,.014)
        // The original profile omits the arms. Supply both versions.
        await page.evaluate(()=>{
          for(const m of window.ctx.meshes)if(/^(11|12|13)/.test(m.name))m.visible=false
        })
        await shot('out/side_no_arms',-90,896,2560,1280,622,33)
        await page.evaluate(()=>{for(const m of window.ctx.meshes)m.visible=true})
      }
    }
    if(mode==='feet'){ for(const [i,a] of [[0,0],[1,-35],[2,-90],[3,161]])await shot(folder+'feet'+i,a,920,600,260,1122,34,.192) }
    if(mode==='hands'){ for(const [i,a,h] of [[0,0,0],[1,-37,1.03],[2,-72,-.39],[3,154,-.27]])await shot(folder+'hand'+i,a,860,620,164,270,-8,h,495) }
    if(mode==='body'){
      for(const [key,a] of full)await shot(folder+'body_'+key,a,970,1170,550,435,0)
    }
    if(mode==='expression'||mode==='vrm'||final){
      for(const [i,value] of values.entries()){
        await setExpr(value)
        await shot(folder+(vrm?'vrm':'glb')+i,0,684,667,174,129,10)
      }
      await setExpr({})
    }
    async function pair(){
      await arrange('stand')
      await page.evaluate(()=>{window.kanamori=window.ctx.scene})
      const minase=await load('minase')
      await pose({leftUpperArm:[0,0,-79],rightUpperArm:[0,0,79],leftLowerArm:[0,0,7],rightLowerArm:[0,0,-7]})
      await page.evaluate(()=>{
        const {scene}=window.ctx
        const unit=1.8/1224
        scene.position.x=-284*unit
        window.kanamori.position.x=535*unit
        scene.add(window.kanamori)
        scene.updateMatrixWorld(true)
      })
      await shot('.tmp/lineup',0,2210,2600,1300,613,0)
      const parentMatches=await page.evaluate(()=>window.ctx.model.humanoid.humanBones.hips.node.name==='hips')
      if(!parentMatches)throw Error('Root mismatched')
      writeJSON('height',{kanamoriMetres:info.dimensions[1],minaseMetres:minase.dimensions[1],
        differenceCentimetres:(info.dimensions[1]-minase.dimensions[1])*100,
        camera:'single orthographic camera, same coordinate system, metres'})
    }
    if(mode==='pair'){await pair();return}
    if(mode==='vrm'||mode==='proof'){
      fs.mkdirSync('out/poses',{recursive:true})
      const data={},report={}
      let wheel
      const views={
        stand:[-12,1325,610,0,.016,0],
        drive:[-44,1203,540,110,.048,0],
        window:[51,1190,552,96,.06,-20],
        one:[-19,1320,610,32,.005,-10],
        point:[-28,1332,611,71,.029,-78],
        recline:[-53,1210,545,114,.049,0],
        down:[-19,1328,608,24,-.04,0]
      }
      for(const key of keys){
        const {rotations,expr,inspect,hand,steeringWheel}=await arrange(key)
        if(key==="drive")wheel=steeringWheel
        const [angle,px,y,z,tilt,x]=views[key]
        const dims=mode==='proof'?[655,784]:[1375,1650]
        const prefix=mode==='proof'?'.tmp/proof_':'out/poses/'
        await shot(prefix+key,angle,...dims,px,y,z,tilt,x)
        if(key==='drive')await shot(prefix+'grip',-19,1400,1150,338,359,272,.22)
        if(key==='window')await shot(prefix+'window_close',54,1380,1230,691,332,75,.062,-110)
        if(key==='one'||key==='point'){
          await shot(prefix+key+'_close',key==='one'?-34:-26,1190,1190,key==='one'?174:180,hand[1]+(key==='one'?6:0),hand[2],.19,hand[0]-(key==='one'?0:16))
        }
        const tests=await fit(key)
        const known={},checked={}
        for(const [pair,stat] of Object.entries(tests)){
          if(pair==='11-14'||pair==='17-18')known[pair]=stat
          else checked[pair]=stat
        }
        data[key]={bones:Object.fromEntries(Object.entries(rotations).map(([k,rotation])=>[k,{rotation}])),expressions:expr}
        const count=Object.values(checked).filter(Boolean).length
        report[key]={tested:checked,intersectingPairs:count,layerJoins:known}
        if(inspect)report[key].steeringWheel=inspect
        console.log(key,'intersecting pairs outside joins:',count)
      }
      if(mode==='proof')return
      writeJSON('poses',{model:'kanamori_v1.vrm',units:'metres',localRotations:'xyzw',
        frame:'VRM 1.0 normalized humanoid, +Y up, +Z forward',steeringWheel:wheel,poses:data})
      // Read the distributed poses again and apply them via the public
      // three-vrm API, including the quaternions for individual fingers.
      const saved=JSON.parse(fs.readFileSync('out/poses.json','utf8'))
      await page.evaluate(poses=>{
        const {model,T}=window.ctx
        for(const pose of Object.values(poses)){
          const h=model.humanoid
          h.resetNormalizedPose()
          h.setNormalizedPose(pose.bones)
          window.setExpression(pose.expressions)
          for(const name of Object.keys(h.humanBones)){
            const stored=new T.Quaternion().fromArray(pose.bones[name].rotation).normalize()
            const q=h.getNormalizedBoneNode(name).quaternion.clone().normalize()
            if(q.angleTo(stored)>1e-6)throw Error('Invalid pose for '+name)
          }
        }
      },saved.poses)
      const bytes=fs.readFileSync(file)
      const gltf=JSON.parse(bytes.toString('utf8',20,20+bytes.readUInt32LE(12)))
      const labels=Object.fromEntries(gltf.meshes.map(m=>[Number(m.name.slice(0,2)),m.name.split(' / ')[1]]))
      writeJSON('pose_checks',{meshes:labels,guideNames:{30:'Wheel',31:'Seat',32:'Window'},
        layerJoins:{'11-14':'Sleeve into jacket at armhole','17-18':'Shoe under trouser hem'},
        coordinateUnitMetres:1.8/1224,normalizedPoseRoundTrip:true,poses:report})
      if(Object.values(report).some(r=>r.intersectingPairs>0))throw Error('Pose check failed')
      await arrange('stand')
    }
    if(mode==='vrm'||mode==='motion'){
      info.motion=await page.evaluate(()=>window.verifyMotion())
      console.log(info.motion.frames,'frames checked,',info.motion.samples,'vertex samples')
      writeJSON('test_vrm',info)
      if(mode==='vrm')await pair()
    }
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1})
