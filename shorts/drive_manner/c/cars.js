import {T,pi,group,mat,enamel,box,oval,mesh,rod,line,loft,grid,hoop,batch,shadow} from './model.js'
const black=0x090c14,rubber=0x171923
const steel=enamel(0x464f5c,.58),chrome=enamel(0x9c9ba4,.73),smoke=enamel(0x0a1422,.21)
const led=mat(0xe2f5ff,{emissive:0xa5d9ff}),red=mat(0x900620,{emissive:0x8b0022})
function wheel(g,x,z,mini){
 const t=group(g,x,.354,z)
 t.rotation.y=Math.sign(x)*pi/2
 hoop(t,rubber,0,0,0,.272,.083)
 rod(t,rubber,[0,0,-.08],[0,0,.082],.283,.283,44)
 for(const [r,d,c] of [[.304,.059,0x24252c],[.27,.08,black],[.253,.083,steel],[.228,.086,black],[.161,.09,0x4c4e58]]){
  hoop(t,c,0,0,d,r,.009)
 }
 for(let i=0;i<(mini?8:12);i++){
  const s=group(t,0,0,.097);s.rotation.z=i*pi*2/(mini?8:12)
  for(const k of [-1,1])box(s,mini?0xece3cf:chrome,k*.023,.144,0,mini?.045:.019,.188,.022).rotation.z=-k*.176
  box(s,steel,0,.11,.01,.026,.123,.014)
 }
 rod(t,steel,[0,0,.085],[0,0,.122],.077,.058,24)
 for(let j=0;j<5;j++)oval(t,chrome,.047*Math.sin(j*1.257),.047*Math.cos(j*1.257),.122,.009,.009,.006)
}
function grille(g){
 const dark=enamel(0x202736,.21),rim=enamel(0x747884,.52)
 const shell=[[.2,.61],[.25,.67],[.84,.738],[.94,.74],[1.04,.66]]
 const z=(x,y)=>2.516-.113*x*x-.17*(y-.64)**2
 grid(g,black,28,shell.length-1,(u,t,i,j)=>{
  const [y,w]=shell[j],x=w*(u*2-1)
  return [x,y,z(x,y)]
 })
 for(const k of [-1,1]){
  line(g,chrome,shell.map(([y,w])=>[k*w,y,z(w,y)+.008]),.019)
  const light=group(g,k*.696,1,2.414)
  light.rotation.y=k*.33;light.rotation.z=.097*k
  box(light,black,0,0,-.024,.501,.166,.158,.043)
  box(light,steel,0,.017,.048,.49,.11,.043,.016)
  for(let i=-1;i<=1;i++){
   box(light,smoke,.132*i,0,.073,.126,.077,.02,.009)
   box(light,led,.132*i,.003,.086,.094,.033,.009,.004)
  }
  box(light,led,0,-.056,.068,.48,.015,.017)
  box(light,chrome,0,.086,.05,.485,.024,.03)
  const vent=group(g,k*.804,.526,2.389)
  vent.rotation.y=.43*k;vent.rotation.z=-.078*k
  box(vent,black,0,0,0,.187,.604,.13,.049)
  box(vent,steel,.047*k,0,.071,.037,.57,.035,.014)
  box(vent,led,.026*k,.073,.091,.013,.375,.016)
  for(let j=-3;j<=3;j++)box(vent,0x393d49,-k*.03,j*.071,.067,.079,.012,.015)
 }
 for(let j=0;j<9;j++){
  const y=.28+.081*j,w=.641+.008*j
  line(g,dark,[-1,-.5,0,.5,1].map(s=>[s*w,y,z(s*w,y)+.013]),.009,24,5)
  for(let i=-8;i<=8;i++){
   const x=w*i/9,d=Math.sign(i||1)
   const a=group(g,x,y+.024,z(x,y)+.017)
   a.rotation.y=.22*x;a.rotation.z=d*.46
   box(a,dark,0,0,0,.061,.051,.026,.007)
   box(a,rim,0,.019,.014,.057,.009,.009)
  }
 }
 for(const y of [.208,1.064])line(g,chrome,[-.65,-.4,0,.4,.65].map(x=>[x,y,z(x,y)+.022]),.018)
 box(g,0x111218,0,.494,2.55,.462,.233,.046,.012)
 box(g,0xfbf7ec,0,.494,2.577,.428,.201,.018,.007)
}
function smallFace(g){
 for(const k of [-1,1]){
  const a=group(g,k*.63,.859,2.395);a.rotation.y=.28*k
  rod(a,steel,[0,0,-.07],[0,0,.06],.189,.154,30)
  hoop(a,chrome,0,0,.071,.161,.017)
  oval(a,led,0,0,.07,.144,.144,.036)
  oval(a,0xff8b27,0,-.245,.04,.064,.038,.034)
 }
 box(g,black,0,.545,2.458,.855,.305,.085,.04)
 for(let i=-1;i<=1;i++)box(g,chrome,0,.549+i*.082,2.51,.825,.02,.023)
 box(g,0xffd54b,0,.414,2.547,.393,.206,.031,.014)
}
function cabin(g){
 const leather=0x845447
 for(const x of [-.445,.445])for(const z of [.22,-.93]){
  box(g,leather,x,1.043,z,.62,.71,.22,.107).rotation.x=-.134
  box(g,0xb07456,x,1.46,z-.06,.38,.3,.19,.085)
  box(g,0x734538,x,.719,z+.285,.61,.17,.61,.075)
  for(let j=-2;j<=2;j++)box(g,0x99664c,x+j*.076,1.057,z+.105,.062,.53,.057,.027).rotation.x=-.134
 }
 box(g,0x272532,0,1.086,1.464,1.71,.198,.58,.083)
 box(g,0x171926,0,.995,0,1.69,.035,3.03)
 box(g,0x171622,0,1.174,1.457,1.637,.032,.349,.016)
 box(g,0x624f49,0,1.749,-.59,1.58,.056,2.79)
 box(g,0x383540,0,1.619,1.032,.306,.099,.059,.029)
 const steering=group(g,-.451,1.117,1.059);steering.rotation.x=.35
 hoop(steering,black,0,0,0,.201,.021)
 box(steering,rubber,0,0,0,.178,.137,.125,.047)
 box(steering,black,0,0,0,.38,.052,.047)
 box(steering,steel,0,-.122,0,.055,.118,.038)
}
export function car(parent,x,z,color,mini=false){
 const g=group(parent,x,0,z)
 const body=enamel(color,mini?.092:.077)
 if(mini)g.scale.set(.838,.894,.715)
 const dz=mini?.28:0
 loft(g,body,[
  [.16,.77,2.25],[.177,.899,2.349],[.216,.946,2.403],[.31,.959,2.431],
  [.39,.944,2.422],[.79,.965,2.425],[.99,.957,2.403],[1.079,.94,2.36],
  [1.115,.921,2.31],[1.15,.86,2.193,-.056],[1.169,.752,1.955,-.159],[1.15,.662,1.78,-.175]
 ],mini?.35:.24,112)
 loft(g,mini?enamel(0xfff6de,.099):body,[
  [1.753,.795,1.496+dz/2,-.693+dz/2],[1.793,.864,1.56+dz/2,-.677+dz/2],
  [1.858,.852,1.533+dz/2,-.674+dz/2],[1.906,.814,1.488+dz/2,-.691+dz/2],
  [1.929,.745,1.411+dz/2,-.699+dz/2],[1.938,.01,.01,-.69]
 ],.23,86)
 if(!mini){
  cabin(g)
  for(const z of [-1.16,-.11])box(g,smoke,0,1.941,z,1.138,.026,.735,.012)
 }
 const wind=mini?smoke:enamel(0x102935,.32,{transparent:true,opacity:.28,depthWrite:false,side:T.DoubleSide})
 function front(s,t){
  return [s*(.905-.087*t),1.135+.676*t+.035*(1-s*s),1.84-(1.039-dz)*t-.14*s*s+.039*Math.sin(pi*t)]
 }
 grid(g,wind,32,9,(u,t)=>front(2*u-1,t))
 for(const f of [0,.965])line(g,black,[-1,-.5,0,.5,1].map(s=>front(s,f)),f?.038:.045)
 box(g,smoke,0,1.436,-2.28,1.637,.664,.074,.037).rotation.x=.146
 for(const k of [-1,1]){
  const side=(z,t)=>[k*(.926-.089*t-.042*(z/2)**4),1.13+.67*t,z]
  const pillar=t=>side(1.7-(1.035-dz)*t,t)
  line(g,body,[0,.5,1].map(pillar),.062)
  const end=mini||k===1?1.7:.031
  grid(g,smoke,24,5,(u,t)=>{
   const f=end>1?pillar(t)[2]:end
   return side(f*(1-u)+(-2.315+.183*t)*u,t)
  },k===-1)
  for(const z of [-2.2,-1.337,0]){
   line(g,z===-2.2?body:black,[0,.5,1].map(t=>side(z+.073*t,t)),.062)
  }
  for(const t of [.02,.964])line(g,steel,[-2.25,-1,0,pillar(t)[2]].map(z=>side(z,t)),.019)
  for(const z of [-.067,-.357])box(g,steel,k*.972,1.01,z,.043,.043,.218,.02)
  for(const z of [-1.452,-.152,1.199])box(g,black,k*.966,.683,z,.006,.716,.009)
  box(g,steel,k*.948,.235,0,.033,.035,2.57)
  box(g,steel,k*.946,1.08,0,.022,.016,4.044)
  box(g,black,k*.914,1.13,.817,.064,.045,1.572)
  rod(g,black,[.87*k,1.14,1.335],[k*1.073,1.275,1.256],.045)
  oval(g,body,k*1.065,1.294,1.257,.161,.087,.114)
  oval(g,steel,k*1.065,1.294,1.194,.139,.068,.059)
  box(g,led,k*1.121,1.279,1.353,.151,.018,.029)
  box(g,red,k*.786,.85,-2.366,.204,.441,.091,.042)
  for(const z of [-1.57,1.57]){
   const arch=Array.from({length:17},(_,i)=>[k*.954,.34+.399*Math.sin(i*pi/16),z+.428*Math.cos(i*pi/16)])
   line(g,black,arch,.04,30);line(g,body,arch.map(([x,y,z])=>[x+.016*k,y+.044,z]),.024,30)
   wheel(g,k*.927,z,mini)
   shadow(g,k*.927,z,.79,1.12)
  }
 }
 if(mini)smallFace(g);else grille(g)
 shadow(g,0,0,3.67,7.56);shadow(g,0,.25,3.06,6.52)
 return batch(g)
}

// Driver's view of the coral car. Coordinates relative to the camera mount.
export function dashboard(scene){
 const g=group(scene)
 box(g,0x202330,-.18,-.427,-.824,1.51,.247,.486,.107)
 box(g,0xe95133,-.19,-.432,-1.246,1.53,.043,.641,.019).rotation.x=-.064
 box(g,0x161924,0,-.297,-.69,.52,.14,.246,.069)
 for(const x of [-.12,.079]){
  hoop(g,steel,x,-.299,-.564,.088,.007)
  for(let i=-5;i<=5;i++){
   const a=i*.32
   box(g,led,x+.07*Math.sin(a),-.299+.07*Math.cos(a),-.56,.004,.01,.005).rotation.z=-a
  }
  rod(g,red,[x,-.299,-.559],[x-.064,-.286,-.559],.004)
 }
 hoop(g,black,.007,-.349,-.469,.192,.018)
 rod(g,black,[-.64,-.336,-.95],[.035,-.312,-.99],.009)
 rod(g,black,[.033,-.319,-.97],[.435,-.312,-.937],.009)
 rod(g,0x383443,[.428,-.285,-1.045],[.305,.413,-.394],.059)
 box(g,0x171b24,-.268,.279,-.734,.312,.101,.045,.021)
 box(g,smoke,-.268,.279,-.711,.289,.082,.017,.008)
 return batch(g)
}
