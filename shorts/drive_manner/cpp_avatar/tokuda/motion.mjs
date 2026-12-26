import {createRequire} from 'node:module'
import {seated} from '../mobs/rig.mjs'
const require=createRequire(import.meta.url)
const lib=require('./dependencies.cjs')
const T=require(lib+'/three')
const {walker}=requireFromSource('../../sa3d/walk.mjs')
function requireFromSource(file){
 const js=require(lib+'/esbuild').buildSync({entryPoints:[file],format:'cjs',platform:'node',bundle:true,write:false,nodePaths:[lib]}).outputFiles[0].text
 const mod={exports:{}}
 new Function('module','exports','require',js)(mod,mod.exports,require)
 return mod.exports
}
const fps=30
const V=(...a)=>new T.Vector3(...a),Q=()=>new T.Quaternion()
const rot=(x,y,z)=>Q().setFromEuler(new T.Euler(x,y,z,'YXZ'))
const ease=(t,a,b)=>T.MathUtils.smoothstep(t,a,b)
const {sin,cos,PI}=Math
const sides=[-1,1],digits=['Index','Middle','Ring','Little']
const sideName=s=>s===1?'left':'right'
function basis(axis,back){
 const x=axis.clone().normalize(),z=V().crossVectors(x,back).normalize(),y=V().crossVectors(z,x)
 return Q().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z))
}
export function performance(doc,spec){
 const joints={},base={},root=new T.Group()
 doc.nodes.slice(0,52).forEach(n=>{
  const b=new T.Bone()
  b.name=n.name
  joints[n.name]=b
  b.position.fromArray(n.translation)
  base[n.name]=b.position.clone()
 })
 doc.nodes.slice(0,52).forEach(n=>n.children?.forEach(i=>joints[n.name].add(joints[doc.nodes[i].name])))
 const bone=k=>joints[k]
 root.add(joints.hips)
 const walk=walker(root,bone,{stride:.92})
 const at=(s,k)=>bone(sideName(s)+k)
 function fingers(s,curl,thumb=0){
   for(const [i,d] of digits.entries())
    for(const [j,part] of ['Proximal','Intermediate','Distal'].entries())
     at(s,d+part).rotation.z=-s*curl*([.74,.95,.67][j]+i*.041)
   at(s,'ThumbMetacarpal').rotation.set(.29*thumb,.41*s*thumb,-.57*s*thumb,'ZXY')
   at(s,'ThumbProximal').rotation.set(.21*thumb,0,-.18*s*thumb)
   at(s,'ThumbDistal').rotation.set(0,-.39*s*thumb,-.13*s*thumb)
 }
 function arm(s,wrist,handQ,curl=.22,spread=.48){
  const b=k=>at(s,k),upper=b('UpperArm'),lower=b('LowerArm'),hand=b('Hand')
  const a=lower.position.length(),l=hand.position.length()
  const start=upper.getWorldPosition(V()),d=wrist.clone().sub(start)
  const distance=T.MathUtils.clamp(d.length(),Math.abs(a-l)+.001,a+l-.001)
  d.normalize()
  const pole=V(s*spread,-1,-.22)
  pole.addScaledVector(d,-d.dot(pole)).normalize()
  const along=(a*a-l*l+distance*distance)/(2*distance)
  const elbow=start.clone().addScaledVector(d,along).addScaledVector(pole,Math.sqrt(a*a-along*along))
  const qa=basis(elbow.clone().sub(start).multiplyScalar(s),V(s,.32,.08))
  const qb=basis(wrist.clone().sub(elbow).multiplyScalar(s),V(s,.08,.54))
  upper.quaternion.copy(upper.parent.getWorldQuaternion(Q()).invert()).multiply(qa)
  lower.quaternion.copy(qa.invert()).multiply(qb)
  hand.quaternion.copy(qb.invert()).multiply(handQ)
  fingers(s,curl,curl)
  return elbow
 }
 const takes={}
 for(const [name,frames] of Object.entries({Stand:90,Walk:60,Pay:90,Fan:90,Type:72,TypeSeated:72,Laugh:78,Shock:72,Drive:90})){
  const tracks={}
  for(let i=0;i<=frames;i++){
   const t=i/fps,phase=2*PI*i/frames
   for(const b of Object.values(joints)){b.quaternion.identity();b.position.copy(base[b.name])}
   const put=(key,...vals)=>(tracks[key]??=[]).push(...vals.map(x=>+x.toFixed(7)))
   function item(key,pos,q=Q()){
     put(':'+key,...pos.toArray())
     put('~'+key,...q.toArray())
   }
   const pulse=(a,b,c,d)=>ease(t,a,b)*(1-ease(t,c,d))
   const face={blink:pulse(2.09,2.18,2.20,2.31)}
   const sitting=name==='Drive'||name==='TypeSeated'
   if(sitting){
     face.lap=1
     const pose=seated(T,bone,2,{...spec,floor_y:spec.floor_y-.007})
     for(const s of sides)for(const d of digits)at(s,d+'Proximal').rotation.z+=s*.412
     joints.hips.position.fromArray(spec.driver_hip).add(new T.Vector3(...pose.offset))
     joints.head.rotation.y=.118*sin(phase)
     face.lookLeft=Math.max(0,.25*sin(phase))
     face.lookRight=Math.max(0,-.25*sin(phase))
   }else{
    for(const s of sides){
     at(s,'UpperArm').rotation.z=-s*1.39
     at(s,'LowerArm').rotation.set(0,-s*.058,-s*.088)
     at(s,'Hand').rotation.z=-s*.125
     fingers(s,.18)
    }
    joints.chest.rotation.x=.014*sin(phase)
    joints.head.rotation.y=.037*sin(phase)
   }
   if(name==='Walk'){
     walk.step(t*.92)
     joints.hips.position.z+=t*.92
   }
   if(name==='Type'||name==='TypeSeated'){
     const buzz=sin(phase*14),hit=cos(phase*14)
     const c=joints.hips.position.clone().add(V(.003*buzz,.306+.006*hit,.279+.004*buzz))
     const tilt=rot(-.24,.028*hit,.026*buzz)
     item('Phone',c,tilt)
     joints.spine.rotation.x=-.113
     joints.chest.rotation.x=-.046+.012*hit
     joints.neck.rotation.x=.126
     joints.head.rotation.set(.34+.025*buzz,.011*hit,.02*buzz)
     face.typeGrip=1;face.typing=.97;face.blink=0;face.lookDown=.37
     for(const s of sides){
       const wrist=V(.119*s,-.033,-.011).applyQuaternion(tilt).add(c)
       const q=tilt.clone().multiply(basis(V(-1,.13*s,.431*s),V(.4*s,0,1)))
       arm(s,wrist,q,.148,.92)
       for(const d of digits)at(s,d+'Proximal').rotation.z=-s*.337
       at(s,'ThumbMetacarpal').rotation.set(.31+.055*s*hit,.11*s,-s*(.667+.046*s*buzz),'ZXY')
       at(s,'ThumbProximal').rotation.z=s*(.27-.12*hit*s)
       at(s,'ThumbDistal').rotation.z=.27*s
     }
   }
   if(name==='Fan'){
     const show=pulse(.08,.87,2.31,2.91),wag=.12*show*sin(phase*4)
     joints.head.rotation.set(-.06*show,-.1*show,.148*show)
     face.smug=show; face.blink=0
     const c=V(-.172-.041*show,.94+.268*show+.009*sin(phase*5),.328-.054*show)
     const q=rot(-.2,-.24,.18+wag)
     item('Receipts',c,q)
     arm(-1,V(-.086,-.042,-.007).applyQuaternion(q).add(c),q.clone().multiply(basis(V(-1,-.26,-.28),V(-.3,0,1))),.32,.96)
     const elbow=arm(1,V(.29,.993,.248),basis(V(.2,.54,1),V(1,0,-.33)),.75,.92)
     item('Bag',elbow.add(V(.031,-.016,.043)),rot(0,-.56,.057*sin(phase)))
   }
   if(name==='Pay'){
     const down=ease(t,.12,.81),extend=pulse(.94,1.64,2.39,2.95),release=ease(t,.74,.99)
     const c=V(-.111-.058*down,.987-.111*down,.292+.129*down)
     item('Gum',c,rot(0,-.22,0))
     item('Candy',c.clone().add(V(.056,.005,.008)),rot(0,.27,0))
     joints.spine.rotation.x=-.1*down
     joints.head.rotation.x=.26*(1-release)-.03*extend
     face.smug=.67*extend
     const w=c.clone().add(V(-.023+.09*extend,.055+.082*release+.081*extend,-.082-.089*release+.163*extend))
     const hand=basis(V(-.29,.32,-1),V(-.23,1,.21)).slerp(basis(V(-.09,-.03,-1),V(-.22,-1,0)),release)
     arm(-1,w,hand,.73-.56*release,.62)
     arm(1,V(.238,.91,.157),basis(V(.24,-.93,.38),V(1,.19,.13)),1,.55)
     item('Bag',at(1,'Hand').getWorldPosition(V()).add(V(.007,-.072,.026)),rot(0,-1.31,.04*sin(phase)))
   }
   if(name==='Laugh'){
    const a=pulse(.02,.42,2.08,2.57),beat=sin(phase*6)
    joints.spine.rotation.x=a*(.14+.023*beat)
    joints.chest.rotation.x=a*(.111+.029*beat)
    joints.head.rotation.x=-a*(.104+.028*beat)
    face.laugh=a*(.91+.09*beat);face.blink=0
    arm(-1,V(-.246,.975+a*(.281+.026*beat),.249-.095*a),basis(V(.26,-.91,-.28),V(-1,0,.6)),1.32,1)
    arm(1,V(.142,.93+.055*a,.217),basis(V(-1,.11,.36),V(.34,0,1)),.36,.67)
   }
   if(name==='Shock'){
    const a=ease(t,.12,.39),shake=.007*sin(phase*9)*a
    joints.spine.rotation.x=.11*a
    joints.head.rotation.set(.08*a,shake,.013*a)
    face.pale=a;face.pale_marks=ease(t,.43,.68);face.blink=0
    for(const s of sides)arm(s,V(s*(.225+shake),.96+.134*a,.204+.022*a),basis(V(.35,s,.32*s),V(0,0,1)),.081,1.17)
   }
   put('@hips',...joints.hips.position.toArray())
   for(const b of Object.values(joints))put(b.name,...b.quaternion.toArray())
   for(const [key,val] of Object.entries(face))put('$'+key,val)
  }
  for(const [key,row] of Object.entries(tracks)){
   const n=row.length/(frames+1)
   if(row.every((x,i)=>row[i%n]===x))tracks[key]=row.slice(0,n)
  }
  takes[name]={frames,tracks:Object.entries(tracks)}
 }
 return {fps,takes}
}
