import * as T from 'three'
import { person } from '../../lot3d/cast.mjs'
import { applyLook as kanamoriLook } from '../kanamori_v3/look.mjs'
import { applyLook as minaseLook } from '../v8/look/look.mjs'

function sheet(w,h,cols,rows) {
 const canvas=document.createElement('canvas')
 canvas.width=w*cols;canvas.height=h*rows
 const c=canvas.getContext('2d')
 c.fillStyle='#f7f7fa';c.fillRect(0,0,canvas.width,canvas.height)
 return {
   put(i,image,title){
     const x=w*(i%cols),y=h*Math.floor(i/cols)
     c.drawImage(image,x,y,w-2,h-2)
     if(!title)return
     c.font='bold 17px sans-serif'
     c.fillStyle='#1d2638'
     c.fillRect(x,y+h-34,Math.ceil(c.measureText(title).width)+26,32)
     c.fillStyle='#ffffff';c.fillText(title,x+12,y+h-12)
   },
   save(name){return window.save(name+'.jpg',canvas.toDataURL('image/jpeg',.96))}
 }
}
export async function expressions(p,stand,render,scene){
 const vowels=['aa','ih','ou','ee','oh']
 const cases=['rest','smug','laugh','pale','sweat','happy','angry','sad','surprised','relaxed','blink','blinkLeft','blinkRight','lookLeft','lookRight','lookUp','lookDown',...vowels]
 const moods=['smug','laugh','pale','sweat']
 const list=cases.map(k=>[k,k==='rest'?{}:{[k]:1}])
 for(const k of moods)for(const v of vowels)list.push([k+' + '+v,{[k]:1,[v]:.85}])
 const board=sheet(300,348,6,Math.ceil(list.length/3))
 for(const [i,[title,face]] of list.entries()){
   stand(-.085,face)
   for(const [j,a] of [0,36].entries()){
     scene.background=new T.Color(i%2===0?0xe1e6ed:0xeef0f4)
     board.put(i*2+j,render(360,418,1.658,.295,a,0,.035),j?'':title)
   }
 }
 await board.save('expressions')
}
export async function standing(p,stand,render,scene){
  const board=sheet(500,950,5,1)
  for(let i=0;i<5;i++){
    scene.background=new T.Color(i%2?0xe6e9ee:0xd6dfe8)
    stand(0,[{angry:.25,aa:1},{smug:1},{angry:.77,ih:.37},{pale:1,sweat:1,oh:.51},{sad:.86,sweat:1}][i])
    if(i===0){
      p.head(-.12,-.09,-.05,.21)
      p.hand('right',[-.275,1.49,.33],[-1,-.74,.02],[.1,1,.27],[.2,.1,-1],1.23)
      p.hand('left',[.32,1.025,.18],[1,-.75,-.8],[0,-.92,.45],[.34,.2,1],1.21)
    }
    if(i===1){
      p.head(-.26,.23,.08,-.04)
      p.hand('right',[-.238,1.038,.065],[-1,0,-.6],[.7,-.73,.1],[0,0,1],.43)
    }
    if(i===2){
      p.head(.06,.25,.02,.14)
      p.hand('right',[-.06,1.438,.53],[-1,-.5,.05],[.61,.18,1],[0,1,0],1.15,true)
    }
    if(i===3){
      p.head(.06,.1,.025,-.06)
      p.both((sd,s)=>p.hand(sd,[.335*s,1.013,.169],[s,-.57,-.53],[.1*s,-1,.38],[.4*s,.5,1],.075))
    }
    if(i===4){
      p.head(.28,0,.04,.16)
      p.both((sd,s)=>p.hand(sd,[.125*s,1.579,.132],[s,-.4,.82],[-.33*s,.82,-.30],[.02,.43,.82],.115))
    }
    board.put(i,render(700,1330,.91,1.95,[-18,21,27,7,19][i],4,.07))
  }
  await board.save('standing')
}
export async function hands(p,stand,render,scene){
  const board=sheet(620,540,2,2)
  const hand=(bend,point)=>p.hand('right',[-.405,1.47,.305],[-1,-1,-.4],[.04,.92,.40],[1,-.05,.06],bend,point)
  scene.background=new T.Color(0xe0e5eb)
  for (let i=0;i<4;i++){
    stand(0)
    if(i===3){
      board.put(i,render(930,810,.076,.254,28,18,.064,.16))
      continue
    }
    hand([.08,.94,1.12][i],i===2)
    const v=p.b('rightHand').getWorldPosition(new T.Vector3())
    board.put(i,render(930,810,v.y+(i===1?.042:.068),.246,[154,13,-49][i],15,v.z,v.x))
  }
  await board.save('hands')
}
export async function cast(scene,sun,p,stand,render){
 const board=sheet(550,715,3,2)
 const minase=await person('../cpp_avatar/out/minase_v8.vrm'),kana=await person('../cpp_avatar/kanamori_v3/out/kanamori_v3.vrm')
 const {light}=minaseLook(minase.r)
 light.uScene.value=.2;light.uRing.value=1.4;light.uBlush.value=1.7
 light.uKeyC.value.set(1.62,1.33,1.14);light.uAmb.value.set(.74,.62,.6);light.uKeyD.value.set(-.55,.85,.9).normalize()
 kanamoriLook(kana.r,{sun,skinSource:[0xfed1b2,0xe59361],colors:{skinBase:0xfed1b2,skinShadow:0xe59361,cheek:0xff8859},cheeks:[.047,1.609,.017,.010],blush:.235})
 scene.add(minase.r,kana.r)
 const actors=[minase,p,kana]
 for (const [i,actor] of actors.entries()){
  for (const a of actors)a.r.visible=a===actor
  actor.place(0,0,0)
  if(i===1)stand(-.155,{smug:.83})
  const a=[16,-16,-16][i]
  scene.background=new T.Color(0xd6dfe8)
  board.put(i,render(660,858,[1.51,1.63,1.63][i],.414,a,0,.046))
  board.put(i+3,render(660,858,.91,1.951,0))
 }
 scene.remove(minase.r,kana.r)
 p.r.visible=true
 await board.save('compare_cast')
}
