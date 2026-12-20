// Generate the same motion for glTF AnimationMixer and the VRM expression manager.
// Distances in metres, time in seconds, Y up, the actor initially looks along +Z.
import {Vector3,Quaternion,Matrix4,Euler} from '../staff/.cache/node_modules/three/build/three.module.js'
import {readFileSync} from 'node:fs'
const vec=(...v)=>new Vector3(...v), q=()=>new Quaternion()
const euler=(x=0,y=0,z=0)=>q().setFromEuler(new Euler(x,y,z,'YXZ'))
const X=vec(1,0,0), Y=vec(0,1,0), Z=vec(0,0,1)
const side=s=>s>0?'left':'right'
const ease=(x,a,b)=>{const f=Math.max(0,Math.min(1,(x-a)/(b-a)));return f*f*(3-2*f)}
const poses=JSON.parse(readFileSync('../kanamori/out/poses.json')).poses
const durations={Drive:1.5,ExitCar:4.6,LookDown:2.2,FoldArms:2.4,LowerGlasses:2.7}
const fps=30
function basis(x,y){
  x=x.clone().normalize()
  const z=x.clone().cross(y).normalize()
  return q().setFromRotationMatrix(new Matrix4().makeBasis(x,z.clone().cross(x),z))
}
function hand(s,forward,thumb){
  const x=forward.clone().multiplyScalar(s)
  return basis(x,thumb.clone().cross(x))
}
function between(keys,t){
  let j=1
  while(j<keys.length-1&&t>keys[j][0])j++
  const a=keys[j-1],b=keys[j],f=ease(t,a[0],b[0])
  return a.slice(1).map((v,i)=>v+(b[i+1]-v)*f)
}
const sample=(p,t)=>vec(...between(p,t))
// Analytic two-link solve. The pole selects a knee or elbow half-plane.
function bend(a,b,start,end,pole){
  const v=end.clone().sub(start)
  const d=Math.max(Math.abs(a-b)+.00001,Math.min(a+b-.00001,v.length()))
  const along=(a*a-b*b+d*d)/(2*d)
  const dir=v.normalize(),axis=pole.clone().addScaledVector(dir,-pole.dot(dir)).normalize()
  const upper=dir.clone().multiplyScalar(along).addScaledVector(axis,Math.sqrt(Math.max(0,a*a-along*along)))
  const lower=dir.multiplyScalar(d).sub(upper)
  return [upper,lower]
}
export function performance(doc,seat){
  const bones=doc.skins[0].joints.map(i=>doc.nodes[i])
  const offset={},parent={}
  for(const b of bones){
    offset[b.name]=vec(...b.translation)
    for(const ch of b.children||[])parent[bones[ch].name]=b.name
  }
  const hip=vec(...seat.driver_hip),wheel=vec(...seat.steering_center)
  const rest=offset.hips
  function frame(name,t){
    const rotation={},expression={}
    let position=rest.clone(),door=0
    for(const b of bones)rotation[b.name]=q().fromArray(poses.stand.bones[b.name].rotation)
    const orient=b=>parent[b]?orient(parent[b]).multiply(rotation[b]):rotation[b].clone()
    const locate=b=>parent[b]?locate(parent[b]).add(offset[b].clone().applyQuaternion(orient(parent[b]))):position.clone()
    const absolute=(b,world)=>rotation[b]=orient(parent[b]).invert().multiply(world)
    function reach(s,wrist,pole,palm){
      const k=side(s),a=k+'UpperArm',b=k+'LowerArm',h=k+'Hand'
      const [u,v]=bend(offset[b].length(),offset[h].length(),locate(a),wrist,pole)
      const normal=u.clone().cross(v).normalize().multiplyScalar(-s)
      absolute(a,basis(u.multiplyScalar(s),normal))
      absolute(b,basis(v.multiplyScalar(s),normal))
      absolute(h,palm)
    }
    function leg(s,target,pole,yaw,tip=0){
      const k=side(s),a=k+'UpperLeg',b=k+'LowerLeg',h=k+'Foot'
      const [u,v]=bend(offset[b].length(),offset[h].length(),locate(a),target,pole)
      // Keep creases facing forward, accounting for the static splay of the feet.
      const yawQ=euler(0,yaw)
      for(const [bone,link,d] of [[a,b,u],[b,h,v]]){
        const restDir=offset[link].clone().normalize().applyQuaternion(yawQ)
        absolute(bone,q().setFromUnitVectors(restDir,d.normalize()).multiply(yawQ))
      }
      absolute(h,euler(tip,yaw-s*.31))
    }
    function relax(s,k){
      for(const [digit,i] of ['Index','Middle','Ring','Little'].map((a,i)=>[a,i])){
        for(const [part,bend] of [['Proximal',.72],['Intermediate',1.26],['Distal',.67]]){
          rotation[side(s)+digit+part]=euler(0,0,-s*bend*k*(.86+.08*i))
        }
      }
    }
    const armKeys=s=>Object.keys(rotation).filter(b=>b.startsWith(side(s))&&!/(Leg|Foot|Toes)/.test(b))
    function blendArm(s,f,fn){
      const before=Object.fromEntries(armKeys(s).map(k=>[k,rotation[k].clone()]))
      fn()
      for(const [k,o] of Object.entries(before))rotation[k]=o.slerp(rotation[k],f)
    }
    for(const s of [-1,1]){
      rotation[side(s)+'UpperArm']=euler(-.05,-s*.048,-s*1.313)
      rotation[side(s)+'LowerArm']=euler(0,-s*.079,-s*.142)
      relax(s,.33)
    }
    if(name==='Drive'||name==='ExitCar'){
      const exit=name==='ExitCar',clock=exit?t:0
      const turn=ease(clock,.63,2.24),up=ease(clock,2.72,3.76),stand=ease(clock,3.26,4.14)
      const pivot=ease(clock,1.67,3.04)
      const yAngle=-1.51*turn+.21*stand
      position=sample([[0,...hip.toArray()],[.78,...hip.toArray()],[1.56,-.563,.482,.064],
          [2.09,-.774,.526,.044],[2.72,-1.039,.581,.055],[3.37,-1.337,.837,.065],
          [3.84,-1.471,1.006,.064],[4.6,-1.47,1.006,.064]],clock)
      door=1.22*ease(clock,.21,1.31)
      const lean=ease(clock,.47,1.81)*(1-stand)
      rotation.hips=euler(0,yAngle)
      rotation.spine=euler(-.157*(1-turn)+.345*lean)
      rotation.chest=euler(-.071*(1-turn)+.257*lean,-.11*lean,.07*lean)
      rotation.neck=euler(.129*(1-turn)+.16*lean,-.29*ease(clock,.21,.87)*(1-pivot))
      rotation.head=euler(.085*(1-turn)+.066*lean,-.34*ease(clock,.07,.69)*(1-turn))
      const fw=Z.clone().applyQuaternion(rotation.hips),across=X.clone().applyQuaternion(rotation.hips)
      for(const s of [-1,1]){
        const ankle=vec(hip.x+s*.147,.317,.811)
        const target=s<0?
          sample([[0,...ankle.toArray()],[.64,...ankle.toArray()],[1.22,-.883,.458,.475],
            [1.62,-1.176,.34,.089],[2.02,-1.406,.11,-.121],[3.07,-1.406,.11,-.121],
            [3.56,-1.511,.11,-.117]],clock):
          sample([[0,...ankle.toArray()],[1.39,...ankle.toArray()],[1.85,-.624,.414,.66],
            [2.29,-.984,.414,.412],[2.75,-1.44,.111,.251],[3.51,-1.43,.11,.246]],clock)
        const swing=s<0?ease(clock,.61,1.8):ease(clock,1.42,2.69)
        const yaw=-1.49*swing
        const pole=Z.clone().applyQuaternion(euler(0,yaw+s*.139*(1-up)))
        leg(s,target,pole,yaw,-.16*(1-swing))
        blendArm(s,1-stand,()=>{
          for(const b of armKeys(s))rotation[b]=q().fromArray(poses.drive.bones[b].rotation)
          const hold=orient(side(s)+'Hand')
          const grip=wheel.clone().add(vec(s*(seat.steering_radius+.023),-.034,-.077))
          reach(s,grip,vec(s*.29,-1,-.16),hold)
          const release=s<0?ease(clock,0,.53):ease(clock,.81,1.49)
          blendArm(s,release,()=>{
            const handAt=position.clone().addScaledVector(fw,.274).addScaledVector(across,s*.216).addScaledVector(Y,.181)
            if(s<0){
              const handle=vec(-.752,.68,.241).sub(vec(-.909,.246,.906)).applyQuaternion(euler(0,door)).add(vec(-.909,.246,.906))
              handAt.lerp(handle,1-ease(clock,1.1,1.96))
            }
            reach(s,handAt,across.clone().multiplyScalar(s*.75).addScaledVector(Y,-.75),
                  hand(s,fw.clone().addScaledVector(Y,-.71),across.clone().multiplyScalar(-s)))
            relax(s,.45)
          })
        })
      }
    }else{
      const lower=name==='LowerGlasses'
      const f=lower?1:ease(t,.13,1.34)
      rotation.neck=euler(.073*f,-.046*f)
      rotation.head=euler(.064*f,.047*f,-.018*f)
      rotation.chest=euler(.022*f)
      expression.lookDown=.44*f
      expression.angry=.89*f
      if(name==='FoldArms'){
        for(const s of [-1,1]){
          const g=s>0?ease(t,.12,1.16):ease(t,.32,1.57)
          const arc=Math.sin(Math.PI*g)
          blendArm(s,g,()=>{
            rotation[side(s)+'Shoulder']=euler(0,-s*.382,0)
            const wrist=vec(-s*(.086-.129*arc),s<0?1.469:1.31,.296+.185*arc)
            reach(s,wrist,vec(s*.67,-.85,.4),
              hand(s,vec(-s,.147,-.21),Y))
            relax(s,.27)
          })
        }
      }
      if(lower){
        const raise=ease(t,.096,.924),down=ease(t,.958,1.49)
        expression.lowerGlasses=down
        const move=raise*(1-ease(t,1.93,2.69))
        blendArm(-1,move,()=>{
          const arc=Math.sin(move*Math.PI)
          const palm=hand(-1,vec(.37,.68,-.63),vec(-.21,.93,.33))
          const temple=vec(-.076,.083-.033*down,.104+.021*down)
                   .applyQuaternion(orient('head')).add(locate('head'))
          const tip=vec(-.1859,-.0018,.0372)
          const wrist=temple.sub(tip.applyQuaternion(palm)).add(vec(-.063*arc,0,.016+.154*arc))
          reach(-1,wrist,vec(-.66,-1,.43),palm)
          relax(-1,.951)
          for(const k of ['Proximal','Intermediate','Distal'])rotation['rightIndex'+k]=q()
          rotation.rightThumbMetacarpal=euler(.3,-.39,.34)
        })
      }
    }
    return {...Object.fromEntries(Object.entries(rotation).map(([b,r])=>[b,r.toArray()])),
      '@hips':position.toArray(), '@door':[door], ...Object.fromEntries(Object.entries(expression).map(([k,v])=>['$'+k,[v]]))}
  }
  const takes={}
  for(const [key,duration] of Object.entries(durations)){
    const frames=Math.round(fps*duration)
    const samples=Array.from({length:frames+1},(_,i)=>frame(key,i/fps))
    const tracks=[]
    for(const [name,start] of Object.entries(samples[0])){
      const data=[]
      let same=true
      for(const row of samples){
        let values=row[name]
        if(values.length===4&&data.length&&q().fromArray(data,data.length-4).dot(q().fromArray(values))<0)values=values.map(x=>-x)
        if(values.some((x,i)=>Math.abs(x-start[i])>1e-6))same=false
        data.push(...values)
      }
      if(same&&start.length===4&&Math.abs(start[3])>.99999999)continue
      if(same&&start.length===1&&start[0]===0)continue
      tracks.push([name,(same?start:data).map(n=>+n.toFixed(7))])
    }
    takes[key]={frames,tracks}
  }
  return {fps,takes}
}
