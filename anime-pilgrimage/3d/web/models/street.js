import * as THREE from 'three';

// Local survey in metres, rings implicitly closed. The road vectors are
// edges (2201), not the routing graph running down the middle of each road.
const edges = [
  [[-95,-17.8],[-45.8,-14.4],[-25.1,-12.2],[-15.2,-10.7],[-3.9,-11.2],[-5.5,-48.7],[-8.8,-95]], // 0
  [[-80.1,-95],[-86.4,-81.6],[-89.4,-64.4],[-95,-65.5]], // 1
  [[-95,-67.8],[-92.4,-83],[-86.7,-95]], // 2
  [[-95,-6.4],[-64.5,-5],[-34.6,-2.1],[-4.4,1.8],[-3.3,-4.9],[-10.5,-5.8],[-10.7,-4.5],[-26,-6.7],[-46.4,-8.8],[-95,-11.9]], // 3
  [[42.5,-95],[48.4,-68.7]], // 4
  [[7.4,-22.7],[17.2,-25.8],[17.7,-26.4],[17.5,-26.9],[14.4,-28.4],[8.9,-32.3],[8,-32.6],[6.7,-32.5],[6,-32],[5.1,-30.6],[5.5,-24],[5.8,-23.4]], // 5
  [[43.7,-69.3],[42.3,-76]], // 6
  [[44.3,-66.1],[43.7,-69.3]], // 7
  [[48.4,-68.7],[49.3,-64.3],[44.8,-63.5],[44.3,-66.1]], // 8
  [[42.3,-76],[38.7,-92.3],[35.8,-95]], // 9
  [[-2.4,-95],[-0.7,-68.7],[7.7,-47.5],[12.5,-40.7],[17.5,-36.2],[20,-34.5],[25.6,-31.8],[31.2,-30.2],[36.2,-29.6],[40.7,-29.6],[49.1,-30.9],[56.6,-34.1],[63.5,-38.9],[67.6,-41.1],[73.2,-42.1],[76.7,-42.4],[93.7,-42],[95,-42.1]], // 10
  [[95,29.8],[73,28],[46,24.7],[-20.8,15.7],[-54.8,9.5],[-70.8,7.4],[-95,6.1]], // 11
  [[95,-33.8],[74.4,-34.1],[70.5,-33.3],[68.3,-32.3],[58.2,-25],[58,-24.2],[58.1,-23],[59.1,-21.2],[61,-20.1],[63.7,-19.4],[95,-15.9]], // 12
  [[95,-10.9],[40.7,-17.2],[40.7,-16.6],[25.2,-18.3],[20.6,-17.7],[12.5,-15.1],[10.1,-14.1],[7.7,-12.2],[5.6,-7.8],[6.1,-2.2],[5,-1.5],[4.4,3.2],[95,15.7]], // 13
];
const track = [[-91.3,-9.5],[-83.5,-8.9],[-75.8,-8.4],[-68.1,-7.8],[-60.4,-7.3],[-52.6,-6.7],[-44.9,-6.2],[-37.2,-5.6],[-29.5,-4.4],[-21.9,-3.3],[-14.2,-2.1],[-6.5,-0.9],[1.1,0.2],[8.8,1.4],[16.5,2.5],[24.1,3.6],[31.8,4.6],[39.5,5.7],[47.1,6.8],[54.8,7.9],[62.5,9],[70.1,10.1],[77.8,11.2],[85.5,12.2],[93.1,13.3]];
const buildings = [
  [[-93.9,-76.4],[-93.9,-79.7],[-95,-79.7],[-95,-76.4]],
  [[-80.3,-88.4],[-78,-87.2],[-77.4,-92.8],[-76.8,-92.8],[-75.7,-95],[-77,-95]],
  [[-69.9,-78.1],[-69.3,-92.5],[-77.4,-92.8],[-78,-78.5]],
  [[-17.1,-80.8],[-16.4,-95],[-68.1,-95],[-68.7,-83.2]],
  [[-84.6,-59],[-81.9,-58.8],[-81.5,-69.8],[-78.1,-78.2],[-78,-83.4],[-79.2,-83.9],[-84.3,-69.7]],
  [[-76.9,-35.9],[-76.8,-38.1],[-81.9,-38.4],[-82,-36.2]],
  [[-45.8,-55.6],[-45.8,-57.7],[-87,-59],[-87.5,-43.6],[-86.5,-42.9],[-79.3,-42.6],[-78.3,-44.5],[-75.1,-44.5],[-75.1,-44.8],[-37.8,-43.7],[-37.8,-41.5],[-18.8,-40.9],[-18.4,-54.6],[-33.1,-55.1],[-33.1,-56.5],[-28,-56.3],[-27.4,-78.3],[-28.9,-78.3],[-28.9,-81.4],[-35.3,-81.6],[-36.2,-55.3]],
  [[-94.8,-39.1],[-95,-21.3],[-89.8,-21.1],[-89.7,-22.5],[-79,-21.9],[-79,-20.6],[-72.6,-20.2],[-72.5,-21.6],[-62,-21],[-62,-19.7],[-55.7,-19.4],[-55.7,-20.6],[-44.7,-20],[-44.8,-18.6],[-38.5,-18.3],[-38.5,-19.6],[-35.3,-19.5],[-35,-26.7],[-30.7,-26.4],[-30.7,-27.8],[-17.4,-27],[-17.1,-34.8],[-30.5,-35.6],[-30.6,-32.5],[-88.1,-35.7],[-87.8,-39.6],[-91,-39.7],[-91,-38.9]],
  [[10.8,-79.7],[11.9,-79.9],[12.3,-78.1],[21.4,-79.6],[20.9,-82.5],[22.4,-82.6],[23.1,-77.6],[29.7,-78.7],[29.2,-81.4],[32.8,-82],[31.5,-89.7],[23.3,-88.3],[22.4,-93.4],[9,-91.4]],
  [[46.5,-85.8],[62.7,-88.4],[61.7,-95],[45.4,-92.6]],
  [[49.6,-82.5],[51.2,-80.9],[51.9,-77.8],[62.4,-79.9],[61,-86.7],[50.5,-84.5]],
  [[7.2,-57.6],[12.8,-59.2],[12.9,-58.5],[19.6,-60.3],[17.9,-66.6],[5.7,-63.1]],
  [[15.1,-55.4],[11.6,-53.2],[16.9,-44.5],[19.8,-42.9],[23.3,-49.6],[20.6,-54],[19.7,-53.5],[18.5,-55.4],[16.1,-53.8]],
  [[-7.1,-24.7],[-6.8,-27.9],[-10.9,-28.1],[-11,-25]],
  [[12.2,-14.3],[11.3,-3.7],[15.9,-3.3],[16.1,-5.4],[20.7,-5],[20.7,-5.4],[21.9,-4.9],[23.6,-5.7],[24.5,-11.3],[21.7,-11.6],[22,-15.3],[15.6,-15.8],[15.5,-14]],
  [[24,-60.7],[25.8,-57.5],[35.7,-63.2],[33.9,-70],[22,-66.8]],
  [[31.2,-53.6],[33.5,-51.7],[35.6,-51.2],[38,-51.3],[38.2,-50.4],[43.2,-51.7],[42.9,-53.7],[44,-54],[42.3,-61.8],[39.9,-61.3],[39.2,-62.7],[29.8,-57.3]],
  [[28,-41.8],[29.5,-35.2],[34.1,-36.5],[32.6,-41.3],[34.1,-43.9],[25,-48.9],[22.6,-44.6]],
  [[37.6,-35.8],[46.9,-36.1],[46.8,-45.2],[37.5,-45]],
  [[52.6,-47.4],[49.2,-47.3],[49.5,-37.8],[53.2,-37.9],[57.1,-40],[56.8,-48.6],[52.5,-48.5]],
  [[51.6,-69.2],[63.8,-71.4],[62.6,-77.8],[50.5,-75.7]],
  [[50.3,-61.9],[45.9,-61],[47.5,-53.1],[52.7,-54],[66.6,-59.7],[64.9,-68.7],[49.6,-65.7]],
  [[60.3,-43.6],[66.9,-43.9],[66.9,-45.1],[69.1,-45.2],[68.7,-53],[65.2,-52.9],[65.2,-53.5],[59.9,-53.4]],
  [[77.7,-57.4],[77.8,-58.4],[81.2,-58.4],[81.4,-64.7],[69.6,-64.9],[69.4,-57.6]],
  [[72.5,-44.7],[79.9,-45.1],[79.3,-55.2],[71.9,-54.8]],
  [[68.6,-29.2],[68.5,-27],[64.3,-27.4],[63.8,-21.7],[74.2,-21],[74.9,-30.3],[71.5,-30.6],[71.4,-29.1]],
  [[77.6,-22.8],[77.6,-21.2],[82,-21],[82.3,-30.7],[76,-31.1],[75.6,-22.8]],
  [[39.1,-1.5],[39.8,-11.7],[33.6,-12.2],[33.9,-15.7],[28.1,-16.2],[27,-2.3]],
  [[45.3,-1.9],[45.7,-4.3],[47.4,-3.9],[46.9,-1],[51.6,-0.1],[54,-14],[42,-16],[39.9,-2.9]],
  [[57.4,0],[58.6,-6.7],[61.4,-6.2],[61.1,-5.2],[66.8,-4.1],[68.2,-12.2],[55.3,-14.5],[52.7,-0.9]],
  [[80.9,1.3],[82.5,-8.6],[74.3,-10],[74.4,-10.7],[70.5,-11.3],[68.7,-0.7]],
  [[87.7,-59.3],[88.7,-59.3],[89.5,-56.4],[92,-54.8],[92,-52.9],[88.8,-52.9],[88.9,-45.4],[95,-45.4],[95,-63.2],[87.6,-63.1]],
  [[83.6,-19.6],[90,-19.5],[90.1,-27],[87.5,-27.2],[87.6,-33.5],[83.8,-33.5]],
  [[92.2,-29.6],[92.7,-21.4],[95,-21.6],[95,-29.8]],
  [[95,4.6],[95,-6.8],[85,-8.4],[83.2,2.7]],
  [[30.6,-49.7],[31.5,-51.3],[28.1,-53.4],[27.2,-51.8]],
  [[69.9,-50.4],[71.9,-50.6],[71.6,-54.7],[69.7,-54.7]],
];

const park = [[-30.7,-12.8],[-30.3,-21.6],[-29.3,-25.8],[-16.2,-24.8],
  [-10.8,-24.2],[-4.5,-23.6],[-3.9,-11.2],[-15.2,-10.7],[-25.1,-12.2]];
const sea = edges[11].slice().reverse();
const north = edges[3].slice(0,4).concat(edges[13].slice(-2));
const shift = (path,d) => path.map(([x,z])=>[x,z+d]);
const band = (a,b) => a.concat(b.slice().reverse());
const blend = (a,b,t) => a+(b-a)*t;
const unit = t => Math.min(1,Math.max(0,t));
function zAt(path,x) {
  if (x<=path[0][0]) return path[0][1];
  const i = path.findIndex(p=>p[0]>=x);
  if (i<0) return path.at(-1)[1];
  const [u,v] = path[i-1], [w,y] = path[i];
  return blend(v,y,(x-u)/(w-u));
}
function inside([x,z],poly) {
  let odd=false;
  for (let i=0,j=poly.length-1;i<poly.length;j=i++) {
    const [a,b]=poly[i], [c,d]=poly[j];
    if ((b>z)!==(d>z) && x<a+(c-a)*(z-b)/(d-b)) odd=!odd;
  }
  return odd;
}

// Layer order is used only to choose one material per piece of land.
// Even intersecting outlines (including the school wings) leave no overlays.
function layout() {
  const regions=[];
  function add(type,p) {
    const xs=p.map(q=>q[0]), zs=p.map(q=>q[1]);
    regions.push({type,p, left:Math.min(...xs), right:Math.max(...xs),
      top:Math.min(...zs), bottom:Math.max(...zs)});
  }
  // Hardstand and paths. Keep the school grounds and all planting beds open.
  add('lot',[[-27,-84],[-12,-86],[-10,-59],[-9,-36],[-17,-35],[-17,-55],[-27,-55]]);
  add('lot',[[69,-94],[95,-94],[95,-66],[72,-66]]);
  add('lot',[[6,-18],[25,-18],[26,-4],[11,-2],[5,-3]]);
  add(null,[[7,-6],[11,-7],[11,-2],[25,-2],[28,-1],[42,-.4],[55,1],[65,2],
    [71,1],[93,4],[93,14],[6,1]]);
  add('path',[[-84,-64],[-79,-68],[-66,-69],[-59,-67],[-48,-68],[-37,-70],[-37,-68.6],
    [-48,-66.4],[-59,-65.4],[-66,-67.3],[-78,-66.5],[-84,-62.3]]);
  add('path',[[-26.5,-12],[-26,-24],[-25,-24],[-25.3,-18],[-23,-18.5],[-23,-17.3],[-25.4,-16.7],[-25.6,-11]]);
  add('path',[[-8,-20],[-4,-22],[-4,-20.5],[-7.4,-18.8]]);
  // Public roads. The mouths on both sides of the level crossing stay open.
  add('lane',[...edges[1],...edges[2]]);
  add('lane',[...edges[4],...edges[8].slice(1),edges[6][0],...edges[9]]);
  add('road',[...edges[0],...edges[10],...edges[12],...edges[13].slice(0,-1),
    [-4.4,1.8],...edges[3].slice(4)]);
  add('highway',band(north,sea));
  add('walk',[[-95,-20],[-46,-16.2],[-25,-13.8],[-15,-12],[-5.1,-12.4],[-5.54,-23.7],
    [-5.3,-30.5],[-4.73,-30.65],...edges[0].slice(0,5).reverse()]);
  add('walk',[[-95,-13.3],[-46,-10.2],[-26,-8.2],[-10.2,-6.1],[-4,-6.4],
    [-3.3,-4.9],...edges[3].slice(5)]);
  add('plaza',[[3,-56],[4.3,-42],[5.1,-30.6],[5.5,-24],[5.8,-23.4],
    [5.9,-16.2],[5.1,-13.4],[6.3,-10.2],[7.7,-12.2],[10.1,-14.1],
    [12.5,-15.1],[20.6,-17.7],[25.2,-18.3],[32,-17.53],[35,-18.7],[36,-20.2],[36.2,-22.4],[36.5,-25.7],[39,-27.7],[39,-29.6],
    ...edges[10].slice(2,9).reverse()]);
  add('walk',[[39,-29.6],...edges[10].slice(9),[95,-40.9],[75,-41],[68,-39.9],
    [64,-37.6],[57,-32.7],[49,-29.4],[40,-28.1]]);
  add('walk',[[58,-24.2],[58.2,-25],...edges[12].slice(0,4).reverse(),
    [95,-35],[74,-35.3],[70,-34.5],[67,-33.2],[57.3,-25.8],[56.95,-24.6]]);
  add('walk',[[95,-12], [41,-18.45],[29,-19.35],[25.2,-18.3],...edges[13].slice(0,3).reverse()]);
  add(null,edges[5]);

  // Leave the railway reservation open. The bed and deck already
  // modelled in the crossing are holes, including the skew deck corners.
  add(null,edges[3]);
  add(null,[[5,-1.5],[6.38,-1.74],[15,-.52],[26,1.05],[35,2.34],
    [62.5,6.15],[95,10.8],[95,15.7],[5.53,3.356]]);
  add('walk',band(north.slice(0,4),shift(north.slice(0,4),.68)));
  add('walk',band([[5.53,3.356],[95,15.7]],[[5.53,4.04],[95,16.38]]));
  add('wall',band(shift(sea,-1.19),shift(sea,1.52)));
  add('apron',band(shift(sea,1.52),shift(sea,2.38)));

  const bed=[[-50,zAt(track,-50)],...track.filter(p=>Math.abs(p[0])<50),[50,zAt(track,50)]];
  add(null,band(shift(bed,-1.32),shift(bed,1.32)));
  const c=1/Math.hypot(1,.15);
  add(null,[[-3.9,-1.8],[3.9,-1.8],[3.9,1.8],[-3.9,1.8]]
    .map(([u,v])=>[1.58+c*(u-.15*v),.36+c*(v+.15*u)]));
  // Leave a millimetre outside the surveyed walls so rounding the cut
  // vertices to Float32 never puts a sliver of pavement inside a footprint.
  for (const p of buildings) {
    const normals=p.map(([x,z],i)=>{
      const [u,v]=p[(i+1)%p.length], len=Math.hypot(u-x,v-z);
      return [(z-v)/len,(u-x)/len];
    });
    add(null,p.map(([x,z],i)=>{
      const a=normals.at(i-1), b=normals[i], k=.001/(1+a[0]*b[0]+a[1]*b[1]);
      return [x+(a[0]+b[0])*k,z+(a[1]+b[1])*k];
    }));
  }
  return regions.reverse();
}

// Split convex cells by the supporting lines of the local survey segments.
// This keeps holes sharp, and the sampling interval independent of parcel size.
function split(poly,a,b,out) {
  const dx=b[0]-a[0], dz=b[1]-a[1];
  const side=([x,z])=>dx*(z-a[1])-dz*(x-a[0]);
  const l=[], r=[];
  let p=poly.at(-1), d=side(p);
  for (const q of poly) {
    const e=side(q);
    if (d*e<0 && Math.min(Math.abs(d),Math.abs(e))>1e-9) {
      const t=d/(d-e);
      const hit=[blend(p[0],q[0],t),blend(p[1],q[1],t)];
      l.push(hit);
      r.push(hit);
    }
    if (e>=-1e-9) l.push(q);
    if (e<= 1e-9) r.push(q);
    p=q;
    d=e;
  }
  if (l.length>=3) out.push(l);
  if (r.length>=3) out.push(r);
}
function mean(poly) {
  let x=0,z=0;
  for (const p of poly) { x+=p[0]; z+=p[1]; }
  return [x/poly.length,z/poly.length];
}
function groundMesh(regions,emit) {
  const nx=144,nz=100;
  const X=i=>-90+i*180/nx, Z=j=>-92+j*125/nz;
  const cells=[], seams=new Map();
  // Force intermediate vertices through the wheel paths and patch boundaries.
  // Breaklines split cells without changing the material priority.
  const cuts = [...patches.map(p=>[...p,p[0]]), ...[-.8,.8,2.2,3.8,5.4,6.2,7.1,8.7].map(d=>shift(shoulder,d))];
  const lines = cuts.map(p=>({p, open:true}));
  // Record the break points on both sides of a tile boundary. Splitting
  // both incident faces at those same points prevents cracks on hillsides.
  for (let j=0;j<nz;j++) {
    const t=Z(j), b=Z(j+1);
    const row=regions.filter(r=>r.top<b && r.bottom>t);
    const segments=[];
    for (const {p,open} of [...row,...lines]) {
      for (let k=0;k<p.length-(open?1:0);k++) {
        const v=p[k], w=p[(k+1)%p.length];
        if (Math.min(v[1],w[1])>=b || Math.max(v[1],w[1])<=t) continue;
        const at=z=>blend(v[0],w[0],unit((z-v[1])/(w[1]-v[1])));
        const [x,y]=v[1]===w[1] ? [v[0],w[0]] : [at(t),at(b)];
        segments.push({v,w,min:Math.min(x,y),max:Math.max(x,y)});
      }
    }
    for (let i=0;i<nx;i++) {
      const l=X(i), r=X(i+1);
      const local=row.filter(p=>p.left<r && p.right>l);
      let parts=[[[l,t],[l,b],[r,b],[r,t]]];
      for (const s of segments) {
        if (s.min>=r || s.max<=l) continue;
        const next=[];
        for (const p of parts) split(p,s.v,s.w,next);
        parts=next;
      }
      const key=([x,z])=>Math.abs(x-l)<1e-8 ? j*(nx+1)+i :
        Math.abs(x-r)<1e-8 ? j*(nx+1)+i+1 :
        Math.abs(z-t)<1e-8 ? (nz+j)*nx+nz+i :
        Math.abs(z-b)<1e-8 ? (nz+j+1)*nx+nz+i : -1;
      for (const p of parts) {
        const m=mean(p);
        const type=local.find(s=>inside(m,s.p))?.type;
        if (!type) continue;
        const keys=[];
        for (let k=0;k<p.length;k++) {
          const a=p[k],q=p[(k+1)%p.length];
          const id=key([(a[0]+q[0])/2,(a[1]+q[1])/2]);
          keys.push(id);
          if (id<0) continue;
          if (!seams.has(id)) seams.set(id,new Set());
          const seam=seams.get(id), index=id<nz*(nx+1)?1:0;
          seam.add(a[index]);
          seam.add(q[index]);
        }
        cells.push({p,keys,m,type});
      }
    }
  }
  for (const {p,keys,m,type} of cells) {
    const ring=[];
    for (let i=0;i<p.length;i++) {
      const a=p[i], b=p[(i+1)%p.length], id=keys[i];
      ring.push(a);
      if (id<0 || seams.get(id).size===2) continue;
      const k=id<nz*(nx+1)?1:0;
      const points=[...seams.get(id)].filter(v=>v>Math.min(a[k],b[k])+1e-7 && v<Math.max(a[k],b[k])-1e-7);
      points.sort((u,v)=>(u-v)*(b[k]-a[k]));
      for (const v of points) ring.push(k?[a[0],v]:[v,a[1]]);
    }
    if (ring.length===p.length) {
      for (let i=2;i<p.length;i++) emit(p[0],p[i-1],p[i],type);
    } else {
      for (let i=0;i<ring.length;i++) emit(m,ring[i],ring[(i+1)%ring.length],type);
    }
  }
}

// Positions picked on the centre of the pale shoulder stripe, 12 px/m.
const shoulder=[[-95,-1.6],[-71,-.64],[-60,.32],[-45,2.08],[-35,3.12],[-25,4.56],
  [-13.1,5.99],[-9.3,6.46],[8.65,9.57],[22.4,11.25],[35,12.93],[46,14.46],[73,18.05],[95,19.56]];
const patches=[
  [[-54,1.9],[-44.4,2.78],[-44.92,5.4],[-54.28,4.35]],
  [[-32.3,8],[-28.1,8.5],[-28.48,11.74],[-32.62,11.11]],
  [[-15.4,3.2],[-10.9,3.9],[-11.2,5.38],[-15.6,4.78]],
  [[13.7,11.2],[26.7,12.9],[26.1,15.39],[13.38,13.74]],
  [[29,16.5],[30.3,16.7],[29.8,20.4],[28.56,20.21]],
  [[56.4,15.7],[71.2,17.8],[70.7,20.9],[56.05,18.7]],
  [[-2.91,-22.6],[.64,-22.8],[.84,-17.1],[-2.7,-16.96]],
  [[-.7,-7.5],[2.67,-7.3],[2.41,-4.27],[-.87,-4.51]],
  [[-36,-11.3],[-28,-10.5],[-28.2,-9.44],[-36.1,-10.13]]
];
const dist=(a,b)=>Math.hypot(b[0]-a[0],b[1]-a[1]);
const lerp2=(a,b,t)=>[blend(a[0],b[0],t),blend(a[1],b[1],t)];
const V=(...p)=>new THREE.Vector3(...p);
const gray=v=>[v,v,v];
const smooth=t=>unit(t)**2*(3-2*unit(t));
const fall=(x,w)=>Math.exp(-((x/w)**2));
function generator(seed) {
  return ()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
}
function noise(x,z) {
  const i=Math.floor(x), j=Math.floor(z);
  function hash(a,b) {
    let k=Math.imul(a,1619)^Math.imul(b,31337);
    k=Math.imul(k^(k>>>16),0x45d9f3b);
    return (Math.imul(k^(k>>>16),0x45d9f3b)|0)/2147483648;
  }
  const row=b=>blend(hash(i,b),hash(i+1,b),smooth(x-i));
  return blend(row(j),row(j+1),smooth(z-j));
}

function batch(group,slot) {
  const pos=[], color=[], uv=[], normal=[];
  // Horizontal maps share one world origin across material and batch seams.
  // Vertical faces use horizontal distance on the wall and absolute height.
  function tri(a,b,c,t,u=t,v=t,axis=null) {
    const n=V().subVectors(b,a).cross(V().subVectors(c,a));
    if(n.lengthSq()<1e-17) return;
    n.normalize();
    const wall=slot!=='roadPaint' && Math.abs(n.y)<.68;
    const dir=wall && (axis || V(-n.z,0,n.x).normalize());
    for(const p of [a,b,c]) {
      const m=p.smoothNormal||n;
      pos.push(p.x,p.y,p.z);
      normal.push(m.x,m.y,m.z);
      if(wall) uv.push(p.dot(dir),p.y);
      else uv.push(p.x,p.z);
    }
    color.push(...t,...u,...v);
  }
  function quad(a,b,c,d,t,axis) {
    tri(a,b,c,t,t,t,axis);
    tri(a,c,d,t,t,t,axis);
  }
  function finish(){
    const geometry=new THREE.BufferGeometry();
    for(const [name,data,size] of [['position',pos,3],['normal',normal,3],['uv',uv,2],['color',color,3]])
      geometry.setAttribute(name,new THREE.Float32BufferAttribute(data,size));
    geometry.computeBoundingSphere();
    const mesh=new THREE.Mesh(geometry,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.86}));
    mesh.name='Street / '+slot;
    mesh.userData.slot=slot;
    mesh.castShadow=slot!=='roadPaint';
    mesh.receiveShadow=true;
    group.add(mesh);
  }
  return {tri,quad,finish};
}

function rise(x,z) {
  const d=z-zAt(shoulder,x);
  const main=.074*fall(d-4.1,4.45);
  const hill=.045*fall(x-.055*z,3.9)*smooth((-z-2)/5);
  const side=.035*fall(z-zAt(edges[0].slice(0,5),x)-2.3,2)*smooth((-x-3)/5);
  // Feather into the deck's low bevel.
  return blend(.038,.063+main+hill+side,smooth((Math.abs(z-.15*x-.12)-1.8)/2.2+Math.max(0,Math.abs(x-1.58)-4)));
}
function curbLift(x,z) {
  return .1*smooth((Math.abs(x+19.95)-1.95)/1.55);
}
const paving=new Set(['walk','path','plaza','wall','apron']);
function pavementHeight(type,x,z){
  if(type==='wall'||type==='apron') return curbLift(x,z);
  if(type==='walk') return .093;
  return 0;
}
function tint(type,x,z,repair) {
  const fine=noise(x*1.31,z*1.31), broad=noise(x*.19,z*.22), d=z-zAt(shoulder,x);
  const fleck=.036*fine+.069*broad;
  if(paving.has(type)) {
    const a=({plaza:1.09,walk:.96,wall:.95,apron:.85,path:.89})[type]+fleck;
    const sand=smooth((z-zAt(sea,x)+1.26)/2)*(.5+.42*noise(.35*x,.8*z)+.16*fine);
    return [a+.115*sand,a+.033*sand,a-.11*sand];
  }
  let a=({lot:.98,highway:1.06,road:1.17,lane:1.21})[type]+fleck+.05*noise(.049*x,.083*z);
  const lane=type==='highway' ? d : x-.055*z;
  const paths=type==='highway'?[.8,2.2,5.4,7.1]:[-2.42,-.87,.85,2.4];
  if(type==='highway'||type==='road') {
    const drift=.12*noise(.12*x,.13*z);
    for(const q of paths) a-=.158*fall(lane-q+drift,.44);
    if(type==='highway'){
      // Turning traffic fans out from the deck and merges into the near lane.
      const arc=Math.hypot(x-7.9,z-3.35);
      const flow=smooth((x+2)*.65)*smooth((12-x)*.3)*smooth((z-2)*.5);
      a-=.115*flow*(fall(arc-6.48,.61)+fall(arc-8.03,.61));
    }
  }
  const edge=type==='highway'?Math.max(fall(d+.5,1.18),fall(z-zAt(sea,x)+1.14,1.14)):
    type==='road'?fall(Math.abs(lane)-4.1,1.03):0;
  const dust=edge*(.87+.31*fine+.32*broad);
  a*=repair;
  return [a+.25*dust,a+.183*dust,a+.078*dust];
}

function buildPaving(parts,at) {
  const faces=[], rim=new Map(), vertices=new Map(), bins=new Map(), ids=new Map();
  function vertex([x,z],type){
    x=Math.fround(x); z=Math.fround(z);
    const lift=pavementHeight(type,x,z);
    const key=x+','+z+'/'+lift;
    if(!vertices.has(key)){
      const p=at(x,z,lift);
      const plan=x+','+z;
      if(!ids.has(plan)) ids.set(plan,ids.size);
      p.id=ids.get(plan);
      p.smoothNormal=V();
      vertices.set(key,p);
    }
    return vertices.get(key);
  }
  groundMesh(layout(),(a,b,c,type)=>{
    const pts=[a,b,c].map(p=>vertex(p,type)), [p,q,r]=pts;
    const n=V().subVectors(q,p).cross(V().subVectors(r,p));
    if(n.y<1e-8) return;
    for(let i=0;i<3;i++) {
      const u=pts[i], v=pts[(i+1)%3];
      u.smoothNormal.add(n);
      const key=Math.min(u.id,v.id)*1e6+Math.max(u.id,v.id);
      const pair=rim.get(key);
      if(!pair) rim.set(key,[u,v,type]);
      else {
        rim.delete(key);
        // At a change of level emit just the exposed riser, never two skirts.
        const [a,b]=pair;
        if(u.y+v.y>a.y+b.y) parts.concrete.quad(v.clone(),u.clone(),b.clone(),a.clone(),gray(.85));
        if(u.y+v.y<a.y+b.y) parts.concrete.quad(b.clone(),a.clone(),v.clone(),u.clone(),gray(.85));
      }
    }
    faces.push({pts,type});
  });
  for(const p of vertices.values()) p.smoothNormal.normalize();
  for(const {pts,type} of faces) {
    const poly=pts.map(p=>[p.x,p.z]), m=mean(poly);
    const j=patches.findIndex(p=>inside(m,p));
    const repair=j<0?1:[.84,.9,.77,.88,.79,.91,.84,.87,.78][j];
    const part=paving.has(type)?parts.concrete:parts.asphalt;
    part.tri(...pts,...poly.map(p=>tint(type,...p,repair)));
    if(part===parts.asphalt||type==='plaza'){
      const f={poly,pts};
      visit(poly,k=>{
        if(!bins.has(k)) bins.set(k,[]);
        bins.get(k).push(f);
      });
    }
  }
  for(const [p,q,type] of rim.values()){
    const a=p.clone(), b=q.clone();
    a.y-=.15+pavementHeight(type,p.x,p.z);
    b.y-=.15+pavementHeight(type,q.x,q.z);
    (paving.has(type)?parts.concrete:parts.asphalt).quad(q.clone(),p.clone(),a,b,gray(.89));
  }
  return bins;
}
function visit(poly,fn){
  const xs=poly.map(p=>p[0]),zs=poly.map(p=>p[1]);
  for(let i=Math.floor(Math.min(...xs)/2);i<=Math.floor(Math.max(...xs)/2);i++)
    for(let j=Math.floor(Math.min(...zs)/2);j<=Math.floor(Math.max(...zs)/2);j++) fn(i*1000+j);
}

// Convex decals are cut at every underlying triangle edge. Interpolating
// the actual surface keeps the offset constant even over a change of grade.
const side=(a,b,p)=>(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]);
function clip(poly,a,b) {
  const out=[];
  let p=poly.at(-1), d=side(a,b,p);
  for(const q of poly) {
    const e=side(a,b,q);
    if((d>0)!==(e>0)) out.push(lerp2(p,q,d/(d-e)));
    if(e<=0) out.push(q);
    d=e; p=q;
  }
  return out;
}
// Exclude areas already striped on this face (e.g. stop bars meeting
// longitudinal lines). Return disjoint convex pieces of the new stroke.
function subtract(poly,mask) {
  const pieces=[];
  let rest=poly;
  for(let i=0;i<mask.length;i++){
    const a=mask.at(i-1),b=mask[i];
    if(rest.every(p=>side(a,b,p)>=-1e-10)) return [poly];
    if(rest.some(p=>side(a,b,p)>1e-10)){
      pieces.push(clip(rest,b,a));
      rest=clip(rest,a,b);
    }
  }
  return pieces;
}
function markings(mesh,bins) {
  const rand=generator(43598);
  function decal(poly,tone) {
    const hits=new Set();
    visit(poly,k=>{for(const f of bins.get(k)||[]) hits.add(f);});
    for(const f of hits) {
      const {poly:[a,b,c],pts:[p,q,r]}=f;
      let piece=poly;
      for(const [u,v] of [[a,b],[b,c],[c,a]]) {
        piece=clip(piece,u,v);
        if(piece.length<3) break;
      }
      if(piece.length<3) continue;
      const masks=(f.masks ??= []);
      let visible=[piece];
      for(const mask of masks) visible=visible.flatMap(p=>subtract(p,mask));
      masks.push(poly);
      for(const part of visible) project(part,a,b,c,p,q,r,tone);
    }
  }
  function project(piece,a,b,c,p,q,r,tone){
    const det=side(a,b,c);
    const pts=piece.map(s=>{
      const u=side(c,a,s)/det, v=side(a,b,s)/det;
      const y=p.y+u*(q.y-p.y)+v*(r.y-p.y);
      const w=V(Math.fround(s[0]),y+.016,Math.fround(s[1]));
      w.smoothNormal=p.smoothNormal.clone().multiplyScalar(1-u-v)
        .addScaledVector(q.smoothNormal,u).addScaledVector(r.smoothNormal,v).normalize();
      return w;
    });
    for(let i=2;i<pts.length;i++) {
      const u=pts[0],v=pts[i-1],w=pts[i];
      const area=(v.z-u.z)*(w.x-u.x)-(v.x-u.x)*(w.z-u.z);
      if(Math.abs(area)>2e-8) mesh.tri(u,area>0?v:w,area>0?w:v,tone);
    }
  }
  const white=[.94,.94,.925];
  function line(path,w,color=white) {
    const ends=frames(path).map(({point})=>[point(-w/2),point(w/2)]);
    for(let i=1;i<path.length;i++){
      const length=dist(path[i-1],path[i]);
      const n=Math.ceil(length/.52);
      function section(t) {
        const a=lerp2(ends[i-1][0],ends[i][0],t), b=lerp2(ends[i-1][1],ends[i][1],t);
        const chip=()=>Math.min(.19,(.014*rand()+(rand()<.08?.052*rand():0))/w);
        return [lerp2(a,b,chip()),lerp2(b,a,chip())];
      }
      let [a,b]=section(0);
      for(let k=1;k<=n;k++){
        const worn=rand()<.047 && length/n>.14;
        const [c,d]=section((k-(worn?.035+.135*rand():0))/n);
        const age=.946+.05*noise(a[0]*.5,a[1]*.5)-.086*rand();
        decal([a,b,d,c],color.map(v=>v*age));
        [a,b]=worn?section(k/n):[c,d];
      }
    }
  }
  function arrow(x,z,t,len=4.05){
    const pt=(u,v)=>[x+Math.cos(t)*u-Math.sin(t)*v,z+Math.sin(t)*u+Math.cos(t)*v];
    const stem=len*.5-1.3;
    if(x>9&&x<16) {
      line([pt(-len*.5,0),pt(-1.45,0)],.184);
      line([pt(-1.31,0),pt(-.86,0)],.205);
      line([pt(-.75,0),pt(stem,0)],.235);
    }else line([pt(-len*.5,0),pt(stem,0)],.214);
    decal([pt(len*.5-1.3,-.42),pt(len*.5-1.3,.42),pt(len*.5,0)],gray(.86));
  }
  // Four pedestrian crossings and stop bars.
  for(let i=0;i<7;i++){
    const x=-.68+.91*i;
    line([[x,-13.19],[x+.04,-9.9]],.5);
  }
  for(let i=0;i<8;i++){
    const x=-4.22+.91*i;
    line([[x-.24,-55.27-.18*x],[x+.24,-51.56-.18*x]],.48);
  }
  for(let i=0;i<8;i++){
    const z=-25.93+i*.92;
    line([[36.5-.06*i,z],[40.65-.06*i,z+.24]],.47);
  }
  for(let i=0;i<10;i++){
    const z=5.86+.91*i,x=-18.96-.165*(z-5.86);
    line([[x-2.01,z-.3],[x+2.01,z+.3]],.49);
  }
  line([[2.15,-14.78],[5.91,-14.78]],.46);
  line([[-1.12,-6.54],[2.44,-6.42]],.44);
  line([[1.27,-2.47],[4.66,-1.97]],.46);
  line([[-3.41,2.38],[.51,2.95]],.46);
  line([[-2.34,10.17],[1.54,10.7]],.44);
  line([[42.92,-23.23],[42.69,-19.99]],.36);
  line([[59.2,-31.1],[60.58,-29.22]],.34);
  line([[-2.65,-48.65],[.51,-48.68]],.32);
  line([[-26.5,4.65],[-26.89,6.96]],.37);
  line([[-13.16,12.14],[-13.67,14.77]],.38);
  line([[-90,-1.4],...shoulder.slice(1,6),[-20.89,5.04]],.282);
  line([[-16.66,5.58],...shoulder.slice(6,8),[-8.22,6.47],[-7.47,6.21],
    [-6.18,5.14],[-4.42,3.15]],.282);
  line([[5.28,3.91],[5.38,6.58],[5.86,8],[6.45,8.82],[7.46,9.35],
    ...shoulder.slice(8,-1),[90,19.18]],.282);
  const verge=shift(sea,-1.747);
  line([[-90,zAt(verge,-90)],...verge.slice(1,3),[-22.9,zAt(verge,-22.9)]],.145);
  line([[-17.97,zAt(verge,-17.97)],...verge.slice(4,-1),[90,zAt(verge,90)]],.145);

  // Tapered separators. Each diagonal ends against the inner edge of its border.
  const west=[[-90,2.17],[-71,2.97],[-55,4.28],[-42,5.93],[-28,8],[-12,10.32],[-4.6,11.48]];
  const east=[[5.55,12.03],[22,14.24],[39,16.65],[46,17.77],[60,20.62],[73,22.2],[90,23.47]];
  function separator(path,xa,xb,radius){
    const mid=x=>zAt(path,x);
    const bound=(x,s)=>[x,mid(x)+s*radius(x)];
    const xs=[xa,...path.map(p=>p[0]).filter(x=>x>xa&&x<xb),xb];
    for(const s of [-1,1]) line(xs.map(x=>bound(x,s)),.157);
    const count=Math.round((xb-xa)/1.69);
    for(let i=0;i<count;i++){
      const x=blend(xa+.98,xb-.98,i/(count-1));
      const r=radius(x)-.075;
      if(r<.16) continue;
      const a=x-.94*r,b=x+.94*r;
      line([[a,mid(a)+Math.max(.03,radius(a)-.118)],[b,mid(b)-Math.max(.03,radius(b)-.118)]],.423);
    }
  }
  line(west.slice(0,3),.163);
  const radius=x=>.083+.87*unit((x+55)/15);
  west.splice(4,0,[-40,zAt(west,-40)]);
  separator(west,-55,-22.18,radius);
  separator(west,-17.26,-5.78,()=>.959);
  line([[-5.78,10.31],[-4.61,10.52],[-5.31,11.45],[-6.32,12.17]],.19);
  line([[-6.48,12.15],[-4.94,10.57]],.32);
  line([[-2.53,11.31],[-3.42,12.14],[-4.84,12.86]],.265);
  line([[-2.51,13.46],[.04,11.35],[1.78,12.97],[3.83,14.12],[-2.48,13.48]],.196);
  line([[-.97,13.4],[.44,12.08]],.24);
  line([[.6,13.56],[1.36,12.89]],.24);
  line(east.slice(0,3),.184,[.96,.81,.6]);
  separator(east,39,90,x=>.083+.989*unit((x-39)/17));
  for(let j=0;j<4;j++) {
    const x=8.22+1.96*j;
    line([[x,13.8+.144*x],[x+1,13.8+.144*x+.15]],.22);
  }
  arrow(12.32,16.96,Math.PI+.14,4.51);
  arrow(12.48,14.12,Math.PI+.14,4.11);
  arrow(-.19,-29.91,Math.PI/2-.116,4.42);
  arrow(69,25.08,Math.PI+.12);
  line([[-4.12,-30.71],[-4.38,-34.91],[-4.51,-37.01],[-4.99,-48.7],[-6.36,-68],[-7.96,-91.96]],.14);
  line([[-1.8,-69],[-3.22,-91.95]],.12);
  for(const p of [[[.37,-35.2],[.18,-38.2]],
      [[-.74,-49.33],[-1.1,-50.8]],[[-2.05,-56.4],[-2.55,-59.4]],[[-3.45,-65],[-3.76,-68]]]) line(p,.14);
  line([[73.3,-39.93],[77,-40.13],[89.96,-40.24]],.14);
  line([[89,-37.24],[91.4,-37.95],[93.8,-37.24],[91.4,-36.53],[89,-37.24]],.14);
  for(let j=0;j<6;j++){
    const z=-57.7-2.63*j;
    line([[-22.45,z+.3],[-17.65,z]],.095);
  }
}

// Right-hand normal to travel in map coordinates. Use the same miter on
// incident sections so both lips of a kerb meet even on the island corners.
function frames(path,step=Infinity,closed=false) {
  const normals=path.map((p,i)=>{
    const q=path[(i+1)%path.length], l=dist(p,q);
    return [(p[1]-q[1])/l,(q[0]-p[0])/l];
  });
  const ends=path.map(([x,z],i)=>{
    const a=(!closed&&i===0)?normals[0]:normals.at(i-1);
    const b=(!closed&&i===path.length-1)?a:normals[i];
    const k=1/(1+a[0]*b[0]+a[1]*b[1]);
    return d=>[x+d*(a[0]+b[0])*k,z+d*(a[1]+b[1])*k];
  });
  const result=[{point:ends[0]}];
  for(let i=0;i<path.length-(closed?0:1);i++){
    const j=(i+1)%path.length;
    const n=Math.max(1,Math.ceil(dist(path[i],path[j])/step));
    for(let k=1;k<=n;k++) result.push({point:d=>lerp2(ends[i](d),ends[j](d),k/n)});
  }
  return result;
}
const rectangle=(a,b,lo,hi)=>[[a,lo],[a,hi],[b,hi],[b,lo]];
function sweep(mesh,rows,profile,tone,closed=false,finish=null){
  if(!closed){
    const caps=THREE.ShapeUtils.triangulateShape(profile.map(([d,h])=>new THREE.Vector2(h,d)),[]);
    for(const [i,j,k] of caps){
      const first=rows[0], last=rows.at(-1);
      mesh.tri(first[k],first[j],first[i],tone);
      mesh.tri(last[i],last[j],last[k],tone);
    }
  }
  for(let i=1;i<rows.length;i++){
    const a=rows[i-1], b=rows[i];
    const axis=V(b[0].x-a[0].x,0,b[0].z-a[0].z).normalize();
    for(let j=0;j<a.length;j++){
      const k=(j+1)%a.length;
      mesh.quad(a[j],a[k],b[k],b[j],finish?finish(j,i):tone,Math.abs(a[j].y-a[k].y)>.001?axis:null);
    }
  }
}
function strip(mesh,at,path,section,color,step=1.55,loop=false){
  const rows=frames(path,step,loop).map(({point})=>section.map(([d,h])=>at(...point(d),h)));
  sweep(mesh,rows,section,color,loop);
}
function box(mesh,pt,x,y,z,w,h,d,tone){
  const section=rectangle(z-d/2,z+d/2,y-h/2,y+h/2);
  sweep(mesh,[x-w/2,x+w/2].map(u=>section.map(([v,l])=>pt(u,l,v))),section,tone);
}
// Cylindrical pipe, with radial side normals and independent flat end caps.
function pipe(mesh,a,b,r,tone,count=8,capStart=true,capEnd=true){
  const axis=b.clone().sub(a).normalize();
  const u=V().crossVectors(axis,Math.abs(axis.y)>.95?V(1,0,0):V(0,1,0)).normalize();
  const v=V().crossVectors(axis,u);
  const rings=[a,b].map(p=>Array.from({length:count},(_,i)=>{
    const t=i*2*Math.PI/count;
    const n=u.clone().multiplyScalar(Math.cos(t)).addScaledVector(v,Math.sin(t));
    const q=p.clone().addScaledVector(n,r);
    q.smoothNormal=n;
    return q;
  }));
  const [s,e]=rings;
  for(let i=0;i<count;i++){
    const j=(i+1)%count;
    mesh.quad(s[i],s[j],e[j],e[i],tone);
    if(i>0&&j!==0){
      if(capStart) mesh.tri(s[0].clone(),s[j].clone(),s[i].clone(),tone);
      if(capEnd) mesh.tri(e[0].clone(),e[i].clone(),e[j].clone(),tone);
    }
  }
}
function range(path,l,r){
  return [[l,zAt(path,l)],...path.filter(p=>p[0]>l&&p[0]<r),[r,zAt(path,r)]];
}

// Channel and bullnose are one section so there is no hidden layer
// along the pavement edge. Positive side of the profile faces traffic.
function streetEdges({concrete,metal,dark},at) {
  function kerb(path,side=1,loop=false,channel=true){
    let profile=[[-.118,-.07],[-.118,.151],[-.09,.176],[.075,.176],[.108,.145],
      ...(channel ? [[.125,.05],[.44,.035],[.44,-.07]] : [[.113,-.07]])];
    if(side<0) profile=profile.reverse().map(([d,h])=>[-d,h]);
    strip(concrete,at,path,profile,gray(1.02),1.43,loop);
    if(!channel)return;
    let next=6.33;
    for(let i=1;i<path.length;i++){
      const a=path[i-1],b=path[i],L=dist(a,b);
      const c=(b[0]-a[0])/L,s=(b[1]-a[1])/L;
      for(;next<L;next+=13.76){
        if(next<.47||next>L-.47) continue;
        const [x,z]=lerp2(a,b,next/L);
        const pt=(u,h,v)=>at(x+c*u-s*(v+side*.281),z+s*u+c*(v+side*.281),h);
        // The narrow spaces between bearing bars expose the dark slot bed.
        box(dark,pt,0,.052,0,.675,.049,.286,[.047,.05,.049]);
        for(let j=-5;j<=5;j++) box(metal,pt,.061*j,.084,0,.029,.053,.243,[.165,.163,.148]);
        for(const d of [-.128,.128]) box(metal,pt,0,.085,d,.69,.064,.037,[.191,.187,.165]);
      }
      next-=L;
    }
  }
  kerb(range(edges[0].slice(0,5),-90,-26.65));
  kerb([[-25.29,-12.22],...edges[0].slice(2,6),[-8.59,-92]]);
  kerb([[-90,-12.98],[-46,-10.2],[-26,-8.2],[-10.2,-6.1],[-4,-6.4]],-1);
  kerb(edges[5],1,true,false);
  kerb([...edges[13].slice(3,11).reverse(),[35.3,-17.17]],-1);
  kerb([[40.7,-16.6],[40.7,-17.2],[90,-11.48]],-1);
  kerb([...edges[10].slice(2,9),[39,-29.6]],1,false,false);
  kerb([[40,-28.1],[49,-29.4],[57,-32.7],[64,-37.6],[68,-39.9],[75,-41],[90,-40.92]]);
  kerb([[57.3,-25.8],[67,-33.2],[70,-34.5],[74,-35.3],[90,-35.05]],-1);
  kerb([park[0],park[1],...park.slice(2,6)],1,false,false);
  // Small retaining walls against the uphill plots.
  for(const path of [[[-90,-20],[-46,-16.2],[-31,-14.49]],
    [[-5.9,-34],[-6.48,-47],[-8.28,-67],[-9.6,-91]],
    [[7.96,-47.95],[12.91,-41.19],[17.83,-36.78],[20.32,-35.13],[25.92,-32.5],[31.32,-30.87],[36.22,-30.29]]]){
    strip(concrete,at,path,[[-.2,-.17],[-.145,.74],[-.192,.76],[-.192,.87],[.18,.87],[.18,.76],[.12,.74],[.205,-.17]],gray(.84));
  }
}
function barriers({concrete,metal},at){
  const enamel=[.71,.701,.645], zinc=[.366,.386,.379];
  function fence(path,pickets){
    strip(concrete,at,path,rectangle(-.107,.107,-.075,.224),gray(.8));
    const line=frames(path,2.02).map(f=>f.point(0));
    for(let i=0;i<line.length;i++){
      const q=line[i];
      pipe(metal,at(...q,.184),at(...q,1.136),.051,zinc);
      if(!i) continue;
      const p=line[i-1];
      // Open inside the post, so two pipe ends never share a cap face.
      for(const h of [.448,1.058]) pipe(metal,at(...p,h),at(...q,h),.034,enamel,7,false,false);
      if(pickets){
        const count=Math.ceil(dist(p,q)/.319);
        for(let j=1;j<count;j++){
          const a=lerp2(p,q,j/count);
          pipe(metal,at(...a,.444),at(...a,1.06),.019,zinc,5);
        }
      }
    }
  }
  fence(range(north,-90,-4.4),true);
  fence(range(north,5.53,90),true);
  fence([[-90,-11.59],[-46.4,-8.8],[-26,-6.7],[-10.7,-4.5],[-10.5,-5.8],[-4.3,-5.02]],false);
  fence([[6.38,-1.74],[15,-.52],[26,1.05],[35,2.34],[62.5,6.15],[90,10.08]],false);
  function guard(path,side){
    let section=[[-.012,.45],[-.012,.793],[.051,.793],[.134,.743],[.134,.689],
      [.066,.625],[.134,.559],[.134,.498],[.051,.45]];
    if(side<0) section=section.reverse().map(([d,h])=>[-d,h]);
    strip(metal,at,path,section,enamel,1.91);
    const rows=frames(path,1.91);
    rows.forEach(({point},i)=>{
      const q=point(-side*.048);
      pipe(metal,at(...q,.021),at(...q,.858),.069,zinc);
      if(i%6===3 && rows.length>9){
        const p=at(...q,1.068);
        pipe(metal,at(...q,.82),p,.024,zinc,6);
        const along=V(.105,0,.014);
        pipe(metal,p.clone().sub(along),p.clone().add(along),.083,enamel,10);
        pipe(metal,p.clone().addScaledVector(along,.97),p.clone().addScaledVector(along,1.32),.062,[.68,.224,.037],10);
      }
      if(i===0||i===rows.length-1){
        const b=point(side*.072);
        pipe(metal,at(...b,.411),at(...b,.825),.131,[.638,.632,.59],10);
      }
    });
  }
  for(const [a,b] of [[-90,-22.59],[-17.54,90]]) guard(shift(range(sea,a,b),.332),-1);
  guard([[-10.15,1.44],[-5.03,2.1],[-4.83,2.57]],1);
  guard([[5.82,3.77],[8.27,4.1],[15.6,5.12]],1);
}

function seawall({concrete,metal},at){
  const rand=generator(1954);
  const section=[[-.15,-.18],[-.15,.147],[.118,.147],[.15,.117],[.15,-.18]];
  const profile=[[1.03,-1.78],[1.03,.659],[.985,.69],[.985,.782],[1.021,.811],
    [1.474,.811],[1.505,.782],[1.505,.655],[1.46,.623],[1.57,-1.78]];
  for(const [a,b] of [[-90,-22.59],[-17.54,90]]){
    strip(concrete,at,shift(range(sea,a,b),-1.19),section,gray(.95));
    const n=Math.ceil((b-a)/6.55);
    for(let i=0;i<n;i++){
      const start=blend(a,b,i/n),end=blend(a,b,(i+1)/n)-.049;
      const course=range(sea,start,end);
      const base=.78+.153*rand();
      // Found on the road datum even when the beach drops below the parapet.
      const rows=frames(course,1.37).map(({point})=>{
        const h=at(...point(0)).y;
        return profile.map(([d,y])=>{const [x,z]=point(d);return V(x,h+y,z);});
      });
      sweep(concrete,rows,profile,gray(base),false,(j,k)=>{
        const stain=noise(start+k*.86,5)*.065;
        if(j>=1&&j<=7) return gray(1.06+stain);
        return [base+stain,base+stain-.022,base+stain-.071];
      });
    }
  }
  // Access from the pedestrian crossing. Fit the flight to the host's
  // beach grade. A level test site gets a single step down off the landing.
  const x=-20.18,z=zAt(sea,x)+2.25;
  const top=at(x,z-.79,.163).y;
  const foot=at(x-.52,z+2.49,-.06).y;
  const n=Math.min(10,Math.max(1,Math.round((top-foot)/.158)));
  const dy=Math.min(.185,Math.max(.115,(top-foot)/n));
  const pt=(u,h,v)=>V(x+u-.18*v,top+h,z+v+.18*u);
  function tread(width,v0,v1,y,depth,tone){
    const section=rectangle(v0,v1,y-depth,y);
    sweep(concrete,[-width/2,0,width/2].map(u=>section.map(([v,h])=>pt(u,h,v))),section,tone);
  }
  tread(3.81,-1.274,0,0,.314,gray(1));
  for(let j=1;j<=n;j++){
    const v=(j-.5)*.32;
    tread(3.73,v-.156,v+.156,-j*dy,.406,gray(.92+.08*rand()));
  }
  for(const s of [-1,1]){
    const cheek=[[-.176,-.72],[-.176,.152],[-.13,.196],[.13,.196],[.176,.152],[.176,-.72]];
    const rows=[[-1.4,0],[0,0],[.16*n,-n*dy*.5],[.32*n,-n*dy]].map(([v,h])=>
      cheek.map(([w,y])=>pt(2.073*s-w,h+y,v)));
    sweep(concrete,rows,cheek,gray(.93));
    const u=1.75*s;
    const rail=[[u,.967,-1],[u,.967,0]];
    if(n>6) rail.push([u,.967-n*dy*.5,n*.16]);
    rail.push([u,.967-n*dy,n*.32]);
    for(const [a,h,b] of rail) pipe(metal,pt(a,h-1.14,b),pt(a,h,b),.045,[.37,.396,.401]);
    for(let j=1;j<rail.length;j++)pipe(metal,pt(...rail[j-1]),pt(...rail[j]),.04,[.55,.574,.557],8,j===1,j===rail.length-1);
  }
}

function furniture({wood,metal,dark},at) {
  const steel=[.146,.16,.162], rim=[.227,.232,.228];
  function utility(x,z,angle,h=0){
    const c=Math.cos(angle),s=Math.sin(angle);
    const pt=(u,y,v)=>at(x+c*u-s*v,z+s*u+c*v,y+h);
    box(dark,pt,0,.008,0,.97,.063,.566,[.081,.086,.08]);
    for(const u of [-.219,.219]){
      box(metal,pt,u,.051,0,.409,.048,.486,rim);
      for(let j=-3;j<=3;j++)box(metal,pt,u+.048*j,.077,0,.021,.064,.378,steel);
    }
  }
  for(const [x,z,t,h] of [[-7.98,2.21,.135],[-17.4,2.1,.13],[-29.4,1.1,.14],
    [7.84,4.65,.13],[17.92,6.7,.14],[45,11,.14],[-4.78,-19,1.52,.093],
    [-28.44,-13.44,.13,.093],[18.4,-25.6,.25],[31.48,-21.3,.1]]) utility(x,z,t,h);
  // Flush annuli and the unlettered raised lozenges of cast lids.
  const iron=[.083,.089,.087];
  for(const [x,z,r] of [[8.72,-38.14,.43],[7.91,-40.91,.202],[11.7,-20.7,.28],
    [21.15,-21.36,.26],[30.9,-21.27,.265],[-1.98,-42.14,.28],[-2.42,-32.85,.32],
    [-2.17,-19.81,.33],[4.97,-7.6,.295],[-12.1,-8.07,.3],[-31.42,-10.93,.318],
    [-54.5,-12.73,.26],[-66.41,3.46,.32],[-22.92,3.32,.34],[6.9,5.73,.297],
    [35.8,9.82,.34],[52,-23,.285],[78,-36.71,.3],[-3.6,-77.4,.29]]){
    const ring=(i,d,h)=>at(x+r*d*Math.cos(i*Math.PI/12),z+r*d*Math.sin(i*Math.PI/12),h);
    const center=at(x,z,.014);
    for(let i=0;i<24;i++){
      const a=ring(i,1,.014),b=ring(i+1,1,.014),c=ring(i,.843,.014),d=ring(i+1,.843,.014);
      metal.quad(a,b,ring(i+1,1,-.03),ring(i,1,-.03),steel);
      metal.quad(b,a,c,d,rim);
      dark.tri(center,d,c,iron);
    }
    for(let j=-2;j<=2;j++)for(let i=-2;i<=2;i++){
      if(i*i+j*j>7)continue;
      const u=x+i*r*.26,v=z+j*r*.26;
      const p=(dx,dz,h)=>at(u+r*dx,v+r*dz,h);
      const l=[[-.097,0],[0,.127],[.097,0],[0,-.127]];
      for(let k=0;k<4;k++)metal.tri(p(...l[k],.014),p(...l[(k+1)%4],.014),p(0,0,.021),steel);
    }
  }
  const level=at(-18.4,-22.48).y;
  const bench=(u,h,v)=>V(-18.4+u-.065*v,level+h,-22.48+v+.065*u);
  for(const x of [-.68,.68]){
    box(metal,bench,x,.22,0,.14,.55,.44,steel);
    box(metal,bench,x,.63,-.231,.08,.58,.072,steel);
  }
  for(let i=-1;i<=1;i++)box(wood,bench,0,.51,i*.156,1.88,.071,.138,[1,.91,.776]);
  for(const h of [.7,.87])box(wood,bench,0,h,-.183,1.88,.128,.064,[1.04,.97,.837]);
}

// Ochre ceramic warning blocks and ribbed guide tiles at the ramps.
function tactile({metal},at){
  const rand=generator(1382);
  function panel(x,z,t,n,guide=false){
    const c=Math.cos(t),s=Math.sin(t);
    const pt=(u,y,v)=>at(x+c*u-s*v,z+s*u+c*v,y);
    for(let i=0;i<n;i++){
      const u=(i-(n-1)/2)*.3;
      const tone=[.54+.075*rand(),.366+.046*rand(),.078];
      box(metal,pt,u,.007,0,.294,.066,.295,tone);
      if(guide){
        for(const v of [-.094,0,.094]){
          const shape=[[v-.023,.04],[v-.012,.047],[v+.012,.047],[v+.023,.04]];
          const rows=[u-.132,u+.132].map(a=>shape.map(([b,h])=>pt(a,h,b)));
          for(let j=0;j<3;j++)metal.quad(rows[0][j],rows[0][j+1],rows[1][j+1],rows[1][j],tone);
        }
      }else{
        for(let j=-2;j<=2;j++) for(let k=-2;k<=2;k++){
          const a=u+.055*j,b=.055*k;
          const ring=[[a-.015,b],[a,b+.015],[a+.015,b],[a,b-.015]].map(([u,v])=>pt(u,.04,v));
          for(let l=0;l<4;l++)metal.tri(ring[l],ring[(l+1)%4],pt(a,.048,b),tone);
        }
      }
    }
  }
  panel(-18.84,4.34,.135,12);
  panel(-18.84,4.04,.135,12);
  panel(-18.65,3.01,-1.44,6,true);
  panel(-20.55,15.79,.15,11);
  panel(-20.60,16.09,.15,11);
  panel(-5.74,3.78,-.845,6,true);
  panel(5.89,5.25,1.4,8,true);
  panel(-3.06,-3.68,1.69,5);
  panel(5.04,-3.51,1.5,6);
}

export function buildStreet(groundAt=()=>0) {
  const group=new THREE.Group();
  group.name='Kamakura coast and hillside streets';
  const at=(x,z,h=0)=>V(x,groundAt(x,z)+rise(x,z)+h,z);
  const parts={};
  for(const slot of ['asphalt','concrete','roadPaint','metal','dark','wood']) parts[slot]=batch(group,slot);
  const bins=buildPaving(parts,at);
  markings(parts.roadPaint,bins);
  streetEdges(parts,at);
  barriers(parts,at);
  seawall(parts,at);
  furniture(parts,at);
  tactile(parts,at);
  for(const part of Object.values(parts)) part.finish();
  return group;
}
