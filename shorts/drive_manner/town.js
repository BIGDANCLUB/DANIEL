// +z が車の正面。単位は m。試作は停止中の車をカメラで回り込む。
import * as T from './three.module.js'
export function parking(W,H){
 const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
 renderer.setSize(W,H)
 renderer.shadowMap.enabled=true
 renderer.shadowMap.type=T.PCFShadowMap
 const scene=new T.Scene(), camera=new T.PerspectiveCamera(44,W/H,.05,140)
 const vec=(...a)=>new T.Vector3(...a)
 const material=(color,metalness=0,roughness=.74)=>new T.MeshStandardMaterial({color,metalness,roughness,side:T.DoubleSide})
 const matte=new Map()
 function mesh(g,m,x=0,y=0,z=0){
  if(typeof m==='number'){
   if(!matte.has(m))matte.set(m,material(m))
   m=matte.get(m)
  }
  const o=new T.Mesh(g,m);o.position.set(x,y,z);scene.add(o)
  o.castShadow=o.receiveShadow=true;return o
 }
 const box=(m,x,y,z,w,h,d)=>mesh(new T.BoxGeometry(w,h,d),m,x,y,z)
 function bar(m,a,b,d){
  const v=vec(...a),u=vec(...b)
  const o=box(m,...v.clone().lerp(u,.5).toArray(),d,d,v.distanceTo(u))
  o.lookAt(u);return o
 }
 function panel(m,...v){
  const g=new T.BufferGeometry().setFromPoints(v.map(a=>vec(...a)))
  g.setIndex([0,1,2,2,3,0]);g.computeVertexNormals()
  return mesh(g,m)
 }
 let seed=317
 const rand=()=> (seed=seed*16807%2147483647)/2147483647
 const hemi=new T.HemisphereLight(0xc5deff,0xe7d4cc,1.55)
 const sun=new T.DirectionalLight(0xffe5bb,3.1)
 sun.position.set(-8,11,5);sun.castShadow=true
 Object.assign(sun.shadow.camera,{left:-9,right:9,top:9,bottom:-9,near:1,far:36})
 sun.shadow.mapSize.set(2048,2048);sun.shadow.normalBias=.013;sun.shadow.bias=-.00012
 scene.add(sun,hemi)
 scene.fog=new T.FogExp2(0xfff2dc,.019)
 const sky=mesh(new T.SphereGeometry(90,48,24),new T.ShaderMaterial({
  side:T.BackSide,vertexShader:'varying vec3 dir; void main(){dir=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:'varying vec3 dir; void main(){gl_FragColor=vec4(mix(vec3(.97,.94,.85),vec3(.23,.60,.98),smoothstep(-.04,.47,normalize(dir).y)),1.);}'
 }))
 sky.castShadow=false
 const canvas=document.createElement('canvas');canvas.width=canvas.height=512
 const ctx=canvas.getContext('2d'),im=ctx.createImageData(512,512)
 for(let i=0;i<im.data.length;i+=4){
  const n=79+rand()*39+rand()*23
  im.data.set([n,n+4,n+14,255],i)
 }
 ctx.putImageData(im,0,0)
 const grain=new T.CanvasTexture(canvas);grain.colorSpace=T.SRGBColorSpace
 grain.wrapS=grain.wrapT=T.RepeatWrapping;grain.repeat.set(16,16);grain.anisotropy=8
 box(new T.MeshStandardMaterial({map:grain}),0,-.06,0,60,.12,60)
 for(let i=-5;i<=5;i++){
  box(0xfff9e9,i*2.55,.004,.32,.12,.008,6.44)
  for(const s of [-1,1])box(0x999591,i*2.55+s*.65,.055,-2.2,.57,.11,.18)
 }
 box(0xc9b696,0,.08,-5,35,.16,3.8)
 box(0xf1e2cb,0,.12,-3.2,35,.24,.19)
 const pane=material(0x487696,.2,.23)
 for(let i=-3;i<=3;i++){
  const x=i*6.1, floors=i===0?2:3+Math.floor(rand()*3)
  box(i%2?0xffedd7:0xe5d5bd,x,floors*1.5,-10,6,floors*3,6)
  for(let j=0;j<floors;j++){
   for(let k=-1;k<=1;k++){
    box(j===0&&i===0?0x936144:pane,x+k*1.82,j*3+1.55,-6.94,1.69,2.36,.12)
    box(0x213447,x+k*1.82,j*3+1.55,-6.85,.05,2.4,.08)
   }
   box(0xfff2df,x,j*3+2.93,-6.65,6.05,.21,1.14)
   if(j>0){
    box(0x908982,x,j*3+.43,-6.22,5.98,.85,.14)
    box(0x505458,x,j*3+.94,-6.22,6,.055,.19)
   }
  }
  box(i%2?0xab5840:0x167477,x,2.7,-6.27,5.9,.17,1.7).rotation.x=.32
  box(i%2?0x843926:0x085456,x,2.35,-5.48,5.9,.20,.08)
 }
 for(let i=-3;i<=3;i++){
  let X=i*5+2.8
  box(0x665049,X,1.87,-4.28,.2,3.74,.23)
  for(let k=0;k<60;k++){
   let a=rand()*6.28,r=rand()*1.45,y=rand()*2.3
   mesh(new T.DodecahedronGeometry(.38+rand()*.52,1),[0x2a5729,0x55892c,0x8eb830,0xbbdb3e][Math.floor(y*1.7)],X+Math.cos(a)*r,3.15+y,-4.28+Math.sin(a)*r)
  }
 }
 for(let x=-14;x<=14;x+=14){
  box(0x636068,x-2,5,-6,.15,10,.15)
  for(let y=8;y<=9;y+=.5)bar(0x30262a,[x-2,y,-6],[x+12,y,-6],.024)
 }
 // 車体を置く前に、街と空の反射を一度だけ焼く。
 for(let x=-14;x<16;x+=5){
  box(0xd4bf9a,x,7,15,4.8,14,3)
  for(let y=2;y<14;y+=3){
   box(0x1c3746,x,y,13.39,4,1.75,.1)
   box(0xfff3db,x,y-1,13.1,5,.13,.8)
  }
 }
 // 正面のガラスにも空の色の差を映す。
 for(let i=0;i<38;i++){
  const o=mesh(new T.SphereGeometry(1,12,8),new T.MeshBasicMaterial({color:0xfff4ec}),rand()*32-16,19+rand()*6,rand()*12-5)
  o.scale.set(2+rand()*1.3,1,1.4);o.castShadow=false
 }
 const rt=new T.WebGLCubeRenderTarget(512,{generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter})
 const cube=new T.CubeCamera(.2,100,rt);cube.position.y=1.35;cube.update(renderer,scene)
 const paint=material(0x141a26,.68,.16),glass=material(0x304867,.79,.055)
 const chrome=material(0xe2e8f4,.89,.14),rubber=material(0x141418),black=material(0x090c12,.12,.42)
 for(const m of [paint,glass,chrome,black]){m.envMap=rt.texture;m.envMapIntensity=m===chrome?1.55:m===glass?1.15:.78}
 const led=new T.MeshBasicMaterial({color:0xebffff})
 // 八角の断面を重ね、ボンネット、窓、屋根を別の材質で作る。
 function ring(y,w,front,back,b){
  return [[-w+b,y,front],[w-b,y,front],[w,y,front-b],[w,y,back+b],[w-b,y,back],[-w+b,y,back],[-w,y,back+b],[-w,y,front-b]]
 }
 let prev
 function section(m,...a){
  const next=ring(...a)
  if(prev)for(let i=0;i<8;i++)panel(m,prev[i],prev[(i+1)%8],next[(i+1)%8],next[i])
  prev=next
 }
 section(paint,.17,.92,2.46,-2.45,.14)
 section(chrome,.205,.95,2.49,-2.46,.13)
 section(paint,.74,.96,2.49,-2.46,.11)
 section(paint,.98,.947,2.43,-2.46,.12)
 section(paint,1.08,.936,1.88,-2.43,.135)
 section(chrome,1.105,.934,1.86,-2.43,.135)
 section(glass,1.79,.846,1.12,-2.35,.125)
 section(paint,1.875,.819,1.02,-2.30,.15)
 section(paint,1.908,.73,.99,-2.27,.12)
 box(paint,0,1.895,-.65,1.39,.03,3.25)
 box(glass,0,1.919,.25,1.2,.012,1.2)
 box(black,0,.211,0,1.79,.19,4.64)
 box(paint,0,.183,2.484,1.76,.065,.13)
 box(chrome,0,.164,2.54,1.65,.02,.036)
 for(let j=0;j<2;j++){
  bar(black,[-.72+j*.75,1.134,1.835],[-.04+j*.75,1.162,1.811],.026)
 }
 box(black,0,.587,2.506,1.39,.75,.05)
 for(let j=0;j<8;j++){
  for(let i=-4;i<=4;i++){
   const x=i*.149,y=.279+j*.087
   for(let s of [-1,1])bar(chrome,[x,y,2.55],[x+s*.067,y+.037,2.532],.028)
  }
 }
 box(chrome,0,.975,2.47,1.71,.035,.11)
 box(0xeeeeea,0,.45,2.57,.4,.19,.032)
 for(let s of [-1,1]){
  bar(chrome,[s*.67,.225,2.546],[s*.71,.81,2.531],.036)
  box(black,s*.807,.528,2.49,.174,.486,.054)
  box(chrome,s*.884,.518,2.512,.022,.448,.025)
  box(glass,s*.716,.864,2.491,.405,.15,.05)
  for(let j=0;j<3;j++) box(led,s*(.598+j*.114),.855,2.523,.091,.038,.01)
  box(led,s*.735,.934,2.52,.405,.012,.016)
  box(0xad2017,s*.955,.921,-2.14,.028,.156,.48)
  for(let z of [-2.17,-1.39,-.11,1.72]){
   const t=z>1?1.01:z
   bar(paint,[s*.936,1.096,z],[s*.846,1.8,t],z===-.11?.123:.073)
  }
  bar(chrome,[s*.86,1.786,1.04],[s*.86,1.786,-2.2],.026)
  bar(chrome,[s*.957,.278,2.13],[s*.957,.278,-2.28],.045)
  for(let z of [-1.24,-.1,.984])bar(black,[s*.94,1.09,z],[s*.964,.31,z],.012)
  for(let z of [-.27,.07])box(chrome,s*.97,.98,z,.055,.042,.221)
  bar(black,[s*.89,1.14,1.18],[s*1.052,1.229,1.18],.065)
  mesh(new T.SphereGeometry(1,22,14),paint,s*1.087,1.26,1.18).scale.set(.144,.083,.097)
  box(led,s*1.095,1.27,1.272,.17,.014,.01)
  for(let z of [-1.542,1.529]){
   const disk=(m,x,r,d)=>{const o=mesh(new T.CylinderGeometry(r,r,d,48),m,s*x,.36,z);o.rotation.z=Math.PI/2}
   disk(black,.948,.392,.052);disk(rubber,.917,.362,.212)
   disk(chrome,1.025,.286,.012);disk(black,1.033,.261,.012)
   for(let j=0;j<16;j++){
    const a=j*Math.PI/8
    bar(chrome,[s*1.046,.36+.056*Math.sin(a),z+.056*Math.cos(a)],[s*1.046,.36+.264*Math.sin(a+.19),z+.264*Math.cos(a+.19)],.023)
   }
   disk(chrome,1.051,.078,.02);disk(black,1.064,.042,.014)
  }
 }
 // 静止車の接地影
 const shade=document.createElement('canvas');shade.width=shade.height=256
 const c=shade.getContext('2d');c.filter='blur(11px)';c.fillStyle='#080813';c.fillRect(32,23,192,210);c.filter='blur(4px)';c.fillRect(44,42,168,172)
 const shadow=mesh(new T.PlaneGeometry(3.15,6.8),new T.MeshBasicMaterial({map:new T.CanvasTexture(shade),transparent:true,opacity:.85}),0,.012,0)
 shadow.rotation.x=-Math.PI/2;shadow.castShadow=false
 for(let s of [-1,1])for(let z of [-1.54,1.54]){
  const pad=mesh(new T.PlaneGeometry(.64,.64),shadow.material,s*.93,.017,z)
  pad.rotation.x=-Math.PI/2;pad.castShadow=false
 }
 renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true
 return (shot,u)=>{
  if(shot===0){camera.position.set(3.5-2*u,3.1+.88*u,8.8);camera.lookAt(0,1.1,.35)}
  else if(shot===3){camera.position.set(-1.25+1.8*u,1.1-.35*u,6.3);camera.lookAt(0,.88,1.72)}
  else {camera.position.set(-.9+1.8*u,7.75,8.95);camera.lookAt(0,1.26,0)}
  renderer.render(scene,camera)
  return renderer.domElement
 }
}
