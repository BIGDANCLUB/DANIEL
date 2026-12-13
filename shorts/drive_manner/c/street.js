import {T,group,pi,rand,mat,paint,mesh,box,oval,rod,line,batch,shadow} from './model.js'
export function sunlight(scene){
 scene.fog=new T.FogExp2(0xffecd8,.021)
 scene.add(new T.HemisphereLight(0xe2efff,0xffc9bc,1.79))
 const sun=new T.DirectionalLight(0xffebcb,2.48)
 scene.add(sun);sun.position.set(-9,13,6);sun.castShadow=true
 Object.assign(sun.shadow.camera,{near:.5,far:46,left:-11,right:11,top:11,bottom:-11})
 sun.shadow.mapSize.set(2048,2048);sun.shadow.bias=-.00018;sun.shadow.normalBias=.014;sun.shadow.radius=3
 const fill=new T.DirectionalLight(0xffedd5,.72);fill.position.set(3,4,-6);scene.add(fill)
 const sky=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,
 vertexShader:`varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`varying vec3 p;
 float hash(vec2 p){vec3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
 float n(vec2 p){vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
 void main(){
 vec3 d=normalize(p);float h=max(d.y,0.);
 vec3 col=mix(vec3(.99,.91,.75),vec3(.105,.465,1.),smoothstep(-.08,.40,h));
 vec2 uv=d.xz*2.5/(h+.04);
 float a=n(uv)*.52+n(uv*2.1)*.24+n(uv*4.3)*.13+n(uv*9.)*.07+n(uv*19.)*.04;
 col=mix(col,mix(vec3(1.2,1.1,1.),vec3(.66,.8,1.),smoothstep(.58,.85,a)),smoothstep(.54,.65,a)*smoothstep(0.,.15,h));
 gl_FragColor=vec4(col,1.);
 #include <colorspace_fragment>
 }`})
 const dome=mesh(scene,new T.SphereGeometry(93,32,16),sky);dome.castShadow=false;dome.renderOrder=3
}
const white=0xfff8df,ink=0x344054,wood=0x985438,pine=0x12716b
function tree(g,x,z,s){
 const t=group(g,x,0,z);t.scale.setScalar(s)
 shadow(t,0,0,2.3,1.9,.165)
 rod(t,0x845949,[0,0,0],[.08,3.4,0],.126,.046)
 for(let j=0;j<11;j++){
  const a=j*2.4,r=1.24*(1-j/15),u=Math.cos(a)*r,w=Math.sin(a)*r,y=2.9+.21*j+.35*rand()
  rod(t,0x714737,[0,1.65+j*.11,0],[u,y,w],.066,.023,7)
  for(let i=0;i<21;i++){
   const q=rand()*2*pi,d=rand()*.87,h=rand(),b=.173+.391*rand()
   const leaf=mesh(t,new T.DodecahedronGeometry(b),[0x23644c,0x46803c,0x6f9e31,0x9dbf38,0xc4cf48][Math.min(4,Math.floor(2.8*h+.16*j+.6*rand()))],u+d*Math.cos(q),y+.97*h,w+d*Math.sin(q))
   leaf.rotation.set(q,i,d);leaf.scale.y=.7;leaf.material.flatShading=true
  }
 }
}
function shop(g){
 const pane=mat(0x223142,{specular:0x283644})
 pane.userData.shop=true
 box(g,0xffe2b8,0,2.2,-8.6,15,4.4,7)
 box(g,wood,0,3.24,-5.03,15,.82,.15)
 box(g,ink,0,4.28,-5.05,15,.13,.3)
 for(let i=-5;i<=5;i++){
  const x=i*1.32
  box(g,pane,x,1.54,-5,1.26,2.72,.14)
  box(g,pane,x,2.14,-4.91,1.19,.94,.04)
  box(g,wood,x+.63,1.56,-4.94,.075,2.95,.28)
  box(g,0xebb96a,x,1.1,-4.92,1.18,.04,.04)
  for(const j of [-1,1]){
   box(g,0x58382e,x+j*.34,.72,-4.869,.053,1.05,.06)
   box(g,wood,x+j*.34,.86,-4.848,.28,.26,.048)
  }
  box(g,0xc98c58,x,.943,-4.798,1.08,.057,.152)
  if(i%2===0){
   rod(g,ink,[x,2.9,-4.85],[x,2.3,-4.85],.012)
   oval(g,new T.MeshBasicMaterial({color:0xffdf92}),x,2.25,-4.85,.11,.12,.09)
  }
 }
 for(let i=-13;i<=13;i++){
  const c=i%2?0x198579:pine
  box(g,c,i*.56,3.015,-4.43,.56,.08,1.36).rotation.x=.33
  box(g,c,i*.56,2.68,-3.8,.56,.26,.06)
  box(g,white,i*.56,2.58,-3.755,.56,.022,.014)
 }
 const sign=paint(1024,128,ctx=>{
  ctx.fillStyle='#124a46';ctx.fillRect(0,0,1024,128)
  ctx.fillStyle='#fff4d4';ctx.textAlign='center';ctx.font='bold 86px serif';ctx.fillText('C A F É    •    P U D D I N G',512,93)
 })
 mesh(g,new T.PlaneGeometry(4.95,.62),mat(0xffffff,{map:sign}),0,3.78,-4.92)
 for(const x of [-6.4,-5,-3.6,3.6,5,6.4]){
  box(g,0x974c35,x,.37,-3.52,1.37,.44,.62)
  for(let i=0;i<28;i++)oval(g,[0x588831,0x288361,0x99b735,0xef6548,0xffd965][i%5],x+rand()*1.34-.67,.58+rand()*.4,-3.52+rand()*.54-.27,.11,.135,.118)
 }
}
function apartment(g,x,z,levels,c){
 const a=group(g,x,0,z)
 box(a,c,0,levels*1.55,0,8,3.1*levels,7)
 for(let k=0;k<levels;k++){
  const y=k*3.1
  box(a,white,0,y+3.09,0,8.35,.21,7.6)
  for(let i=-1;i<=1;i++){
   for(const sign of [-1,1]){
    box(a,0x49647b,i*2.48,y+1.36,sign*3.52,1.92,2.22,.09)
    box(a,white,i*2.48,y+1.36,sign*3.58,.052,2.26,.1)
    box(a,0x415d71,sign*4.02,y+1.58,i*2.2,.12,1.53,1.18)
    box(a,0xe4d2bd,sign*4.08,y+.77,i*2.2,.3,.11,1.36)
   }
  }
  box(a,white,0,y+.19,3.9,8,.2,1.29)
  box(a,0xb2bdbe,0,y+.64,4.42,7.93,.75,.1)
  box(a,ink,0,y+1.1,4.42,8,.055,.1)
  for(let i=-4;i<=4;i++)box(a,ink,i*.98,y+.68,4.5,.055,.88,.04)
 }
}
export function street(scene){
 const g=group(scene)
 const road=paint(1024,1024,(ctx,w,h)=>{
  const pic=ctx.createImageData(w,h)
  for(let i=0;i<pic.data.length;i+=4){
   const a=rand()*48+rand()*18-33
   pic.data.set([112+a,116+a,130+a,255],i)
  }
  ctx.putImageData(pic,0,0)
  for(let i=0;i<6000;i++){ctx.fillStyle=i%2?'#eeeeff3b':'#12122a40';ctx.fillRect(rand()*w,rand()*h,rand()*3,rand()*3)}
 })
 road.wrapS=road.wrapT=T.RepeatWrapping;road.repeat.set(28,28)
 mesh(g,new T.PlaneGeometry(96,96),mat(0xffffff,{map:road}),0,0,0).rotation.x=-pi/2
 for(let i=-3;i<=3;i++){
  box(g,0xfffefa,i*2.55,.003,.28,.132,.006,6.12)
  if(i<3)for(const k of [-.64,.64])box(g,0xc4bbb0,i*2.55+1.275+k,.074,-2.34,.62,.148,.185,.034)
 }
 box(g,white,0,.003,-2.74,15.35,.006,.13)
 box(g,0xcbb8a7,0,.075,-6,18,.15,6.28)
 for(let i=-9;i<9;i++)box(g,0xf6e1c3,i+.5,.104,-2.97,.989,.206,.22)
 for(const z of [9.5,18.6]){
  box(g,0xd9cbba,0,.075,z,78,.15,1.65)
  for(let i=-24;i<24;i++)box(g,white,i*1.5,.09,z-.83,1.49,.18,.16)
 }
 for(const z of [10.66,17.46])box(g,white,0,.005,z,78,.01,.12)
 for(let x=-36;x<=36;x+=5)box(g,0xffb84e,x,.006,14,2.45,.012,.14)
 for(let x=-27;x<31;x+=13){
  rod(g,0x818281,[x,0,10],[x,8.2,10],.155,.087)
  for(const y of [1.36,1.68,2])rod(g,0xf7b832,[x,y,10],[x,y+.17,10],.157)
  for(const h of [6.7,7.65]){
   box(g,ink,x,h,10,.09,.1,2.48)
   for(const z of [9,10,11]){
    rod(g,white,[x,h, z],[x,h+.23,z],.055)
    line(g,ink,[[x,h+.22,z],[x+6.5,h-.18,z],[x+13,h+.22,z]],.017,9,4)
   }
  }
 }
 shop(g)
 for(let i=-4;i<=4;i++){
  for(const z of [-16,24])apartment(g,9*i,z,3+Math.floor(rand()*4),[0xe9b880,0xc9d4db,0xf5e6cc,0xeec49e][(i+4)%4])
 }
 for(const x of [-16,16])for(const z of [-6,3,11])apartment(g,x,z,3,0xfce3bb)
 for(const [x,z,s] of [[-8,-3.6,1.22],[8,-3.6,1.35],[-3,-3.36,.88],[4.8,-3.28,1.02],[-7,9.6,1.35],[2,9.6,1.14],[8,9.6,1.4],[-9,2,1.3],[10,2,1.24]])tree(g,x,z,s)
 batch(g)
}
