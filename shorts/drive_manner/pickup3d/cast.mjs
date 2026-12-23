// DM-008 の人物：キララ＋子ども、警察官、水無瀬 v6、後ろの車の運転手。
import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {VRMLoaderPlugin} from '@pixiv/three-vrm'
import {belt} from '../cars3d/pose.js'
import {officer} from '../cpp_avatar/police/shots.mjs'
import {reach,notepad} from '../dm006/film/props.mjs'
import {driverPlayer} from '../cpp_avatar/mobs/driver.mjs'
import {kiraraWithChild} from './hug.mjs'
import {ease as E} from '../aori3d/motion.mjs'
const {sin,cos,PI}=Math, V=(...a)=>new T.Vector3(...a)
const VOW=['aa','ih','ou','ee','oh']
const pulse=(t,a,b,d=.16)=>E(t,a,a+d)*(1-E(t,b-d,b))
const blinks=(t,p=3.1,o=0)=>1-E(Math.abs(((t+o)%p)-p*.5),.02,.11)
const load=p=>new GLTFLoader().register(q=>new VRMLoaderPlugin(q)).loadAsync(new URL(p,import.meta.url).href)
export const K0={x:3.6,z:-.85}, P0={x:3.6,z:.85}
function prepare(root){root.traverse(o=>{if(!o.isMesh)return;o.frustumCulled=false;o.castShadow=true;for(const m of [o.material].flat())m.toneMapped=false})}
function mouthMeshes(root){const l=[];root.traverse(o=>{if(o.morphTargetDictionary?.aa!=null)l.push(o)});return l}

// 放置車両確認標章（簡略。実物の文言や番号は写さない）
function markProp(){
  const c=document.createElement('canvas');c.width=520;c.height=740;const x=c.getContext('2d')
  x.fillStyle='#ffd814';x.fillRect(0,0,520,740);x.strokeStyle='#23222a';x.lineWidth=12;x.strokeRect(18,18,484,704)
  x.fillStyle='#d3202c';x.fillRect(18,18,484,200);x.fillStyle='#fff';x.textAlign='center';x.font='900 92px "Noto Sans CJK JP"';x.fillText('駐車違反',260,152)
  x.fillStyle='#1d1c22';x.font='900 82px "Noto Sans CJK JP"';x.fillText('確認標章',260,330)
  x.fillStyle='#4b4326';for(let i=0;i<7;i++)x.fillRect(60,390+i*42,i%3==2?270:400,9)
  const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;map.anisotropy=8
  const g=new T.Group(),f=new T.Mesh(new T.PlaneGeometry(.148,.21),new T.MeshBasicMaterial({map,toneMapped:false}))
  const b=new T.Mesh(new T.PlaneGeometry(.148,.21),new T.MeshBasicMaterial({color:0xe9c53a,toneMapped:false}));b.rotation.y=PI;f.position.z=.0006
  g.add(f,b);return g
}
function photoScreen(){
  const c=document.createElement('canvas');c.width=912;c.height=512;const x=c.getContext('2d')
  x.fillStyle='#8fa3ad';x.fillRect(0,0,912,512);x.fillStyle='#6b7077';x.fillRect(0,330,912,182);x.fillStyle='#f5f3ee'
  x.beginPath();x.roundRect(250,150,410,230,34);x.fill();x.fillStyle='#2c3138';x.beginPath();x.roundRect(285,172,340,92,16);x.fill()
  x.fillStyle='#c0262e';x.fillRect(262,268,30,64);x.fillRect(618,268,30,64);x.fillStyle='#ffd83a';x.fillRect(300,205,86,44);x.fillStyle='#22252a';x.fillRect(300,364,64,40);x.fillRect(548,364,64,40)
  x.strokeStyle='#fff';x.lineWidth=9;for(const [a,b,s,t] of [[60,50,1,1],[852,50,-1,1],[60,462,1,-1],[852,462,-1,-1]]){x.beginPath();x.moveTo(a+70*s,b);x.lineTo(a,b);x.lineTo(a,b+60*t);x.stroke()}
  x.fillStyle='#ff3b41';x.beginPath();x.arc(790,410,22,0,7);x.fill()
  const m=new T.CanvasTexture(c);m.colorSpace=T.SRGBColorSpace;return m
}
async function seatedMinase(car){
  const g=await load('../cpp_avatar/out/minase_v6.vrm'),actor=g.scene,vrm=g.userData.vrm,em=vrm.expressionManager
  const bone=k=>vrm.humanoid.getRawBoneNode(k)??actor.getObjectByName(k),spec=car.getObjectByName('Car').userData,values={}
  vrm.lookAt?.update(0)
  for(const [k,a] of g.parser.json.extras.minasePerformance.takes.Drive.tracks){
    if(k[0]==='$')values[k.slice(1)]=a[a.length===1?0:36]
    else if(k==='@hips')bone('hips').position.fromArray(a)
    else bone(k).quaternion.fromArray(a,a.length===4?0:144)
  }
  bone('head').rotation.y=0;values.lookRight=0
  actor.position.fromArray(spec.driver_hip).sub(bone('hips').position);prepare(actor)
  const group=new T.Group();group.name='MinaseV6';const b=belt(spec,false);b.name='SeatBelt';group.add(actor,b);car.add(group)
  const h=bone('head').rotation.clone(),n=bone('neck').rotation.clone(),lips=mouthMeshes(actor)
  function pose(s){
    const {id,t}=s,u=s.cueU,v=s.voice,mine=v.who==='minase',amp=mine?v.amp:0
    const left=id==='1'?.06:.52, bow=id==='11'?pulse(u,.02,.50,.20):0, sigh=id==='27'?pulse(u,.0,.40,.16):0
    bone('head').rotation.copy(h);bone('neck').rotation.copy(n)
    bone('head').rotation.y+=.62*left+.02*sin(t*3);bone('neck').rotation.y+=.30*left
    bone('head').rotation.x+=.018*sin(t*5)+.20*bow+.10*sigh-(id==='15'?.035:0);bone('neck').rotation.x+=.10*bow+.04*sigh
    bone('head').rotation.z+=.018*sin(t*2.6)+(id==='1'?-.05:id==='15'?.055:id==='27'?-.06:0)
    const e={...values,blink:Math.max(blinks(t,3.3,.7),bow*.9,sigh*.75),worried:.45,lookLeft:.42*left}
    if(id==='1'){const o=pulse(t,.12,.95,.14);Object.assign(e,{surprised:.62*o,worried:.45-.15*o,blink:pulse(t,.98,1.18,.08)});bone('head').rotation.x-=.075*o;bone('neck').rotation.x-=.03*o}
    if(id==='15')Object.assign(e,{surprised:.35,worried:.3,blink:blinks(t,3.3,.2)})
    if(id==='27')e.worried=.55
    em.resetValues()
    for(const k of VOW)e[k]=mine?v.w[k]:0
    e.press=Math.max(0,1-amp)
    for(const [k,x] of Object.entries(e))if(em.getExpression(k))em.setValue(k,x)
    em.update()
    for(const o of lips){const d=o.morphTargetDictionary,m=o.morphTargetInfluences;for(const k of ['notice','surprised','sad','angry','happy','worried','smile','smilingEyes'])if(k in d)m[d[k]]=0
      if('press' in d){m[d.press]=1-amp;if('notice' in d)m[d.notice]=.2*amp}}
  }
  return {group,actor,vrm,bone,pose,car}
}
async function seatedMob(i,car){
  const g=await load('../cpp_avatar/mobs/out/mob'+i+'_v1.vrm'),world=car.getObjectByName('World')??car
  const spec=world.userData?.driver_hip?world.userData:car.getObjectByName('Car').userData,p=driverPlayer(g,spec)
  prepare(p.group);(car.getObjectByName('Car')??car).add(p.group)
  return {group:p.group,pose:t=>p.pose(.2,0,{aa:0,blink:blinks(t,3.7,i)})}
}

export async function createActors(root,queue){
  const [k,cop,minase,...mobs]=await Promise.all([kiraraWithChild(),officer(photoScreen(),'./out/police_v2.vrm'),seatedMinase(queue[1].root),seatedMob(2,queue[2].root),seatedMob(1,queue[3].root)])
  root.add(k.group,cop.root);prepare(cop.root)
  const pb=n=>cop.root.getObjectByName(n),note=notepad(cop.root),mark=markProp();cop.root.add(mark);mark.visible=false
  {const d=cop.player.tablet.getObjectByName('Display').clone();d.rotation.y=PI;d.position.z=-.0076;cop.player.tablet.add(d)}
  const kLips=mouthMeshes(k.root),pLips=mouthMeshes(cop.root)
  function lips(list,v,who,style){
    const on=v.who===who,a=on?v.amp:0
    for(const o of list)for(const [key,n] of Object.entries(o.morphTargetDictionary)){
      let x=0
      if(VOW.includes(key)&&on)x=v.w[key]*(style==='rant'?.54:.95)
      else if(style==='rant'){if(key==='rant')x=.78*a;else if(key==='angry')x=1-a}
      else if(key==='press')x=Math.max(0,1-a)
      o.morphTargetInfluences[n]=x
    }
  }
  function kirara(s){
    const {id,name,u,t,cry}=s,g=k.group,n=+id.replace(/\D/g,'')
    g.visible=n>=5;if(!g.visible)return
    let x=K0.x,z=K0.z,yaw=0,walk=0,dist=0
    if(id==='5'){const p=E(s.cueU,0,.80);x=5.55-1.95*p;z=-1.02+.17*p;yaw=-1.42*(1-E(s.cueU,.52,.86));walk=1-E(s.cueU,.66,.84);dist=1.95*p}
    g.position.set(x,.004,z);g.rotation.y=yaw
    const loud=s.voice.who==='kirara'?s.voice.amp:0,shake=loud*sin(t*17)
    let take='Rant',a=.3,beat=0,high=0,right='back',torso=[.055*loud,.02*loud*sin(t*9),0],head=[.02+.085*loud*sin(t*12),.03*sin(t*4),.03*sin(t*5.3)],neck=[.02,0,0]
    const face={angry:.93,blink:blinks(t,2.9,.3),lookLeft:0,lookRight:0,lookUp:0,lookDown:0,happy:0,rant:0}
    const jab=(w0,w1)=>{take='Point';a=w0+(w1-w0)*u;right='take'}
    if(id==='6a'){head[0]+=.20*pulse(u,.25,.85,.2);face.blink=pulse(u,.3,.7,.12)}
    if(id==='7'){torso[0]+=.05;head[2]-=.07;}
    if(id==='9'){if(name==='finger')jab(.45,1.15)}
    if(id==='12'){const o=pulse(s.cueU,.0,.62,.2);head[1]-=.85*o;neck[1]-=.42*o;face.lookRight=.75*o;torso[1]-=.18*o}
    if(id==='14a'){torso[0]-=.04;head[0]-=.06;if(name==='wave'){right='open';beat=t*1.5}}
    if(id==='14b'){const o=E(s.cueU,.02,.3);head[1]-=.58*o;neck[1]-=.26*o;head[2]+=.09*o;face.lookRight=.8*o;face.lookUp=.3*o;face.angry=.93-.45*o;face.sad=.25*o}
    if(id==='17'){head[2]+=.10*sin(t*7);head[0]-=.05;right='open';beat=t*1.6}
    if(id==='18'||id==='24'||id==='8'){head[1]+=.42;head[0]+=.10;face.lookLeft=.5;face.angry=.7}
    if(id==='19'){const o=E(s.cueU,.02,.28);head[0]-=.30*o;neck[0]-=.17*o;torso[0]-=.05*o;face.lookUp=.6*o;face.sad=.5;face.angry=.6;right='open';beat=t*1.1;high=-.55}
    if(id==='21'){torso[0]+=.05+.03*sin(t*9);head[2]+=.07*sin(t*8);right='open';beat=t*1.9}
    if(id==='23'){const f={point:[.15,.8],finger:[.80,1.15],angry:[1,1.3],pointWide:[.4,1.1]}[name];if(f)jab(...f);torso[0]+=.05}
    if(id==='26'){torso[0]+=.07;head[0]+=.05;head[2]+=.05*sin(t*11)}
    if(id==='28'){torso[0]+=.05;head[2]+=.06*sin(t*10);if(name!=='angry'){right='open';beat=t*1.8}}
    if(['10','13','16','20','22','25'].includes(id)){head[2]+=.05;head[0]-=.04;torso[1]+=.05*sin(t*2)}
    head[1]+=.045*shake
    const sob=cry,kick=id==='24'?1:.10*cry
    k.pose({take,t:a,face,torso,head,neck,right,beat,high,seconds:t,sob,kick,grip:id==='18'?1:.3*cry,startle:id==='8'?pulse(u,0,.45,.1):0})
    if(walk>0){ // 早足。腕と子はそのまま、足だけ
      const ph=dist/.98
      for(const [side,o] of [['left',0],['right',.5]]){
        const c=(ph+o)%1,sw=Math.max(0,sin((c-.5)*2*PI)),zz=(c<.5?.23-c*.92:-.23+.46*E(c,.5,1))*walk,b=.55*sw*walk+.08
        const pitch=-Math.atan2(zz,.70)-b*.52;k.bone(side+'UpperLeg').rotation.x=pitch;k.bone(side+'LowerLeg').rotation.x=b;k.bone(side+'Foot').rotation.x=-b-pitch+.25*sw*walk
      }
      g.position.y-=.022*walk*sin(ph*2*PI)**2
    }
    lips(kLips,s.voice,'kirara','rant')
  }
  function police(s){
    const {id,name,u,t}=s,r=cop.root,n=+id.replace(/\D/g,'')
    const at=n<=4;r.position.set(at?2.02:P0.x,.004,at?.40:P0.z)
    let yaw=at?-PI/2:PI,take='Talk',a=.2+(t%1.9),writing=false,lift=0
    const e={blink:blinks(t,3.4,1),troubled:.25,firm:.35,sad:0,lookDown:0,lookLeft:0,lookRight:0,surprised:0}
    const speaking=s.voice.who==='police';let hy=.0,hx=.02,hz=0
    if(id==='1'||id==='2'){take='Stand';a=.5}
    if(id==='3'){take='Window';a=1.0+.1*sin(t*3);if(name==='call'){take='Talk';a=.4+u;yaw=-PI/2+1.9;hy=.45*sin(u*4)}else hy=.22*sin(t*2.2)}
    if(id==='4'){take=name==='mark'?'Stand':'Tablet';a=1.1+.4*u;yaw=name==='mark'?-PI/2:-PI/2-.15}
    if(id==='5'){take='Stand';a=.6;yaw=PI-.55*(1-E(s.cueU,.25,.6));e.surprised=.35;hy=-.35*E(s.cueU,.05,.3)*(1-E(s.cueU,.5,.9))}
    if(['7','8','9','12'].includes(id)){take='Stand';a=.5;e.troubled=.6;hx=-.03}
    if(['14a','14b','19','21','28'].includes(id)){writing=true;take='Stand';hx=.16;e.lookDown=.4;if(id==='21')hx=.02}
    if(id==='13'){writing=name==='writing';take='Stand';hx=name==='writing'?.22*(1-E(s.cueU,.15,.45)):.03}
    if(id==='17'||id==='18'||id==='24'){take='Stand';a=.7;e.troubled=.7}
    if(id==='22'){take='Stand';e.surprised=.7;e.troubled=.55;e.firm=0;e.blink=Math.max(pulse(u,.35,.5,.06),pulse(u,.58,.73,.06));hz=.10*E(s.cueU,.1,.5);hx=-.04;writing=true;lift=.03}
    if(id==='23'||id==='26'){take='Stand';e.troubled=.95;e.surprised=.3;hx=-.09;hy=.05*sin(t*8)}
    if(id==='25'){take='Stand';e.troubled=1;e.sad=.4;e.firm=0;hx=.10;hz=-.07;e.lookDown=.3}
    if(id==='16')yaw=PI-.62*E(s.cueU,0,.28)
    if(id==='27'){take='Stand';writing=true;hx=.18}
    cop.player.seek(take,a,e);r.rotation.y=yaw
    pb('head').rotation.x+=hx+.03*sin(t*7)*(speaking?1:.3);pb('head').rotation.y+=hy+.02*sin(t*3);pb('head').rotation.z+=hz
    note(writing?t*(lift?0:1):0,writing,lift)
    // 手で示す：手のひらを開き、指はそろえる
    const show=(side,wrist,dir,thumb,q)=>{const s0=side==='left'?1:-1,rest=V(s0*.24,.86,.05).lerp(V(...wrist),q);reach(r,r,side,rest.toArray(),[s0,-1,-.3],dir,thumb,.10+.25*(1-q))}
    const up=E(s.cueU,.02,.24)
    if(id==='6b')show('left',[.30,1.30,.40],[.18,.16,1],[-.3,1,0],up)
    if(id==='10')show('left',[.42,1.24,.32],[.62,.05,.8],[-.2,1,.1],up)
    if(id==='16')show('right',[-.46,1.26,.14],[-1,.10,-.10],[.05,1,.1],up)
    if(id==='20')show('left',[.47,1.20,.20],[1,-.04,.25],[-.05,1,.1],up)
    if(id==='25'){show('left',[.20,1.12,.34],[-.25,.75,.6],[-.6,.3,-.5],up);show('right',[-.20,1.12,.34],[.25,.75,.6],[.6,.3,-.5],up)}
    mark.visible=(id==='4'&&name==='mark')||id==='5'||id==='6a'
    if(mark.visible){const q=id==='4'?[-.10,1.22,.40]:[-.22,1.02,.26];reach(r,r,'right',q,[-1,-1,-.3],[.25,.45,.86],[.55,.75,-.3],.35)
      mark.position.set(q[0]+.055,q[1]+.135,q[2]+.115);mark.rotation.set(-.12,PI+(id==='4'?.25:.4),.05)}
    lips(pLips,s.voice,'police','calm')
    r.updateMatrixWorld(true)
  }
  function pose(s){
    kirara(s);police(s);minase.pose(s);for(const m of mobs)m.pose(s.t)
  }
  return {kirara:k,police:cop,minase,mobs,mark,pose}
}
