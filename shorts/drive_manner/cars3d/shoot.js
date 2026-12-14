import {controls} from './rig.js'
import * as T from 'three'
import {GLTFLoader} from '/examples/jsm/loaders/GLTFLoader.js'
import {HDRLoader} from '/examples/jsm/loaders/HDRLoader.js'
const V=(...p)=>new T.Vector3(...p)
const deg=Math.PI/180
const add=(scene,obj,x,y,z)=>{obj.position.set(x,y,z);scene.add(obj);return obj}
export async function studio({v,spec,draft,hdr,views,yaw,exposure,scale}){
  const van=v==='van'
  const [W,H,L]=spec.size_m
  const gltf=new GLTFLoader()
  const map=new T.TextureLoader()
  const [asset,env,pavement,normal]=await Promise.all([gltf.loadAsync('/model'),new HDRLoader().setDataType(T.FloatType).loadAsync('/light'),map.loadAsync('/diff'),map.loadAsync('/nor_gl')])
  const scene=new T.Scene()
  const car=asset.scene
  scene.add(car)
  const lookup=name=>car.getObjectByName(name)
  car.traverse(o=>{if(o.isMesh){o.castShadow=!o.material.transparent;o.receiveShadow=true}})
  const control=controls(car)
  // Test actual parent transforms after loading, including the instance geometry.
  function inspectMotion(){
    const pos=o=>o.getWorldPosition(V())
    const sample=name=>{
      const obj=lookup(name)
      let m
      obj.traverse(o=>{if(o.isMesh&&!m)m=o})
      return m.localToWorld(V().fromBufferAttribute(m.geometry.attributes.position,0))
    }
    const pivot=pos(lookup('Door_R'))
    const windowName='Pane_-1_2'
    const windowPt=sample(windowName)
    const before=spec.wheels.spin_nodes.map(name=>sample(name))
    const rim=sample('SteeringWheel')
    control.door(62*deg)
    control.travel(.46)
    control.turn(21*deg,19*deg)
    control.steeringWheel(.43)
    car.updateMatrixWorld(true)
    const windowTravel=windowPt.distanceTo(sample(windowName))
    const hingeDelta=pivot.distanceTo(pos(lookup('Door_R')))
    const rimTravel=rim.distanceTo(sample('SteeringWheel'))
    const wheelTravel=spec.wheels.spin_nodes.map((name,i)=>before[i].distanceTo(sample(name)))
    const axleDelta=spec.wheels.spin_nodes.map((name,i)=>V(...spec.wheels.centers[name.slice(-2)]).distanceTo(pos(lookup(name))))
    if(windowTravel<.35||hingeDelta>1e-6||rimTravel<.002||Math.min(...wheelTravel)<.1||Math.max(...axleDelta)>1.e-5)throw Error('Rig motion test failed')
    control.door(0);control.travel(0);control.turn(0);control.steeringWheel(0)
    car.updateMatrixWorld(true)
    if(windowPt.distanceTo(sample(windowName))>1.e-5)throw Error('Door did not return to closed position')
    return {pass:true,hingeDelta,axleDelta,windowTravel,rimTravel,wheelTravel}
  }
  window.motionTest=inspectMotion()
  let driver,harness
  if(views.some(k=>['driver','ride','through','seat','window','test'].includes(k))){
    const vrm=await gltf.loadAsync('/avatar');driver=vrm.scene
    scene.add(driver)
    const fit=await import('./pose.js')
    window.fit=await fit.sit(vrm,spec,van,36,car)
    harness=fit.belt(spec,van)
    scene.add(harness)
  }
  const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,powerPreference:'high-performance'})
  r.shadowMap.enabled=true
  r.shadowMap.type=T.PCFSoftShadowMap
  r.toneMapping=T.ACESFilmicToneMapping
  r.toneMappingExposure=exposure?+exposure:1.36
  // Split the sun from the soft outdoor field to obtain proper directional contact shadows.
  let skydome
  const src=env.image.data
  if(hdr==='garden'){
    const sky=await new HDRLoader().setDataType(T.FloatType).loadAsync('/sky')
    const [w,h]=[env.image.width,env.image.height]
    // Lower the apparent horizon of the nearby garden and blend in an open sky.
    const ground=src.slice()
    for(let y=0;y<h;y++){
      const a=.5-y/h
      const b=Math.floor(T.MathUtils.clamp(.5-a*(a>0?2.38:1.62),.001,.999)*h)
      const sy=Math.floor(T.MathUtils.clamp(.5-a*.898,.001,.999)*h)
      const m=T.MathUtils.smoothstep(a,.041,.146)
      const road=T.MathUtils.smoothstep(-a,.012,.164)
      for(let x=0;x<w;x++){
        const i=(y*w+x)*4,I=(b*w+x)*4
        const luma=ground[I]*.23+ground[I+1]*.72+ground[I+2]*.05
        const mul=3.24/(1+1.75*luma)
        const blue=[1.25,1.22,1.16]
        // Branches at the edge of the parking area, from the upper hemisphere of the garden.
        const u=x/w
        const roll=Math.cos((u-.538)*2*Math.PI)
        const leaf=.82*T.MathUtils.smoothstep(a,.124,.193)*T.MathUtils.smoothstep(roll,-.14,.234)
        const foliage=(Math.round(h*(.44-.68*Math.max(0,a)))*w+((x+Math.round(w*.643))%w))*4
        const pavement=[.278,.247,.225]
        for(let ch=0;ch<3;ch++){
          const old=ground[I+ch]
          const s=sky.image.data[(sy*w+((x+w-Math.round(w*.158))%w))*4+ch]
          const grey=road*pavement[ch]
          src[i+ch]=((.81*old+.19*luma)*mul*(1-road*.894)+grey)*(1-m)+m*(s*blue[ch]*(1-leaf)+ground[foliage+ch]*leaf*2.64)
        }
      }
    }
    if(views.some(x=>x==='hero'||x.startsWith('sky')||x.startsWith('rot'))){
      // The vertical camera looks across a second part of the garden.
      skydome=sky
      const raw=sky.image.data,copy=raw.slice()
      for(let y=0;y<h;y++){
        const a=.5-y/h
        const sy=Math.floor(T.MathUtils.clamp(.5-a*(a>0?1.74:1.05),.001,.999)*h)
        const t=T.MathUtils.smoothstep(a,.03,.069)
        const rgb=[3.0-t*2.62,2.58-t*1.862,2.16-t*.969]
        for(let x=0;x<w;x++)for(let k=0;k<3;k++){
          raw[(y*w+x)*4+k]=Math.min(20,copy[(sy*w+x)*4+k]*rgb[k]*(k===0?.67:k===1?.832:1.07))
        }
      }
      sky.mapping=T.EquirectangularReflectionMapping
      sky.needsUpdate=true
    }else sky.dispose()
  }
  for(let j=0;j<src.length;j+=4){
    let peak=Math.max(src[j],src[j+1],src[j+2])
    let f=Math.min(1,42/Math.max(peak,.001))
    for(let k=0;k<3;k++)src[j+k]*=f
  }
  env.mapping=T.EquirectangularReflectionMapping
  env.needsUpdate=true
  scene.environment=scene.background=env
  scene.environmentIntensity=1.12
  scene.backgroundIntensity=1.0
  scene.backgroundBlurriness=.009
  scene.backgroundRotation.y=scene.environmentRotation.y=(yaw?+yaw:264)*deg
  const sun=add(scene,new T.DirectionalLight(0xffe8c5,3.91),-5.2,6.7,4.83)
  const fill=add(scene,new T.HemisphereLight(0xe5eeff,0xf5dcd0,.58),0,4,0)
  sun.castShadow=true
  sun.shadow.mapSize.setScalar(draft?1536:3072)
  Object.assign(sun.shadow.camera,{left:-3.55,right:3.55,bottom:-3.55,top:3.55,near:.5,far:18})
  sun.shadow.camera.updateProjectionMatrix()
  sun.shadow.bias=-.00024
  sun.shadow.normalBias=0
  for(const t of [pavement,normal]){
    t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(36.667,36.667)
    t.anisotropy=8
  }
  pavement.colorSpace=T.SRGBColorSpace
  const ground=add(scene,new T.Mesh(new T.PlaneGeometry(110,110),new T.MeshStandardMaterial({map:pavement,color:0xbdb9b7,roughness:.91,normalMap:normal,normalScale:new T.Vector2(.35,.35)})),0,-.002,0)
  ground.rotation.x=-Math.PI/2
  ground.receiveShadow=true
  ground.material.transparent=true
  // Break up the direct sun with an out-of-frame tree crown on the vertical shot.
  const mottling={value:0}
  ground.material.onBeforeCompile=shader=>{
    shader.uniforms.dapple=mottling
    shader.fragmentShader=`
      uniform float dapple;
      float leaf(vec2 p) {
        return fract(sin(dot(p,vec2(23.225,74.287)))*43758.5541);
      }
      float penumbra(vec2 p) {
        vec2 i=floor(p),q=fract(p);
        q=q*q*(3.0-2.0*q);
        return mix(mix(leaf(i),leaf(i+vec2(1.,0.)),q.x),mix(leaf(i+vec2(0.,1.)),leaf(i+vec2(1.,1.)),q.x),q.y);
      }
    `+shader.fragmentShader.replace('#include <lights_fragment_end>',`
      #include <lights_fragment_end>
      if(dapple>.01){
        vec2 pos=cameraPosition.xz-(vec4(vViewPosition,0.)*viewMatrix).xz;
        float n=.43*penumbra(pos*2.8)+.27*penumbra(pos*8.)+.2*penumbra(pos*16.)+.1*penumbra(pos*32.);
        float light=smoothstep(.437,.594,n);
        float mask=smoothstep(3.2,4.65,pos.y)+smoothstep(1.75,2.52,abs(pos.x))*.66;
        reflectedLight.directDiffuse*=mix(1.,light,clamp(mask,0.,1.)*.88);
      }`)
    shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`vec2 localGround=(vec4(vViewPosition,0.)*viewMatrix).xz-cameraPosition.xz; if(dapple>0.)localGround.y=max(0.,localGround.y);diffuseColor.a*=1.-smoothstep(5.,13.,length(localGround));
    #include <opaque_fragment>`)
  }
  ground.renderOrder=-4
  const lines=[]
  for(let x of [-2.45,0,2.45]){
    let road=add(scene,new T.Mesh(new T.PlaneGeometry(.109,5.82),new T.MeshStandardMaterial({color:0xebebec,roughness:.83,normalMap:normal,normalScale:new T.Vector2(.16,.16)})),x,-.001,.23)
    road.rotation.x=-Math.PI/2
    road.receiveShadow=true
    lines.push(road)
  }
  // Ground contact occlusion, separate from the delivered vehicle.
  let mask=document.createElement('canvas');mask.width=768;mask.height=1024
  let cx=mask.getContext('2d')
  cx.scale(140,140);cx.translate(mask.width/280,mask.height/280)
  function shade(x,z,w,l,blur,alpha){
    cx.filter='blur('+blur+'px)'
    cx.fillStyle='rgba(0,0,0,'+alpha+')'
    cx.beginPath();cx.roundRect(x-w/2,z-l/2,w,l,Math.min(.29,w/2,l/2));cx.fill()
  }
  shade(0,0,W,L,43,.53)
  shade(0,0,W*.95,L*.962,17,.69)
  for(let [x,y,z] of Object.values(spec.wheels.centers)){
    shade(x,z,.32,.6,12,.67)
    shade(x,z,van?.234:.156,.204,3,.94)
  }
  let ao=add(scene,new T.Mesh(new T.PlaneGeometry(mask.width/140,mask.height/140),new T.MeshBasicMaterial({map:new T.CanvasTexture(mask),transparent:true,depthWrite:false})),0,-.0004,0)
  ao.rotation.x=-Math.PI/2
  ao.renderOrder=-1
  const [hx,hy,hz]=spec.driver_hip
  let neighbors
  async function stage(k){
    const multi=['before','after','lineup'].includes(k)
    if(!multi&&!neighbors)return
    if(!neighbors){
      neighbors=[]
      for(const id of ['kei_mint','kei_yellow']){
        const other=(await gltf.loadAsync('/'+id)).scene
        other.traverse(o=>{if(o.isMesh){o.castShadow=!o.material.transparent;o.receiveShadow=true}})
        const shadow=ao.clone()
        shadow.scale.set(.758,.67,1)
        other.add(shadow)
        scene.add(other)
        neighbors.push(other)
      }
      const line=lines[0].clone()
      scene.add(line)
      lines.push(line)
    }
    const overhead=k==='before'||k==='after'
    sun.shadow.camera.left=multi?-6:-3.55
    sun.shadow.camera.right=multi?6:3.55
    sun.shadow.camera.updateProjectionMatrix()
    car.position.x=ao.position.x=k==='before'?1.25:0
    const [mint,yellow]=neighbors
    mint.visible=multi
    yellow.visible=k==='after'||k==='lineup'
    mint.position.set(-2.5,0,k==='lineup'?.78:-.64)
    yellow.position.set(2.5,0,k==='lineup'?.78:-.64)
    for(let j=0;j<4;j++){
      lines[j].visible=j<3?multi||lines[j].visible:multi
      if(multi){
        lines[j].position.x=(j-1.5)*2.5
        lines[j].scale.y=.953
      }else{
        lines[j].position.x=(j-1)*2.45
        lines[j].scale.y=1
      }
    }
    if(overhead)ground.renderOrder=-4
  }
  return async k=>{
    scene.environmentRotation.y=scene.backgroundRotation.y=(yaw?+yaw:264)*deg
    const overrideYaw=k.startsWith('rot')
    if(k.startsWith('rot')||k.startsWith('env')){
      scene.environmentRotation.y=scene.backgroundRotation.y=(+k.slice(3))*deg
      k=k.startsWith('env')?'angle':'hero'
    }
    let skyPos=165
    if(k.startsWith('sky')){
      skyPos=+k.slice(3)
      k='hero'
    }
    scene.background=(k==='hero'&&skydome)?skydome:env
    if(k==='hero'){
      scene.backgroundRotation.y=skyPos*deg
      if(!yaw&&!overrideYaw)scene.environmentRotation.y=230*deg
    }
    if(k==='hero'){
      sun.position.set(-6.61,5.922,3.803)
      sun.color.set(0xffdbab)
    }else{
      sun.position.set(-5.2,6.7,4.83)
      sun.color.set(0xffe8c5)
    }
    sun.intensity=k==='hero'?8.47:3.91
    scene.environmentIntensity=k==='hero'?1.57:1.12
    const inside=['interior','cabin','rows','seats','seat','driver'].includes(k)
    r.toneMappingExposure=(exposure?+exposure:1.36)*(inside?(['rows','seats'].includes(k)&&van?1.65:1.26):k==='hero'?1.152:1)
    fill.intensity=inside?.86:.55
    scene.backgroundBlurriness=k==='hero'?.0065:.013
    let open=['door','driver','seat','test'].includes(k)
    if(driver)driver.visible=['driver','ride','through','seat','window','test'].includes(k)
    if(harness)harness.visible=driver.visible
    control.door(open?(k==='seat'?79:62)*deg:0)
    control.turn(k==='door'?-.39:0)
    control.travel(k==='door'?1.1*spec.wheels.radius:0)
    control.steeringWheel(k==='door'?1.22:0)
    lines.forEach(o=>o.visible=['hero','compare','close'].includes(k))
    mottling.value=k==='hero'?1:0
    await stage(k)
    let w=draft?900:1800,h=draft?600:1200
    let camera
    function cam(p,to,f){
      camera=new T.PerspectiveCamera(f,w/h,.025,170)
      camera.position.set(...p)
      camera.lookAt(...to)
    }
    function outside(yaw,tilt,dist,height,angle,lead=0){
      let a=yaw*deg,b=tilt*deg
      cam([dist*Math.sin(a)*Math.cos(b),height+dist*Math.sin(b),dist*Math.cos(a)*Math.cos(b)],[0,height,lead],angle)
    }
    const d=van?8.62:6.47,m=H*.474
    if(k==='angle')outside(30,7,d,m,van?22.7:24,.49)
    if(k==='side')outside(-90,4,van?10:7.5,m,van?22.5:21.2)
    if(k==='rear')outside(180,5.4,d-.55,m,van?24.2:25)
    if(k==='back')outside(-147,9,d,m,van?24.2:24,-.49)
    if(k==='front')outside(0,4.5,d-.55,m,van?24.2:25)
    if(k==='door')outside(-64,13,d+.6,m,van?25:26,.025)
    if(k==='hero'||k==='compare'){
      if(k==='hero'){w=draft?540:1080;h=w*16/9}
      if(van)cam([3.807405,1.62956,14.22189],[-.14171,k==='hero'?1.49814:.955,0],k==='hero'?26.513:11.61)
      else outside(22,7,6.35,k==='hero'?1.48:m,k==='hero'?54:24,.45)
    }
    if(k==='wheel')cam([W/2+1.31,spec.wheels.radius+.14,spec.wheels.centers.FL[2]+.542],[W/2-.084,spec.wheels.radius+.045,spec.wheels.centers.FL[2]],van?38:31)
    if(k==='paint')cam([-W/2-.93,1.15,1.359],[-W/2+.008,1.004,-.022],van?31:35)
    if(k==='close')cam([1.1,.71,4.63],[.11,.656,2.45],31)
    if(k==='driver'||k==='test')cam([hx-(van?.621:.528),hy+(van?.598:.558),hz+(van?.578:.438)],[hx+.014,hy+(van?.513:.381),hz+.134],van?69:73)
    if(k==='window')cam([hx-1.33,hy+.569,hz+.55],[hx,hy+(van?.522:.391),hz+.11],van?38:36)
    if(k==='ride')cam([hx-.263,hy+.767,hz+2.225],[hx+.1,hy+.45,hz+.01],32)
    if(k==='seat')cam([hx-(van?1.41:1.19),hy+.23,hz-.044],[hx,hy+.178,hz+.267],van?63:70)
    if(k==='through')cam([hx+.501,hy+.594,hz+.601],[hx,hy+(van?.523:.41),hz+.046],61)
    if(k==='interior')cam([hx+.128,hy+(van?.617:.527),hz-.055],[hx+.22,spec.steering_center[1]+.056,hz+.78],79)
    if(k==='rows')cam([0,van?1.418:1.321,van?-.135:-.166],[0,van?1.02:.957,van?-1.243:-.919],van?78:83)
    if(k==='seats')cam([.291,van?1.412:1.307,van?.829:.626],[-.171,.981,-.499],van?72:80)
    if(k==='cabin')cam([0,1.47,-.41],[0,.95,1.27],68)
    if(k==='lineup')cam([2.473,2.688,14.852],[.09,.856,.58],23.5)
    if(k==='before'||k==='after'){
      const size=4.786
      camera=new T.OrthographicCamera(-size,size,size*h/w,-size*h/w,.025,170)
      camera.position.set(0,12,.12);camera.up.set(0,0,-1);camera.lookAt(0,0,.12)
    }
    if(k==='top'){
      camera=new T.OrthographicCamera(-L*.599,L*.599,L*.599*h/w,-L*.599*h/w,.025,170)
      camera.position.set(0,12,0);camera.up.set(-1,0,0);camera.lookAt(0,0,0)
    }
    if(!camera)throw new Error('Unknown view '+k)
    r.setSize(Math.round(w*scale),Math.round(h*scale))
    r.render(scene,camera)
    let canvas=r.domElement
    if(scale>1){
      canvas=document.createElement('canvas')
      canvas.width=w;canvas.height=h
      const ctx=canvas.getContext('2d')
      ctx.imageSmoothingQuality='high'
      ctx.drawImage(r.domElement,0,0,w,h)
    }
    return canvas.toDataURL('image/png').split(',')[1]
  }
}
