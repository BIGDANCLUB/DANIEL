// A blocking figure for Kirara. Local origin at the hip. Replace the whole
// factory in createSet({driverFactory}) when the separate VRM is available.
import * as T from 'three'
import {ease} from './motion.mjs'

const V=(...a)=>new T.Vector3(...a)
const up=V(0,1,0)
const lerp=T.MathUtils.lerp
const surface=(color,roughness=.73,metalness=0)=>new T.MeshStandardMaterial({color,roughness,metalness})
const peach=surface(0xffd0ac),pink=surface(0xe47979),rib=surface(0xb75664),pants=surface(0x333348)
const hair=surface(0xaf6b36,.41),streak=surface(0xe2a765,.46),gold=surface(0xffc687,.17,.68)
const sole=surface(0xede9e3),ink=surface(0x23202a),lip=surface(0xa7454d)
const sphere=new T.SphereGeometry(1,22,16)
function mesh(parent,geo,m,pos=[0,0,0]){
  const o=new T.Mesh(geo,m)
  o.castShadow=o.receiveShadow=true
  o.position.fromArray(pos);parent.add(o)
  return o
}
function oval(parent,m,pos,scale){
  const o=mesh(parent,sphere,m,pos)
  o.scale.fromArray(scale)
  return o
}
function row(parent,m,samples,k=1){
  const profile=samples.map(([y,r])=>new T.Vector2(r,y))
  const o=mesh(parent,new T.LatheGeometry(profile,32),m)
  o.scale.z=k
  return o
}
function curve(parent,m,points,radius){
  return mesh(parent,new T.TubeGeometry(new T.CatmullRomCurve3(points.map(p=>V(...p))),18,radius,8),m)
}

function chain(root,upper,lower,hue,r,leg=false){
  const segment=(length,width)=>row(root,hue,[
    [-.066,.001],[-.044,.71*width],[-.011,.961*width],[.068,width],
    [length*.59,.885*width],[length*.89,.779*width],[length,.74*width],
    [length+.029,.54*width],[length+.041,.001]])
  const a=segment(upper,r),b=segment(lower,r*.838)
  const pivot=oval(root,hue,[0,0,0],[r*.834,r*.82,r*.837])
  const cuff=oval(root,leg?pants:rib,[0,0,0],[r*.697,.027,r*.697])
  const attach=new T.Group()
  root.add(attach)
  function place(o,p,q,l){
    o.position.copy(p)
    const d=q.clone().sub(p)
    o.scale.y=d.length()/l
    o.quaternion.setFromUnitVectors(up,d.normalize())
  }
  function reach(from,to,bend){
    const axis=to.clone().sub(from)
    const d=Math.min(upper+lower-.001,axis.length())
    axis.normalize()
    const length=(d*d+upper*upper-lower*lower)/(2*d)
    const h=Math.sqrt(Math.max(0,upper*upper-length*length))
    const pole=bend.addScaledVector(axis,-axis.dot(bend)).normalize()
    const joint=from.clone().addScaledVector(axis,length).addScaledVector(pole,h)
    pivot.position.copy(joint)
    place(a,from,joint,upper)
    place(b,joint,to,lower)
    cuff.position.copy(to).lerp(joint,.04)
    cuff.quaternion.copy(b.quaternion)
    attach.position.copy(to)
    attach.quaternion.copy(b.quaternion)
  }
  return {attach,reach,pivot}
}

export function standin(car) {
  const group=new T.Group(), body=new T.Group(), face=new T.Group()
  group.name='Kirara_StandIn'
  group.add(body);body.add(face);car.add(group)
  oval(group,pants,[0,.003,-.001],[.158,.107,.103])
  row(body,pink,[[-.023,.044],[-.014,.16],[.016,.167],[.069,.151],[.17,.133],
    [.25,.141],[.329,.168],[.389,.169],[.423,.144],[.444,.092],[.45,.048],[.451,0]],.689)
  row(body,rib,[[-.014,.161],[-.01,.165],[.019,.169],[.031,.166]],.7)
  row(body,peach,[[.409,.047],[.552,.048]],.974)
  row(body,rib,[[.414,.103],[.441,.098],[.452,.085],[.456,.061],[.451,.047]])
  curve(body,rib,[[0,.006,.118],[0,.162,.095],[0,.348,.118],[0,.414,.096],[0,.45,.079]],.004)
  oval(body,gold,[0,.395,.107],[.008,.016,.005])
  face.position.y=.508
  oval(face,peach,[0,.089,.012],[.104,.135,.106])
  oval(face,peach,[0,.063,.109],[.012,.017,.014])
  oval(face,hair,[0,.122,-.026],[.117,.133,.13])
  const pony=new T.Group()
  face.add(pony);pony.position.set(0,.192,-.103)
  oval(pony,rib,[0,.008,0],[.052,.038,.047])
  oval(pony,hair,[0,.039,-.06],[.073,.071,.079])
  oval(pony,streak,[0,-.045,-.073],[.059,.115,.056]).rotation.x=.26
  curve(face,lip,[[-.023,.021,.105],[0,.023,.106],[.023,.021,.105]],.0028)
  for(const s of [-1,1]){
    oval(face,peach,[s*.101,.061,0],[.018,.034,.02])
    mesh(face,new T.TorusGeometry(.021,.0034,8,20),gold,[s*.107,.021,.019]).rotation.y=s*.71
    oval(face,hair,[s*.093,.147,.045],[.038,.084,.051]).rotation.z=.22*s
    curve(face,streak,[[0,.234,.044],[s*.059,.197,.097],[s*.094,.129,.081],[s*.106,.044,.045]],.009)
    curve(face,ink,[[s*.022,.085,.116],[s*.048,.09,.107],[s*.069,.095,.092]],.0034)
    curve(face,hair,[[s*.021,.109,.113],[s*.047,.12,.106],[s*.067,.121,.093]],.005)
    oval(face,ink,[s*.044,.078,.108],[.007,.011,.005])
  }
  const belt=new T.Group()
  body.add(belt)
  curve(belt,ink,[[-.207,.546,-.097],[-.134,.434,.069],[-.061,.34,.124],[.08,.167,.096],[.213,.003,.091]],.018)
  curve(belt,ink,[[-.194,.022,.034],[-.096,.068,.117],[.088,.062,.12],[.213,.003,.091]],.018)
  const limbs=[-1,1].map(s=>{
    const arm=chain(group,.25,.238,pink,.057)
    const leg=chain(group,.399,.387,pants,.088,true)
    oval(arm.attach,peach,[0,.047,0],[.034,.061,.028])
    const finger=oval(arm.attach,peach,[0,.11,.008],[.012,.054,.013])
    oval(arm.attach,peach,[-s*.021,.038,-.018],[.019,.031,.015])
    oval(leg.attach,sole,[0,-.043,.036],[.056,.054,.123])
    oval(leg.attach,ink,[0,-.082,.036],[.056,.017,.119])
    oval(leg.attach,sole,[0,-.021,-.009],[.057,.064,.074])
    oval(leg.attach,pink,[0,-.019,.072],[.047,.014,.031])
    return {s,arm,leg,finger}
  })

  function pose(state){
    const {seconds:t,driver:d,wagon:w}=state
    const {swivel,out,step,walk}=d
    const phase=d.distance/1.37
    const bob=.035*Math.cos(phase*4*Math.PI)*walk
    const hip=lerp(.726,.868,out)+bob*.6
    group.position.set(d.x,hip,d.z)
    group.rotation.y=d.yaw
    const lean=.28*swivel*(1-step)+.073*walk+.174*d.point+.056*d.facePolice
    body.rotation.set(lean,Math.sin(2*Math.PI*phase)*walk*.093,.025*walk*Math.cos(2*Math.PI*phase))
    face.rotation.set(-.59*lean+.107*swivel*(1-step),
       .88*(ease(t,6.02,6.58)-ease(t,7.02,7.63))-.41*(ease(t,11.87,12.28)-ease(t,12.7,13.08)),.016)
    pony.rotation.x=.24*walk*Math.sin(4*Math.PI*phase)
    belt.visible=t<11.91
    for(const {s,arm,leg,finger} of limbs){
      const u=(phase+(s>0?.5:0))%1
      const swing=Math.max(0,Math.sin((u-.5)*Math.PI*2))
      const z=u<.5?.3425-1.37*u:-.3425+.685*ease(u,.5,1)
      const foot=V(s*.098,.38-hip,.615)
      // Leading right shoe drops outside first. Lift the second shoe over the sill.
      const plant=s<0?ease(t,12.416,12.972):ease(t,12.821,13.372)
      foot.lerp(V(s*.101,.098-hip,.205),plant)
      foot.y+=.089*Math.sin(Math.PI*plant)
      foot.lerp(V(s*.102,.098-hip+.137*swing*walk,walk*z),step)
      leg.reach(V(s*.079,0,.003),foot,V(.14*s,.07,1))
      leg.attach.rotation.set(-.22*(1-plant)+.39*walk*swing,s*.088,0)
      const shoulder=V(.156*s,.398,-.004).applyQuaternion(body.quaternion)
      const steer=-w.steering*9.65
      const hand=V(s*.191*Math.cos(steer),.302+s*.16*Math.sin(steer),.365)
      const away=ease(t,11.655,12.379)
      const free=V(s*(.223+.028*Math.sin(t*5)*d.facePolice),-.076+.055*walk,.038-z*walk*.632)
      free.z+=.139*swivel*(1-step)
      free.y+=.233*swivel*(1-step)
      hand.lerp(free,away)
      const point=s<0?d.point:0
      hand.lerp(V(-.121,.37+.032*Math.sin(t*6.6),.379),point)
      if(s>0)hand.lerp(V(.221,.242+.055*Math.sin(6*t),.26),d.facePolice)
      arm.reach(shoulder,hand,V(s*.54,-1,-.55))
      finger.visible=point>.58
      if(finger.visible)arm.attach.quaternion.setFromUnitVectors(up,V(0,-.02,1).normalize())
    }
  }
  return {group,body,limbs,pose}
}
