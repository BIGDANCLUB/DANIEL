// Use the project's supplied driving poses and corrective morphs at original scale.
import * as T from 'three'
export async function sit(asset,spec,van,frame=36,car=null){
  const actor=asset.scene
  const info=asset.parser.json
  const expr=info.extensions.VRMC_vrm.expressions
  const weights={}
  const find=k=>actor.getObjectByName(k)
  if(van){
    let {poses}=await (await fetch('/poses')).json()
    for(const [k,v] of Object.entries(poses.drive.bones))find(k).quaternion.fromArray(v.rotation)
    Object.assign(weights,poses.drive.expressions)
    // Bend the long trouser legs for this higher footwell. Keep each shoe level.
    for(const side of ['right','left']){
      const thigh=find(side+'UpperLeg'),calf=find(side+'LowerLeg'),shoe=find(side+'Foot')
      const sideSign=side==='right'?-1:1
      thigh.rotation.set(-1.856,0,.033*sideSign)
      const tibia=new T.Quaternion().setFromEuler(new T.Euler(-.695,0,.025*sideSign))
      calf.quaternion.copy(thigh.quaternion).invert().multiply(tibia)
      shoe.quaternion.copy(tibia).invert().multiply(new T.Quaternion().setFromEuler(new T.Euler(-.14,.049*sideSign,0)))
    }
  }else{
    const tracks=info.extras.minasePerformance.takes.Drive.tracks
    for(const [k,t] of tracks){
      if(k[0]==='$')weights[k.slice(1)]=t[t.length===1?0:frame]
      else if(k==='@hips')find('hips').position.fromArray(t)
      else find(k).quaternion.fromArray(t,t.length===4?0:4*frame)
    }
  }
  for(const [key,v] of Object.entries(weights)){
    let expression=expr.custom?.[key]??expr.preset?.[key]
    for(const {node,index,weight} of expression?.morphTargetBinds||[]){
      const part=await asset.parser.getDependency('node',node)
      part.traverse(o=>{if(o.morphTargetInfluences)o.morphTargetInfluences[index]+=v*weight})
    }
  }
  actor.position.fromArray(spec.driver_hip).sub(find('hips').position)
  actor.updateMatrixWorld(true)
  actor.traverse(o=>{if(o.isSkinnedMesh){o.frustumCulled=false;o.castShadow=true;o.skeleton.update()}})
  const bones=Object.fromEntries(['hips','head','leftHand','rightHand','leftFoot','rightFoot','rightLowerLeg'].map(k=>[k,find(k).getWorldPosition(new T.Vector3()).toArray().map(x=>+x.toFixed(4))]))
  const box=new T.Box3().setFromObject(actor,true)
  const details={bones,bounds:[box.min.toArray(),box.max.toArray()],units:'m',
    clearanceToFloor:box.min.y-spec.floor_y,clearanceToNominalRoof:spec.size_m[1]-box.max.y,
    source:van?'kanamori_v1.vrm • drive with seated leg adjustment':'minase_v3.vrm • Drive',scale:actor.scale.toArray()}
  if(car){
    // Evaluate the skinned vertices, including hair and finger morph targets,
    // against the real roof lining and the two sides of the wheel.
    const center=new T.Vector3().fromArray(spec.steering_center)
    const crown=new T.Vector3(0,-Infinity,0)
    const point=new T.Vector3()
    const hand=Object.fromEntries(['left','right'].map(side=>[side,{
      wrist:find(side+'Hand').getWorldPosition(new T.Vector3()),rim:[],closest:Infinity,
    }]))
    function vertexLoop(root,visit){
      root.traverse(o=>{
        if(!o.isMesh)return
        for(let i=0;i<o.geometry.attributes.position.count;i++){
          o.getVertexPosition(i,point).applyMatrix4(o.matrixWorld)
          visit(point)
        }
      })
    }
    vertexLoop(car.getObjectByName('SteeringWheel'),p=>{
      if(Math.abs(p.x-center.x)>.136&&Math.abs(p.y-center.y)<.078)
        hand[p.x<center.x?'right':'left'].rim.push(p.clone())
    })
    vertexLoop(actor,p=>{
      if(p.y>crown.y)crown.copy(p)
      const side=hand[p.x<center.x?'right':'left']
      if(p.distanceToSquared(side.wrist)>.155**2)return
      for(const q of side.rim)side.closest=Math.min(side.closest,p.distanceToSquared(q))
    })
    const ceiling=new T.Raycaster(crown,new T.Vector3(0,1,0))
      .intersectObject(car.getObjectByName('Frame'),true)
      .find(hit=>hit.object.material.name==='Liner')
    details.verticalClearanceAtCrown=ceiling?.distance??null
    details.nearestGripVertexDistance=Object.fromEntries(Object.entries(hand).map(([k,v])=>[k,Math.sqrt(v.closest)]))
  }
  if(Math.abs(details.clearanceToFloor)>.01||details.clearanceToNominalRoof<.13)throw Error('Seat fit outside control limits')
  console.log(JSON.stringify(details))
  return details
}

// Webbing for these two particular seated performances. Kept on the driver
// preview, so it is never suspended in front of an empty seat in the GLB.
export function belt(spec,van){
  const V=(a,b,c)=>new T.Vector3(a,b,c)
  const g=new T.Group()
  g.position.fromArray(spec.driver_hip)
  const strap=new T.MeshStandardMaterial({color:0x25262b,roughness:.76,side:T.DoubleSide})
  const edge=new T.MeshStandardMaterial({color:0x424349,roughness:.69})
  function band(points,horizontal=false){
    const curve=new T.CatmullRomCurve3(points.map(p=>V(...p)))
    const positions=[],indices=[]
    const samples=64
    const paths=[[],[]]
    for(let i=0;i<=samples;i++){
      let t=i/samples,mid=curve.getPointAt(t),tangent=curve.getTangentAt(t)
      const normal=horizontal?V(Math.cos(Math.PI*t)*-.74,.62,1):V(0,Math.max(0,1-t*2),Math.min(1,t*3))
      const across=normal.cross(tangent).normalize()
      for(let s of [-1,1]){
        const p=mid.clone().addScaledVector(across,s*(van?.023:.0192))
        paths[s<0?0:1].push(p)
        positions.push(...p.toArray())
      }
      if(i){
        let k=i*2
        indices.push(k-2,k-1,k,k,k-1,k+1)
      }
    }
    const geo=new T.BufferGeometry()
    geo.setAttribute('position',new T.Float32BufferAttribute(positions,3))
    geo.setIndex(indices)
    geo.computeVertexNormals()
    const m=new T.Mesh(geo,strap)
    m.castShadow=true;m.receiveShadow=true
    g.add(m)
    for(let p of paths)g.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(p),samples,.00117,5),edge))
  }
  if(van){
    band([[-.290,.799,-.421],[-.218,.673,-.16],[-.163,.627,-.018],[-.144,.612,.073],[-.119,.572,.141],[-.078,.493,.191],[-.032,.401,.21],[.034,.325,.219],[.109,.207,.208],[.197,.127,.184],[.249,.069,.128],[.286,.006,.046]])
    band([[-.281,-.13,-.061],[-.287,-.028,.013],[-.255,.05,.132],[-.173,.104,.194],[0,.112,.211],[.187,.097,.185],[.286,.006,.046]],true)
  }else{
    // Match the silhouette of the checked Drive take in the avatar project.
    const points=[[-170,149,-135],[-122,165,-71],[-81,178,-22],[-60,187,3],[-50,198,24],[-42,212,44],[-29,235,68],[-13,257,88],[4,274,95],[24,298,92],[43,322,73],[67,349,53],[97,385,52],[111,411,55],[126,443,59]]
    band([[-.222,.644,-.304],[-.176,.572,-.217],[-.132,.485,-.102],...points.slice(3).map(([x,y,z])=>[x*1.68/1006,(438-y)*1.68/1006,(z-4)*1.68/1006]),[.235,.003,.044]])
    band([[-.246,-.133,-.036],[-.231,-.049,.044],[-.194,.04,.122],[-.111,.075,.155],[0,.086,.17],[.136,.062,.126],[.236,.003,.044]],true)
  }
  return g
}
