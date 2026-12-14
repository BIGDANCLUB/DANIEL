// Poses use local rotations on VRM normalised humanoid bones. GLB has
// the same rest axes, so it can be used during fitting before conversion.
window.arrange = key => {
  const {T,scene,model,meshes}=window.ctx
  const V=(...v)=>new T.Vector3(...v)
  const X=V(1,0,0),Y=V(0,1,0),Z=V(0,0,1)
  const rad=Math.PI/180, unit=1.8/1224
  const point=(x,y,z)=>V(x,1234-y,z).multiplyScalar(unit)
  const drawing=p=>[p.x/unit,1234-p.y/unit,p.z/unit].map(v=>+v.toFixed(2))
  const bone=k=>model?model.humanoid.getNormalizedBoneNode(k):scene.getObjectByName(k)
  const pos=k=>bone(k).getWorldPosition(V())
  const rot=(k,x=0,y=0,z=0)=>bone(k).rotation.set(x*rad,y*rad,z*rad)
  const setWorld=(k,q)=>{
    const parent=bone(k).parent.getWorldQuaternion(new T.Quaternion())
    bone(k).quaternion.copy(parent.invert().multiply(q))
  }
  const basis=(s,d,up)=>{
    const x=d.clone().normalize().multiplyScalar(s)
    const y=up.clone().cross(x).normalize(), z=x.clone().cross(y)
    return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z))
  }
  const limbs=['right','left'],fingers=['Index','Middle','Ring','Little']
  const names=model?Object.keys(model.humanoid.humanBones):meshes[0].skeleton.bones.slice(0,52).map(b=>b.name)
  for(const k of names)bone(k).quaternion.identity()
  window.setExpression({})
  if(window.props){
    scene.remove(window.props)
    for(const m of window.props.children){m.geometry.dispose();m.material.dispose()}
  }
  const props=window.props=new T.Group()
  scene.add(props)
  const body=(spine,chest,upper,neck,head)=>{
    for(const [i,k] of ['spine','chest','upperChest','neck','head'].entries())rot(k,...[spine,chest,upper,neck,head][i])
  }
  const curl=(side,angles,thumb=[12,10,4],indexUp=false)=>{
    const s=side==='left'?1:-1
    fingers.forEach((k,i)=>{
      const a=indexUp&&i===0?[1,3,2]:Array.isArray(angles[0])?angles[i]:angles
      rot(side+k+'Proximal',0,s*(indexUp&&i===0?-2.5:(i-1)*.84),-s*a[0])
      rot(side+k+'Intermediate',0,0,-s*a[1])
      rot(side+k+'Distal',0,0,-s*a[2])
    })
    ;['Metacarpal','Proximal','Distal'].forEach((k,i)=>{
      rot(side+'Thumb'+k,thumb[3+i]||0,s*(thumb[6+i]||0),-s*thumb[i])
    })
  }
  const arm=(side,target,pole,handDir,thumb,dorsal=null)=>{
    const s=side==='left'?1:-1
    const k=side+'UpperArm',j=side+'LowerArm',h=side+'Hand'
    const origin=pos(k),a=origin.distanceTo(pos(j)),b=pos(j).distanceTo(pos(h))
    const axis=target.clone().sub(origin)
    const len=Math.min(axis.length(),(a+b)*.99996)
    if(axis.length()>a+b+.005)console.warn('Reach limit',key,side,Math.round((axis.length()-a-b)/unit))
    axis.normalize()
    const d=(a*a+len*len-b*b)/(2*len), r=Math.sqrt(Math.max(0,a*a-d*d))
    const lift=pole.clone().addScaledVector(axis,-axis.dot(pole)).normalize()
    const upper=axis.clone().multiplyScalar(d).addScaledVector(lift,r)
    const fore=axis.clone().multiplyScalar(len).sub(upper)
    const top=dorsal||thumb
    setWorld(k,basis(s,upper,top))
    setWorld(j,basis(s,fore,thumb))
    setWorld(h,basis(s,handDir,thumb))
  }
  const rest=(side,s)=>{
    rot(side+'UpperArm',-3,0,-s*71)
    rot(side+'LowerArm',0,-s*7,-s*8)
    rot(side+'Hand',0,s*2,-s*5)
    curl(side,[12,16,5],[3,13,7])
  }
  const sit=(spread=5)=>{
    limbs.forEach((side,i)=>{
      const s=2*i-1
      rot(side+'UpperLeg',-77,s*4,s*spread)
      rot(side+'LowerLeg',58,0,0)
      rot(side+'Foot',12,s*4,0)
    })
  }
  const theta=.296, rim=118, cord=10.4
  const normal=V(0,-Math.sin(theta),Math.cos(theta)),up=V(0,Math.cos(theta),Math.sin(theta))
  const center=point(0,365,328)
  const grip=(side,s)=>{
    const wrist=center.clone().addScaledVector(X,unit*s*(rim+22.5)).addScaledVector(normal,-unit*51.2)
    arm(side,wrist,V(s*.7,-1,0),normal,up,V(s*.43,.61,.61))
    curl(side,[[51,53.75,56.25],[58.5,63.75,59],[51.75,60.25,58],[41.75,39.5,52.25]],
      [31,25.25,14,9,4,9,0,3,6])
  }
  // The following scale guides are for inspection. Their geometry stays
  // outside the exported model and the humanoid pose data.
  function guide(geo,hex,where,q,group=30){
    geo.computeVertexNormals()
    const a=geo.attributes.normal,light=V(-.44,.82,.42).normalize()
    const values=[],base=new T.Color(hex)
    for(let i=0;i<a.count;i++){
      const dir=V().fromBufferAttribute(a,i)
      if(q)dir.applyQuaternion(q)
      const u=dir.dot(light)
      const c=base.clone().multiplyScalar(.77+.3*u+.43*Math.pow(Math.max(0,u),8))
      values.push(c.r,c.g,c.b)
    }
    geo.setAttribute('color',new T.Float32BufferAttribute(values,3))
    const m=new T.Mesh(geo,new T.MeshBasicMaterial({vertexColors:true}))
    m.position.copy(where)
    if(q)m.quaternion.copy(q)
    m.name=String(group)+' Guide'
    props.add(m)
  }
  function wheel(){
    const q=new T.Quaternion().setFromAxisAngle(X,theta)
    guide(new T.TorusGeometry(rim*unit,cord*unit,20,144),0x393947,center,q)
    const axis=new T.Quaternion().setFromUnitVectors(Y,normal)
    guide(new T.CylinderGeometry(46*unit,49*unit,29*unit,48),0x504f5f,center,axis)
    guide(new T.CylinderGeometry(38*unit,39*unit,4*unit,48),0x777482,center.clone().addScaledVector(normal,14*unit),axis)
    guide(new T.CylinderGeometry(36*unit,37*unit,6*unit,48),0x434352,center.clone().addScaledVector(normal,15*unit),axis)
    for(const a of [-.56,Math.PI+.56,-Math.PI*.5]){
      const d=X.clone().multiplyScalar(Math.cos(a)).addScaledVector(up,Math.sin(a))
      const h=new T.Quaternion().setFromUnitVectors(X,d)
      guide(new T.BoxGeometry(83*unit,18*unit,12*unit),0x5a5b68,center.clone().addScaledVector(d,unit*76),h)
      guide(new T.BoxGeometry(52*unit,4*unit,13*unit),0xb6b6be,center.clone().addScaledVector(d,unit*72),h)
    }
  }
  function block(w,h,depth,r,p,hex,q,group=31,adjust=null){
    const box=new T.BoxGeometry(w,h,depth,10,10,10)
    const pos=box.attributes.position
    const extent=V(w/2-r,h/2-r,depth/2-r)
    for(let i=0;i<pos.count;i++){
      const pt=V().fromBufferAttribute(pos,i)
      const mid=pt.clone().clamp(extent.clone().negate(),extent)
      const out=pt.sub(mid).normalize().multiplyScalar(r).add(mid).multiplyScalar(unit)
      if(adjust)adjust(out)
      pos.setXYZ(i,out.x,out.y,out.z)
    }
    guide(box,hex,p,q,group)
  }
  function seat(tilt){
    const q=new T.Quaternion().setFromAxisAngle(X,-tilt*rad)
    const base=point(0,673,-146)
    const up=Y.clone().applyQuaternion(q)
    block(353,110,339,26,point(0,793,31),0xb3b9c5,null,31,v=>{
      const z=v.z/unit+31
      const depth=Math.min(75,.17*(140-z)+.00255*Math.max(0,93-z)**2)
      v.y+=depth*unit*(.5+v.y/unit/110)
    })
    block(323,508,70,28,base.clone().addScaledVector(up,203*unit),0xbec4ce,q)
    for(const s of [-1,1]){
      block(41,482,79,18,base.clone().addScaledVector(up,203*unit).addScaledVector(X,s*155*unit),0xa3acbc,q)
      block(13,69,13,5,base.clone().addScaledVector(up,473*unit).addScaledVector(X,s*50*unit),0x8290a3,q)
    }
    block(182,118,76,31,base.clone().addScaledVector(up,541*unit).addScaledVector(Z,unit*(tilt>0?9:22)),0xb8c0ce,q)
    block(272,48,217,14,point(0,855,36),0x959fb2)
  }
  function windowFrame(){
    // The sill and exposed runners define the open right-hand window.
    const side=-236
    block(25,254,579,9,point(side,637,46),0xc7d3e0,null,32)
    block(30,21,586,6,point(side,506,46),0x424b5e,null,32)
    block(29,5,576,2,point(side,520,46),0x91a0b6,null,32)
    block(30,464,37,10,point(side,273,-222),0x535e70,null,32)
    block(30,20,427,7,point(side,43,-31),0x637189,null,32)
    block(30,509,30,9,point(side,273,249),0x596477,new T.Quaternion().setFromAxisAngle(X,-20*rad),32)
    block(8,19,81,3,point(side-16,557,-114),0x8b9db1,null,32)
    block(11,10,74,4,point(side-18,554,-114),0xe2ebf6,null,32)
  }
  limbs.forEach((side,i)=>rest(side,2*i-1))
  let expr={}
  switch(key){
    case 'stand': break
    case 'drive':
      sit()
      body([4],[3],[0],[0],[-4,1,0])
      limbs.forEach((side,i)=>grip(side,2*i-1))
      wheel()
      seat(3)
      expr={lookLeft:.24}
      break
    case 'window':
      sit()
      body([11,-5,31],[3,-12,10],[4,-13,3],[-3,-7,-12],[-8,-20,-10])
      arm('right',point(-338,381,171),V(-.5,-1,0),V(.13,-.24,1),V(.85,.32,0))
      curl('right',[13,19,9])
      grip('left',1)
      wheel()
      seat(3)
      windowFrame()
      expr={angry:.35,lookRight:.72}
      break
    case 'one':
      body([0],[0,6],[0,3],[0],[-6,-14,-3])
      arm('right',point(-230,285,170),V(-.19,-1,0),V(.11,1,.17),X,V(-.12,.1,1))
      curl('right',[72,84,62],[38,20,14,27,34,15,0,17,5],true)
      expr={happy:.61,lookRight:.45}
      break
    case 'point':
      body([1,-6],[1,-9],[1,-6],[0,-4],[-3,-13,1])
      arm('right',point(-309,299,205),V(-.31,-1,0),V(-.69,.043,.76),Y,V(-.27,.76,.43))
      curl('right',[74,87,57],[28,26,12,16,32,4,2,19,8],true)
      rot('leftUpperArm',-3,0,-63)
      rot('leftLowerArm',0,-10,-17)
      expr={angry:.82,lookRight:.68}
      break
    case 'recline':
      sit(13)
      body([-13],[-6,6],[-3,2],[-2],[-9,-9,-4])
      for(const [i,side] of limbs.entries()){
        const s=2*i-1
        arm(side,point(238*s,512,86),V(s*.93,-1,-.53),V(-s*.22,-.24,1),V(-s,1,0),V(s*.41,.17,1))
        curl(side,[11,26,17])
      }
      seat(15)
      expr={happy:1,lookDown:.84}
      break
    case 'down':
      body([6],[5],[2],[7],[13,6,5])
      limbs.forEach((side,i)=>{
        const s=2*i-1
        rot(side+'Shoulder',0,0,-8*s)
        rot(side+'UpperArm',-5,0,-s*61)
        rot(side+'LowerArm',0,-8*s,-8*s)
        rot(side+'Hand',0,0,-2*s)
      })
      expr={sad:1,lookDown:.41}
      break
    default:throw Error(key)
  }
  window.setExpression(expr)
  scene.updateMatrixWorld(true)
  if(model){
    model.springBoneManager?.reset()
    for(let i=0;i<75;i++)model.update(1/60)
    scene.updateMatrixWorld(true)
  }
  const rotations=Object.fromEntries(names.map(k=>[k,bone(k).quaternion.toArray().map(x=>+x.toFixed(8))]))
  const positions=Object.fromEntries(['head','rightHand','leftHand'].map(k=>[k,drawing(pos(k))]))
  const hand=drawing(pos('rightMiddleProximal'))
  const inspect=key==='drive'?wheelDistance():null
  const steeringWheel={center:center.toArray(),rotationAboutXInRadians:theta,radius:rim*unit,rimTubeRadius:cord*unit}
  function wheelDistance(){
    const vec=V()
    const byFinger={}
    const indices=meshes[0].skeleton.bones.map(b=>b.name)
    for(const m of meshes){
      if(m.material.name!=='Sunlit_skin'&&m.material.name!=='Sunlit skin')continue
      const attr=m.geometry.attributes
      for(let i=0;i<attr.position.count;i++){
        const label=indices[attr.skinIndex.getX(i)].replace(/Intermediate|Proximal|Metacarpal|Distal/,'')
        if(!/^(left|right)(Thumb|Index|Middle|Ring|Little|Hand)/.test(label))continue
        vec.copy(m.getVertexPosition(i,vec)).sub(center).divideScalar(unit)
        const r=Math.hypot(Math.hypot(vec.x,vec.dot(up))-rim,vec.dot(normal))-cord
        const prev=byFinger[label]||{min:1e3,penetration:0}
        if(r<prev.min){prev.min=+r.toFixed(2);prev.xy=[+vec.dot(normal).toFixed(1),+(Math.hypot(vec.x,vec.dot(up))-rim).toFixed(1)]}
        if(r<0)prev.penetration++
        byFinger[label]=prev
      }
    }
    return byFinger
  }
  return {key,positions,hand,expr,rotations,inspect,steeringWheel}
}
