import {draw,open,meta} from './view.mjs'
import shots from './shots.cjs'
const $=id=>document.getElementById(id)
const {keep,shots:still}=shots
const face={y:138,z:6,span:317}
const upper={y:217,z:7,span:487}
const wide={y:506,z:4,span:1080,a:-26,follow:true}
const seated={...keep.drive_side,span:1350}
const poses={
 Notice:['そこ、２台分ですよ！',{'店の前':keep.notice,'顔のアップ':face,'胸から上':upper}],
 Waiting:['もう一台、待ってますよ。',{'店の前':keep.notice,'顔のアップ':face,'胸から上':upper}],
 StepBack:['一歩引く',{'横から':{...wide,a:74,z:-40},'正面から':{...wide,a:0},'表情':face}],
 CallStaff:['お店の人、呼びますね。',{'店の前':keep.notice,'顔のアップ':face,'胸から上':upper}],
 WalkToCafe:['店へ歩く',{'斜め前から':wide,'横から':{...wide,a:-89},'後ろから':{...wide,a:167}}],
 Itadakimasu:['いただきます。',{'笑顔':keep.itadakimasu,'プリンと手元':keep.cafe,'スプーン':{...still.bowed,span:403}}],
 Drive:['運転席',{'窓の外から':keep.drive_vertical,'横から':seated,'斜め前から':{...seated,a:39,span:1215,pitch:7},'右手':{...keep.grip,span:202},'左手':{...still.gripL,span:202},'膝とスカート':{...keep.knees,span:709}}],
 Vowels:['あいうえお',{'顔のアップ':face,'横顔':{...face,a:-90},'口の形':{y:143,z:45,span:81}}],
 Turn:['横を向く',{'正面から':upper,'毛先':{...upper,a:164},'イヤリング':{...upper,a:48,x:-20,y:133,span:143}}],
 RaiseHand:['手を上げる',{'手と顔':{y:342,z:0,x:-74,span:928},'全身':{...wide,a:4,x:-54},'後ろから':{...wide,a:155}}],
 Walk:['歩く・その場',{'全身':wide,'横から':{...wide,a:90},'後ろから':{...wide,a:180}}]
}
let key='Notice',version='v3',frame=22,frames={},playing=false,busy=true,start
const options=new Map()
function label(tag,parent,value){
  const e=document.createElement(tag)
  e.textContent=value
  parent.append(e);return e
}
for(const [k,[name]] of Object.entries(poses)){
  if(k==='Notice'||k==='Drive')label('h3',$('list'),k==='Drive'?'姿勢と動き':'案１の場面')
  const b=label('button',$('list'),name)
  options.set(k,[b,label('small',b,'')])
  b.onclick=()=>{if(!busy){pause();key=k;frame=0;changeCameraList();render()}}
}
function changeCameraList(){
  for(const [k,[b]] of options)b.classList.toggle('on',k===key)
  $('camera').replaceChildren()
  for(const name in poses[key][1])label('option',$('camera'),name)
  reset()
}
function reset(){
  $('angle').value=0;$('zoom').value=100;$('raise').value=0
}
function render(save=false){
  if(busy)return
  const base=poses[key][1][$('camera').value]
  const yaw=Number($('angle').value),zoom=Number($('zoom').value),adjust=Number($('raise').value)
  const span=base.span*100/zoom
  const alpha=$('alpha').checked
  const canvas=draw({...base,show:alpha?'studio':base.show,canvas:true,transparent:alpha,
    a:(base.a??0)+yaw,span,y:base.y+span*.005*adjust,time:frame/30,take:key,
    w:save?1080:540,h:save?1920:960})
  if(!canvas.parentNode)$('screen').replaceChildren(canvas)
  $('bar').max=frames[key];$('bar').value=frame
  $('timer').textContent=(frame/30).toFixed(2)+' / '+(frames[key]/30).toFixed(2)+' 秒'
  $('info').textContent=key+'    ／    '+frame+' コマ目    ／    '+(version==='vrm'?'VRM 1.0':'GLB')
  $('angleText').value=yaw+'°';$('zoomText').value=zoom+'%';$('raiseText').value=adjust
  return canvas
}
function pause(){
  playing=false;$('play').textContent='再生'
}
function step(d){
  if(busy)return
  pause();frame=Math.max(0,Math.min(frames[key],frame+d));render()
}
function tick(t){
  if(!playing||busy)return
  const f=Math.floor((t-start)*.03)%frames[key]
  if(frame!==f&&f>=0){frame=f;render()}
  requestAnimationFrame(tick)
}
$('play').onclick=()=>{
  if(busy)return
  if(playing)return pause()
  playing=true;$('play').textContent='停止'
  start=performance.now()-frame*1000/30
  requestAnimationFrame(tick)
}
$('prev').onclick=()=>step(-1)
$('next').onclick=()=>step(1)
$('bar').oninput=()=>{pause();frame=Number($('bar').value);render()}
$('camera').onchange=()=>{reset();render()}
$('reset').onclick=()=>{reset();render()}
for(const id of ['angle','zoom','raise','alpha'])$(id).oninput=()=>render()
$('png').onclick=()=>{
  if(busy)return
  pause()
  const a=document.createElement('a')
  a.download='minase_'+key+'_'+frame+'.png'
  a.href=render(true).toDataURL('image/png')
  a.click();render()
}
async function load(v){
  pause();busy=true
  for(const b of document.querySelectorAll('button,select,input'))b.disabled=true
  $('info').textContent='モデルを準備しています…'
  try{
    const str=atob($('data-'+v).textContent.trim())
    const bytes=new Uint8Array(str.length)
    for(let i=0;i<str.length;i++)bytes[i]=str.charCodeAt(i)
    const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
    await open(v,await new Response(stream).arrayBuffer())
    version=v;frames=Object.fromEntries(meta())
    for(const [k,[,sec]] of options)sec.textContent=(frames[k]/30).toFixed(1)+' 秒'
    $('glb').classList.toggle('on',v==='v3');$('vrm').classList.toggle('on',v==='vrm')
    for(const b of document.querySelectorAll('button,select,input'))b.disabled=false
    busy=false
    render()
  }catch(e){
    $('err').textContent='表示できません。WebGL 2 が有効な Chrome でお試しください。 '+e.message
    console.error(e)
  }
}
$('glb').onclick=()=>load('v3')
$('vrm').onclick=()=>load('vrm')
changeCameraList()
load('v3')
