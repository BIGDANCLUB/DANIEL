import * as T from 'three';
import {makeGround,boundary} from './map-ground.js';
import {stops as stations,points,track,pos,center} from './map-data.js';
import {drawNames} from './map-labels.js';
import {progress,runTime,createTrain} from './train.js';
import {mix,ramp,clamp,value,start,first,middle,base} from './direction.js';
import {at} from './cues.js';

const deck=.22,peak=Math.max(...Object.values(DATA.series).flatMap(rows=>rows.map(p=>p.all)));
const mint = new T.Color('#50ac28'), warm = new T.Color('#ed5207'), cold = new T.Color('#0077d3');

function mesh(parent, geometry, material) {
  const m=new T.Mesh(geometry, material);
  parent.add(m);
  return m;
}
const solid = color => new T.MeshBasicMaterial({color});
const beamVertex = `
varying vec2 vUv;
varying vec3 vNormal;
void main(){
  vUv = uv;
  vNormal = normal;
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.);
}`;
const beamFragment = `
varying vec2 vUv;
varying vec3 vNormal;
uniform vec3 tint;
uniform float gain;
uniform float height;
void main() {
  vec3 n=normalize(vNormal);
  vec3 eye=normalize(vec3(viewMatrix[0].z,0.,viewMatrix[2].z));
  float edge=1.-smoothstep(.18,.43,abs(dot(eye,n)));
  vec3 sun=normalize(vec3(.68,0.,.42));
  float light=.32+1.28*max(0.,dot(n,sun))+.14*vUv.y;
  float glare=pow(max(0.,dot(normalize(eye+sun),n)),28.);
  float rim=1.-smoothstep(.008,.018,(1.-vUv.y)*height);
  vec3 c=tint*light*gain+vec3(.56,.51,.46)*glare;
  gl_FragColor=vec4(mix(c,vec3(1.56),max(edge,rim)),1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

function makeStations(world) {
  const tube = new T.CylinderGeometry(.118,.118,1,32,1,true).translate(0,.5,0);
  const pin = new T.CylinderGeometry(.118,.118,.018,32);
  const base = new T.CylinderGeometry(.153,.14,.064,24);
  const rim = new T.TorusGeometry(.139,.017,6,32).rotateX(Math.PI/2);
  const call = new T.TorusGeometry(.264,.027,6,64).rotateX(Math.PI/2);
  const ink = solid(0x0b212d);
  const marks = stations.map(({point,name})=>{
    const parent = new T.Group(); world.add(parent);
    parent.position.copy(point); parent.position.y+=deck;
    const m = solid(mint);
    mesh(parent,base,ink).position.y=.013;
    mesh(parent,rim,m).position.y=.048;
    const core = mesh(parent,tube,new T.ShaderMaterial({
      uniforms:{tint:{value:new T.Color()},gain:{value:1},height:{value:1}},
      vertexShader:beamVertex,fragmentShader:beamFragment
    }));
    core.position.y=.055;
    const cap=mesh(parent,pin,solid(mint));
    const crown=mesh(parent,rim,m);
    crown.scale.setScalar(.70);
    const ring=mesh(parent,call,new T.MeshBasicMaterial({transparent:true,depthWrite:false}));
    ring.position.y=.05;
    // 影は地面に置き、真上からも高さの起点が見えるようにする。
    const shadow=mesh(parent,new T.PlaneGeometry(.38,1).rotateX(-Math.PI/2),
      new T.ShaderMaterial({transparent:true,depthWrite:false,
        vertexShader:beamVertex,
        fragmentShader:`
        varying vec2 vUv;
        void main(){
          float u=abs(vUv.x-.5);
          float a=1.-smoothstep(.14,.49,u);
          float end=1.-smoothstep(.75,.995,vUv.y+u*u*.45);
          gl_FragColor=vec4(.018,.04,.071,.46*a*end);
        }`}));
    shadow.rotation.y=Math.atan2(.105,.195);
    shadow.position.y=.003-deck;
    return {name,point,parent,m,core,cap,crown,ring,shadow};
  });
  return marks;
}

function valueAt(name,year){
  const lo = Math.floor(year), frac = year-lo;
  const a=value(name,lo);
  return frac ? mix(a,value(name,lo+1),frac) : a;
}

function route(world){
  // カーブに沿う帯。駅へ寄ったときも海岸線と並走する線形を隠さない。
  const ps=track.points;
  const edges=ps.map((p,i)=>{
    const v=ps[Math.min(i+1,ps.length-1)].clone().sub(ps[Math.max(0,i-1)]);
    return new T.Vector3(v.z,0,-v.x).normalize();
  });
  const layer=[];
  for(const [w,c] of [[1,0x082133],[.83,0xfffeed],[.65,0x138549],[.32,0xff7404]]){
    const f=[],g=new T.BufferGeometry(),mat=solid(c);
    for(let i=2;i<2*ps.length;i+=2)f.push(i-2,i-1,i,i-1,i+1,i);
    const p=new T.BufferAttribute(new Float32Array(6*ps.length),3);
    g.setAttribute('position',p);g.setIndex(f);
    mat.side=T.DoubleSide;mat.depthWrite=false;mat.depthTest=false;
    const m=mesh(world,g,mat);m.frustumCulled=false;m.renderOrder=-6+layer.length;
    layer.push({p,w});
  }
  return scale=>{
    const width=Math.min(.5,Math.max(.057,13/scale));
    for(const {p,w} of layer){
      ps.forEach(({x,y,z},i)=>{
        const d=edges[i],r=width*w;
        p.setXYZ(2*i,x+d.x*r,y+.056,z+d.z*r);
        p.setXYZ(2*i+1,x-d.x*r,y+.056,z-d.z*r);
      });p.needsUpdate=true;
    }
  };
}
// 表が出る間は左側の地図に寄る。区間は駅配列の両端で指定。
export function bounds(d){
  const {s,line,t}=d;
  switch(s.id){
    case 'opening':return line==='0-4'?[0,20,1]:line==='0-3'&&t>=at('0-3',1)?[7,9]:[18,20];
    case 'defs':return t<at('1-4')?[3,5]:[15,20];
    case 'p1_replay':return [0,20,1];
    case 'p2_replay':return [0,20,+(t<at('P2-2'))];
    case 'p1_shonan':case 'p2_shonan':return [5,7];
    case 'p1_mid':return [9,11];
    case 'p1_west':return line==='W1-1'?[10,20]:line==='W1-1b'||line==='W1-1c'?[10,14]:line==='W1-3'||line==='W1-4'?[18,20]:[16,20];
    case 'p2_west':return line==='W2-2b'||line==='W2-3'?[17,20]:line==='W2-3b'||line==='W2-4'?[11,14]:[11,20];
    case 'p2_yugawara':return [19,20];
    case 'summary':if(line==='Z-5')return [12,20];if(line==='Z-6')return [0,20,1];break;
    case 'ranking':if(line==='R-3f')return [10,20];if(d.insert?.place===1)return [0,20];break;
  }
  if(s.kind==='station'||d.insert){
    const i=stations.findIndex(q=>q.name===d.target);
    return [Math.max(0,i-2),Math.min(20,i+2)];
  }
  return [0,20];
}
function frameOf([a,b,wide],yaw){
  const span=center(a,b),proj=p=>Math.cos(yaw)*p.x-Math.sin(yaw)*p.z;
  const dx=proj(points[a])-proj(points[b]);
  return {span,scale:Math.min(119,(wide?1545:b-a===20?836:b-a>6?901:695)/dx),cx:wide?1010:b-a===20?598:548,cy:wide?553:543};
}
function move(d,camera){
  const {t,s,approach}=d;
  const yaw=.54+.021*Math.sin(.16*t),tilt=.682+.025*Math.sin(t*.139);
  const region=bounds(d);
  const sizes=([a,b,wide])=>wide?[14,224]:b-a>=10?[9,139]:[19,191];
  let [width,unit]=sizes(region);
  let {scale,span,cx,cy}=frameOf(region,yaw);
  // 同じカット内の画角変更は注視点と対数倍率を補間。
  const keys={defs:[at('1-4')],p1_west:[at('W1-1b'),at('W1-2'),at('W1-3')],
    p2_west:[at('W2-2b'),at('W2-3b')],p2_replay:[at('P2-2')],summary:[at('Z-5'),at('Z-6')],
    ranking:[at('R-3f'),at('R-4')]};
  const key=keys[s.id]?.find(q=>t>=q&&t<q+1.35);
  if(key){
    const line=s.lines.findLast(l=>l.start<key).id;
    const lastRegion=bounds({...d,t:key-.01,line});
    const prev=frameOf(lastRegion,yaw),k=ramp(t,key,key+1.35);
    const [w,h]=sizes(lastRegion);
    width=mix(w,width,k);unit=mix(h,unit,k);
    span.lerp(prev.span,1-k);cx=mix(prev.cx,cx,k);scale*=Math.pow(prev.scale/scale,1-k);
  }
  if(s.kind==='credits'){
    cx=1502;cy=274;scale=7.56+.41*Math.sin(d.dt*.37);
  }
  if(approach&&d.target){
    span.lerp(pos(d.target),ramp(approach,0,.46));
    scale*=Math.exp(approach*2.5);
  }
  cy+=Math.sin(t*.217)*6;
  const angle=s.kind==='credits'?yaw+.14*Math.sin(d.dt*.33):yaw;
  const dir=new T.Vector3(Math.cos(tilt)*Math.sin(angle),Math.sin(tilt),Math.cos(tilt)*Math.cos(angle));
  camera.position.copy(span).addScaledVector(dir,148);
  camera.lookAt(span);camera.zoom=scale;
  const [jx,jy]=d.jitter??[0,0];
  camera.setViewOffset(1920,1080,960-cx+jx,540-cy+jy,1920,1080);
  camera.updateMatrixWorld();
  return {camera,region,scale,tilt,width,unit,shift:key!=null?ramp(t,key+1.14,key+1.35):1};
}
function fly(d,camera){
  const {t}=d,u=progress(t),k=ramp(t,runTime-1.2,runTime+1.12);
  const aim=new T.Vector3();
  for(let i=-16;i<=16;i++){
    const p=track.getPointAt(clamp(u+i*.002));
    aim.addScaledVector(p,(17-Math.abs(i))/289);
  }
  // 湘南から西を向く間、富士山が奥の稜線より上に入るよう旋回する。
  const west=ramp(t,4.58,6.6)*(1-ramp(t,7.74,9.63));
  const theta=mix(mix(1.64,.64,ramp(t,0,runTime)),1.17,.68*west);
  const behind=new T.Vector3(13*Math.sin(theta),6.15-2.24*west,13*Math.cos(theta));
  aim.z+=3.6*(1-ramp(t,0,runTime*.53));
  const [jx,jy]=d.jitter??[0,0];
  const yaw=.54+.021*Math.sin(.16*t),tilt=.682+.025*Math.sin(t*.139);
  const end=center(18,20),dist=mix(540/(Math.tan(.34)*frameOf([18,20],yaw).scale),128,ramp(t,runTime,runTime+1.12));
  camera.fov=T.MathUtils.radToDeg(2*Math.atan(540/(dist*frameOf([18,20],yaw).scale)));
  aim.lerp(end,k);
  camera.position.copy(aim).add(behind.lerp(new T.Vector3(Math.sin(yaw)*Math.cos(tilt),Math.sin(tilt),Math.cos(yaw)*Math.cos(tilt)).multiplyScalar(dist),k));
  camera.lookAt(aim);camera.setViewOffset(1920,1080,265+147*k+jx,mix(-83-78*west,-3-6*Math.sin(t*.217),k)+jy,1920,1080);
  camera.updateMatrixWorld();
  // 遷移の最後は遠近項のみを連続的にゼロへ。正射影への切替点で画角を一致させる。
  const flatten=ramp(t,runTime+.15,runTime+1.12);
  const a=camera.projectionMatrix.elements;
  for(const i of [0,5,8,9,10,11,14])a[i]/=dist;
  for(const i of [0,1]){
    a[12+i]=-flatten*a[8+i]*dist;
    a[8+i]*=1-flatten;
  }
  a[11]*=1-flatten;a[15]=flatten;
  a[10]=-.004;a[14]=-.004*dist;
  camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
  return {camera,region:[18,20],scale:mix(96,frameOf([18,20],yaw).scale,k),tilt:.65,shift:0};
}
function animate(markers,d,v,ctx){
  const {camera,scale,tilt,region}=v;
  const {t,s,year,line}=d,air=t<runTime+1.12;
  const info=[];
  for(const [i,q] of markers.entries()){
    const {name,point,parent,core,m,cap,crown,shadow,ring}=q;
    const none=stations[i].nodata;
    const chosen=d.names.includes(name);
    const val=none?0:valueAt(name,year);
    let a=s.from??first;
    if(s.id==='p2_teiki'||s.kind==='recovery')a=base;
    if(line==='S2-1'&&year===middle)a=first;
    if(line==='Z-5')a=start;
    const neutral=none||s.id==='defs'||s.id==='opening'&&line!=='0-4'||s.kind==='scale'||s.kind==='ranking'&&!chosen;
    let delta=neutral?0:val-value(name,a);
    if(s.kind==='recovery')delta=0;
    const color=delta>0?warm:delta<0?cold:mint;
    const reveal=air?0:s.id==='opening'?ramp(t,at('0-4'),at('0-4')+.68):1;
    const {width=19,unit=191}=v;
    const radius=width/scale;
    const h=unit*Math.cbrt(val/peak)/(scale*Math.cos(tilt));
    parent.scale.setScalar(radius/.118);
    const height=h/parent.scale.x*reveal;
    parent.visible=!air;
    cap.material.color.copy(color);
    m.color.copy(chosen?new T.Color(0xffc52b):color);
    core.visible=cap.visible=crown.visible=shadow.visible=!!height;
    core.scale.y=height;
    core.material.uniforms.tint.value.copy(color);
    core.material.uniforms.height.value=height;
    core.material.uniforms.gain.value=chosen?1.68+.18*Math.sin(t*5):1;
    cap.position.y=crown.position.y=height+.057;
    shadow.scale.y=height*.44;
    shadow.position.set(-height*.105,.002,-height*.195);
    ring.visible=chosen;
    ring.scale.setScalar(1.16+.18*Math.sin(4.3*t));
    ring.material.color.setRGB(1.95,.78,.042);ring.material.opacity=.96;
    if(ctx){
      const project=level=>{const p=point.clone().setY(point.y+deck+parent.scale.x*level).project(camera);
        return [960*(1+p.x),540*(1-p.y)];};
      info.push({...stations[i],chosen,base:project(.05),tip:project(height+.05),delta});
    }
  }
  if(ctx&&!air&&s.kind!=='credits'&&s.kind!=='scale')drawNames(ctx,d,info,v);
}
export async function createMap(renderer){
  const world=new T.Scene();world.background=new T.Color(.089,.182,.305);
  const camera=new T.OrthographicCamera(-960,960,540,-540,.05,380);
  const flyCam=new T.PerspectiveCamera(.68*180/Math.PI,16/9,.07,190);
  await makeGround(world);
  for(const o of world.children)if(o.isMesh)o.renderOrder=-10;
  const rails=route(world);
  const train=createTrain(world),markers=makeStations(world);
  return {frame(d,ctx,inspect=false){
    const v=d.t<runTime+1.12?fly(d,flyCam):move(d,camera);
    if(!inspect){rails(v.scale);train(d.t);}
    if(ctx&&d.t>=runTime+1.12)boundary(ctx,v.camera,d);
    animate(markers,d,v,ctx);
    if(!inspect)renderer.render(world,v.camera);
  }};
}
