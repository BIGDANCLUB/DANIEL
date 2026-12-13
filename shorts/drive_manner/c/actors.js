// Both actors are built in local coordinates. The changing facial features
// are projected onto the front half of a sculpted head, in object space.
import {T,group,mat,paint,pi,grid,oval,box,rod,hoop,line,loft,shadow,batch,enamel,v} from './model.js'
const hair=mat(0x13121d,{specular:0x545065,shininess:24})
const hair2=mat(0x242333,{specular:0x665361,shininess:18})
const copper=mat(0x76311e,{specular:0x995339,shininess:26})
const gold=enamel(0xe5a235,.27),navy=0x182449,red=0xaf1531
function features(ctx,woman,open,blink,gaze){
 const skin=woman?'#ffe1ce':'#e7a378'
 ctx.save()
 ctx.scale(.75,.75)
 ctx.clearRect(0,0,1024,1024)
 ctx.fillStyle=skin;ctx.fillRect(0,0,1024,1024)
 function path(d,c,stroke,width=3){
  const p=new Path2D(d)
  if(c){ctx.fillStyle=c;ctx.fill(p)}
  if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=width;ctx.stroke(p)}
  return p
 }
 function ellipse(x,y,w,h,c){
  ctx.fillStyle=c;ctx.beginPath();ctx.ellipse(x,y,w,h,0,0,pi*2);ctx.fill()
 }
 function glow(x,y,r,c){
  const a=ctx.createRadialGradient(x,y,0,x,y,r)
  a.addColorStop(0,c);a.addColorStop(1,c.slice(0,7)+'00');ellipse(x,y,r,r,a)
 }
 ctx.lineJoin='round';ctx.lineCap='round'
 for(const k of [-1,1]){
  ctx.save()
  ctx.translate(512,0);ctx.scale(k,1)
  glow(260,671,158,woman?'#ff75857c':'#d5573c55')
  glow(195,526,167,'#b3514142')
  if(woman){
   for(let j=0;j<5;j++)path('M'+(188+18*j)+' 672 l12 -15',null,'#df777a61',2)
   path('M65 442 Q165 469 307 411 Q225 415 155 433 Q109 444 65 431','#322134')
  }else{
   const y=k===1?396:430
   path('M48 464 Q117 '+(y+20)+' 226 '+(y-27)+' L332 '+(y+16)+' Q246 '+(y-2)+' 193 '+(y+38)+' Q62 546 48 464','#371b22')
   path('M318 550 l42 -16 M317 556 l41 11 M54 439 l-16 -38',null,'#8e4637',5)
  }
  ctx.translate(194,550)
  ctx.scale(woman?.93:1.08,woman?.84:.58)
  ctx.translate(0,blink*39);ctx.scale(1,1-blink*.977)
  const eye='M-106 18 C-91 -40 9 -85 113 -48 C107 10 67 52 2 55 Q-77 59 -106 18'
  const eyePath=path(eye,'#fffcf7')
  ctx.save();ctx.clip(eyePath)
  const x=k*gaze-4
  const iris=ctx.createLinearGradient(0,-51,0,63)
  iris.addColorStop(0,'#100e22');iris.addColorStop(.53,woman?'#344566':'#744324')
  iris.addColorStop(1,woman?'#8ec9ea':'#ec9526')
  ellipse(x,0,68,75,'#190f22');ellipse(x,0,61,69,iris)
  ellipse(x,-4,33,51,'#0e1023')
  ellipse(x,-57,145,44,'#27193157')
  ellipse(x+19*k,-27,15,13,'white');ellipse(x-36*k,16,8,7,'#fffefc')
  ellipse(x+16,39,17,6,'#ffffff8a')
  ctx.restore()
  path('M-112 25 C-93 -52 4 -95 99 -68 L138 -86 L119 -60 L144 -67 L107 -19 C90 -61 -42 -72 -112 25','#1d1120')
  path('M-88 -30 Q-5 -107 92 -86 M-58 50 Q-7 72 49 50',null,'#773c41',4)
  path('M66 38 L94 14 L109 8',null,'#31192a',4)
  ctx.restore()
 }
 glow(512,688,52,'#de746852')
 if(woman){
  path('M511 650 l-6 23 12 6','#b86c5e')
  ellipse(514,647,6,8,'#fff5e7')
 }else{
  path('M448 622 Q411 675 461 679 L487 672 M549 679 Q614 687 568 635',null,'#9c513d',9)
  path('M405 889 Q487 934 614 877 L576 971 L472 998Z','#38222b')
  path('M391 721 Q498 663 626 700 Q535 702 504 719 Q451 701 391 721','#562829')
 }
 ctx.translate(512,woman?783:765)
 if(woman){
  glow(0,9,85,'#ff726755')
  const a=open*79
  if(open<.065)path('M-71 0 Q-2 -12 72 1',null,'#973d45',6)
  else{
   const p=path('M-73 0 Q0 '+(-12-a*.36)+' 73 0 Q0 '+(a*1.74)+' -73 0','#802535','#8d3943',5)
   ctx.save();ctx.clip(p);ellipse(0,a*1.04,65,a*.56,'#ff8583')
   ellipse(0,-25-a*.13,91,25,'#fff9e5');ctx.restore()
  }
  ellipse(5,23+a*.83,24,4,'#fff4e6')
 }else{
  const a=24+open*103
  const p=path('M-151 4 Q0 -15 154 -51 Q64 '+(a*1.34)+' -65 '+(a*.73)+' Q-130 '+(a*.47)+' -151 4','#561327','#833830',7)
  ctx.save();ctx.clip(p)
  path('M-149 -20 L165 -73 L139 -23 Q7 30 -136 23','#fff8e6')
  ellipse(-10,a+14,101,33,'#f17172')
  ctx.restore()
  path('M-146 -22 l-22 38 M147 -68 l21 25',null,'#9f4d38',6)
 }
 ctx.restore()
}
function face(parent,woman){
 const map=paint(768,768,c=>features(c,woman,0,0,0))
 const skin=woman?0xffdec7:0xe7a378
 const m=mat(0xffffff,{map,specular:0x261917,shininess:33,emissive:0x000000,emissiveMap:map})
 const g=group(parent)
 const nose=woman?.076:.21
 m.emissive.setRGB(...(woman?[.28,.234,.242]:[.135,.14,.17]))
 const head=grid(g,m,96,72,(u,t)=>{
  const a=(2*u-1)*pi,y=2*t-1,s=Math.sqrt(1-y*y)
  const jaw=woman?1-.33*Math.max(0,-y)**1.9:1+.137*Math.max(0,-y)**2
  const x=Math.sin(a)*s*jaw
  const bump=(cx,cy,w,h)=>Math.exp(-(((x-cx)/w)**2+((y-cy)/h)**2))
  let z=Math.cos(a)*s
  if(z>0){
   z=z**.72+.085*Math.max(0,-y)+nose*(bump(0,-.295,.122,.107)+.64*bump(0,-.17,.093,.26))
    +.042*bump(0,-.55,.28,.168)-.042*bump(Math.abs(x),-.073,.232,.116)
  }
  return [x,y,z]
 })
 const {uv,position}=head.geometry.attributes
 for(let i=0;i<uv.count;i++)uv.setXY(i,position.getZ(i)<0?0:.5+position.getX(i)/2,.5+position.getY(i)/2)
 head.receiveShadow=false
 for(const k of [-1,1]){
  oval(g,skin,k*.953,-.21,.006,.155,.226,.11)
  oval(g,woman?0xe69989:0xb45945,k*.999,-.218,.086,.073,.135,.039)
  if(woman){
   oval(g,gold,k*1.015,-.387,.128,.046,.048,.048)
   hoop(g,gold,k*1.015,-.46,.132,.045,.011,19)
   const drop=group(g,k*1.015,-.645,.135)
   loft(drop,mat(0x146adc,{specular:0xbcdcff,shininess:9,flatShading:true,emissive:0x002b62}),[[-.182,0,0],[-.04,.098,.073],[.151,.003,.003]],1,7)
   line(drop,gold,[[0,.154,0],[-.104,-.043,0],[0,-.186,0],[.104,-.043,0],[0,.154,0]],.009)
   oval(drop,0xaeeaff,-.038,-.013,.057,.014,.045,.014)
  }
 }
 if(!woman){
  for(const k of [-1,1]){
   const l=group(g,k*.431,-.228,.984)
   l.rotation.y=.39*k;l.rotation.z=.087*k
   const glass=mat(0xcc6111,{transparent:true,opacity:.37,specular:0xaa6932,shininess:35,depthWrite:false})
   box(l,glass,0,0,0,.744,.183,.025,.012)
   for(const t of [-1,1]){
    rod(l,gold,[-.355,t*.092,0],[.355,t*.092,0],.014)
    rod(l,gold,[t*.364,-.091,0],[t*.364,.091,0],.013)
   }
   line(g,gold,[[.764*k,-.18,.837],[.986*k,-.124,.569],[1.034*k,-.036,.024]],.024)
  }
  line(g,gold,[[-.098,-.19,1.146],[0,-.151,1.207],[.097,-.19,1.146]],.02)
 }
 return (open,blink,gaze)=>{
  features(map.image.getContext('2d'),woman,open,blink,gaze);map.needsUpdate=true
 }
}
// Tapering locks swept along splines with an elliptical cross section.
function lock(g,c,pts,r,d){
 const curve=new T.CatmullRomCurve3(pts.map(p=>v(...p)))
 grid(g,c,12,18,(u,t)=>{
  const p=curve.getPoint(t),a=2*pi*u
  const width=r*(.83+.17*Math.sin(pi*t))*(1-t**3)**.68
  return [p.x+width*Math.sin(a),p.y,p.z+d*width*Math.cos(a)]
 },true)
}
function haircut(g,woman){
 const h=group(g)
 grid(h,woman?hair:0x371e21,80,30,(u,t)=>{
  const a=u*2*pi-pi,front=Math.max(0,Math.cos(a))
  const b=(1-t)*(2.05-(woman?.95:1.2)*front**2)
  return [1.072*Math.sin(a)*Math.sin(b),1.096*Math.cos(b)+.063,1.111*Math.cos(a)*Math.sin(b)-.092]
 })
 if(woman){
  for(let k=-6;k<=6;k++){
   const s=k/6
   lock(h,k%3?hair:hair2,[[s*.43,1,-.34],[s*1.018,.31,-.94+.83*s*s],[s*1.085,-1,-.89+.66*s*s],[s*1.20,-2.8,-1.01+.42*s*s],[s*1.1,-4.7+.4*s*s+.18*Math.sin(k*3),-1.2]],.32,.93)
  }
  for(let j=-5;j<=5;j++){
   const k=j/5,a=Math.abs(k)
   const end=.131+.19*a*a+.051*Math.sin(4*j)
   lock(h,j%3?hair:hair2,[[k*.28,1.134,.037],[k*.61,.95,.56-.22*a*a],[k*.816,.54,.967-.44*a*a],[k*.837+.06*Math.cos(j*2),end,1.079-.452*a*a]],.138,.41)
  }
  for(let j=-9;j<=9;j++){
   const k=j/9
   lock(h,j%3?hair2:hair,[[k*.27,1.148,.046],[k*.56,.972,.61-.218*k*k],[k*.752,.645,1.013-.471*k*k],[k*.835+.096*Math.sin(j*2),.095+.13*k*k+.032*Math.sin(j),1.093-.379*k*k]],.028,.32)
  }
  for(const k of [-1,1]){
   lock(h,hair,[[.28*k,1.096,.11],[.848*k,.747,.493],[.932*k,.03,.457],[.867*k,-.42,.411],[.756*k,-.708,.432]],.096,.77)
   lock(h,hair2,[[.45*k,1,.04],[.96*k,.47,.298],[1.083*k,-.019,.222],[1.19*k,-.767,.031],[1.21*k,-2.15,-.27]],.086,.94)
  }
 }else{
  for(let j=-6;j<=6;j++){
   const s=j/6
   lock(h,copper,[[s*.742,1.226-.469*s*s,.241],[s*.721-.031,1.132-.32*s*s,.832-.425*s*s],[s*.73+.153,.887-.279*s*s,.873-.443*s*s],[s*.753,.463-.156*s*s,.766-.307*s*s]],.087,1.8)
  }
  for(let j=-4;j<=4;j++){
   const s=j/4
   lock(h,j%2?copper:0x57211c,[[s*.86,1.157-.449*s*s,-.39],[s*.75+.115,1.372-.426*s*s,.38],[s*.76+.166,1.07-.266*s*s,.866-.456*s*s],[s*.762,.508-.21*s*s,.682-.243*s*s]],.221,1.16)
  }
 }
 batch(h)
}
function minase(g){
 const skin=0xffdec7
 shadow(g,0,0,.69,.58)
 for(const k of [-1,1]){
  const x=.088*k
  rod(g,skin,[x,.115,0],[x,.625,0],.027,.055,22)
  oval(g,0x493033,x,.061,.036,.054,.057,.11)
  box(g,0x2b1c24,x,.021,.041,.102,.041,.212,.02)
  rod(g,0x513335,[x,.054,0],[x,.194,0],.046,.051)

 }
 grid(g,navy,144,16,(u,t)=>{
  const a=pi*2*u,r=.128+.159*(1-t)**.78+.012*Math.cos(a*16)*(1-t)
  return [r*Math.sin(a),.381+.611*t+.008*Math.cos(a*16)*(1-t),.859*r*Math.cos(a)]
 })
 loft(g,skin,[[1.18,.141,.065],[1.288,.207,.063],[1.32,.199,.056],[1.341,.161,.052],[1.359,.084,.046],[1.383,.058,.055],[1.51,.055,.052]])
 const rows=[[.964,.123,.098],[1.059,.119,.094],[1.135,.145,.123,.013],[1.198,.157,.135,.021],[1.231,.151,.123,.021],[1.295,.118,.103,.015],[1.356,.071,.078,.007],[1.371,.067,.069]]
 loft(g,red,rows)
 for(let j=-6;j<=6;j++){
  const a=j*.192
  line(g,0x87122a,rows.map(([y,w,d,z=0])=>[w*Math.sin(a),y,z+d*Math.cos(a)]),.00135)
 }
 for(const k of [-1,1])line(g,navy,[[.146*k,1.205,.076],[.104*k,1.29,.069],[.054*k,1.364,.061]],.005)
 for(const y of [1.354,1.393])rod(g,navy,[0,y,0],[0,y+.009,0],.072)
 rod(g,red,[0,1.36,0],[0,1.394,0],.069)
 rod(g,navy,[0,.967,0],[0,1.004,0],.131)
 box(g,gold,0,.99,.132,.043,.033,.008)
 box(g,navy,0,.99,.137,.034,.024,.006)
}
function arm(g,k){
 const skin=0xffdec7
 const joint=group(g,k*.169,1.285,0)
 const arm=group(joint)
 loft(arm,skin,[[-.284,.033,.032,.015,k*.037],[-.18,.039,.041,.008,k*.029],[-.062,.047,.051,0,k*.01],[0,.047,.051,0,k*.004],[.025,.044,.045,0,0],[.044,.035,.034,0,-k*.008],[.053,.017,.013,0,-k*.014]])
 oval(arm,skin,k*.037,-.284,.015,.033,.035,.034)
 const elbow=group(arm,k*.037,-.284,.015)
 rod(elbow,skin,[0,0,0],[k*.024,-.225,.087],.033,.021,22)
 oval(elbow,skin,k*.024,-.265,.091,.021,.055,.035)
 for(let j=-1;j<=2;j++)rod(elbow,skin,[k*.024,-.288,.081+j*.014],[k*.023,-.356+Math.abs(j)*.011,.091+j*.014],.008,.006)
 oval(elbow,skin,k*.011,-.261,.126,.011,.031,.012).rotation.x=-.46
 return u=>{
  joint.rotation.z=k*.63*u
  arm.rotation.x=-.514*u
  elbow.rotation.x=-1.04*u
  elbow.rotation.z=k*.15*u
 }
}
function driver(g){
 const skin=0xe7a378,suit=0x781837
 loft(g,suit,[[.76,.19,.134],[1.142,.237,.148],[1.235,.254,.132],[1.287,.183,.118],[1.314,.087,.094]])
 loft(g,0x211c2b,[[1,.04,.044,.124],[1.252,.13,.057,.091],[1.336,.087,.079,.019]])
 rod(g,skin,[0,1.284,0],[0,1.44,0],.084,.072)
 for(const k of [-1,1]){
  box(g,0x922345,k*.126,1.196,.139,.073,.216,.045,.022).rotation.z=-.424*k
  oval(g,suit,k*.227,1.203,0,.076,.079,.092)
 }
 rod(g,suit,[.229,1.197,0],[.25,1.009,.14],.071,.06)
 rod(g,suit,[.25,1.009,.14],[.173,1.111,.392],.064,.042)
 oval(g,skin,.17,1.119,.397,.045,.051,.066)
 rod(g,suit,[-.224,1.196,.023],[-.327,1.04,.129],.069,.06)
 rod(g,suit,[-.327,1.04,.129],[-.193,1.224,.124],.067,.053)
 rod(g,skin,[-.193,1.224,.124],[-.108,1.338,.103],.046,.043)
 const fist=group(g,-.13,1.308,.114)
 oval(fist,skin,0,0,0,.044,.044,.049)
 for(let j=0;j<4;j++){
  const z=.041-j*.025
  oval(fist,skin,-.028,.026,z,.024,.031,.014).rotation.z=-.39
  oval(fist,skin,-.009,.044,z,.027,.015,.014)
 }
 oval(fist,skin,.018,.04,.011,.024,.015,.047)
 const watch=group(g,-.179,1.238,.127)
 watch.rotation.z=-.615
 rod(watch,gold,[0,-.025,0],[0,.025,0],.054)
 for(let i=-2;i<=2;i++)hoop(watch,gold,0,i*.009,0,.054,.003,26).rotation.x=pi/2
 const dial=group(watch,-.036,0,.038);dial.rotation.y=-.79
 hoop(dial,gold,0,0,0,.033,.006)
 rod(dial,0x192034,[0,0,-.005],[0,0,.009],.031,.031,32)
 for(let i=0;i<12;i++)oval(dial,gold,.025*Math.sin(i*pi/6),.025*Math.cos(i*pi/6),.01,.0016,.0016,.002)
 rod(dial,gold,[0,0,.011],[.017,.011,.011],.0015)
 rod(dial,gold,[0,0,.011],[-.009,.011,.011],.002)
 line(g,gold,[[-.089,1.303,.116],[0,1.197,.19],[.089,1.303,.116]],.004)
}
export function cast(scene){
 const woman=group(scene,-1.55,0,.56),man=group(scene,-.447,0,.528)
 woman.rotation.y=1.269;man.rotation.y=-.416
 minase(woman);driver(man);batch(woman);batch(man)
 function rig(parent,female){
  const head=group(parent,0,female?1.557:1.475,0)
  if(female)head.scale.set(.113,.135,.115)
  else head.scale.set(.116,.144,.12)
  const draw=face(head,female);haircut(head,female)
  return {head,draw}
 }
 arm(woman,1)
 const gesture=arm(woman,-1)
 const f=rig(woman,true),m=rig(man,false)
 const blink=(frame,center)=>Math.max(0,1-Math.abs(frame-center)/2.1)
 return (i,lip)=>{
  const reach=Math.min(1,Math.max(0,(i-185)/35))
  const motion=reach*reach*(3-2*reach)
  gesture(motion)
  const a=Math.min(1,Math.max(0,(i-31)/22)),b=Math.min(1,Math.max(0,(i-63)/20))
  f.head.rotation.set(.105-.14*Math.sin(a*pi)+lip*.028,-.098+.2*a-.69*motion,-.044+.048*a,'YXZ')
  m.head.rotation.set(-.09-.173*Math.sin(b*pi)+.025*lip,-.398-.422*b+.76*motion,.084-.109*b,'YXZ')
  f.draw(i<63||i>=192?lip:0,blink(i,37),11-17*a)
  m.draw(i>=63&&i<192?lip:0,blink(i,90),-15)
 }
}
