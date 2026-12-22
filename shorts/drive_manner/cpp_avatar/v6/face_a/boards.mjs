// Side-by-side renders from one lens. The server resolves v5 to the actual
// immutable approved A file and v6 to this directory's current candidate.
import {draw,open} from '../../v5/studio.mjs'
import {sheet} from '../../v5/sheets.mjs'
const ink='#20243b',green='#21665d',peach='#f1c7ab'
const steel='#ebe9e7'
const portrait={span:172,y:84,bg:0xffffff,light:'day'}
function board(title,sub,width,height){
  const g=sheet(width,height)
  g.box(0,0,width,128,ink)
  g.box(33,27,5,74,peach)
  g.text(58,43,title,39,'white',700)
  g.text(59,92,sub,23,'#ece6e0')
  g.text(width-40,47,'水無瀬　/　A',32,peach,700,'right')
  return g
}
function label(g,x,y,w,name,accent=false){
  g.text(x+.5*w,y+23,name,25,accent?green:ink,700,'center')
  g.box(x,y+46,w,3,accent?green:steel)
}
function strip(g,label,x,y,w){
  g.box(x,y,w,54,steel)
  g.text(x+19,y+25,label,26,ink,700)
}
async function pic(key,opts){
  await open(key)
  return draw(key,opts)
}
export function tasks(mode,argv){
  const jobs=[['turn','compare_a'],['overlay','overlay_a'],['expressions','compare_expressions_a']]
  if(mode==='matrix')return (argv.length?argv:['depth','mixes','blends','lights']).map(k=>({type:k,name:'compare_'+k+'_a'}))
  return jobs.filter(([k])=>!argv.length||argv.includes(k)).map(([type,name])=>({type,name}))
}
export async function build({type}){
  if(type==='turn')return turn()
  if(type==='overlay')return overlay()
  if(type==='expressions')return expressions()
  const {matrix}=await import('./tests.mjs')
  return matrix(type,{board,strip,headings:(g,items,x,y,w,gap)=>items.forEach((k,i)=>label(g,x+(w+gap)*i,y-22,w,k)),pic})
}
async function turn(){
  const angles=[0,15,30,45,60,90,135,180]
  const w=834,h=894,x0=24,step=2*w+45,row=h+74
  const g=board('承認済み A と修正版　／　8方向','各組の左が A、右が修正版。同じカメラと昼の光で、顔の形、分け目、頬の短い毛、耳と首のつながりを比較。',2*step+21,143+4*row)
  for(const [i,yaw] of angles.entries()){
    const x=x0+step*(i%2),y=143+row*Math.floor(i/2)
    for(const [j,k] of ['v5','v6'].entries()){
      const xx=x+j*(w+9)
      label(g,xx,y,w,yaw+'°　'+(j?'A 修正版':'承認済み A'),!!j)
      g.place(await pic(k,{w,h,yaw,...portrait,y:87}),xx,y+55)
    }
  }
  return {jpg:g.jpg()}
}
function snapshot(canvas){
  const {width,height}=canvas
  const layer=document.createElement('canvas')
  layer.width=width
  layer.height=height
  const c=layer.getContext('2d',{willReadFrequently:true})
  c.drawImage(canvas,0,0)
  return {layer,pixels:c.getImageData(0,0,width,height)}
}
// Measure in the lossless frame, before any JPEG encoding. Never use
// image registration, a second framing pass or a per-model alignment.
function difference(a,b,box){
  const [x,y,w,h]=box
  let changed=0,over2=0,sum=0,max=0
  for(let j=y;j<y+h;j++)for(let i=x;i<x+w;i++){
    const o=(j*a.width+i)*4
    let peak=0
    for(let c=0;c<3;c++){
      const d=Math.abs(a.data[o+c]-b.data[o+c])
      peak=Math.max(d,peak)
      sum+=d
    }
    max=Math.max(max,peak)
    if(peak>0)changed++
    if(peak>2)over2++
  }
  return {box,changed,over2,max,mae:+(sum/(w*h*3)).toFixed(5)}
}
async function overlay(){
  const w=703,h=861,dx=w+11,dy=h+75
  const g=board('A との重ね合わせ　／　各 50 %','承認時と同じ倍率で撮影。左から A、修正版、等分の重ね、画素差。右端は変化した場所だけを明るく表示。',4*dx+41,149+4*dy)
  const views={}
  for(const [row,yaw] of [0,-35,45,55].entries()){
    const opts={w,h,...portrait,yaw},y=145+row*dy
    const a=snapshot(await pic('v5',opts)),b=snapshot(await pic('v6',opts))
    for(const [i,l] of ['承認済み A','A 修正版','50 % 重ね','差分 × 4'].entries())
      label(g,25+i*dx,y,w,yaw+'°　'+l,i===2)
    const yy=y+54
    g.place(a.layer,25,yy)
    g.place(b.layer,25+dx,yy)
    g.place(a.layer,25+2*dx,yy)
    g.ctx.globalAlpha=.5
    g.place(b.layer,25+2*dx,yy)
    g.ctx.globalAlpha=1
    const d=new ImageData(w,h)
    for(let i=0;i<d.data.length;i+=4){
      const t=Math.max(...[0,1,2].map(c=>Math.abs(a.pixels.data[i+c]-b.pixels.data[i+c])))
      d.data[i]=21+4*t
      d.data[i+1]=22+3.83*t
      d.data[i+2]=34+3.35*t
      d.data[i+3]=255
    }
    g.ctx.putImageData(d,25+3*dx,yy)
    const stats=box=>difference(a.pixels,b.pixels,box)
    views[yaw]={all:stats([0,0,w,h])}
    if(yaw===0){
      views[yaw].eyesAndBrows=stats([173,422,357,175])
      views[yaw].noseAndLips=stats([277,598,149,174])
      views[yaw].fringe=stats([172,144,358,336])
    }else if(yaw===-35){
      views[yaw].eyesAndBrows=stats([83,422,318,175])
      views[yaw].noseAndLips=stats([138,598,141,174])
      views[yaw].fringe=stats([95,144,303,336])
      views[yaw].farIris=stats([98,510,56,81])
      views[yaw].nearIris=stats([268,510,100,81])
    }
  }
  return {jpg:g.jpg(),metrics:{source:'minase_v5_A_approved.vrm',width:w,height:h,...portrait,views}}
}
const expressionsList=[
  'blink','blinkLeft','blinkRight','smilingEyes','relaxed',
  'lookLeft','lookRight','lookUp','lookDown','press',
  'aa','ih','ou','ee','oh',
  'happy','angry','sad','surprised','notice',
  'smile','grin','closedSmile','openSmile','delight',
  'worried','scream','seatDrape','spoonHold','wheelGrip'
]
async function expressions() {
  const info=await open('v6')
  if([...info.expressions].sort().join()!==[...expressionsList].sort().join())throw Error('Expression list changed')
  const w=551,h=525,gap=10,y0=156
  const g=board('A 修正版　／　表情と発音 全30種','単独で各キーを 100 % にした状態。末尾の3つは着座時の髪・服や手に使うキーのため、顔が変わらないことも確認。',50+5*w+4*gap,y0+6*(h+67)+12)
  for(const [i,k] of expressionsList.entries()){
    const x=25+(i%5)*(w+gap),y=y0+Math.floor(i/5)*(h+67)
    strip(g,String(i+1).padStart(2,'0')+'　'+k,x,y,w)
    g.place(await pic('v6',{w,h,span:112,y:114,z:38,light:'day',face:{[k]:1}}),x,y+54)
  }
  return {jpg:g.jpg()}
}
