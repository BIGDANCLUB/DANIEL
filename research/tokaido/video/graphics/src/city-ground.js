import {horizon} from './city-horizon.js';
import * as T from 'three';
import { traffic, deckHeight } from './city-traffic.js';
import { Kit, seedFor } from './city-model.js';

// Coordinates in this file remain east/north metres until they enter three.js.
// A single mipmapped surface keeps junctions coplanar even at grazing angles.
let radius=800, px=2;
const walk = new Set(['pedestrian','footway','steps','path','cycleway']);
const inside = ([x,y])=>Math.abs(x)<radius && Math.abs(y)<radius;
function bounds(points){
  let x0=Infinity, y0=Infinity, x1=-Infinity, y1=-Infinity;
  for(const [x,y] of points){
    x0=Math.min(x0,x);x1=Math.max(x1,x);
    y0=Math.min(y0,y);y1=Math.max(y1,y);
  }
  return [Math.max(-radius,x0),Math.max(-radius,y0),Math.min(radius,x1),Math.min(radius,y1)];
}
function path(points){
  const p=new Path2D();
  p.moveTo(...points[0]);
  for(let i=1;i<points.length;i++)p.lineTo(...points[i]);
  return p;
}
function lamps(ctx,kit,roads,random) {
  for (const road of roads) {
    const {pts,width,cls,level}=road;
    if(walk.has(cls)||width<6||level!==0)continue;
    let next=5+random()*13, side=random()<.5?1:-1;
    for(let i=1;i<pts.length;i++){
      const [x,y]=pts[i-1], dx=pts[i][0]-x,dy=pts[i][1]-y,len=Math.hypot(dx,dy);
      if(!len) continue;
      for(;next<len;next+=width>9?23:32){
        const a=x+dx*next/len, b=y+dy*next/len;
        if(!inside([a,b]))continue;
        const h=width>9?6:4.7;
        for(let j=0;j<(width>9?2:1);j++){
          side=-side;
          const u=dy*side/len,v=-dx*side/len;
          const X=a+u*(width*.5+.38), Y=b+v*(width*.5+.38);
          const angle=Math.atan2(-u,v);
          kit.put(X,h/2,-Y,.18,h,.18,0x6a7f9a);
          kit.put(X-u*.55,h,-Y+v*.55,.2,.19,1.3,0x879caa,angle);
          kit.put(X-u,h-.12,-Y+v,.54,.38,.95,0xe3e4df,angle);
        }
      }
      next-=len;
    }
  }
}
function roadsAndPaths(ctx,kit,roads){
  const nodes=new Map();
  for(const road of roads){
    const {pts,width,cls,level}=road;
    if(walk.has(cls)||width<5||level!==0)continue;
    for(let i=0;i<pts.length;i++){
      const key=pts[i].join();
      const junction=nodes.get(key)??{arms:[],max:0};
      junction.max=Math.max(junction.max,width);
      for(const j of [i-1,i+1]) if(pts[j]){
        const [x,y]=pts[i],dx=pts[j][0]-x,dy=pts[j][1]-y;
        junction.arms.push({x,y,dx,dy,len:Math.hypot(dx,dy),width});
      }
      nodes.set(key,junction);
    }
  }
  ctx.lineJoin=ctx.lineCap='round';
  function stroke(p,width,color){
    ctx.lineWidth=width;
    ctx.strokeStyle=color;
    ctx.stroke(p);
  }
  for(const road of roads){
    road.shape=path(road.pts);
    const {shape,width,cls}=road;
    if(walk.has(cls))stroke(shape,width,cls==='steps'?'#8d8782':'#b5b0a8');
    else if(width>=5)stroke(shape,width+Math.min(width*.3,4),'#9b9b93');
  }
  for(const {shape,width,cls} of roads)if(!walk.has(cls))stroke(shape,width+.6,'#c6c7c0');
  for(const {shape,width,cls} of roads)if(!walk.has(cls))stroke(shape,width,width>=8?'#404348':'#4d4d50');
  ctx.lineCap='butt';
  for(const {shape,pts,width,cls,oneway} of roads)if(!walk.has(cls)&&width>=6.4){
    if(!oneway)stroke(shape,.47,'#fdf4c8');
    if(width>=11 || oneway) {
      ctx.setLineDash([3.8,5.2]);
      if(oneway)stroke(shape,.41,'#ffffff');
      else for(const sign of [-1,1]){
        const lane=pts.map(([x,y],i)=>{
          const a=pts[Math.max(0,i-1)],b=pts[Math.min(pts.length-1,i+1)];
          const dx=b[0]-a[0],dy=b[1]-a[1];
          const k=sign*width*.246/Math.max(.01,Math.hypot(dx,dy));
          return [x-dy*k,y+dx*k];
        });
        stroke(path(lane),.41,'#ffffff');
      }
      ctx.setLineDash([]);
    }
  }
  // 停止位置の手前で車線を止め、交差点中央の破線を舗装に戻す。
  for(const {arms,max} of nodes.values()){
    if(max<7||arms.length<3)continue;
    const {x,y}=arms[0];
    ctx.fillStyle=max>=8?'#404348':'#4d4d50';
    ctx.beginPath();ctx.arc(x,y,max*.49,0,Math.PI*2);ctx.fill();
  }
  // Shared OSM nodes with at least three arms are candidate intersections.
  for (const {arms,max} of nodes.values()){
    if(max<8||arms.length<3)continue;
    for (const {x,y,dx,dy,width,len} of arms) {
      if(len<max*.5+5 || width<5)continue;
      ctx.save();ctx.translate(x,y);ctx.rotate(Math.atan2(dy,dx));
      ctx.fillStyle='#e0ded3';
      for(let a=1-width/2;a<width/2-.5;a+=1.18) ctx.fillRect(max*.5+1.2,a,3.33,.54);
      ctx.fillRect(max*.5+5.4,-width*.43,.4,width*.4);
      ctx.restore();
    }
  }
  for(const {pts,width,level,cls} of roads) {
    if(level<1)continue;
    const pedestrian=walk.has(cls), h=pedestrian?4.8:deckHeight({cls,level});
    let next=7;
    for(let i=1;i<pts.length;i++){
      const [x,y]=pts[i-1],dx=pts[i][0]-x,dy=pts[i][1]-y,len=Math.hypot(dx,dy);
      if(!len||(!inside(pts[i])&&!inside(pts[i-1])))continue;
      const X=x+dx*.5,Y=y+dy*.5,a=Math.atan2(dx,-dy);
      kit.put(X,h-.47,-Y,width,.94,len+.27,pedestrian?0xc1bbaa:0x606062,a);
      if(width>=6)kit.light(X,h+.03,-Y,.21,.07,len,0xffdc9b,.63,a);
      for(const sign of [-1,1]){
        const d=sign*(width*.5-.11)/len;
        kit.put(X+dy*d,h+.32,-Y+dx*d,.25,.82,len+.3,0x91a5b1,a);
      }
      for(;next<len;next+=pedestrian?15:29){
        kit.put(x+dx*next/len,h*.39,-y-dy*next/len,width*.46,h*.86,1.61,0x687a8b,a);
      }
      next-=len;
    }
  }
}

function planting(ctx,data,kit,random,roads){
  const canopy=new T.IcosahedronGeometry(.5,1);
  const xyz=canopy.attributes.position, colors=[];
  for(let i=0;i<xyz.count;i++){
    const x=xyz.getX(i),y=xyz.getY(i),z=xyz.getZ(i);
    const k=1+.25*Math.cos(x*21+y*4)*Math.sin(z*17-y*7);
    xyz.setXYZ(i,x*k,y*k,z*k);
    const value=.75+y*.77+.23*Math.sin((x-z)*17);
    colors.push(value*(1+y*.39),value,value*.89);
  }
  canopy.computeVertexNormals();
  for(let i=0;i<xyz.count;i++){
    const n=canopy.attributes.normal;
    const N=new T.Vector3().fromBufferAttribute(xyz,i).normalize()
      .lerp(new T.Vector3().fromBufferAttribute(n,i),.52).normalize();
    n.setXYZ(i,N.x,N.y,N.z);
  }
  canopy.setAttribute('color',new T.Float32BufferAttribute(colors,3));
  const foliage=new T.MeshLambertMaterial({vertexColors:true});
  const palette=[0x315a21,0x658426,0x438027,0x264c22,0x356331,0x7d9b33];
  const plant=(x,y,h)=>{
    if(!inside([x,y])||data.roofAt?.(x,-y)>2)return;
    if(data.station==='小田原'){
      const keep=data.meta.landmarks[0],d=Math.hypot(x-keep.x,y-keep.y);
      if(d<29)return;
      if(d<68)h*=.65;
    }
    const c=palette[Math.floor(random()*palette.length)];
    kit.put(x,h*.31,-y,.3,h*.62,.3,0x544b47);
    kit.put(x,h*.71,-y,h*.72,h*.87,h*.68,c,random()*6,foliage,canopy);
    kit.put(x+h*.17,h*.83,-y+h*.11,h*.53,h*.62,h*.46,c,random()*6,foliage,canopy,1.18);
    if(Math.hypot(x,y)<470){
      for(let j=0;j<5;j++){
        const a=j*2.40+x, r=h*(.21+random()*.12);
        const s=h*(.31+random()*.26);
        kit.put(x+r*Math.cos(a),h*(.55+random()*.38),-y+r*Math.sin(a),
          s,s*1.16,s*.93,c,a,foliage,canopy,.72+random()*.54);
      }
    }
    ctx.fillStyle='rgba(3,17,30,.39)';
    ctx.beginPath();ctx.arc(x,y,h*.36,0,Math.PI*2);ctx.fill();
  };
  // 幅がある歩道上の街路樹と通行人。位置は歩道の長さと駅別シードで固定する。
  const dress=[0x1d2b3b,0xf4f2e9,0xa8b4c4,0x455464,0x294865,0xa34f39];
  const head=new T.IcosahedronGeometry(.5,0);
  const along=seedFor(data.station+'街路樹');
  for(const {pts,width,level,cls} of roads){
    if(level!==0||!walk.has(cls)&&width<8)continue;
    const foot=walk.has(cls);
    let gap=along()*13;
    for(let i=1;i<pts.length;i++){
      const [x,y]=pts[i-1],dx=pts[i][0]-x,dy=pts[i][1]-y,len=Math.hypot(dx,dy);
      for(;gap<len;gap+=foot?5+along()*8:12+along()*16){
        const side=along()<.5?1:-1;
        const off=foot?width*(along()-.5):side*(width*.5+1.15);
        const X=x+(dx*gap-dy*off)/len,Y=y+(dy*gap+dx*off)/len;
        if(Math.hypot(X,Y)>(data.station==='小田原'?776:335)||data.roofAt?.(X,-Y)>1)continue;
        if(!foot&&width>(data.station==='小田原'?6:9)&&along()<.56){
          kit.put(X,.135,-Y,1.38,.29,1.46,0x696656,Math.atan2(dx,-dy));
          plant(X,Y,3.7+along()*2.25);
        }else if(Math.hypot(X,Y)<180&&along()<.57){
          const rot=Math.atan2(dx,-dy);
          kit.put(X,.485,-Y,.43,.89,.36,0x293541,rot);
          kit.put(X,1.15,-Y,.55,.77,.39,dress[Math.floor(along()*dress.length)],rot);
          kit.put(X,1.68,-Y,.362,.411,.37,0x665247,rot,undefined,head);
        }
      }
      gap-=len;
    }
  }
  if(data.alt&&data.station!=='小田原'){
    for(let i=0;i<15900;i++){
      const x=random()*2010-1160,y=random()*2240-1210;
      const distance=Math.hypot(x,y);
      if(data.alt(x,-y)>Math.max((data.ground.sea??-77)+5,26+random()*54-56*T.MathUtils.smoothstep(distance,420,925))&&distance>225)plant(x,y,7+random()*12);
    }
  }
  for(const [x,y] of data.ground.trees??[]) plant(x,y,4+random()*4.6);
  for(const {ring} of data.ground.parks??[]){
    if(!ring?.length)continue;
    const p=path(ring),[x0,y0,x1,y1]=bounds(ring);
    for(let x=x0;x<x1;x+=7.1) for(let y=y0;y<y1;y+=7.1){
      const X=x+random()*9,Y=y+random()*9;
      if(random()>(data.station==='小田原'?.53:.75))continue;
      if(ctx.isPointInPath(p,(radius+X)*px,(radius-Y)*px)) plant(X,Y,4+random()*7);
    }
  }
}
function water(data){
  const water=data.ground.water??[];
  const vertices=[];
  for(const {ring} of water) {
    if(!ring?.length)continue;
    const contour=ring.map(([x,y])=>new T.Vector2(x,y));
    for(const face of T.ShapeUtils.triangulateShape(contour,[])){
      for(const i of face){
        const [x,y]=ring[i];
        vertices.push(x,.078,-y);
      }
    }
  }
  if(!vertices.length)return;
  const geo=new T.BufferGeometry();
  geo.setAttribute('position',new T.Float32BufferAttribute(vertices,3));
  geo.computeVertexNormals();
  // Small capillary waves perturb the reflected sightline. Sample the same
  // real roof envelope as the facades to find buildings along that ray.
  const mat=new T.MeshPhongMaterial({color:0x125275,specular:0x97b6a4,shininess:47,side:T.DoubleSide});
  // 水面は水平で投影影を受けない。固定平行光の拡散反射はワールド座標で
  // 一度だけ求め、視点に依存しない色がGPUの丸めで変化するのを防ぐ。
  const waterDiffuse=new T.Color(0);
  for(const light of data.scene.children){
    if(!light.isDirectionalLight)continue;
    const direction=light.position.clone().sub(light.target.position).normalize();
    waterDiffuse.add(light.color.clone().multiplyScalar(light.intensity*Math.max(0,direction.y)/Math.PI));
  }
  waterDiffuse.multiply(mat.color);
  const clock={value:0};
  data.updates.push(t=>{clock.value=t-data.s.start;});
  mat.onBeforeCompile=shader=>{
    shader.uniforms.sunward={value:data.sun};
    shader.uniforms.elapsed=clock;
    shader.uniforms.waterDiffuse={value:waterDiffuse};
    shader.uniforms.roofs={value:data.heightMap??null};
    shader.vertexShader='varying vec3 surface;\n'+shader.vertexShader.replace('#include <project_vertex>',
      'surface=position;\n#include <project_vertex>');
    shader.fragmentShader='varying vec3 surface; uniform vec3 waterDiffuse,sunward; uniform float elapsed; uniform sampler2D roofs;\n'+shader.fragmentShader
      .replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
        reflectedLight.directDiffuse=waterDiffuse;`)
      .replace('#include <opaque_fragment>',`
        vec2 p=surface.xz;
        float t=elapsed;
        float wave=sin(p.x*.64+p.y*.47+t*.82)+.57*cos(p.x*.28-p.y*.32+t*.46);
        float shortWaves=sin(p.x*1.52-p.y*1.98+t*1.17+wave);
        shortWaves*=1.-smoothstep(.28,1.5,length(fwidth(p)));
        vec3 n=normalize(vec3(.021*wave+.018*shortWaves,1.,.026*sin(p.x*.57+p.y*.83+t*.87)-.024*shortWaves));
        vec3 v=normalize(cameraPosition-surface);
        vec3 r=reflect(-v,n);
        float skyline=0.;
        for(int i=1;i<=10;i++){
          float d=float(i*i)*1.64;
          vec2 uv=(p+r.xz*d)/1536.+.50065104;
          float h=textureLod(roofs,uv,.43).r*255.;
          skyline=max(skyline,smoothstep(-4.,6.,h-d*r.y));
        }
        float fresnel=.11+.74*pow(1.-max(0.,dot(v,n)),3.);
        vec3 sky=mix(vec3(.21,.42,.73),vec3(.71,.56,.39),smoothstep(.38,.98,dot(r,sunward)));
        vec3 facade=mix(vec3(.031,.055,.097),vec3(.31,.19,.135),
          .3+.28*sin(dot(p,vec2(.31,.047))+wave)+.21*shortWaves);
        outgoingLight+=mix(sky,facade,skyline)*fresnel;
        outgoingLight+=vec3(2.8,2.67,2.41)*pow(max(0.,dot(r,sunward)),85.)*(1.-skyline)
          *smoothstep(.03,.97,shortWaves+.4*wave);
        outgoingLight*=.91+.08*wave+.044*shortWaves;
        #include <opaque_fragment>`);
  };
  data.scene.add(new T.Mesh(geo,mat));
}

// 品川は線路の中心線だけでは広い構内に道床が描かれない。ホーム長辺に
// 平行な砂利の敷き分けと保守用の通路を描く。線形・運行経路は追加しない。
function yard(ctx,g){
  ctx.save();
  const area=new Path2D();
  for(const {ring} of g.rail_area)area.addPath(path(ring));
  ctx.clip(area);
  const r=seedFor('品川構内の砂利');
  // ホーム外周を南北方向に走査し、実際の両端の曲がり方に沿わせる。
  for(const {ref,ring} of g.platforms){
    if(!ref||ref==='tbd'||!ring?.length)continue;
    const [,low,,high]=bounds(ring);
    if(low>360||high< -300||high-low<90)continue;
    const edge=[];
    for(let y=low+2;y<high;y+=5){
      const xs=[];
      for(let j=1;j<ring.length;j++){
        const [x1,y1]=ring[j-1],[x2,y2]=ring[j];
        if((y1>y)!==(y2>y))xs.push(x1+(x2-x1)*(y-y1)/(y2-y1));
      }
      if(xs.length>=2)edge.push([Math.min(...xs),Math.max(...xs),y]);
    }
    if(edge.length<12)continue;
    for(const sign of [-1,1]){
      const i=sign===1?1:0;
      const pts=edge.map(p=>[p[i]+sign*1.93,p[2]]);
      const [x,y]=pts[2], [u,v]=pts.at(-3);
      const slope=(u-x)/(v-y);
      const north=102+r()*88,south=79+r()*69;
      pts.unshift([x-slope*south,y-south]);
      pts.push([u+slope*north,v+north]);
      const stroke=(offset,width,colour)=>{
        ctx.lineWidth=width;ctx.strokeStyle=colour;
        ctx.stroke(path(pts.map(([x,y])=>[x+offset*sign,y])));
      };
      ctx.lineCap='butt';ctx.lineJoin='round';
      stroke(0,7.2,r()>.45?'#564a40':'#51453d');
      stroke(0,4.1,r()>.5?'#746451':'#736357');
      stroke(0,2.6,'#4c4039');
      ctx.setLineDash([.37,.54]);
      stroke(0,2.35,'#766b5e');
      ctx.setLineDash([]);
      stroke(1.92,.42,'#3e3834');
      stroke(2.42,.71,'#8a7e6d');
      ctx.setLineDash([5,2,10,22,1,7]);
      stroke(2.48,.36,'#b2a897');
      ctx.setLineDash([]);
    }
  }
  ctx.restore();
}

export function ground(data) {
  const {scene,ground:g}=data;
  radius=data.alt?2048:data.station==='平塚'?1300:900;
  px=data.alt||radius>1000?1:2;
  data.paving=[];
  const random=seedFor('ground_'+data.station),kit=new Kit(scene);
  const canvas=document.createElement('canvas');
  canvas.width=canvas.height=radius*2*px;
  const ctx=canvas.getContext('2d',{alpha:false,willReadFrequently:true});
  ctx.fillStyle='#838179';ctx.fillRect(0,0,canvas.width,canvas.height);
  ctx.translate(canvas.width/2,canvas.height/2);
  ctx.scale(px,-px);
  // 丁目程度の舗装差と、駅前の石張り・小さな駐車区画。実道路を上から描き直す。
  const lots=seedFor(data.station+'舗装');
  ctx.save();
  ctx.rotate(.225);
  for(let x=-1060;x<=1060;x+=47)for(let y=-1060;y<=1060;y+=61){
    const p=lots();
    ctx.fillStyle=p<.26?'#747573':p<.48?'#8a837a':p<.67?'#74706e':p<.86?'#827f7b':'#8e8b84';
    ctx.fillRect(x,y,47.1,61.1);
    if(Math.hypot(x,y)<270){
      ctx.fillStyle='#453d373b';
      for(let i=0;i<47;i+=2.75)ctx.fillRect(x+i,y,.23,61);
      for(let i=0;i<61;i+=2.75)ctx.fillRect(x,y+i,47,.23);
    }
    if(p<.19){
      ctx.fillStyle='#545355';ctx.fillRect(x+7,y+7,28,16);
      ctx.fillStyle='#bab9ac';
      for(let i=0;i<11;i++)for(const k of [7.4,17.7])ctx.fillRect(x+8+i*2.53,y+k,.21,4.8);
    }
  }
  ctx.restore();
  if(data.alt){
    ctx.save();ctx.resetTransform();ctx.drawImage(data.meta.baseMap,0,0,canvas.width,canvas.height);ctx.restore();
  }
  for(const {ring} of g.plazas??[]){
    ctx.fillStyle='#b8ae9c';ctx.fill(path(ring));
    ctx.strokeStyle='#dcdac8';ctx.lineWidth=.6;ctx.stroke(path(ring));
  }
  ctx.lineCap=ctx.lineJoin='round';
  for(const {pts,width} of g.channels??[]){
    const shape=path(pts);
    for(const [w,c] of [[width+4.6,'#a39e91'],[width+1,'#3b554e'],[width,'#167699'],[width*.75,'#125779']]){
      ctx.lineWidth=w;ctx.strokeStyle=c;ctx.stroke(shape);
    }
  }
  for(const [rings,color] of [[g.rail_area,'#665144'],[g.parks,'#46752e'],[g.water,'#176296']]){
    ctx.fillStyle=color;
    for(const {ring} of rings??[])if(ring?.length)ctx.fill(path(ring));
  }
  ctx.lineJoin=ctx.lineCap='round';
  for(const {pts,level} of data.meta?.rails??[]){
    if(level!==0||!pts?.length)continue;
    ctx.strokeStyle='#715e52';ctx.lineWidth=10.2;ctx.stroke(path(pts));
    ctx.strokeStyle='#514036';ctx.lineWidth=5.7;ctx.stroke(path(pts));
  }
  if(data.station==='品川')yard(ctx,g);
  const roads=(g.roads??[]).filter(r=>r.level>=0 && r.pts?.length>1 && r.pts.some(inside))
    .map(r=>({...r})).sort((a,b)=>a.width-b.width);
  roadsAndPaths(ctx,kit,roads);
  planting(ctx,data,kit,random,roads);
  lamps(ctx,kit,roads,random);
  // A fine tile of uncorrelated aggregate softens bare asphalt and ballast.
  const grain=document.createElement('canvas');
  grain.width=grain.height=193;
  const gc=grain.getContext('2d'),dots=gc.createImageData(193,193);
  for(let i=0;i<dots.data.length;i+=4){
    const c=random()*255;
    dots.data[i]=dots.data[i+1]=dots.data[i+2]=c;dots.data[i+3]=255;
  }
  gc.putImageData(dots,0,0);
  ctx.resetTransform();ctx.globalAlpha=.125;ctx.globalCompositeOperation='overlay';
  ctx.fillStyle=ctx.createPattern(grain,'repeat');ctx.fillRect(0,0,canvas.width,canvas.height);
  const texture=new T.CanvasTexture(canvas);
  texture.colorSpace=T.SRGBColorSpace;
  texture.anisotropy=8;
  const steps=data.alt?512:1;
  const geo=new T.PlaneGeometry(radius*2,radius*2,steps,steps);
  if(data.alt){
    const p=geo.attributes.position;
    for(let j=0;j<p.count;j++)p.setZ(j,data.meta.grid[j]/50);
    geo.computeVertexNormals();
  }
  horizon(data,radius,geo);
  const surface=new T.Mesh(geo,new T.MeshLambertMaterial({map:texture}));
  surface.rotation.x=-Math.PI/2;
  surface.receiveShadow=true;
  scene.add(surface);
  data.paving.push(surface);
  traffic(data,roads.filter(r=>!walk.has(r.cls)&&r.width>=5));
  if(data.alt){
    for(const {items} of kit.batches.values())for(const [m] of items)m.elements[13]+=data.alt(m.elements[12],m.elements[14]);
  }else water(data);
  kit.finish();
}
