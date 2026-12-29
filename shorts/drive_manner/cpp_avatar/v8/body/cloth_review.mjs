// Compare two GLBs with the exact studio camera, shadows and material conversion.
// "cached" uses matching probe.cjs sheets in body/.work without rerendering.
import {shots} from '../look/studio.mjs'
const dir='/cpp_avatar/v8/body/'
const views={
  cloth:[
    {cam:[20,2],at:1.36,dist:2.2,fov:5.5},
    {cam:[25,4],at:1.17,dist:2.2,fov:7},
    {cam:[20,4],at:.86,dist:2.2,fov:9},
    {cam:[30,3],at:.84,dist:4.7,fov:22}
  ],
  extra:[
    {cam:[9,0],at:1.201,dist:2.1,fov:1.93},
    {cam:[-5,2],at:1.069,dist:2.14,fov:4.25},
    {cam:[-7,0],at:.45,dist:2.15,fov:4.55}
  ],
  wire:[
    {cam:[20,2],at:1.295,dist:2.2,fov:9.8},
    {cam:[15,2],at:.919,dist:2.2,fov:10.9},
    {cam:[16,0],at:.755,dist:2.2,fov:20.8}
  ]
}
function canvas(w,h,bg='#f4f6fb'){
  const c=document.createElement('canvas')
  c.width=w;c.height=h
  const g=c.getContext('2d')
  g.fillStyle=bg;g.fillRect(0,0,w,h)
  return g
}
function label(g,words,x,y,px,color,bold=false,right=false){
  g.font=(bold?'700 ':'500 ')+px+'px "Noto Sans CJK JP",sans-serif'
  g.fillStyle=color;g.textAlign=right?'right':'left'
  g.fillText(words,x,y)
}
const save=(g,name)=>window.saveJpeg(name,g.canvas.toDataURL('image/jpeg',.979))
function place(g,img,i,x,y){
  g.drawImage(img,620*(i%3),620*Math.floor(i/3),620,620,x,y,620,620)
}
async function sheet(key,after,cached){
  const name=key==='cloth'?(after?'cloth1':'before'):key+(after?'_new':'_old')
  let url=dir+'.work/'+name+'.jpg'
  if(!cached){
    const file=['/cpp_avatar/v8/head/head_b.glb',dir+(after?'body.glb':'.work/R3.glb')]
    const result=await shots({file,name,cols:3,w:620,h:620,list:views[key],wire:key==='wire'})
    url=result[name]
  }
  const img=new Image()
  img.src=url
  await img.decode()
  if(img.width!==1860||img.height!==(key==='cloth'?1240:620)) throw new Error(name)
  return img
}
export async function neckband(){
  const file=['/cpp_avatar/v8/head/head_b.glb',dir+'body.glb']
  const list=[views.cloth[0],{cam:[10,0],at:1.375,dist:2.1,fov:2.51},
    {cam:[-35,0],at:1.38,dist:2.1,fov:2.91}]
  const result=await shots({file,name:'neckband',cols:3,w:620,h:620,list})
  await window.saveJpeg('neckband',result.neckband)
}

export async function compare(args){
  const images={}
  for(const key of Object.keys(views)){
    images[key]=[]
    for(const after of [false,true])images[key].push(await sheet(key,after,args.includes('cached')))
  }
  const pairs=[
    ['襟と袖ぐり','紺の編みひもと赤いリブ','cloth',0],
    ['身頃','胸下から脇へ続く陰影','cloth',1],
    ['糸の拡大','幅 2.2 mm × 高さ 1.7 mm','extra',0],
    ['ベルト','革のしぼと磨いたふち','extra',1],
    ['スカート','45° の綾織りとひだの影','cloth',2],
    ['裾の折り返し','ひと針 3 mm','extra',2],
    ['ひだの網目','表は縦 38 段、ひだごとに横 26 分割','wire',1],
    ['全身','同じ頭部・カメラ・照明で比較','cloth',3]
  ]
  const navy='#17223e',teal='#006b66',gray='#56637d'
  const g=canvas(2604,2900)
  g.fillStyle=navy;g.fillRect(0,0,g.canvas.width,94)
  label(g,'水無瀬　衣装の質感',34,62,39,'white',true)
  label(g,'v8   /   R3  →  T1',2568,60,30,'#d7e3fa',true,true)
  pairs.forEach(([title,detail,key,i],j)=>{
    const x=32+1288*(j%2),y=94+Math.floor(j/2)*696
    label(g,title,x,y+48,29,navy,true)
    label(g,'変更前　R3',x+612,y+48,23,gray,true,true)
    label(g,detail,x+632,y+48,24,teal)
    label(g,'変更後　T1',x+1244,y+48,23,teal,true,true)
    place(g,images[key][0],i,x,y+65)
    place(g,images[key][1],i,x+632,y+65)
  })
  await save(g,'cloth_before_after')
  const four=canvas(1240,1240)
  for(let i=0;i<4;i++)place(four,images.cloth[1],i,(i%2)*620,Math.floor(i/2)*620)
  await save(four,'cloth1')
  const wire=canvas(1860,1376)
  for(const row of [0,1]){
    const y=row*688
    label(wire,row?'変更後　T1':'変更前　R3',20,y+46,27,row?teal:gray,true)
    label(wire,row?'44,355 四角　221 部品':'24,987 四角　221 部品',1836,y+46,25,navy,true,true)
    wire.drawImage(images.wire[row],0,y+68)
  }
  await save(wire,'cloth_wire')
}
