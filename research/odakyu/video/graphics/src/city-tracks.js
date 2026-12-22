import {at} from './cues.js';
import * as T from 'three';
import {Kit,V,mint,smooth} from './city-model.js';

// Split OSM ways at a level change share endpoints. Retain every plan vertex,
// join only coincident ends and interpolate height over the approach ramps.
function chains(paths) {
  const pool=new Set(paths);
  const lines=[];
  for(const first of pool){
    const pieces=[first];
    pool.delete(first);
    for(let pass=0;pass<2;pass++){
      for(;;){
        const end=pieces.at(-1).pts.at(-1);
        let candidate;
        for(const other of pool) {
          const a=other.pts[0],b=other.pts.at(-1);
          if(a[0]===end[0]&&a[1]===end[1]){candidate=other;break;}
          if(b[0]===end[0]&&b[1]===end[1]){
            candidate=other;other.pts.reverse();break;
          }
        }
        if(!candidate) break;
        pieces.push(candidate);pool.delete(candidate);
      }
      pieces.reverse();
      for(const r of pieces)r.pts.reverse();
    }
    lines.push(pieces);
  }
  return lines;
}
function drawHeight(station,{route,level,pts}) {
  if(route==='monorail')return 15;
  if(route==='yurikamome')return 13;
  if(level<0)return -9;
  if(route==='tram')return .32;
  if(level===0)return 1.03;
  if(route==='toneri')return 13;
  return 8.2;
}
export function alignment({station,meta,ground,alt}) {
  const lines=new Map();
  for(const {route,level,pts} of meta?.rails??[]){
    if(!lines.has(route))lines.set(route,[]);
    const path=pts.filter((p,i)=>i===0||p[0]!==pts[i-1][0]||p[1]!==pts[i-1][1]);
    if(path.length>=2)lines.get(route).push({route,level,pts:path});
  }
  const rails=[];
  for(const [route,ways] of lines){
    for(const pieces of chains(ways)){
      const points=[],heights=[];
      for(const piece of pieces){
        const height=drawHeight(station,piece);
        piece.pts.forEach(([x,y],i)=>{
          if(i===0 && points.length)return;
          points.push(V(x,height,-y));
          heights.push(height);
        });
      }
      // Long segments need interior samples to keep changes of level local.
      const path=[points[0].clone()];
      for(let i=1;i<points.length;i++){
        const p=points[i-1], q=points[i];
        const n=Math.ceil(p.distanceTo(q)/15);
        for(let j=1;j<=n;j++)path.push(p.clone().lerp(q,j/n).setY(heights[i]));
      }
      const steps=[0];
      for(let i=1;i<path.length;i++){
        const a=path[i-1],b=path[i];
        steps.push(steps[i-1]+Math.hypot(a.x-b.x,a.z-b.z));
      }
      // Short bridge ways represent a crossing, not a roller-coaster.
      const levels=path.map(p=>p.y);
      const below=levels.some(v=>v<0);
      if(route==='tokaido'&&below) {
        // A short covered crossing requires only a shallow dip.
        for(let i=0;i<levels.length;i++)if(levels[i]<0)levels[i]=path[i].y=-2.62;
      }
      for(let i=0;i<path.length;i++){
        let h=levels[i];
        if(h<0)continue;
        for(let j=i-1;j>=0&&steps[i]-steps[j]<72;j--){
          h=Math.max(h,levels[j]-.105*(steps[i]-steps[j]));
        }
        for(let j=i+1;j<path.length&&steps[j]-steps[i]<72;j++){
          h=Math.max(h,levels[j]-.105*(steps[j]-steps[i]));
        }
        if(below){
          for(let j=i-1;j>=0&&steps[i]-steps[j]<70;j--){
            if(levels[j]<0)h=Math.min(h,levels[j]+.13*(steps[i]-steps[j]));
          }
          for(let j=i+1;j<path.length&&steps[j]-steps[i]<70;j++){
            if(levels[j]<0)h=Math.min(h,levels[j]+.13*(steps[j]-steps[i]));
          }
        }
        path[i].y=h;
      }
      if(path.length<2) continue;
      // 駅前は平坦化済み。先の谷では橋脚を延ばし、急な斜面にはトンネルを通す。
      if(alt&&ground?.datum!=null)for(let j=0;j<path.length;j++){
        const p=path[j],r=Math.hypot(p.x,p.z);
        p.y+=T.MathUtils.clamp(alt(p.x,p.z),-r*.024,r*.024)*smooth(180,540,r);
      }
      const track=new T.CatmullRomCurve3(path);
      track.arcLengthDivisions=Math.max(200,path.length*3);
      const length=track.getLength();
      let near=Infinity,u=0;
      for(let i=0;i<path.length;i++){
        const d=Math.hypot(path[i].x,path[i].z);
        if(d<near){near=d;u=steps[i]/steps.at(-1);}
      }
      rails.push({route,path,track,length,u,near,priority:near+Math.max(0,420-length)});
    }
  }
  return rails.sort((a,b)=>a.priority-b.priority);
}

// Extrude a common rail profile over both level and sloped ways. UV distance
// follows the alignment so sleeper spacing is independent of OSM node density.
function trackTexture() {
  const canvas=document.createElement('canvas');
  canvas.width=canvas.height=256;
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  const pix=ctx.createImageData(256,256);
  let seed=4487;
  for(let i=0;i<pix.data.length;i+=4) {
    seed=(Math.imul(seed,1664525)+1013904223)>>>0;
    const n=33+seed/4294967296*68;
    pix.data.set([n*1.18,n*1.05,n*.92,255],i);
  }
  ctx.putImageData(pix,0,0);
  for(let i=0;i<6;i++){
    const z=(i+.5)*256/6;
    ctx.fillStyle='#272e3c';ctx.fillRect(43,z-8,171,20);
    ctx.fillStyle=i%3===1?'#806d61':'#665851';ctx.fillRect(45,z-8,166,16);
    for(const x of [86,170]) {
      ctx.fillStyle='#564940';ctx.fillRect(x-12,z-8,24,16);
      ctx.fillStyle='#c5b6a4';ctx.fillRect(x-8,z-7,16,5);
    }
  }
  for(const x of [86,170]) {
    ctx.fillStyle='rgba(34,32,37,.48)';ctx.fillRect(x-6,0,14,256);
  }
  const tex=new T.CanvasTexture(canvas);
  tex.colorSpace=T.SRGBColorSpace;
  tex.wrapT=T.RepeatWrapping;
  tex.anisotropy=8;
  return tex;
}

export function trackwork(data,rails) {
  const kit=new Kit(data.scene), seen=new Set();
  const positions=[],colors=[],index=[];
  const stonePos=[],stoneUV=[],stoneIdx=[];
  for(const rail of rails) {
    const {path,route}=rail;
    const tram=route==='tram', light=['monorail','yurikamome','toneri'].includes(route);
    const w=tram?1.61:1.94, gauge=route==='shinkansen'?.74:.6;
    const raised=light?1.35:.72;
    const knots=path.map((p,i)=>{
      const a=path[Math.max(0,i-1)],b=path[Math.min(path.length-1,i+1)];
      const x=b.z-a.z,z=a.x-b.x,len=Math.hypot(x,z)||1;
      return {p,nx:x/len,nz:z/len};
    });
    let start=0,next=4,wire=null;
    const pair=(target,{p,nx,nz},x,y)=>target.push(p.x+x*nx,p.y+y,p.z+x*nz);
    const steel=new T.Color(0xfffcf2),rust=new T.Color(0x65524a);
    const deck=new T.Color(0x637282),tone=new T.Color(0x9eafbe);
    const kerb=new T.Color(0x48545f);
    for(let i=1;i<knots.length;i++) {
      const a=knots[i-1],b=knots[i],d=a.p.distanceTo(b.p);
      if(d<.001)continue;
      const p=a.p.clone().lerp(b.p,.5);
      const radial=Math.hypot(p.x,p.z);
      const base=data.ground.datum!=null?data.alt(p.x,p.z):0;
      if((a.p.y<base-.55&&b.p.y<base-.55)||radial>830)continue;
      const key=Math.round(p.x*10)+'/'+Math.round(p.z*10);
      if(seen.has(key))continue;
      seen.add(key);
      function band(x,y,xx,yy,color) {
        const vs=color?positions:stonePos;
        const ix=color?index:stoneIdx;
        const id=vs.length/3;
        pair(vs,a,x,y); pair(vs,a,xx,yy); pair(vs,b,x,y); pair(vs,b,xx,yy);
        ix.push(id,id+2,id+1,id+2,id+3,id+1);
        if(color)for(let j=0;j<4;j++)colors.push(color.r,color.g,color.b);
        else stoneUV.push(0,start/4.4,1,start/4.4,0,(start+d)/4.4,1,(start+d)/4.4);
      }
      if(!light) band(-w,0,w,0);
      else band(-w,0,w,0,tone);
      band(-w,-1.3,-w,0,deck);band(w,0,w,-1.3,deck);
      band(w,-1.3,-w,-1.3,kerb);
      for(const side of [-1,1]){
        const railX=side*(light?1.07:gauge), half=light?.24:.106;
        band(railX-half,.17,railX+half,.17,light?kerb:steel);
        band(railX-half,0,railX-half,.17,rust);
        band(railX+half,.17,railX+half,0,rust);
        if(p.y-base>1.7){
          const edge=side*w;
          band(edge,0,edge,raised,deck);
          band(edge-side*.26,raised,edge,raised,tone);
          band(edge-side*.26,raised,edge-side*.26,0,kerb);
        }
      }
      start+=d;
      for(;next<d;next+=tram?20:31){
        const q=a.p.clone().lerp(b.p,next/d),g=Math.atan2(b.p.x-a.p.x,b.p.z-a.p.z);
        if(route==='monorail'){
          const x=q.x+4.2*Math.cos(g),z=q.z-4.2*Math.sin(g);
          kit.put(x,q.y*.5,z,1.1,q.y,1.34,0xbbc4c9,g);
          kit.put((x+q.x)*.5,q.y+.45,(z+q.z)*.5,5.85,1.07,1.2,0xe8e8e1,g);
        }else {
          const floor=data.ground.datum!=null?data.alt(q.x,q.z):0;
          if(q.y-floor>2)kit.put(q.x,(q.y+floor)*.5-.76,q.z,1.82,q.y-floor+.18,1.68,0x788699,g);
        }
        if(light||radial>510)continue;
        const far=radial>306;
        const side=tram?2.14:2.05;
        const x=q.x+side*Math.cos(g),z=q.z-side*Math.sin(g);
        kit.put(x,q.y+3.52,z,.18,7.1,.18,0x8d9dae,g);
        kit.put(x,q.y+1,z,.38,1.64,.39,0x677381,g);
        kit.put(q.x,q.y+6.85,q.z,side*2.1,.18,.21,0x97aaba,g);
        kit.put(q.x,q.y+6.31,q.z,.17,1.13,.18,0xc6dae5,g);
        if(far)continue;
        for(let i=0;i<2;i++)kit.put(q.x+.09,q.y+6.62-i*.42,q.z,.47,.14,.17,0xd5c9b2,g);
        if(wire&&q.distanceTo(wire)<36){
          const v=q.clone().sub(wire),c=wire.clone().lerp(q,.5);
          kit.put(c.x,c.y+5.89,c.z,.071,.062,v.length(),0x3d4652,Math.atan2(v.x,v.z));
        }
        wire=q;
      }
      next-=d;
    }
  }
  kit.finish();
  const add=(pos,idx,color,tex)=>{
    if(!pos.length)return;
    const geo=new T.BufferGeometry();
    geo.setAttribute('position',new T.Float32BufferAttribute(pos,3));
    geo.setIndex(idx);geo.computeVertexNormals();
    if(tex)geo.setAttribute('uv',new T.Float32BufferAttribute(stoneUV,2));
    else geo.setAttribute('color',new T.Float32BufferAttribute(color,3));
    const mat=new T.MeshLambertMaterial({vertexColors:!tex,side:T.DoubleSide,map:tex});
    const mesh=new T.Mesh(geo,mat);
    mesh.castShadow=mesh.receiveShadow=true;
    data.scene.add(mesh);
  };
  add(positions,index,colors,null);
  add(stonePos,stoneIdx,null,trackTexture());
}

function axis(points) {
  let a=points[0],b=a,d=0;
  for(const p of points)for(const q of points){
    const distance=(p[0]-q[0])**2+(p[1]-q[1])**2;
    if(distance>d){a=p;b=q;d=distance;}
  }
  return [a,b];
}

function platform(kit,points,line,rails) {
  const [a,b]=axis(points);
  const dx=b[0]-a[0],dy=b[1]-a[1],len=Math.hypot(dx,dy);
  if(len<12)return;
  const ux=dx/len,uy=dy/len;
  const center=V((a[0]+b[0])*.5,0,-(a[1]+b[1])*.5);
  let closest=Infinity,rail,h;
  for(const r of rails)for(let i=1;i<r.path.length;i++){
    const l=r.path[i-1], q=r.path[i], x=q.x-l.x, z=q.z-l.z;
    if(Math.abs(ux*x-uy*z)<Math.hypot(x,z)*.75)continue;
    const t=T.MathUtils.clamp(((center.x-l.x)*x+(center.z-l.z)*z)/(x*x+z*z),0,1);
    const p=l.clone().lerp(q,t);
    const distance=Math.hypot(center.x-p.x,center.z-p.z);
    if(distance<closest){closest=distance;rail=r;h=p.y;}
  }
  // Underground platform polygons have no level in the extract. Identify
  // them by their adjacent rail instead of drawing them over the road.
  if(!rail||h<0||closest>26)return;
  const tint=rail.route==='tokaido'?mint:rail.route==='shinkansen'?0x93caff:0xffdc9a;
  const local=points.map(([x,y])=>[(x-a[0])*ux+(y-a[1])*uy,(x-a[0])*uy-(y-a[1])*ux]);
  function cross(dist) {
    let min=Infinity,max=-Infinity;
    for(let i=0;i<local.length;i++){
      const p=local[i],q=local[(i+1)%local.length];
      if((dist<p[0])===(dist<q[0]))continue;
      const offset=T.MathUtils.lerp(p[1],q[1],(dist-p[0])/(q[0]-p[0]));
      min=Math.min(min,offset);max=Math.max(max,offset);
    }
    const c=min===Infinity?0:(min+max)*.5;
    return {x:a[0]+dist*ux+c*uy,z:-a[1]-dist*uy+c*ux,w:line?4.2:Math.max(.65,max-min)};
  }
  const count=Math.ceil(len/6);
  for(let i=0;i<count;i++){
    const l=cross((i+.1)/count*len),r=cross((i+.9)/count*len);
    const {x,z,w}=cross((i+.5)/count*len);
    const dx=r.x-l.x,dz=r.z-l.z, angle=Math.atan2(dx,dz),d=Math.hypot(dx,dz)/.8+.1;
    kit.put(x,h+.48,z,w,1.42,d,0xbdb79f,angle);
    const canopy=(i+.5)/count;
    for(const sign of [-1,1]){
      const offset=(w*.5-.26)*sign;
      kit.light(x+Math.cos(angle)*offset,h+1.21,z-Math.sin(angle)*offset,.32,.08,d,0xffc469,.88,angle);
    }
    if(canopy<.08||canopy>.92)continue;
    kit.put(x,h+3.48,z,.29,4.66,.37,0xc5c6c0,angle);
    kit.put(x,h+5.93,z,w+.19,.52,d,0x9baea9,angle);
    kit.put(x,h+6.21,z,w*.64,.12,d,0x486b69,angle);
    // 上屋を横切る継ぎ目と明かり取り、柱の足、ホームの待合ベンチ。
    kit.put(x,h+6.32,z,w+.1,.13,.18,0x79898a,angle);
    kit.put(x,h+6.37,z,w*.18,.22,d*.9,i%6?0x9db6c2:0x6f7c83,angle);
    kit.put(x,h+1.56,z,.55,.9,.61,0x676b67,angle);
    if(i%5===2&&w>3){
      const X=x+.72*Math.cos(angle),Z=z-.72*Math.sin(angle);
      kit.put(X,h+1.65,Z,.63,.19,2.55,0xb69062,angle);
      kit.put(X,h+1.36,Z,.39,.45,1.67,0x555a58,angle);
    }
    kit.put(x,h+5.43,z,w,.19,.26,0xe8eedb,angle);
    for(const sign of [-1,1]){
      const offset=w*.5*sign;
      kit.light(x+Math.cos(angle)*offset,h+5.57,z-Math.sin(angle)*offset,.38,.29,d,tint,1.16,angle);
    }
  }
  return rail;
}

export function buildPlatforms(data,rails){
  const {s,station,ground}=data;
  const kit=new Kit(data.scene);
  const bullet=station==='品川'?new Kit(data.scene):null;
  let count=0,highSpeed=0;
  for(const {ring,line,ref} of ground?.platforms??[]){
    if(ref==='tbd')continue;
    const points=ring||line;
    if(!points||!points.some(([x,y])=>Math.hypot(x,y)<500))continue;
    const special=bullet&&['21;22','23;24'].includes(ref);
    const rail=platform(special?bullet:kit,points,!!line,rails);
    if(rail?.route==='tokaido')count++;
    if(special&&rail)highSpeed++;
  }
  function fallback(target,route,length){
    const rail=rails.find(r=>r.route===route);if(!rail)return;
    const points=[];
    for(let i=-10;i<=10;i++){
      const u=T.MathUtils.clamp(rail.u+i*length/(20*rail.length),0,1);
      const p=rail.track.getPointAt(u),v=rail.track.getTangentAt(u);
      points.push([p.x+v.z*4.3,-p.z+v.x*4.3]);
    }
    platform(target,points,true,rails);
  }
  if(!count)fallback(kit,'tokaido',216);
  kit.finish();
  if(bullet){
    if(!highSpeed) fallback(bullet,'shinkansen',287);
    const root=bullet.finish(),begin=at('S1-3');
    const duration=2.5;
    data.rises.push({name:'新幹線ホーム',at:begin,duration});
    data.updates.push(t=>{
      const phase=smooth(begin,begin+duration,t);
      root.visible=phase>0;
      root.scale.y=Math.max(.001,phase);
    });
  }
}
