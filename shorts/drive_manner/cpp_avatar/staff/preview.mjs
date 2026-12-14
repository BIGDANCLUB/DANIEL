import * as T from 'three'
import {actors,frame,renderer,open,unit,view} from './view.mjs'
import {film} from './camera.mjs'

const $=id=>document.getElementById(id)
const poses=[
  ['Window','窓の外を示す',40],['Bow','お辞儀をする',50],['No','首を横に振る',25],
  ['Carry','両手で運ぶ',42],['Place','皿を置く',47],['Vowels','あいうえお',7],
  ['Stand','立ち姿',0],['T','Ｔポーズ',0]
]
const faces=[
  ['','動作に合わせる'],['smile','基本の笑顔'],['bow','お辞儀'],['troubled','こまり笑い'],['firm','きっぱり'],
  ['smilingEyes','笑った目'],['blink','まばたき'],['blinkLeft','左目を閉じる'],['blinkRight','右目を閉じる'],
  ['aa','あ'],['ih','い'],['ou','う'],['ee','え'],['oh','お'],['press','唇を合わせる'],
  ['lookLeft','左を見る'],['lookRight','右を見る'],['lookUp','上を見る'],['lookDown','下を見る'],
  ['happy','うれしい'],['relaxed','穏やか'],['angry','怒る'],['sad','悲しい'],['surprised','驚く']
]
let take='Carry',now=0,limit=0,playing=false,cued=false,yaw=0,tilt=0,lens='auto',last=0
const stage=renderer.domElement,headPos=new T.Vector3()
const clip=(v,lo,hi)=>Math.max(lo,Math.min(v,hi))
const pressed=(id,fn)=>{for(const b of $(id).children)b.setAttribute('aria-pressed',String(fn(b)))}
const seconds=()=>now/actors.vrm.takes.fps

function cameraPose(){
  const auto=take==='T'?{span:2080,y:625}:film(take,seconds())
  if(lens==='auto')return auto
  if(lens==='full')return {span:take==='T'?2080:1310,y:625,z:take==='Place'?135:0}
  const head=actors.vrm.vrm.humanoid.getRawBoneNode('head')
  head.localToWorld(headPos.set(0,32*unit,20*unit)).divideScalar(unit)
  const {x,y,z}=headPos
  if(lens==='head')return {span:285,x,y:1234-y+18,z}
  return {span:716,x,y:1234-y+185,z}
}
function paint(save=false){
  const choice=$('exp').value
  const exp=choice&&choice!=='smile'?{[choice]:1}:{}
  frame({kind:'vrm',take:take==='T'?null:take,showT:take==='T',time:seconds(),exp,override:!!choice,props:$('props').checked})
  const cam=cameraPose()
  cam.a=yaw+(cam.a||0)
  cam.pitch=clip(tilt+(cam.pitch||0),-65,65)
  cam.span*=100/Number($('zoom').value)
  const bg={none:null,cafe:'cafe',plain:0xf8f6f0}[$('bg').value]
  const scale=save?120:Math.max(44,Math.min(90,Math.round($('screen').clientWidth*devicePixelRatio/9)))
  view({...cam,w:9*scale,h:16*scale,bg})
  $('time').value=Math.round(now)
  $('stamp').value=seconds().toFixed(2)+' / '+(limit/actors.vrm.takes.fps).toFixed(2)
  pressed('angles',b=>Math.abs(Math.sin((cam.a-Number(b.dataset.a))*Math.PI/360))<.001)
}
function stop(){
  playing=false
  $('play').textContent='再生'
}
function resetCamera(next){
  yaw=tilt=0
  lens=next
  $('zoom').value=100
  pressed('lenses',b=>b.dataset.lens===lens)
}
function choose(name,pos){
  stop()
  take=name
  const data=actors.vrm.takes.takes[name]
  const still=name==='T'||name==='Stand'
  limit=still?0:data.frames
  now=pos
  cued=true
  $('play').disabled=$('time').disabled=still
  $('time').max=limit
  $('line').textContent=name==='T'?'Ｔポーズ':data.line
  pressed('moves',b=>b.dataset.take===take)
  resetCamera(still?'full':'auto')
  paint()
}
function tick(t){
  if(!playing)return
  now+=Math.max(0,t-last)*actors.vrm.takes.fps*Number($('speed').value)/1000
  last=t
  if(now>=limit){
    if($('loop').checked)now%=limit
    else {now=limit;stop()}
  }
  paint()
  if(playing)raf=requestAnimationFrame(tick)
}
let raf=0
function toggle(){
  if(!limit)return
  if(playing){stop();now=Math.round(now);paint();return}
  if(cued||now>=limit)now=0
  cued=false
  playing=true
  $('play').textContent='停止'
  last=performance.now()
  cancelAnimationFrame(raf)
  raf=requestAnimationFrame(tick)
}
function seek(value){
  stop()
  cued=false
  now=clip(value,0,limit)
  paint()
}
async function start(){
  if(!('DecompressionStream' in window))throw Error('最新版の Chrome または Edge で開いてください。')
  const blob=new Blob([Uint8Array.from(atob($('model').textContent),c=>c.charCodeAt(0))])
  $('model').remove()
  const data=await new Response(blob.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
  await open('vrm',data)
  $('screen').append(stage)
  for(const [name,label,pos] of poses){
    const b=document.createElement('button')
    b.dataset.take=name
    b.textContent=label
    let s=document.createElement('span')
    const player=actors.vrm.takes
    s.textContent=['T','Stand'].includes(name)?'静止':(player.takes[name].frames/player.fps).toFixed(1)+' 秒'
    b.append(s)
    b.onclick=()=>choose(name,pos)
    $('moves').append(b)
  }
  for(const [key,label] of faces)$('exp').add(new Option(label,key))
  for(const b of $('lenses').children)b.onclick=()=>{resetCamera(b.dataset.lens);paint()}
  for(const b of $('angles').children)b.onclick=()=>{
    if(lens==='auto')resetCamera(['Vowels','No'].includes(take)?'head':take==='Place'?'full':'bust')
    yaw=Number(b.dataset.a);tilt=0;paint()
  }
  $('play').onclick=toggle
  $('time').oninput=()=>seek(Number($('time').value))
  for(const name of ['exp','props','zoom','bg'])$(name).oninput=()=>paint()
  document.addEventListener('keydown',e=>{
    if(e.altKey||e.ctrlKey||e.metaKey||e.target.matches('select,input[type=checkbox]'))return
    if(e.code==='Space'&&!e.target.matches('button')){e.preventDefault();toggle()}
    if(!e.target.matches('input')&&(e.code==='ArrowLeft'||e.code==='ArrowRight')){
      e.preventDefault()
      seek(Math.round(now)+(e.code==='ArrowLeft'?-1:1))
    }
  })
  let drag
  stage.onpointerdown=e=>{
    drag={id:e.pointerId,x:e.clientX,y:e.clientY,a:yaw,p:tilt}
    stage.setPointerCapture(e.pointerId)
  }
  stage.onpointermove=e=>{
    if(!drag||drag.id!==e.pointerId)return
    yaw=drag.a-(e.clientX-drag.x)*270/stage.clientWidth
    tilt=clip(drag.p+(e.clientY-drag.y)*120/stage.clientHeight,-65,65)
    paint()
  }
  stage.onlostpointercapture=()=>{drag=null}
  stage.onwheel=e=>{
    e.preventDefault()
    $('zoom').value=Number($('zoom').value)*Math.exp(-.001*e.deltaY)
    paint()
  }
  $('save').onclick=()=>{
    seek(Math.round(now))
    paint(true)
    const link=document.createElement('a')
    link.download='staff_'+take+'_'+now+'.png'
    link.href=stage.toDataURL('image/png')
    link.click()
    paint()
  }
  window.onresize=()=>paint()
  choose('Carry',42)
  $('save').disabled=false
  $('wait').remove()
}
start().catch(e=>{
  $('wait').textContent='読み込みに失敗しました。'+e.message
  console.error(e)
})
