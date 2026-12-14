// Soft focus location plates, generated offline from brush marks, panes and
// slats. There is no face or other part of the character in the backdrop.
import * as T from 'three'
const cache=new Map()
export function plate(kind,aspect){
  if(!['lot','cafe','window'].includes(kind))return null
  const k=kind+' '+aspect.toFixed(2)
  if(cache.has(k))return cache.get(k)
  let seed=1542
  const random=()=>((seed=Math.imul(1664525,seed)+1013904223|0)>>>0)/2**32
  const paint=document.createElement('canvas')
  const w=paint.width=Math.round(1460*aspect),h=paint.height=1460
  const ctx=paint.getContext('2d')
  const gradient=(y,l,...colors)=>{
    let g=ctx.createLinearGradient(0,y,0,y+l)
    colors.forEach((c,i)=>g.addColorStop(i/(colors.length-1),c))
    return g
  }
  const square=(x,y,d,h,c)=>{ctx.fillStyle=c;ctx.fillRect(x,y,d,h)}
  const path=(p,c)=>{
    ctx.fillStyle=c
    ctx.beginPath();for(const [x,y] of p)ctx.lineTo(x,y)
    ctx.closePath();ctx.fill()
  }
  const disc=(x,y,r,c,ratio=1)=>{
    ctx.fillStyle=c;ctx.beginPath();ctx.ellipse(x,y,r,r*ratio,0,0,Math.PI*2);ctx.fill()
  }
  square(0,0,w,h,gradient(0,h,'#81c2de','#cef3fa','#fcf9e1','#e7d9c4'))
  // Houses, the distant windows and pale high cloud bands.
  for(let i=0;i<48;i++)disc(random()*w,135+random()*350,100+random()*240,'#fffcf664',.28*random())
  for(let x=-40;x<w;x+=147){
    let y=random()*280+328
    square(x,y,172,728,'#f2dfc4')
    square(x,y,171,12,'#beb099')
    square(x+107,y+7,44,544,'#c6b9af')
    for(let n=0;n<3;n++)square(x+21,y+n*145+44,62,65,'#7b9ba8')
  }
  const leaves=['#46786b','#68956b','#8fb761','#9bc774','#c2d67c','#b8cd74','#f6edaa','#dae998']
  function tree(x,y,r){
    path([[x-18,1027],[x-3,y-18],[x+33,1027]],'#7b7563')
    for(let i=0;i<310;i++){
      const angle=random()*6.283,d=Math.sqrt(random()),dx=d*Math.cos(angle),dy=d*Math.sin(angle)
      const idx=Math.floor((1-dy)*2+random()*3)
      disc(x+r*dx,y+r*dy,11+random()*r*.19,leaves[idx],.5+random())
    }
  }
  square(0,940,w,540,gradient(940,530,'#a5a398','#b9bbc0','#dedfdd'))
  path([[w*.1,h],[w*.75,940],[w*.77,940],[w*.26,h]],'#fcfceb')
  for(let i=0;i<w/400+1;i++)tree(i*430,521+random()*88,265+95*random())
  if(kind==='cafe'){
    const wood='#95623f',brown='#5b3829'
    square(0,0,w,h,'#fffad447')
    for(let x=0;x<w;x+=w*.34){
      square(x,0,36,h,wood);square(x+2,0,11,h,brown);square(x+33,0,6,h,'#f3d58b')
    }
    square(0,846,w,61,wood);square(0,853,w,39,brown)
    square(0,900,w,h-900,gradient(900,h-900,'#885238','#412719'))
    for(let i=0;i<8;i++){
      let y=i*29-11
      square(0,y,w,24,gradient(y,25,'#9b602f','#ebbd7c'))
    }
    square(w*.83,0,w*.2,h,'#996444')
    square(w*.87,0,w*.13,h,'#6c422e')
    for(let y=108;y<1200;y+=317){
      square(w*.88,y,w*.12,31,'#482414')
      square(w*.88,y+37,w*.12,9,'#d3a468')
    }
    for(let i=0;i<2;i++){
      let x=[w*.128,w*.889][i],y=[343,225][i]
      square(x-4,0,8,y,'#482214')
      disc(x,y,65,'#ffe8a8');disc(x,y,48,'#fff9db')
      path([[x-28,y-96],[x+26,y-96],[x+93,y+2],[x-93,y+2]],gradient(y-95,96,'#583621','#c98a45'))
      const g=ctx.createRadialGradient(x,y,5,x,y,162)
      g.addColorStop(0,'#fff7c9e1');g.addColorStop(1,'#ffbc4500');disc(x,y,162,g)
    }
  }
  if(kind==='lot'){
    const start=w*.66
    square(start,23,w*.72,1116,gradient(0,1200,'#fff5cd','#f3d3a3','#dfa872'))
    square(start+78,310,w*.65,580,'#905d4a')
    square(start+105,348,w*.53,512,gradient(334,505,'#2b4445','#899c89'))
    square(start+212,323,22,560,'#865743')
    for(let x=0;x<9;x++){
      let d=100,s=x*d+start-48,y=90,c=x%2?'#fff3d5':'#537b68'
      path([[s,y],[s+d,y],[s+d-80,y+184],[s-80,y+184]],c)
      square(s-80,y+180,d,44,c);disc(s-30,y+224,50,c,.63)
    }
    for(let i=0;i<20;i++)tree(start+random()*w*.6,956+92*random(),60+69*random())
    // The parked car on camera-left, intentionally out of focus.
    path([[-5,760],[w*.14,779],[w*.32,1054],[w*.55,1216],[w*.55,h],[-5,h]],'#9bdbc7')
    path([[-5,731],[w*.17,755],[w*.16,800],[-5,776]],'#fffcf0')
    path([[-10,825],[w*.12,838],[w*.25,1042],[-10,1021]],'#456470')
  }
  const soft=document.createElement('canvas')
  soft.width=w;soft.height=h
  const c=soft.getContext('2d')
  c.filter='blur('+(kind==='cafe'?12:16)+'px)'
  c.drawImage(paint,-35,-35,w+70,h+70)
  c.filter='blur(3px)'
  for(let i=0;i<56;i++){
    c.beginPath();c.fillStyle=i%4?'#fffae13c':'#fffad069'
    c.arc(w*random(),240+random()*698,5+28*random(),0,Math.PI*2);c.fill()
  }
  c.filter='none'
  const light=c.createLinearGradient(0,126,w,950)
  light.addColorStop(0,'#fffce955');light.addColorStop(.5,'#fff8de14');light.addColorStop(1,'#d795510a')
  c.fillStyle=light;c.fillRect(0,0,w,h)
  const a=new T.CanvasTexture(soft)
  a.colorSpace=T.SRGBColorSpace;cache.set(k,a);return a
}
