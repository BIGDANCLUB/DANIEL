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
  const i = path.findIndex(p=>p[0]>=x);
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
  add('yard',[[-96,-96],[96,-96],[96,52],[-96,52]]);
  // School gardens, the bank above the switchback and small private plots.
  add('bank',[[-95,-96],[-69,-96],[-69,-80],[-34,-79],[-34,-56],[-84,-53],[-87,-36],[-95,-35]]);
  add('path',[[-84,-64],[-79,-68],[-66,-69],[-59,-67],[-48,-68],[-37,-70],[-37,-68.6],
    [-48,-66.4],[-59,-65.4],[-66,-67.3],[-78,-66.5],[-84,-62.3]]);
  add('bank',[[-87,-46],[-18,-44],[-16,-33],[-32,-35],[-34,-33],[-86,-36]]);
  add('lot',[[-27,-84],[-12,-86],[-10,-59],[-9,-36],[-17,-35],[-17,-55],[-27,-55]]);
  add('bank',[[-12.2,-95],[-6,-95],[-3,-38],[-8.2,-34],[-9,-55]]);
  add('bank',[[-3,-95],[12,-95],[13,-81],[25,-78],[25,-69],[15,-63],[5,-61],[8,-48],[1,-39]]);
  add('bank',[[29,-94],[40,-94],[47,-67],[39,-62],[34,-72],[21,-73]]);
  add('bank',[[61,-95],[72,-95],[74,-65],[65,-62]]);
  add('bank',[[79,-60],[87,-62],[92,-54],[90,-42],[80,-40]]);
  add('bank',[[4,-54],[8,-56],[13,-49],[23,-41],[29,-38],[38,-41],
    [38,-34],[54,-37],[60,-42],[68,-41],[58,-30],[28,-24],[9,-36]]);
  add('bank',[[26,-53],[32,-51],[40,-50],[55,-53],[65,-57],[66,-54],[48,-48],[31,-45],[24,-48]]);
  add('lot',[[69,-94],[95,-94],[95,-66],[72,-66]]);
  add('lot',[[6,-18],[25,-18],[26,-4],[11,-2],[5,-3]]);
  add('bank',[[7,-6],[11,-7],[11,-2],[25,-2],[28,-1],[42,-.4],[55,1],[65,2],
    [71,1],[93,4],[93,14],[6,1]]);
  add('bank',[[-36,-26],[-31,-26],[-30,-12],[-35,-12]]);
  add('lawn',park);
  add('earth',[[-24,-22.9],[-18,-23.5],[-11,-22.8],[-7.4,-20.8],[-7,-16.5],
    [-11,-15.2],[-21,-15.7],[-24.3,-17.4]]);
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
  add('walk',[[3,-56],[4.3,-42],[5.1,-30.6],[5.5,-24],[5.8,-23.4],
    [5.9,-16.2],[5.1,-13.4],[6.3,-10.2],[7.7,-12.2],[10.1,-14.1],
    [12.5,-15.1],[20.6,-17.7],[25.2,-18.3],[32,-17.53],[35,-18.7],[37,-20.2],[38.4,-22.4],[39,-25.7],[39,-29.6],
    ...edges[10].slice(2,9).reverse()]);
  add('walk',[[39,-29.6],...edges[10].slice(9),[95,-40.9],[75,-41],[68,-39.9],
    [64,-37.6],[57,-32.7],[49,-29.4],[40,-28.1]]);
  add('walk',[[58,-24.2],[58.2,-25],...edges[12].slice(0,4).reverse(),
    [95,-35],[74,-35.3],[70,-34.5],[67,-33.2],[57.3,-25.8],[56.95,-24.6]]);
  add('walk',[[95,-12], [41,-18.45],[29,-19.35],[25.2,-18.3],...edges[13].slice(0,3).reverse()]);
  add('lawn',edges[5]);

  // Reservation, masonry apron and the beach. The bed and deck already
  // modelled in the crossing are holes, including the skew deck corners.
  add('grit',edges[3]);
  add('grit',[[5,-1.5],[6.38,-1.74],[15,-.52],[26,1.05],[35,2.34],
    [62.5,6.15],[95,10.8],[95,15.7],[5.53,3.356]]);
  add('walk',band(north.slice(0,4),shift(north.slice(0,4),.68)));
  add('walk',band([[5.53,3.356],[95,15.7]],[[5.53,4.04],[95,16.38]]));
  add('wall',band(sea,shift(sea,1.52)));
  add('apron',band(shift(sea,1.52),shift(sea,2.38)));
  add('sand',[...shift(sea,2.38),[95,54],[-95,54]]);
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
  const nx=120,nz=96;
  const X=i=>-90+i*180/nx, Z=j=>-92+j*142/nz;
  const cells=[], seams=new Map();
  // Record the break points on both sides of a tile boundary. Splitting
  // both incident faces at those same points prevents cracks on hillsides.
  for (let j=0;j<nz;j++) {
    const t=Z(j), b=Z(j+1);
    const row=regions.filter(r=>r.top<b && r.bottom>t);
    const segments=[];
    for (const {p} of row) {
      for (let k=0;k<p.length;k++) {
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

const tones = {
  highway:0x797b7b, road:0x818380, lane:0x858682, lot:0x757878, yard:0xaca89c,
  walk:0xccc9bc, bank:0x7c864f, path:0xbab29b, earth:0xb1a282, lawn:0x8e995a,
  wall:0xbdb8ab, apron:0x9e9b91, sand:0xa8a59b, grit:0x837769
};
function tint(type,x,z) {
  const color = new THREE.Color(tones[type]);
  const fleck=Math.sin(x*71.3+z*29.67)*Math.cos(z*67.12-x*41.21);
  const swell=Math.sin(x*.39+z*.17)+Math.sin(z*.62-x*.19);
  if (type==='sand') {
    const beach=z-zAt(sea,x);
    const wet=unit((z-36-.14*x-2*Math.sin(x*.07)+.8*swell)/9);
    color.lerp(new THREE.Color(0x7d776d),wet*.82);
    return color.multiplyScalar(1+.03*fleck+.039*Math.sin(beach*1.1+swell*.7)-.14*Math.exp(-beach+2.4));
  }
  if (type==='bank' || type==='lawn' || type==='earth') {
    if (type==='bank') color.lerp(new THREE.Color(0xafa079),unit(.3+.29*swell+.2*fleck));
    return color.multiplyScalar(1+.062*swell+.1*fleck);
  }
  if (type==='grit') return color.multiplyScalar(.97+.22*fleck+.04*swell);
  return color.multiplyScalar(.99+.025*swell+.046*fleck);
}

// The reference paint is at +.038. Ease down the adjoining pavement
// below it, keeping the 5 cm nominal lift away from the painted approaches.
function lift(x,z) {
  const coastal=Math.max(Math.abs(x)-37, Math.abs(z-.145*x-9)-9);
  const hill=Math.max(Math.abs(x)-8, -37-z, z-5);
  return .008+.042*unit(Math.min(coastal,hill)/3);
}
const V=(...p)=>new THREE.Vector3(...p);
function batch(group,name) {
  const pos=[],colors=[];
  function tri(a,b,c,ca,cb=ca,cc=ca) {
    for (const p of [a,b,c]) pos.push(p.x,p.y,p.z);
    for (let col of [ca,cb,cc]) {
      if (typeof col==='number') col=new THREE.Color(col);
      colors.push(col.r,col.g,col.b);
    }
  }
  function quad(a,b,c,d,col) {
    tri(a,b,c,col);
    tri(a,c,d,col);
  }
  function finish(shadows=false) {
    const g=new THREE.BufferGeometry();
    g.setAttribute('position',new THREE.Float32BufferAttribute(pos,3));
    g.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
    g.computeVertexNormals();
    const mesh=new THREE.Mesh(g,new THREE.MeshLambertMaterial({vertexColors:true}));
    mesh.name=name;
    mesh.receiveShadow=true;
    mesh.castShadow=shadows;
    group.add(mesh);
  }
  return {tri,quad,finish};
}

function markings(group,at) {
  const {tri,quad,finish}=batch(group,'Lane lines and approaches');
  const white=0xeeeade;
  const painted=([x,z])=>at(x,z,.03+.009*unit((lift(x,z)-.008)/.042));
  // Stroke a polyline with common mitres at bends, including those at
  // the join with the crossing's shoulder lines.
  function line(p,width) {
    const d=p.slice(1).map(([x,z],i)=>{
      const u=x-p[i][0], v=z-p[i][1], len=Math.hypot(u,v);
      return [-v/len,u/len,len];
    });
    const ends=p.map(([x,z],i)=>{
      const a=d[i-1]||d[0], b=d[i]||a;
      const k=width*.5/(1+a[0]*b[0]+a[1]*b[1]);
      return [-1,1].map(s=>[x+s*k*(a[0]+b[0]),z+s*k*(a[1]+b[1])]);
    });
    for (let i=0;i<d.length;i++) {
      const n=Math.ceil(d[i][2]/.85);
      let [a,b]=ends[i].map(painted);
      for (let j=1;j<=n;j++) {
        const [c,e]=ends[i].map((p,k)=>painted(p.map((v,l)=>blend(v,ends[i+1][k][l],j/n))));
        quad(a,b,e,c,white);
        a=c; b=e;
      }
    }
  }
  function arrow(x,z,t) {
    const pt=(u,v)=>painted([x+Math.cos(t)*u-Math.sin(t)*v,z+Math.sin(t)*u+Math.cos(t)*v]);
    line([[-1.95,0],[.6,0]].map(([u])=>[x+Math.cos(t)*u,z+Math.sin(t)*u]),.19);
    tri(pt(.6,-.48),pt(.6,.48),pt(1.95,0),white);
  }
  const left=[[-90,.16],[-71,.42],[-54,1.98],[-37,3.004],[-35,3.27]];
  const right=[[35,13.08],[37,13.08+2*1.58/12.6],[46,14.46],[73,18.05],[90,19.18]];
  line([[-89.97,.16],...left.slice(1)],.23);
  line([...right.slice(0,-1),[89.97,19.18]],.23);
  const west=[[-90,3.39],[-71,3.65],[-55,5.2],[-34,7.674]];
  const east=[[35,16.38],[46,16.38+11*4.32/30.33],[73,22.03],[90,23.41]];
  line([[-89.97,3.39],[-71,3.65],[-55,5.2]],.17);
  line(east.slice(0,2),.17);
  for (let x=-35.62;x>-55;x-=1.52) {
    const k=unit((x+55)/10);
    const z=zAt(west,x);
    line([[x-.79*k,z+.83*k],[x+.79*k,z-.83*k]],.43);
  }
  for (let x=46.8;x<89;x+=1.52) {
    const k=unit((x-46)/13), z=zAt(east,x);
    line([[x-.8*k,z+.87*k],[x+.8*k,z-.87*k]],.43);
  }
  const verge=shift(sea,-.74);
  verge[0]=[-89.94,zAt(verge,-89.94)];
  verge[verge.length-1]=[89.94,zAt(verge,89.94)];
  // End the extensions at the edges of the supplied crossing model.
  line([verge[0],verge[1],verge[2],[-35,zAt(verge,-35)]],.15);
  line([[35,zAt(verge,35)],...verge.slice(4)],.15);
  arrow(-50,3.94,.108);
  arrow(49,16.46,.124);
  arrow(69,23.5,Math.PI+.12);
  // Edge of the climbing street and short interrupted centre marks.
  line([[-4.38,-34.91],[-4.51,-37.01],[-4.99,-48.7],[-6.36,-68],[-7.96,-91.96]],.14);
  line([[-1.8,-69],[-3.22,-91.95]],.12);
  for (const p of [[[.37,-35.2],[.18,-38.2]], [[-.65,-47.8],[-1.1,-50.8]],
                   [[-2.05,-56.4],[-2.55,-59.4]], [[-3.45,-65],[-3.76,-68]]]) line(p,.14);
  arrow(-1.77,-25,Math.PI/2-.055);
  line([[46.6,-21.35],[46.3,-18.16]],.36);
  line([[59.2,-31.1],[60.85,-28.82]],.34);
  line([[73.3,-40.38],[77,-40.55],[89.96,-40.24]],.14);
  // Short bay dividers by the north-west car court.
  for (let j=0;j<6;j++) {
    const z=-57.7-2.63*j;
    line([[-22.45,z+.3],[-17.65,z]],.095);
  }
  finish();
}

// Sweep an anticlockwise (height, cross-street) section along the street.
// The basis points in the order travel, up, right.
function sweep(mesh,rows,colors,cap) {
  const start=rows[0], end=rows.at(-1);
  for (let i=2;i<start.length;i++) {
    mesh.tri(start[0],start[i],start[i-1],cap);
    mesh.tri(end[0],end[i-1],end[i],cap);
  }
  for (let i=1;i<rows.length;i++) {
    const a=rows[i-1], b=rows[i];
    for (let j=0;j<a.length;j++) {
      const k=(j+1)%a.length;
      mesh.quad(a[j],a[k],b[k],b[j],colors[j]);
    }
  }
}
function rect(mesh,p,x,y,z,w,h,d,color) {
  const rings=[x-w/2,x+w/2].map(u=>[p(u,y-h/2,z-d/2),p(u,y+h/2,z-d/2),
    p(u,y+h/2,z+d/2),p(u,y-h/2,z+d/2)]);
  sweep(mesh,rings,Array(4).fill(color),color);
}

function parkFurniture(mesh,at) {
  function hedge(x,z,u,v,w,h) {
    const dx=u-x,dz=v-z,l=Math.hypot(dx,dz), n=Math.ceil(l/.78);
    const rows=[];
    for (let i=0;i<=n;i++) {
      const t=i/n;
      const top=h+.034*Math.sin(i*2.7), r=w*.5;
      rows.push([[-.02,-r*.85],[top-.15,-r],[top,-r+.16],[top,r-.16],
        [top-.15,r],[-.02,r*.85]].map(([y,d])=>at(x+t*dx-d*dz/l,z+t*dz+d*dx/l,y)));
    }
    sweep(mesh,rows,[0x395736,0x577338,0x66823e,0x577638,0x425f36,0x2c4226],0x4b6738);
  }
  hedge(-23,-14.47,-14.7,-13.46,1.44,1.1);
  hedge(-14.38,-13.46,-7.3,-13.72,1.4,1.04);
  hedge(-28.48,-14.19,-28.17,-22.83,1.33,1.31);
  hedge(-25.65,-24.19,-18.8,-23.76,.86,.77);
  const p=(u,h,v)=>at(-18.4+u-.065*v,-22.48+v+.065*u,h);
  for (const x of [-.68,.68]) {
    rect(mesh,p,x,.22,0,.14,.55,.44,0x505453);
    rect(mesh,p,x,.63,-.231,.08,.58,.072,0x505453);
  }
  for (let i=-1;i<=1;i++) rect(mesh,p,0,.51,i*.156,1.88,.071,.138,0xa46f44);
  for (const h of [.7,.87]) rect(mesh,p,0,h,-.183,1.88,.128,.064,0xbb8653);
}
function distanceToEdge(x,z,p) {
  let best=Infinity;
  for (let i=0;i<p.length;i++) {
    const [a,b]=p[i], [c,d]=p[(i+1)%p.length];
    const u=c-a,v=d-b;
    const t=unit(((x-a)*u+(z-b)*v)/(u*u+v*v));
    best=Math.min(best,(x-a-t*u)**2+(z-b-t*v)**2);
  }
  return Math.sqrt(best);
}
function gardens(group,mesh,at,regions) {
  let seed=4027;
  const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
  const tau=2*Math.PI, greens=[0x416335,0x55773e,0x728741,0x395e40];
  const crowns=[], twigs=[], stems=[], occupied=[];
  // Reject a site if even the *outside* of its crown could cross a road,
  // rail boundary, building, wall or walkway.
  const forbidden=regions.filter(s=>!['bank','earth','yard','lawn'].includes(s.type));
  function clearance(x,z,r) {
    r=Math.min(r,(89.96-Math.abs(x))*.78,(z+91.96)*.78);
    for (const s of forbidden) {
      if (x+r<s.left || x-r>s.right || z+r<s.top || z-r>s.bottom) continue;
      r=Math.min(r,distanceToEdge(x,z,s.p)-.08);
    }
    return r;
  }
  function clump(list,x,y,z,rx,ry,rz,color) {
    const m=new THREE.Matrix4().makeRotationY(random()*tau);
    m.scale(V(rx,ry,rz)).setPosition(x,y,z);
    list.push({m,color});
  }
  function plant(x,z,r,h,tree) {
    const y=at(x,z).y;
    const tone=Math.floor(4*random());
    if (tree) clump(stems,x,y+.22*h,z,.045*h,.54*h,.045*h,0x6b5341);
    const base=tree ? .32*h : 0;
    const depth=h-base;
    clump(crowns,x,y+base+(tree ? .52 : .43)*depth,z,.77*r,(tree ? .49 : .56)*depth,.8*r,greens[tone]);
    const n=tree?5:3;
    for (let k=0;k<n;k++) {
      const a=(k+random()*.42)*tau/n, d=r*(.4+random()*.09);
      const ry=depth*(.27+.1*random());
      clump(twigs,x+Math.cos(a)*d,y+base+(.34+.21*random())*depth,z+Math.sin(a)*d,
        .47*r,ry,.42*r,greens[random()<.65?tone:(tone+1)%4]);
    }
  }
  // Elliptical clusters traced from the canopy patches. In narrow strips
  // reduce the radius and use lower shrubs to keep the same footprint.
  const patches=[
    // Garden behind the long school block and western bank
    [-85.6,-73,3.5,9,9,.44],[-88.1,-55,2,10,8,.24],
    [-73,-72,8,6,11,.6],[-62,-75.5,7,3.4,7,.52],
    [-50,-71.5,11,7,21,.58],[-78,-62.4,4.7,3.3,6,.2],
    [-65,-62,8,3,10,.29],[-49,-62,11,2.9,15,.34],
    [-71,-39.6,6.2,2.9,7,.16],[-56,-39.6,10,2.6,12,.33],
    [-37,-38.7,9,2.5,11,.21],[-24,-38,5,1.7,6,.1],
    [-33,-19,1.65,5.7,7,.09],
    // Above the climb
    [-9.6,-82,2.3,8.2,9,.27],[-8.2,-66,2.4,6,8,.24],
    [-6.65,-48.4,1.8,7.3,8,.18],
    [4,-86,4.4,7.1,9,.5],[6.5,-74,6.4,7.2,13,.49],
    [16.1,-72,8.2,4.65,12,.47],[34,-80,3.9,6.6,6,.45],
    [65.7,-77.4,3,12,8,.35],[85.7,-50.3,4,7,8,.46],
    // Narrow gardens either side of the crescent and behind the railway
    [10,-47.3,2,3.8,4,.1],[22,-38.2,5,3,6,.21],
    [35,-33.1,6.6,2,6,.07],[47,-34.2,5.3,2,5,.14],
    [39,-48.1,10,2.5,10,.24],[56,-52.8,6,3,6,.3],
    [9,-3.6,1,1.16,3,0],[21,-1.4,4.2,1.36,5,0],[39,1.17,6,1.4,7,.06],
    [53.3,2.63,5,1.33,6,0],[70,3.76,4.6,2.4,7,.12],[84,6.9,4,1.25,4,0]
  ];
  for (const [cx,cz,rx,rz,count,chance] of patches) {
    let remaining=count;
    for (let n=0;n<count*18 && remaining;n++) {
      const a=random()*tau, rho=Math.sqrt(random());
      const x=cx+rho*rx*Math.cos(a), z=cz+rho*rz*Math.sin(a);
      if (regions.find(s=>inside([x,z],s.p))?.type!=='bank') continue;
      const tree=random()<chance;
      const r=clearance(x,z,tree?1.5+random()*1.46:.6+random()*.85);
      if (r<(tree?1.18:.45) || occupied.some(([u,v,w])=>(x-u)**2+(z-v)**2<(.69*(w+r))**2)) continue;
      const h=tree?Math.min(6.9,2.14*r+.6+random()*1.4):.55+r*random()*1.5;
      plant(x,z,r,h,tree);
      occupied.push([x,z,r]);
      remaining--;
    }
  }
  for (const [x,z,r,h] of [[-28,-23.5,1.1,1.69],[-28.3,-17,1.12,1.7],
    [-22.9,-14.2,.89,1.34],[-7.37,-14,.97,1.47],[-6.56,-15.25,.81,1.32],
    [-6.8,-22.16,.88,1.49],[-16.86,-23.43,.69,.83]]) plant(x,z,r,h,false);

  function instances(name,geo,list) {
    const pos=geo.attributes.position;
    const colors=[];
    for (let i=0;i<pos.count;i++) {
      const x=pos.getX(i), y=pos.getY(i), z=pos.getZ(i);
      if (list!==stems) {
        const k=.984+.048*Math.sin(x*13+z*22+y*9)+.03*Math.sin(y*18+x*7);
        pos.setXYZ(i,x*k,y*k,z*k);
      }
      const v=.91+.26*y+.057*Math.sin(25*x-8*y-17*z);
      colors.push(v,v,v);
    }
    geo.computeVertexNormals();
    geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3));
    const m=new THREE.InstancedMesh(geo,new THREE.MeshLambertMaterial({vertexColors:true}),list.length);
    m.name=name;
    list.forEach(({m:matrix,color},i)=>{
      m.setMatrixAt(i,matrix);
      m.setColorAt(i,new THREE.Color(color));
    });
    m.castShadow=m.receiveShadow=true;
    group.add(m);
  }
  instances('Tree trunks',new THREE.CylinderGeometry(.56,1,1,7),stems);
  instances('Broadleaf crowns',new THREE.IcosahedronGeometry(1,1),crowns);
  instances('Outer leaf clusters',new THREE.IcosahedronGeometry(1,0),twigs);
  parkFurniture(mesh,at);
}

function traffic(mesh,at) {
  // Local longitudinal coordinate points towards the bonnet. Use the
  // grades under each pair of wheels to pitch and roll the rigid body.
  function car(x,z,t,paint) {
    const c=Math.cos(t),s=Math.sin(t);
    const road=(u,v)=>at(x+u*c-v*s,z+u*s+v*c);
    const dir=road(1.36,0).sub(road(-1.36,0)).normalize();
    const normal=road(0,.68).sub(road(0,-.68)).cross(dir).normalize();
    const right=dir.clone().cross(normal);
    const base=road(0,0);
    const p=(u,h,v)=>base.clone().addScaledVector(dir,u).addScaledVector(normal,h).addScaledVector(right,v);
    const glass=0x344957, rubber=0x26252a, hub=0xa2a6a5;
    const shell=[[-2.105,.72,.68],[-1.84,.785,.84],[1.77,.785,.84],[2.105,.75,.69]]
      .map(([u,r,h])=>[[.2,-r+.08],[.31,-r],[h-.08,-r],[h,-r+.11],
        [h,r-.11],[h-.08,r],[.31,r],[.2,r-.08]].map(([y,v])=>p(u,y,v)));
    sweep(mesh,shell,[rubber,paint,paint,paint,paint,paint,rubber,rubber],paint);
    const cabin=[[-1.76,.801,.7],[-1.16,1.4,.655],[-.9,1.47,.62],[.52,1.47,.62],
      [.81,1.39,.65],[1.48,.801,.695]];
    for (let i=1;i<cabin.length;i++) {
      const [a,h,r]=cabin[i-1], [b,k,w]=cabin[i];
      mesh.quad(p(a,h,-r),p(a,h,r),p(b,k,w),p(b,k,-w),i===1||i===5?glass:paint);
      for (const side of [-1,1]) {
        const pts=[p(a,.785,.738*side),p(a,h,r*side),p(b,k,w*side),p(b,.785,.738*side)];
        mesh.quad(...(side>0?pts.reverse():pts),glass);
      }
    }
    for (const side of [-1,1]) {
      rect(mesh,p,-.28,1.13,.69*side,.092,.61,.155,paint);
      rect(mesh,p,2.103,.558,.53*side,.09,.145,.318,0xfff5d9);
      rect(mesh,p,-2.103,.535,.53*side,.09,.17,.306,0xb54435);
      for (const u of [-1.36,1.36]) {
        function wheel(v,r,col) {
          const rows=[v-.084,v+.084].map(q=>Array.from({length:10},(_,j)=>{
            const angle=j*Math.PI/5;
            return p(u+r*Math.cos(angle),.314+r*Math.sin(angle),q);
          }));
          sweep(mesh,rows,Array(10).fill(col),col);
        }
        wheel(.735*side,.317,rubber);
        wheel(.772*side,.179,hub);
      }
    }
    rect(mesh,p,2.105,.37,0,.09,.14,.71,0x3b3e43);
  }
  car(-85,1.96,.03,0xd8d7ce);
  car(-75,-1.56,.05,0xb7c2c4);
  car(-61.8,3.08,.088,0x516471);
  car(-43.15,9.08,Math.PI+.15,0x46505a);
  car(-38.25,4.98,.119,0xe3e2d9);
  car(8.85,16.4,Math.PI+.14,0x3b4350);
  car(22.4,18.18,Math.PI+.14,0xc3c8c9);
  car(40.3,11.6,.13,0x425564);
  car(84,20.5,.094,0xe6e3d9);
}

export function buildStreet(groundAt=()=>0) {
  const group=new THREE.Group();
  group.name='Kamakura coast and hillside streets';
  const at=(x,z,h=0)=>V(x,groundAt(x,z)+lift(x,z)+h,z);
  const regions=layout();
  const surfaces=batch(group,'Paving, ballast shoulders, gardens and foreshore');
  groundMesh(regions,(a,b,c,type)=>{
    const [p,q,r]=[a,b,c].map(([x,z])=>at(Math.fround(x),Math.fround(z)));
    const area=(q.z-p.z)*(r.x-p.x)-(q.x-p.x)*(r.z-p.z);
    if (area<=1e-10) return;
    surfaces.tri(p,q,r,...[a,b,c].map(([x,z])=>tint(type,x,z)));
  });
  surfaces.finish();
  markings(group,at);
  const detail=batch(group,'Park furniture, clipped hedges and traffic');
  gardens(group,detail,at,regions);
  traffic(detail,at);
  detail.finish(true);
  return group;
}
